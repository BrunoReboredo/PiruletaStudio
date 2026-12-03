"""Windows desktop application. Python 3.11+, plus Pillow/OpenCV/imageio-ffmpeg for fast field exports."""
import base64
import re
import copy
import json
import math
import os
import queue
import sys
import threading
import time
import uuid
import tkinter as tk
from prematch_panel import PrematchPanel
from tkinter import ttk, filedialog, colorchooser, messagebox
from pathlib import Path
import webbrowser

from studio import Studio, GameConnection, defaults, validate, detect_decal, fingerprint, CARS, valid_media_keys
from server import make_server
from render import prepare, cached_clips, load_preparation
from library import Library
from obs import OBS, SCENES
from marker import MarkerPanel, install_check_style
from media import imported_manifest, mp4_duration
from vendor.postmatch.basic_metrics import CATALOG, normalize_metrics
from vendor.animations.paint_finishes import FINISHES

ROOT = Path(__file__).resolve().parent
if os.name == 'nt':
    import ctypes
    ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID('PiruletaStudio.Desktop')
DATA = (Path(sys.executable).resolve().parent if getattr(sys, 'frozen', False) else ROOT)/'data'
LIBRARY = Path(os.environ.get('LOCALAPPDATA', str(Path.home())))/'Piruleta Studio'/'Biblioteca'
LABELS = dict(prematch='Prepartido · estadísticas', field='Campo', pre='Coches', game='Partido', stats='Estadísticas',
              victory0='Victoria A', victory1='Victoria B', complete='Fin de serie')


class App:
    def __init__(self, root, library_dir=None):
        self.root = root
        self.library = Library(library_dir or LIBRARY)
        self.profile_fingerprints = set()
        self.legacy_fingerprints = set()
        root.title('Piruleta Studio 0.9 · Control de retransmisión')
        self.icon_image = tk.PhotoImage(master=root, file=str(ROOT/'vendor/branding/piruleta.png'))
        root.iconphoto(True, self.icon_image)
        if os.name == 'nt':
            root.iconbitmap(default=str(ROOT/'vendor/branding/piruleta.ico'))
        root.geometry('1280x940')
        root.minsize(1000, 760)
        root.configure(bg='#14121e')
        style = ttk.Style()
        style.theme_use('clam')
        install_check_style(root, style)
        style.configure('.', background='#201c2e', foreground='#faf6ff', font=('Segoe UI', 10))
        style.configure('TFrame', background='#14121e')
        style.configure('TLabelframe', background='#201c2e', padding=12)
        style.configure('TLabelframe.Label', foreground='#ffb4df', font=('Segoe UI', 11, 'bold'))
        style.configure('TEntry', fieldbackground='#100e18', foreground='#ffffff', padding=5)
        style.configure('TSpinbox', fieldbackground='#100e18', foreground='#ffffff', insertcolor='#ffffff', arrowsize=14)
        style.configure('TCombobox', fieldbackground='#100e18', foreground='#ffffff', padding=5)
        style.map('TCombobox', fieldbackground=[('readonly', '#100e18')], foreground=[('readonly', '#ffffff')])
        style.configure('TButton', background='#3b304b', padding=(12, 7))
        style.map('TButton', background=[('active', '#65415d')])
        style.configure('Accent.TButton', background='#e749a0', foreground='white', font=('Segoe UI', 10, 'bold'))
        style.configure('Title.TLabel', foreground='#FA54B7', background='#14121e', font=('Segoe UI', 25, 'bold'))
        # Use the same checks everywhere, retaining Elements' behavior.
        # Composite the current hover highlight halfway into the panel background.
        panel = style.lookup('Marker.TCheckbutton', 'background')
        hover = root.winfo_rgb(style.lookup('Marker.TCheckbutton', 'background', ('active',)))
        background = root.winfo_rgb(panel)
        half_hover = '#' + ''.join(f'{round((a+b)/2/257):02x}' for a, b in zip(hover, background))
        style.map('Marker.TCheckbutton', background=[('active', half_hover)])
        self.store = Studio()
        self.game = GameConnection(self.store)
        self.media = {}
        self.profile = None
        self.awaiting_opening = False
        self.loaded_marker_settings = None
        self.events = queue.Queue()
        self.cancelled = threading.Event()
        self.render_thread = None
        self.stop = threading.Event()
        self.obs = OBS()
        self.obs_settings = None
        self.obs_version = 0
        self.obs_ready = False
        self.server = make_server(self.store, self.media)
        self.url = f'http://127.0.0.1:{self.server.server_port}'
        threading.Thread(target=self.server.serve_forever, daemon=True).start()
        self.team_sync_job = None
        self.fields = []
        self.vars = {key: tk.StringVar(value=str(value)) for key, value in defaults().items() if key != 'teams'}
        self.vars['victory_header'] = tk.StringVar(value=defaults()['event'])
        self.vars['render_folder'] = tk.StringVar(value=str(DATA/'renders'))
        self.password = tk.StringVar()
        self.note = tk.StringVar(value='Completa los equipos para preparar la retransmisión.')
        self.status = tk.StringVar()
        self.obs_status = tk.StringVar(value='OBS · sin conectar')
        self.phase = tk.StringVar(value='Serie sin preparar')
        ttk.Label(root, text='PIRULETA STUDIO', style='Title.TLabel').pack(anchor='w', padx=24, pady=(18, 2))
        ttk.Label(root, text='Una serie. Un control. Toda la retransmisión.', background='#14121e', foreground='#b6a9c8').pack(anchor='w', padx=25, pady=(0, 14))
        self.tabs = ttk.Notebook(root)
        self.tabs.pack(fill='both', expand=True, padx=20)
        self.setup_tab, self.setup, self.setup_canvas = self.scroll_page()
        self.control_tab = ttk.Frame(self.tabs)
        self.control = ttk.Frame(self.control_tab, padding=12)
        self.control.pack(fill='both', expand=True)
        self.category_pages = {}
        self.tabs.add(self.setup_tab, text='  1 · Configuración de la serie  ')
        self.tabs.add(self.control_tab, text='  2 · Panel de control  ', state='disabled')
        def wheel(event):
            if event.widget.winfo_class() in ('TCombobox', 'TSpinbox', 'Text'):
                return
            canvas = self.category_pages.get(self.categories.select(), self.setup_canvas) if self.tabs.select() == str(self.control_tab) else self.setup_canvas
            canvas.yview_scroll(int(-event.delta/120), 'units')
        root.bind('<MouseWheel>', wheel)
        self.build_setup()
        self.build_control()
        self.populate(defaults())
        ttk.Label(root, textvariable=self.note, wraplength=1140, background='#14121e', foreground='#ffcf6a').pack(fill='x', padx=24, pady=(8, 2))
        ttk.Label(root, textvariable=self.status, background='#14121e', foreground='#b6a9c8').pack(fill='x', padx=24, pady=(0, 12))
        ttk.Label(
            root,
            text='Versión 0.9\nAplicación desarrollada por Bruno Reboredo Álvarez',
            justify='right', background='#14121e', foreground='#b6a9c8', font=('Segoe UI', 8),
        ).pack(anchor='e', padx=24, pady=(0, 10))
        root.protocol('WM_DELETE_WINDOW', self.close)
        threading.Thread(target=self.obs_loop, daemon=True).start()
        root.after(100, self.tick)

    def scroll_page(self, parent=None):
        page = ttk.Frame(parent or self.tabs)
        canvas = tk.Canvas(page, background='#14121e', highlightthickness=0)
        scroll = ttk.Scrollbar(page, orient='vertical', command=canvas.yview)
        canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side='right', fill='y')
        canvas.pack(side='left', fill='both', expand=True)
        inner = ttk.Frame(canvas, padding=16)
        item = canvas.create_window((0, 0), window=inner, anchor='nw')
        inner.bind('<Configure>', lambda e: canvas.configure(scrollregion=canvas.bbox('all')))
        canvas.bind('<Configure>', lambda e: canvas.itemconfigure(item, width=e.width))
        return page, inner, canvas

    def entry(self, parent, label, variable, row, browse=None):
        ttk.Label(parent, text=label).grid(row=row, column=0, sticky='w', padx=(0, 12), pady=5)
        ttk.Entry(parent, textvariable=variable).grid(row=row, column=1, sticky='ew', pady=5)
        if browse:
            ttk.Button(parent, text='Elegir…', command=browse).grid(row=row, column=2, padx=(6, 0))

    def schedule_team_sync(self, *_):
        if self.team_sync_job is not None:
            self.root.after_cancel(self.team_sync_job)
        self.team_sync_job = self.root.after_idle(self.sync_marker_teams)

    def sync_marker_teams(self):
        if self.team_sync_job is not None:
            self.root.after_cancel(self.team_sync_job)
        self.team_sync_job = None
        if not hasattr(self, 'marker') or self.store.armed:
            return
        with self.store.lock:
            for i, fields in enumerate(self.fields):
                team = self.store.config['teams'][i]
                team.update(name=fields['name'].get().strip(), short=fields['short'].get().strip(), abbreviation=fields['short'].get().strip()[:4])
                path = Path(fields['logo'].get())
                logo = ''
                try:
                    if path.is_file() and path.suffix.lower() in ('.png', '.jpg', '.jpeg') and path.stat().st_size <= 4_000_000:
                        data = path.read_bytes()
                        if data.startswith(b'\x89PNG\r\n\x1a\n') or data.startswith(b'\xff\xd8\xff'):
                            mime = 'image/png' if data.startswith(b'\x89PNG') else 'image/jpeg'
                            logo = 'data:'+mime+';base64,'+base64.b64encode(data).decode()
                except OSError:
                    pass
                team['logo'] = logo
                color = fields['color'].get()
                if re.fullmatch(r'#[0-9a-fA-F]{6}', color):
                    self.store.config['colors']['pink' if i == 0 else 'yellow'] = color
                self.marker.team_vars[i]['name'].set(team['name'])
                self.marker.team_vars[i]['abbreviation'].set(team['abbreviation'])
        self.marker.sync_colors()
        self.marker.refresh_match_controls()

    def build_setup(self):
        teams = ttk.Frame(self.setup)
        teams.pack(fill='x')
        for i in range(2):
            box = ttk.LabelFrame(teams, text=f'Equipo {i+1} · lado '+('azul' if i == 0 else 'naranja'))
            box.grid(row=0, column=i, sticky='nsew', padx=(0, 8) if i == 0 else (8, 0))
            teams.columnconfigure(i, weight=1)
            box.columnconfigure(1, weight=1)
            fields = {key: tk.StringVar() for key in ('name', 'short', 'logo', 'color', 'car', 'skin', 'skin_confirmed')}
            self.fields.append(fields)
            for key in ('name', 'short', 'logo', 'color'):
                fields[key].trace_add('write', self.schedule_team_sync)
            self.entry(box, 'Nombre *', fields['name'], 0)
            self.entry(box, 'Abreviatura *', fields['short'], 1)
            self.entry(box, 'Logo *', fields['logo'], 2, lambda i=i: self.pick_team(i, 'logo'))
            self.entry(box, 'Color *', fields['color'], 3, lambda i=i: self.pick_color(i))
            ttk.Label(box, text='Coche *').grid(row=4, column=0, sticky='w')
            ttk.Combobox(box, textvariable=fields['car'], values=CARS, state='readonly').grid(row=4, column=1, sticky='ew', pady=6)
            self.entry(box, 'Calcomanía', fields['skin'], 5, lambda i=i: self.pick_team(i, 'skin'))
            ttk.Button(box, text='Confirmar coche de la calcomanía', command=lambda i=i: self.confirm_skin(i)).grid(row=6, column=0, columnspan=3, sticky='w', pady=6)
        ttk.Label(self.setup, text='* Obligatorio. Calcomanías opcionales: solo Octane, Fennec y Dominus. ZIP o imagen; sin conversión entre coches.', wraplength=1080).pack(anchor='w', pady=12)
        series = ttk.LabelFrame(self.setup,text='Serie')
        series.pack(fill='x',pady=8)
        ttk.Label(series,text='Formato').pack(side='left')
        self.setup_format = tk.StringVar(value='')
        format_choice = ttk.Combobox(series,textvariable=self.setup_format,values=[f'BO{n}' for n in (1,2,3,4,5,7)],state='readonly',width=8)
        format_choice.pack(side='left',padx=10)
        def select_format(event=None):
            self.vars['bestof'].set(self.setup_format.get()[2:])
            self.vars['format_selected'].set('True')
        format_choice.bind('<<ComboboxSelected>>',select_format)
        self.build_animation_settings(self.setup)
        buttons = ttk.Frame(self.setup)
        buttons.pack(fill='x', pady=14)
        ttk.Button(buttons, text='Guardar configuración…', command=self.save).pack(side='left')
        ttk.Button(buttons, text='Cargar configuración…', command=self.load).pack(side='left', padx=8)
        self.continue_button = ttk.Button(buttons, text='Continuar al panel →', style='Accent.TButton', command=self.configure)
        self.continue_button.pack(side='right')

    def build_animation_settings(self, parent):
        prep = ttk.LabelFrame(parent,text='Preparación de animaciones')
        prep.pack(fill='x',pady=12)
        prep.columnconfigure(1, weight=1)
        self.entry(prep, 'Aplicación Blender', self.vars['blender'], 0, self.pick_blender)
        self.entry(prep, 'Guardar animaciones en', self.vars['render_folder'], 1, self.pick_render_folder)
        ttk.Label(prep, text='Modo de render').grid(row=2, column=0, sticky='w', pady=8)
        mode = ttk.Combobox(prep, textvariable=self.vars['render_engine'], values=('EEVEE', 'CYCLES'), state='readonly', width=14)
        mode.grid(row=2, column=1, sticky='w')
        ttk.Label(prep, text='EEVEE: rápido · CYCLES: calidad').grid(row=2, column=2, sticky='w')
        ttk.Label(prep, text='Estadio · Campo rápido').grid(row=5, column=0, sticky='w')
        stadium = ttk.Combobox(prep, textvariable=self.vars['stadium'], values=('Champions Field','Mannfield','Estadio DFH'), state='readonly')
        stadium.grid(row=5, column=1, sticky='ew', pady=8)
        self.entry(prep, 'Texto inicial de Campo', self.vars['field_title'], 9)
        self.entry(prep, 'Segundo texto de Campo', self.vars['field_subtitle'], 10)
        ttk.Label(prep, text='Texto de victoria').grid(row=7, column=0, sticky='w')
        self.victory_text = ttk.Entry(prep, textvariable=self.vars['victory_header'])
        self.victory_text.grid(row=7, column=1, sticky='ew', pady=8)
        ttk.Label(prep,text='Acabado común de los coches').grid(row=6,column=0,sticky='w')
        finish=ttk.Combobox(prep,textvariable=self.vars['paint_finish'],values=FINISHES,state='readonly')
        finish.grid(row=6,column=1,sticky='ew',pady=8)
        ttk.Label(prep,text='No modifica calcomanías personalizadas.').grid(row=6,column=2,sticky='w')

        ttk.Label(prep,text='Aperturas a preparar').grid(row=11,column=0,sticky='w',pady=8)
        ttk.Combobox(prep,textvariable=self.vars['opening_mode'],values=('Campo','Coches','Ambos'),state='readonly').grid(row=11,column=1,sticky='ew')
        ttk.Label(prep,text='Siempre se preparan las dos victorias.').grid(row=11,column=2,sticky='w',padx=8)
        self.entry(prep,'Logo del torneo en Campo',self.vars['field_logo'],12,self.pick_field_logo)
        for row,key,title in [(13,'field_relief','Relieve discreto en los textos'),(14,'field_motion','Entrada suave con desplazamiento')]:
            ttk.Checkbutton(prep,text=title,variable=self.vars[key],onvalue='True',offvalue='False',style='Marker.TCheckbutton').grid(row=row,column=0,columnspan=3,sticky='w',pady=4)
        for row,prefix,label in [(15,'field_title','Texto inicial'),(16,'field_subtitle','Segundo texto')]:
            ttk.Label(prep,text=label+' · formato').grid(row=row,column=0,sticky='w',pady=8)
            line=ttk.Frame(prep);line.grid(row=row,column=1,columnspan=2,sticky='ew')
            ttk.Spinbox(line,from_=16,to=200,textvariable=self.vars[prefix+'_size'],width=5).pack(side='left')
            ttk.Combobox(line,textvariable=self.vars[prefix+'_align'],values=('Izquierda','Centrado','Derecha'),state='readonly',width=9).pack(side='left',padx=4)
            ttk.Combobox(line,textvariable=self.vars[prefix+'_style'],values=('Negrita','Normal'),state='readonly',width=9).pack(side='left',padx=4)
            ttk.Entry(line,textvariable=self.vars[prefix+'_color'],width=10).pack(side='left',padx=4)
        ttk.Label(prep,text='Tamaño 16–200 px · alineación izquierda/centro/derecha · negrita/normal · color hexadecimal. Cambia estos datos y pulsa Continuar al panel.',wraplength=1050).grid(row=17,column=0,columnspan=3,sticky='w',pady=10)

    def pick_field_logo(self):
        path=filedialog.askopenfilename(filetypes=[('Logo PNG/JPG/WebP','*.png *.jpg *.jpeg *.webp')])
        if path:
            self.vars['field_logo'].set(path)

    def build_control(self):
        top = ttk.Frame(self.control)
        top.pack(fill='x', pady=(0, 8))
        ttk.Label(top, textvariable=self.phase, font=('Segoe UI', 17, 'bold'), background='#14121e').pack(side='left')
        self.start_button = ttk.Button(top, text='Iniciar serie', command=self.start, state='disabled', style='Accent.TButton')
        self.start_button.pack(side='right')
        connection = ttk.LabelFrame(self.control, text='Una única URL para OBS · fuente de navegador de 1920 × 1080')
        connection.pack(fill='x', pady=(0, 10))
        self.program_url = tk.StringVar(value=self.url+'/program')
        ttk.Entry(connection, textvariable=self.program_url, state='readonly').pack(side='left', fill='x', expand=True, padx=(0, 10))
        ttk.Button(connection, text='Copiar URL para OBS', command=self.copy_url,width=20).pack(side='right',padx=4)
        ttk.Button(connection,text='Vista del programa',style='PreviewControl.TButton',command=lambda:self.marker.open_browser(self.url+'/program'),width=20).pack(side='right',padx=4)
        ttk.Button(connection,text='Conectar al juego',command=lambda:self.marker.setup_game_api(),width=20).pack(side='right',padx=4)
        self.categories = ttk.Notebook(self.control)
        self.categories.pack(fill='both', expand=True)
        pages = {}
        for key, title in (('marker', 'Marcador'), ('blender', 'Blender y animaciones'), ('stats', 'Estadísticas'), ('program', 'Emisión y OBS')):
            page, inner, canvas = self.scroll_page(self.categories)
            self.categories.add(page, text='  '+title+'  ')
            self.category_pages[str(page)] = canvas
            pages[key] = inner
        self.marker = MarkerPanel(pages['marker'], self)
        ttk.Style(self.root).configure('PreviewControl.TButton', background='#F26722', foreground='white')
        self.build_animation_controls(pages['blender'])
        self.build_stats_controls(pages['stats'])
        self.build_program_controls(pages['program'])

    def build_animation_controls(self, parent):
        prep = ttk.LabelFrame(parent, text='Generar animaciones con Blender')
        prep.pack(fill='x', pady=(0, 12))
        row = ttk.Frame(prep)
        row.grid(row=3, column=0, columnspan=3, sticky='ew', pady=10)
        self.render_button = ttk.Button(row, text='Preparar vídeos · generar solo los que faltan', command=self.render, style='Accent.TButton')
        self.render_button.pack(side='left')
        ttk.Button(row, text='Cancelar generación', command=self.cancelled.set).pack(side='left', padx=8)
        ttk.Button(row, text='Cargar preparación…', command=self.load_manifest).pack(side='left')
        ttk.Label(prep, text='EEVEE es el modo rápido predeterminado. Solo los vídeos nuevos necesitan Blender 4.4 o posterior. '
                  'Se recuperan automáticamente los que coinciden con los equipos y el modo de render.', wraplength=980).grid(row=4, column=0, columnspan=3, sticky='w')
        references = ttk.Frame(prep)
        references.grid(row=8, column=0, columnspan=3, sticky='w', pady=8)
        ttk.Label(references, text='Referencias visuales:').pack(side='left')
        for filename, label in [('Plantilla.png', 'Coches'), ('Victoria.png', 'Victoria')]:
            ttk.Button(references, text=label, style='PreviewControl.TButton', command=lambda name=filename: self.show_animation_reference(name)).pack(side='left', padx=6)
        library = ttk.LabelFrame(parent, text='Biblioteca local de logos, calcomanías y vídeos')
        library.pack(fill='x', pady=(0, 12))
        ttk.Label(library, text=str(self.library.root), wraplength=980).pack(anchor='w')
        ttk.Label(library, text='Al continuar con los datos se guardan copias de tus recursos. La coincidencia se comprueba por contenido, '
                  'aunque el archivo tenga otro nombre o esté en otra carpeta.', wraplength=980).pack(anchor='w', pady=6)
        row = ttk.Frame(library)
        row.pack(fill='x')
        ttk.Button(row, text='Abrir biblioteca', command=self.open_library).pack(side='left')
        ttk.Button(row, text='Comprobar vídeos guardados', command=self.check_library).pack(side='left', padx=8)
        manual = ttk.LabelFrame(parent, text='Usar vídeos propios · no requiere Blender')
        manual.pack(fill='x', pady=(0, 12))
        manual.columnconfigure(1, weight=1)
        self.video_fields = {key: tk.StringVar() for key in ('field', 'pre', 'victory0', 'victory1')}
        for row, (key, title) in enumerate((('field', 'Campo'), ('pre', 'Coches'), ('victory0', 'Victoria equipo A'), ('victory1', 'Victoria equipo B'))):
            self.entry(manual, title, self.video_fields[key], row, lambda k=key: self.pick_video(k))
        ttk.Label(manual, text='Selecciona ambas victorias y al menos una apertura, Campo o Coches, en MP4 H.264. La duración de cada animación se detecta automáticamente. '
                  'Comprueba que cada victoria corresponde al equipo A/B de los datos iniciales.', wraplength=980).grid(row=4, column=0, columnspan=3, sticky='w', pady=10)
        ttk.Button(manual, text='Usar estos vídeos', command=self.use_manual_videos, style='Accent.TButton').grid(row=5, column=0, columnspan=3, sticky='w')
        self.video_summary = tk.StringVar(value='Sin vídeos preparados. Puedes generarlos o seleccionar los tuyos.')
        ttk.Label(parent, textvariable=self.video_summary, wraplength=980, foreground='#ffcf6a').pack(anchor='w', pady=8)

    def show_animation_reference(self, filename):
        from PIL import Image, ImageTk
        path = Path(__file__).resolve().parent/'vendor/animations/previews'/filename
        dialog = tk.Toplevel(self.root)
        dialog.title('Referencia de animación')
        image = Image.open(path)
        image.thumbnail((min(1200, self.root.winfo_screenwidth()-100), min(700, self.root.winfo_screenheight()-140)))
        photo = ImageTk.PhotoImage(image, master=dialog)
        label = ttk.Label(dialog, image=photo)
        label.image = photo
        label.pack(padx=10, pady=10)
        ttk.Label(dialog, text='Referencia del diseño. Los vídeos generados utilizan los datos de tus equipos.').pack(pady=(0, 10))

    def build_stats_controls(self, parent):
        self.statistics_tabs = ttk.Notebook(parent)
        self.statistics_tabs.pack(fill='both', expand=True)
        prematch_page = ttk.Frame(self.statistics_tabs, padding=12)
        postmatch_page = ttk.Frame(self.statistics_tabs, padding=12)
        self.statistics_tabs.add(prematch_page, text='Prepartido')
        self.statistics_tabs.add(postmatch_page, text='Postpartido')
        self.prematch_panel = PrematchPanel(prematch_page, self, self.library.root/'prepartido.json')
        parent = postmatch_page
        box = ttk.LabelFrame(parent, text='Estadísticas de final de partido')
        box.pack(fill='x')
        self.stats_auto = tk.BooleanVar(value=True)
        self.stats_duration = tk.StringVar(value='10')
        row = ttk.Frame(box)
        row.pack(fill='x', pady=8)
        ttk.Label(row, text='Duración predeterminada (segundos)').pack(side='left')
        ttk.Spinbox(row, from_=1, to=300, textvariable=self.stats_duration, width=7).pack(side='left', padx=10)
        ttk.Button(row, text='Aplicar duración', command=self.apply_stats_options).pack(side='left')
        ttk.Label(box, text='Aparecen automáticamente después de cada partido. En el último: MVP → victoria → estadísticas.', wraplength=980).pack(anchor='w', pady=8)
        comparison = ttk.Frame(box)
        comparison.pack(fill='x', pady=8)
        ttk.Label(comparison, text='Comparativa central').pack(side='left', padx=(0, 10))
        self.comparison_modes = {'Totales': 'total', 'Medias por jugador': 'mean', 'Diferencia entre equipos': 'difference', 'Porcentaje por equipo': 'share', 'No mostrar': 'none'}
        self.post_comparison = tk.StringVar(value='Totales')
        self.post_comparison_selector = ttk.Combobox(comparison, textvariable=self.post_comparison, values=list(self.comparison_modes), state='readonly', width=26)
        self.post_comparison_selector.pack(side='left')
        self.post_comparison_selector.bind('<<ComboboxSelected>>', self.apply_post_comparison)
        selection = ttk.LabelFrame(parent, text='Estadísticas básicas · máximo 6')
        selection.pack(fill='x', pady=12)
        self.metric_vars = {}
        for metric in CATALOG:
            var = tk.BooleanVar(value=metric['key'] in self.store.config['metrics'])
            self.metric_vars[metric['key']] = var
            ttk.Checkbutton(selection, text=metric['label'], variable=var, style='Marker.TCheckbutton',
                            command=lambda k=metric['key']: self.toggle_metric(k)).pack(anchor='w', pady=3)
        self.metric_order = tk.Listbox(selection, height=6, bg='#100e18', fg='white', exportselection=False)
        self.metric_order.pack(fill='x', pady=8)
        row = ttk.Frame(selection)
        row.pack(fill='x')
        ttk.Button(row, text='Subir', command=lambda: self.move_metric(-1)).pack(side='left')
        ttk.Button(row, text='Bajar', command=lambda: self.move_metric(1)).pack(side='left', padx=8)
        self.stats_summary = tk.StringVar(value='Esperando al primer partido finalizado.')
        ttk.Label(parent, textvariable=self.stats_summary, wraplength=980, foreground='#ffcf6a').pack(anchor='w', pady=18)
        self.refresh_metric_controls()

    def apply_post_comparison(self, event=None):
        with self.store.lock:
            self.store.config['team_mode'] = self.comparison_modes[self.post_comparison.get()]

    def refresh_metric_controls(self):
        if not hasattr(self, 'metric_vars'):
            return
        if hasattr(self, 'post_comparison'):
            mode = self.store.config.get('team_mode', 'total')
            self.post_comparison.set(next(k for k,v in self.comparison_modes.items() if v == mode))
        chosen = self.store.config['metrics']
        names = {m['key']:m['label'] for m in CATALOG}
        for key, var in self.metric_vars.items():
            var.set(key in chosen)
        self.metric_order.delete(0, 'end')
        for key in chosen:
            self.metric_order.insert('end', names[key])

    def toggle_metric(self, key):
        chosen = list(self.store.config['metrics'])
        if self.metric_vars[key].get():
            chosen.append(key)
        elif key in chosen:
            chosen.remove(key)
        try:
            with self.store.lock:
                self.store.config['metrics'] = normalize_metrics(chosen)
        except ValueError as exc:
            self.error(exc)
        self.refresh_metric_controls()

    def move_metric(self, direction):
        selected = self.metric_order.curselection()
        if not selected:
            return
        chosen = list(self.store.config['metrics'])
        i, j = selected[0], selected[0]+direction
        if 0 <= j < len(chosen):
            chosen[i], chosen[j] = chosen[j], chosen[i]
            with self.store.lock:
                self.store.config['metrics'] = chosen
            self.refresh_metric_controls()
            self.metric_order.selection_set(j)

    def build_program_controls(self, parent):
        view = ttk.LabelFrame(parent, text='Mostrar animaciones en la emisión')
        view.pack(fill='x', pady=8)
        for key in ('field', 'pre', 'victory0', 'victory1'):
            ttk.Button(view, text=LABELS[key], command=lambda k=key: self.force(k)).pack(side='left', padx=4)
        ttk.Button(view, text='Cortar animación', command=lambda: self.store.duration('cut')).pack(side='left', padx=10)

        stats = ttk.LabelFrame(parent, text='Mostrar estadísticas en la emisión')
        stats.pack(fill='x', pady=(0, 12))
        self.prematch_panel.build_visibility_control(stats)
        row = ttk.Frame(stats)
        row.pack(fill='x', pady=8)
        ttk.Label(row, text='Postpartido').pack(side='left', padx=(0, 10))
        ttk.Button(row, text='Mostrar hasta que las quite', command=lambda: self.show_statistics(False)).pack(side='left')
        ttk.Button(row, text='Ocultar estadísticas', command=self.store.hide_stats, style='Accent.TButton').pack(side='left', padx=8)

        scenes = ttk.LabelFrame(parent, text='Control de la emisión')
        scenes.pack(fill='x', pady=(0, 12))
        for key in ('game', 'complete'):
            ttk.Button(scenes, text=LABELS[key], command=lambda k=key: self.force(k)).pack(side='left', padx=4)
        ttk.Button(scenes, text='Cortar escena actual', command=lambda: self.store.duration('cut')).pack(side='left', padx=8)
        ttk.Button(scenes, text='Añadir 10 s', command=lambda: self.store.duration('extend')).pack(side='left')
        ttk.Button(scenes, text='Pausar / reanudar temporizador', command=lambda: self.store.duration('hold')).pack(side='left', padx=8)
        timing=ttk.Frame(parent)
        timing.pack(fill='x',pady=8)
        self.mvp_delay=tk.StringVar(value=str(self.store.config.get('mvp_delay',3)))
        ttk.Label(timing,text='Espera tras el inicio del podio / MVP (s)').pack(side='left')
        ttk.Spinbox(timing,from_=.5,to=30,increment=.5,textvariable=self.mvp_delay,width=7).pack(side='left',padx=8)
        ttk.Button(timing,text='Aplicar espera',command=self.apply_mvp_delay).pack(side='left')
        obs = ttk.LabelFrame(parent, text='Opcional · cambiar también las escenas de OBS (WebSocket 5)')
        obs.pack(fill='x', pady=10)
        row = ttk.Frame(obs)
        row.pack(fill='x')
        ttk.Label(row, text='Puerto').pack(side='left')
        ttk.Entry(row, textvariable=self.vars['obs_port'], width=7).pack(side='left', padx=8)
        ttk.Label(row, text='Contraseña').pack(side='left')
        ttk.Entry(row, textvariable=self.password, show='•', width=20).pack(side='left', padx=8)
        ttk.Button(row, text='Conectar y preparar escenas', command=self.connect_obs).pack(side='left')
        ttk.Label(obs, textvariable=self.obs_status, wraplength=980).pack(anchor='w', pady=8)
        ttk.Label(parent, text='La URL única funciona sin WebSocket ni contraseña. Añádela encima de la captura del juego y mantén la app abierta. '
                  'Si usas el control opcional de escenas, coloca la captura debajo de «Piruleta · Programa» en «Piruleta · Partido».', wraplength=980).pack(anchor='w', pady=8)

    def pick_render_folder(self):
        path = filedialog.askdirectory(title='Dónde guardar las animaciones generadas')
        if path:
            self.vars['render_folder'].set(path)

    def open_library(self):
        try:
            self.library.root.mkdir(parents=True, exist_ok=True)
            os.startfile(self.library.root)
        except Exception as exc:
            self.error(exc)

    def apply_mvp_delay(self):
        try:
            value=float(self.mvp_delay.get())
            if not math.isfinite(value) or not .5 <= value <= 30:
                raise ValueError('La espera tras MVP debe estar entre 0,5 y 30 segundos.')
            with self.store.lock:
                self.store.config['mvp_delay']=value
            self.note.set(f'Espera tras el podio / MVP: {value:g} segundos.')
        except ValueError as exc:
            self.error(exc)

    def change_victory_header(self, event=None):
        if not self.profile:
            return
        if self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            self.vars['victory_header'].set(self.profile.get('victory_header', self.profile['event']))
            return
        candidate = dict(self.profile, victory_header=self.vars['victory_header'].get())
        try:
            self.profile = validate(candidate)
        except ValueError as exc:
            self.error(exc)
            return
        self.profile_fingerprints = {fingerprint(self.profile)}
        self.media.clear()
        self.start_button.configure(state='disabled')
        self.check_library()

    def change_finish(self, event=None):
        if not self.profile:
            return
        if self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            self.vars['paint_finish'].set(self.profile.get('paint_finish','Brillante'))
            return
        self.profile['paint_finish']=self.vars['paint_finish'].get()
        self.profile_fingerprints={fingerprint(self.profile)}
        self.media.clear()
        self.start_button.configure(state='disabled')
        self.check_library()

    def change_stadium(self, event=None):
        if not self.profile:
            return
        if self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            self.vars['stadium'].set(self.profile.get('stadium','Champions Field'))
            return
        if any(len(self.vars[key].get().strip()) > 120 for key in ('field_title', 'field_subtitle')):
            self.error('Los textos de Campo admiten hasta 120 caracteres.')
            return
        self.profile['stadium'] = self.vars['stadium'].get()
        self.profile['field_title'] = self.vars['field_title'].get().strip()
        self.profile['field_subtitle'] = self.vars['field_subtitle'].get().strip()
        self.profile_fingerprints = {fingerprint(self.profile)}
        self.media.clear()
        self.start_button.configure(state='disabled')
        self.check_library()

    def change_engine(self, event=None):
        if not self.profile:
            return
        if self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            self.vars['render_engine'].set(self.profile.get('render_engine', 'EEVEE'))
            self.error('Cambia el modo antes de iniciar la serie o de generar sus vídeos.')
            return
        self.profile['render_engine'] = self.vars['render_engine'].get()
        self.media.clear()
        self.start_button.configure(state='disabled')
        for variable in self.video_fields.values():
            variable.set('')
        self.check_library()

    def check_library(self):
        if not self.profile or self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            return
        try:
            clips = cached_clips(self.profile, self.library.root)
            count = sum(clip is not None for clip in clips.values())
            if count == len(clips):
                self.accept_manifest(dict(fingerprint=fingerprint(self.profile), source='library',
                                          engine=self.profile.get('render_engine', 'EEVEE'),
                                          files={key: clip['path'] for key, clip in clips.items()}, reused=list(clips)))
                self.note.set('Los vídeos elegidos coinciden con la biblioteca y están listos. No hace falta renderizar.')
            else:
                self.video_summary.set(f'Biblioteca: {count}/{len(clips)} vídeos disponibles para '+self.profile.get('render_engine', 'EEVEE')+
                                       '. Preparar vídeos generará únicamente los que faltan.')
        except Exception as exc:
            self.error(exc)

    def pick_video(self, key):
        path = filedialog.askopenfilename(title='Seleccionar '+LABELS[key], filetypes=[('Vídeo MP4 H.264', '*.mp4')])
        if path:
            try:
                duration = mp4_duration(path)
                self.video_fields[key].set(path)
                self.video_summary.set(LABELS[key]+f' seleccionado · {duration:.2f} s. Pulsa Usar estos vídeos para aplicarlos.')
            except Exception as exc:
                self.error(exc)

    def use_manual_videos(self):
        if self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            self.error('Configura una nueva serie o espera a terminar la generación antes de cambiar los vídeos.')
            return
        try:
            manifest = imported_manifest(fingerprint(self.profile), {k: v.get() for k, v in self.video_fields.items() if v.get().strip()})
            self.accept_manifest(manifest)
        except Exception as exc:
            self.error(exc)

    def apply_stats_options(self):
        try:
            seconds = int(self.stats_duration.get())
            if not 1 <= seconds <= 300:
                raise ValueError('La duración debe estar entre 1 y 300 segundos.')
            with self.store.lock:
                self.store.stats_seconds = seconds
                self.store.stats_enabled = self.stats_auto.get()
            self.note.set(f'Estadísticas: {seconds} s. Aparición automática '+('activada.' if self.stats_auto.get() else 'desactivada.'))
            return True
        except Exception as exc:
            self.error(exc)
            return False

    def show_statistics(self, timed):
        if self.apply_stats_options():
            try:
                self.store.show_stats(timed)
            except Exception as exc:
                self.error(exc)

    def stats_timer(self, action):
        if self.store.phase == 'stats':
            self.store.duration(action)

    def populate(self, profile):
        for key, var in self.vars.items():
            value = profile.get(key, profile.get('event', defaults()['event']) if key == 'victory_header' else defaults().get(key, var.get()))
            if key.endswith('_align'):
                value = {'left':'Izquierda','center':'Centrado','right':'Derecha'}.get(value,value)
            elif key.endswith('_style'):
                value = {'bold':'Negrita','regular':'Normal'}.get(value,value)
            var.set(str(value))
        if hasattr(self,'setup_format'):
            self.setup_format.set(f"BO{profile['bestof']}" if profile.get('format_selected',False) else '')
        for fields, team in zip(self.fields, profile['teams']):
            for key, var in fields.items():
                var.set(team.get(key, ''))

    def collect(self):
        profile = {key: var.get() for key, var in self.vars.items()}
        for key in ('bestof', 'obs_port', 'api_port','field_title_size','field_subtitle_size'):
            profile[key] = int(profile[key])
        for key in ('field_title_align','field_subtitle_align'):
            profile[key] = {'Izquierda':'left','Centrado':'center','Derecha':'right'}.get(profile[key],profile[key])
        for key in ('field_title_style','field_subtitle_style'):
            profile[key] = {'Negrita':'bold','Normal':'regular'}.get(profile[key],profile[key])
        for key in ('format_selected','field_relief','field_motion'):
            profile[key] = profile.get(key) == 'True'
        profile['teams'] = [{k: v.get() for k, v in fields.items()} for fields in self.fields]
        return profile

    def error(self, exc):
        messagebox.showerror('Piruleta Studio', str(exc), parent=self.root)

    def pick_team(self, i, field):
        types = [('Calcomanía', '*.zip *.png *.jpg *.jpeg *.tga *.dds')] if field == 'skin' else [('Logo', '*.png *.jpg *.jpeg')]
        path = filedialog.askopenfilename(filetypes=types)
        if path:
            self.fields[i][field].set(path)
            if field == 'skin':
                self.fields[i]['skin_confirmed'].set('')
                try:
                    model = detect_decal(path)
                    if model:
                        self.fields[i]['car'].set(model)
                        self.note.set('Calcomanía identificada: '+model+'. Coche actualizado.')
                    else:
                        self.note.set('Coche no identificable. Confirma la compatibilidad de esta calcomanía.')
                except Exception as exc:
                    self.error(exc)

    def confirm_skin(self, i):
        fields = self.fields[i]
        if fields['skin'].get():
            fields['skin_confirmed'].set(fields['car'].get())
            self.note.set('Compatibilidad confirmada por el usuario para '+fields['car'].get())

    def pick_color(self, i):
        color = colorchooser.askcolor(color=self.fields[i]['color'].get(), parent=self.root)[1]
        if color:
            self.fields[i]['color'].set(color)

    def pick_blender(self):
        path = filedialog.askopenfilename(filetypes=[('Blender', 'blender.exe')])
        if path:
            self.vars['blender'].set(path)

    def marker_settings(self):
        excluded={'teams','bestof','game','format_selected','api_port'}
        settings={k:copy.deepcopy(v) for k,v in self.store.config.items() if k not in excluded}
        settings['colors']={k:v for k,v in settings['colors'].items() if k not in ('pink','yellow')}
        return settings

    def save(self):
        try:
            profile = self.collect()
            profile['marker_settings'] = copy.deepcopy(self.loaded_marker_settings if self.loaded_marker_settings is not None else self.marker_settings())
            path = filedialog.asksaveasfilename(defaultextension='.json', filetypes=[('Configuración de la serie', '*.json')])
            if path:
                Path(path).write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding='utf-8')
        except Exception as exc:
            self.error(exc)

    def load(self):
        path = filedialog.askopenfilename(filetypes=[('Configuración de la serie', '*.json')])
        if path:
            try:
                profile = json.loads(Path(path).read_text(encoding='utf-8-sig'))
                validated=validate(profile)
                settings=profile.get('marker_settings')
                if settings is not None and not isinstance(settings,dict):
                    raise ValueError('Los ajustes del marcador deben ser un objeto.')
                self.loaded_marker_settings=copy.deepcopy(settings)
                self.populate(validated)
            except Exception as exc:
                self.error(exc)

    def configure(self):
        try:
            profile = validate(self.collect())
            if self.store.armed and not messagebox.askyesno('Nueva serie', 'Esto detendrá la automatización y reiniciará el resultado de la serie. ¿Continuar?', parent=self.root):
                return
            self.profile_fingerprints = {fingerprint(profile)}
            self.legacy_fingerprints = {fingerprint(profile, include_stadium=False)}
            profile = self.library.import_profile(profile)
            self.profile_fingerprints.add(fingerprint(profile))
            self.legacy_fingerprints.add(fingerprint(profile, include_stadium=False))
            self.populate(profile)
            self.profile = profile
            self.awaiting_opening = False
            self.start_button.configure(text='Iniciar serie')
            settings=copy.deepcopy(self.loaded_marker_settings if self.loaded_marker_settings is not None else self.marker_settings())
            self.store.configure(profile)
            if settings:
                from vendor.overlay.app import normalize_config
                base=copy.deepcopy(self.store.config)
                base.update({k:v for k,v in settings.items() if k not in ('teams','bestof','game','format_selected','api_port','colors')})
                base['colors'].update({k:v for k,v in settings.get('colors',{}).items() if k not in ('pink','yellow')})
                self.store.config=normalize_config(base)
            self.loaded_marker_settings=None
            self.media.clear()
            self.start_button.configure(state='disabled')
            self.game.connect(profile['api_port'])
            self.tabs.tab(self.control_tab, state='normal')
            self.tabs.select(self.control_tab)
            self.marker.sync()
            for variable in self.video_fields.values():
                variable.set('')
            self.video_summary.set('Sin vídeos preparados para esta serie.')
            self.note.set('Datos sincronizados. Prepara los vídeos elegidos antes de iniciar la serie.')
            self.check_library()
        except Exception as exc:
            self.error(exc)

    def render(self):
        if not self.profile:
            self.error('Completa los datos de la nueva serie antes de preparar vídeos.')
            return
        try:
            if fingerprint(validate(self.collect())) != fingerprint(self.profile):
                self.error('Hay cambios en Configuración de la serie. Pulsa Continuar al panel para aplicarlos antes de preparar vídeos.')
                return
        except (ValueError,OSError) as exc:
            self.error(exc)
            return
        if self.store.armed:
            self.error('Configura una nueva serie antes de volver a preparar sus escenas.')
            return
        if self.render_thread and self.render_thread.is_alive():
            return
        self.cancelled.clear()
        if self.vars['victory_header'].get().strip() != self.profile.get('victory_header', self.profile['event']):
            self.change_victory_header()
            if self.vars['victory_header'].get().strip() != self.profile.get('victory_header', self.profile['event']):
                return
        if any(self.vars[key].get().strip() != self.profile.get(key, '') for key in ('field_title', 'field_subtitle')):
            self.change_stadium()
            if any(self.vars[key].get().strip() != self.profile.get(key, '') for key in ('field_title', 'field_subtitle')):
                return
        profile = copy.deepcopy(self.profile)
        profile['blender'] = self.vars['blender'].get()
        profile['render_engine'] = self.vars['render_engine'].get()
        self.profile['render_engine'] = profile['render_engine']
        destination = self.vars['render_folder'].get().strip()
        if not destination:
            self.error('Selecciona dónde guardar las animaciones.')
            return
        self.render_button.configure(state='disabled')
        self.continue_button.configure(state='disabled')
        self.start_button.configure(state='disabled')
        self.note.set('Comprobando biblioteca. Se generarán solo los vídeos que falten · '+profile['render_engine'])
        def work():
            try:
                manifest = prepare(profile, destination, lambda msg: self.events.put(('note', msg)), self.cancelled,
                                   library_dir=self.library.root)
                self.events.put(('manifest', manifest))
            except Exception as exc:
                self.events.put(('error', str(exc)))
            finally:
                self.events.put(('render_done', None))
        self.render_thread = threading.Thread(target=work, daemon=True)
        self.render_thread.start()

    def accept_manifest(self, manifest):
        allowed = self.profile_fingerprints | {fingerprint(self.profile), fingerprint(self.profile,include_animation_options=False),fingerprint(self.profile,include_stadium=False,include_animation_options=False)}
        if 'field' not in manifest['files']:
            allowed |= self.legacy_fingerprints | {fingerprint(self.profile, include_stadium=False)}
        if manifest['fingerprint'] not in allowed:
            raise ValueError('La preparación corresponde a otros datos. Vuelve a generar los vídeos.')
        if not valid_media_keys(manifest['files']):
            raise ValueError('Se necesitan ambas victorias y al menos una apertura: Campo o Coches.')
        durations = {key: mp4_duration(path) for key, path in manifest['files'].items()}
        updated = copy.deepcopy(manifest)
        updated.update(durations=durations, version=uuid.uuid4().hex)
        self.media.clear()
        self.media.update(updated)
        with self.store.lock:
            self.store.scene_seconds = durations
        for key, path in updated['files'].items():
            self.video_fields[key].set(path)
        origin = 'Vídeos propios' if updated.get('source') == 'manual' else ('Biblioteca' if updated.get('source') == 'library' else 'Preparación de Blender')
        if updated.get('engine'):
            origin += ' · '+updated['engine']
        self.video_summary.set(origin+' lista · '+ ' / '.join(LABELS[k]+f': {v:.2f} s' for k,v in durations.items()))
        self.start_button.configure(state='normal')
        self.note.set('Los vídeos están listos. Ya puedes iniciar la serie.')

    def load_manifest(self):
        if self.store.armed or (self.render_thread and self.render_thread.is_alive()):
            self.error('Espera a terminar la preparación o configura una nueva serie.')
            return
        path = filedialog.askopenfilename(title='Selecciona un MP4 de la preparación (o un manifest.json antiguo)', filetypes=[('Vídeo de preparación','*.mp4'),('Preparación antigua','*.json')])
        if path:
            try:
                self.accept_manifest(load_preparation(path,self.library.root))
            except Exception as exc:
                self.error(exc)

    def choose_opening(self):
        dialog = tk.Toplevel(self.root)
        dialog.title('Escena inicial de la serie')
        dialog.transient(self.root)
        dialog.resizable(False, False)
        result = [None]
        ttk.Label(dialog, text='¿Cómo quieres empezar la serie?', font=('Segoe UI',14,'bold')).pack(padx=28,pady=20)
        row = ttk.Frame(dialog, padding=16)
        row.pack(fill='x')
        def choose(value):
            result[0] = value
            dialog.destroy()
        for key, label in [('field','Campo'),('pre','Coches')]:
            ttk.Button(row, text=label, command=lambda k=key: choose(k), state='normal' if key in self.media['files'] else 'disabled').pack(side='left',padx=8)
        ttk.Button(row,text='Cancelar',command=dialog.destroy).pack(side='left',padx=8)
        dialog.grab_set()
        self.root.wait_window(dialog)
        return result[0]

    def start(self):
        if not self.profile:
            self.error('Completa los datos de la nueva serie antes de iniciarla.')
            return
        if not self.media:
            return
        if self.store.armed:
            self.error('La serie ya está iniciada. Para una nueva serie vuelve a Datos y pulsa Continuar.')
            return
        if not self.store.config.get('format_selected'):
            self.error('Selecciona el formato de la serie en Marcador antes de iniciarla.')
            return
        if not self.awaiting_opening:
            try:
                self.store.set_prematch_visibility(True)
            except ValueError:
                messagebox.showwarning('Prepartido no disponible','No hay estadísticas de prepartido listas. Puedes elegir la cinemática inicial.',parent=self.root)
            else:
                self.awaiting_opening = True
                self.start_button.configure(text='Elegir cinemática e iniciar')
                self.note.set('Prepartido en pantalla. Cuando quieras continuar, pulsa Elegir cinemática e iniciar.')
                return
        opening = self.choose_opening()
        if opening is None:
            return
        if opening not in self.media['files']:
            self.error('Falta el vídeo de Campo. Prepáralo o súbelo antes de elegir esta apertura.')
            return
        self.store.start(opening)
        self.awaiting_opening = False
        self.start_button.configure(text='Iniciar serie')
        self.start_button.configure(state='disabled')
        self.note.set('Serie iniciada. Las escenas seguirán los finales de partido del juego.')

    def force(self, phase):
        if phase in ('field', 'pre', 'victory0', 'victory1') and (not self.media or phase not in self.media['files']):
            self.error('Prepara los vídeos antes de mostrar esta escena.')
            return
        if phase == 'stats' and not self.store.postmatch:
            self.error('Todavía no hay estadísticas de un partido finalizado.')
            return
        seconds = self.store.scene_seconds.get(phase, self.store.stats_seconds if phase == 'stats' else None)
        self.store.transition(phase, seconds)

    def copy_url(self):
        self.root.clipboard_clear()
        self.root.clipboard_append(self.url+'/program')
        self.note.set('URL copiada. Pégala en una fuente de navegador de OBS de 1920 × 1080. No necesitas conectar WebSocket.')

    def connect_obs(self):
        try:
            port = int(self.vars['obs_port'].get())
            if not 1 <= port <= 65535:
                raise ValueError('Puerto OBS inválido.')
            self.obs_settings = (port, self.password.get())
            self.obs_version += 1
            self.obs_status.set('OBS · conectando…')
        except Exception as exc:
            self.error(exc)

    def obs_loop(self):
        version, revision = -1, -1
        while not self.stop.wait(.05):
            if self.obs_settings is None:
                continue
            try:
                if version != self.obs_version or not self.obs.sock:
                    port, password = self.obs_settings
                    self.obs.connect(port, password)
                    self.obs.prepare(self.url)
                    version, revision = self.obs_version, -1
                    self.events.put(('obs', 'OBS · conectado'))
                with self.store.lock:
                    current, phase = self.store.revision, self.store.phase
                if current != revision:
                    # Do not change the live OBS scene just by connecting during setup.
                    if self.store.armed:
                        self.obs.switch(phase)
                    revision = current
                if not hasattr(self, '_ping') or time.monotonic()-self._ping > 5:
                    self.obs.request('GetVersion')
                    self._ping = time.monotonic()
            except Exception as exc:
                self.obs.close()
                self.events.put(('obs', 'OBS · reintentando: '+str(exc)))
                self.stop.wait(2)

    def finish_series_form(self):
        """Keep the completed result on air while collecting the next series."""
        with self.store.lock:
            self.store.armed = False
        wins = ' — '.join(str(t['wins']) for t in self.store.config['teams'])
        self.phase.set('Serie finalizada · '+wins)
        self.profile = None
        self.profile_fingerprints.clear()
        self.start_button.configure(state='disabled')
        for fields in self.fields:
            for variable in fields.values():
                variable.set('')
        self.vars['bestof'].set('5')
        self.tabs.select(self.setup_tab)
        self.setup_canvas.yview_moveto(0)
        self.note.set('Serie finalizada ('+wins+'). Completa los datos de los nuevos equipos para preparar otra serie.')

    def tick(self):
        self.prematch_panel.refresh()
        self.store.tick()
        state = self.store.snapshot()
        self.marker.refresh()
        result = state['postmatch']
        self.stats_summary.set(('Último partido: '+result['config']['teams'][0]['name']+' '+str(result['match']['scores'][0])+' — '+str(result['match']['scores'][1])+' '+result['config']['teams'][1]['name']) if result else 'Esperando al primer partido finalizado.')
        s = state['studio']
        suffix = f' · {math.ceil(s["remaining"])} s' if s['remaining'] is not None else ' · temporizador pausado' if s['held'] else ''
        if s['waiting_podium'] and s['phase'] == 'game':
            suffix = ' · esperando al podio / MVP'
        elif s['podium_remaining'] is not None and s['phase'] == 'game':
            next_scene = 'victoria' if s['pending_victory'] else 'estadísticas'
            suffix = f' · {next_scene} en {math.ceil(s["podium_remaining"])} s'
        self.phase.set(('Serie preparada · pendiente de inicio' if not self.store.armed and self.profile else LABELS[s['phase']])+suffix)
        self.status.set(state['connection']['status']+'   |   '+self.url+'/program'+('   |   Corrección manual activa' if s['manual'] else ''))
        while True:
            try:
                kind, value = self.events.get_nowait()
            except queue.Empty:
                break
            if kind == 'note':
                self.note.set(value)
            elif kind == 'obs':
                self.obs_status.set(value)
            elif kind == 'manifest':
                try:
                    self.accept_manifest(value)
                except Exception as exc:
                    self.error(exc)
            elif kind == 'error':
                self.error(value)
                self.note.set(value)
            elif kind == 'render_done':
                self.render_button.configure(state='normal')
                self.continue_button.configure(state='normal')
                if self.media and not self.store.armed:
                    self.start_button.configure(state='normal')
        if self.store.armed and s['phase'] == 'complete' and state['series']['complete']:
            self.finish_series_form()
        self.root.after(100, self.tick)

    def close(self):
        if self.team_sync_job is not None:
            self.root.after_cancel(self.team_sync_job)
            self.team_sync_job = None
        if hasattr(self, 'prematch_panel'):
            self.prematch_panel.active = False
        self.stop.set()
        self.cancelled.set()
        if self.render_thread and self.render_thread.is_alive():
            self.render_thread.join(timeout=6)
        self.game.disconnect()
        self.server.shutdown()
        self.server.server_close()
        self.obs.close()
        self.root.destroy()


if __name__ == '__main__':
    root = tk.Tk()
    App(root)
    root.mainloop()
