"""Full standalone Overlay controls, embedded in Studio's shared state."""
import copy
import json
import math
from pathlib import Path
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from vendor.overlay.app import App as OverlayApp, SERIES_FORMATS, DESIGNS, STATS_STYLES


def install_check_style(root, style):
    images = []
    for selected in (False, True):
        image = tk.PhotoImage(master=root, width=18, height=18)
        image.put('#b6a4c3', to=(0, 0, 18, 18))
        image.put('#e749a0' if selected else '#100e18', to=(1, 1, 17, 17))
        if selected:
            for x, y in [(4, 9), (5, 10), (6, 11), (7, 12), (8, 11), (9, 10), (10, 9), (11, 8), (12, 7), (13, 6)]:
                image.put('#ffffff', to=(x, y, x+2, y+2))
        images.append(image)
    root.marker_check_images = images
    style.element_create('Marker.indicator', 'image', images[0], ('selected', images[1]))
    style.layout('Marker.TCheckbutton', [('Checkbutton.padding', {'sticky': 'nswe', 'children': [
        ('Marker.indicator', {'side': 'left', 'sticky': ''}),
        ('Checkbutton.focus', {'side': 'left', 'sticky': 'w', 'children': [
            ('Checkbutton.label', {'sticky': 'nswe'})]})]})])



class MarkerPanel(OverlayApp):
    def __init__(self, parent, owner):
        self.owner = owner
        self.root = owner.root
        self.store = owner.store
        self.connection = owner.game
        style = ttk.Style(self.root)
        style.configure('Preview.TButton', background='#F26722', foreground='white')
        style.map('Preview.TButton',background=[('active','#F26722'),('pressed','#F26722')],foreground=[('active','white')])
        style.configure('PreviewControl.TButton', background='#F26722', foreground='white', padding=(12,6))
        style.map('PreviewControl.TButton', background=[('active','#F26722'),('pressed','#F26722')], foreground=[('active','white')])
        self.url = owner.url + '/overlay'
        self.vars, self.team_vars = {}, [{}, {}]
        head = tk.Frame(parent, bg='#12101a')
        head.pack(fill='x', padx=24, pady=(20, 12))
        tk.Label(head, text='Marcador en directo', fg='#fa54b7', bg='#12101a', font=('Segoe UI', 23, 'bold')).pack(side='left')
        self.apply_button = ttk.Button(head, text='Aplicar cambios', style='Control.TButton', command=self.apply)
        self.apply_button.pack(side='right')
        body = ttk.Frame(parent)
        body.pack(fill='both', expand=True, padx=24)
        left = ttk.Frame(body, padding=12)
        left.pack(side='left', fill='both', expand=True)
        nb = ttk.Notebook(left)
        self.design_tabs = nb
        nb.pack(fill='both', expand=True, pady=(0, 14))
        teams, visibility_page, design_page, cameras, advertising = (
            ttk.Frame(nb, padding=20) for _ in range(5))
        nb.add(teams, text='Ajustes')
        nb.add(visibility_page, text='Elementos')
        nb.add(design_page, text='Diseño')
        nb.add(cameras, text='Cámaras')
        nb.add(advertising, text='Publicidad')
        self.build_advertising_tab(advertising)
        design_page.columnconfigure(0, weight=1, uniform='design-halves')
        design_page.columnconfigure(2, weight=1, uniform='design-halves')
        design_page.rowconfigure(0, weight=1)
        design = ttk.Frame(design_page)
        design.grid(row=0, column=0, sticky='nsew', padx=(0, 18))
        tk.Frame(design_page, bg='white', width=1).grid(row=0, column=1, sticky='ns')
        backgrounds = ttk.Frame(design_page)
        backgrounds.grid(row=0, column=2, sticky='nsew', padx=(18, 0))
        ttk.Label(backgrounds, text='Fondos', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 10))
        visibility = ttk.Frame(visibility_page)
        visibility.pack(fill='x')
        ttk.Label(visibility, text='General', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 10))
        camera_options = ttk.Frame(visibility_page)
        ttk.Label(camera_options, text='Cámaras', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 8))
        advertising_options = ttk.Frame(visibility_page)
        ttk.Label(advertising_options, text='Publicidad', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 8))
        for key, title in [('show_sponsor_rotation', 'Publicidad rotativa'),
                           ('show_sponsor_replay', 'Publicidad en repetición'),
                           ('show_sponsor_overtime', 'Publicidad en prórroga')]:
            variable = tk.BooleanVar(value=self.store.config[key])
            self.vars[key] = variable
            ttk.Checkbutton(advertising_options, text='  '+title, variable=variable,
                            command=self.apply, style='Marker.TCheckbutton').pack(anchor='w', pady=3)
        self.palette_labels = {'dark': 'Fondo principal', 'pink': 'Equipo A', 'coral': 'Color central',
                               'yellow': 'Equipo B', 'text': 'Color del texto'}
        self.panel_color_vars = {}
        ttk.Label(backgrounds, text='Fondos vinculados a la paleta del marcador principal.').pack(anchor='w', pady=(0, 12))
        for key, label in [('boost0', 'Turbo · equipo A'), ('boost1', 'Turbo · equipo B'),
                           ('stats0', 'Estadísticas · equipo A'), ('stats1', 'Estadísticas · equipo B'),
                           ('players0', 'Jugadores equipo A'), ('players1', 'Jugadores equipo B')]:
            row = ttk.Frame(backgrounds)
            row.pack(fill='x', pady=3)
            ttk.Label(row, text=label, width=23).pack(side='left')
            var = tk.StringVar(value=self.palette_labels[self.store.config['panel_colors'][key]])
            self.panel_color_vars[key] = var
            selector = ttk.Combobox(row, textvariable=var, state='readonly', values=list(self.palette_labels.values()))
            selector.pack(side='left', fill='x', expand=True)
            selector.bind('<<ComboboxSelected>>', lambda event: self.apply())
        self.vars['scoreboard_gradient'] = tk.BooleanVar(value=self.store.config['scoreboard_gradient'])
        ttk.Checkbutton(backgrounds, text='  Fondo del marcador en degradado (desmarcado: plano)',
                        variable=self.vars['scoreboard_gradient'], command=self.apply,
                        style='Marker.TCheckbutton').pack(anchor='w', pady=6)
        ttk.Label(backgrounds, text='Al cambiar esos colores en Diseño, los fondos elegidos se actualizan también.',
                  wraplength=500, foreground='#b6a4c3').pack(anchor='w', pady=12)
        info_header = ttk.Frame(teams)
        info_header.pack(fill='x', pady=(0, 12))
        ttk.Label(info_header, text='Información del partido', font=('Segoe UI', 16, 'bold')).pack(side='left')
        match_info = ttk.Frame(teams)
        match_info.pack(fill='x')
        for column, weight in enumerate((1, 3, 4)):
            match_info.columnconfigure(column, weight=weight, uniform='matchinfo' if column > 0 else '')
        format_box = ttk.Frame(match_info)
        format_box.grid(row=0, column=0, sticky='nsew', padx=(0, 8))
        ttk.Label(format_box, text='Formato de la serie').pack(anchor='w', pady=(0, 5))
        self.format_var = tk.StringVar(value=f"BO{self.store.config['bestof']}" if self.store.config.get('format_selected') else '')
        self.format_selector = ttk.Combobox(format_box, textvariable=self.format_var, state='readonly',
                                          values=[f'BO{n}' for n in SERIES_FORMATS], width=7)
        self.format_selector.pack(fill='x')
        self.format_selector.bind('<<ComboboxSelected>>', self.change_format)
        for column, key, title in [(1, 'round', 'Texto de abajo'), (2, 'event', 'Texto de arriba')]:
            box = ttk.Frame(match_info)
            box.grid(row=0, column=column, sticky='nsew', padx=(0, 8) if column == 1 else 0)
            ttk.Label(box, text=title).pack(anchor='w', pady=(0, 5))
            self.vars[key] = tk.StringVar(value=self.store.config[key])
            field = ttk.Entry(box, textvariable=self.vars[key], width=15)
            field.pack(fill='x', expand=True)
            field.bind('<Return>', lambda event: self.apply())
        ttk.Separator(teams).pack(fill='x', pady=10)
        team_actions = ttk.Frame(teams)
        team_actions.pack(fill='x')
        for style_name, color in [('ResetSeries', '#1675bb'), ('SwapTeams', '#198f86'), ('ClearTeams', '#bc0060')]:
            style.configure(style_name+'.TButton', background=color, foreground='white', padding=(12, 12))
            style.map(style_name+'.TButton', background=[('active', color)])
        for column, text, command, button_style in [
                (0, 'Reiniciar serie', self.reset_series, 'ResetSeries.TButton'),
                (1, 'Cambiar equipos de lado', self.swap_teams, 'SwapTeams.TButton'),
                (2, 'Borrar nombres y escudos', self.clear_teams, 'ClearTeams.TButton')]:
            team_actions.columnconfigure(column, weight=1, uniform='teamactions')
            ttk.Button(team_actions, text=text, command=command, style=button_style).grid(
                row=0, column=column, sticky='ew', padx=(0, 10) if column < 2 else 0)
        team_columns = ttk.Frame(teams)
        team_columns.pack(fill='both', expand=True, pady=(53, 0))
        self.score_labels, self.win_labels, self.logo_labels = [], [], []
        self.logo_images, self.logo_sources = {}, {}
        for i, title in enumerate(('Equipo azul', 'Equipo naranja')):
            team_columns.columnconfigure(i, weight=1, uniform='teams')
            card = ttk.LabelFrame(team_columns, text=title.upper(), padding=20)
            card.grid(row=0, column=i, sticky='nsew', padx=(0, 12) if i == 0 else (12, 0))
            series_row = ttk.Frame(card)
            series_row.pack(fill='x', pady=(0, 18))
            score_box = ttk.Frame(series_row)
            score_box.pack(side='left', fill='x', expand=True)
            ttk.Label(score_box, text='Victorias de serie', foreground='#b6a4c3').pack(anchor='w')
            controls = ttk.Frame(score_box)
            controls.pack(anchor='w', pady=(4, 0))
            label = ttk.Label(controls, text='Serie 0', font=('Segoe UI', 15, 'bold'), width=9)
            label.pack(side='left')
            self.win_labels.append(label)
            ttk.Button(controls, text='−', width=3, style='Control.TButton', command=lambda i=i: self.win(i, -1)).pack(side='left', padx=(0, 4))
            ttk.Button(controls, text='+', width=3, style='Control.TButton', command=lambda i=i: self.win(i, 1)).pack(side='left')
            logo_label = ttk.Label(series_row, text='Sin escudo', anchor='center', width=12)
            logo_label.pack(side='right', padx=(12, 0))
            self.logo_labels.append(logo_label)
            variable = tk.StringVar(value=self.store.config['teams'][i]['name'])
            self.team_vars[i]['name'] = variable
            identity = ttk.Frame(card)
            identity.pack(fill='x', pady=(7,16))
            identity.columnconfigure(0,weight=1)
            ttk.Label(identity,text='Nombre').grid(row=0,column=0,sticky='w')
            ttk.Label(identity,text='Siglas (máx. 4)').grid(row=0,column=1,sticky='w',padx=(8,0))
            ttk.Entry(identity,textvariable=variable).grid(row=1,column=0,sticky='ew')
            abbreviation = tk.StringVar(value=self.store.config['teams'][i].get('abbreviation',self.store.config['teams'][i].get('short','')[:4]))
            self.team_vars[i]['abbreviation'] = abbreviation
            ttk.Entry(identity,textvariable=abbreviation,width=8,validate='key',validatecommand=(self.root.register(lambda v:len(v)<=4),'%P')).grid(row=1,column=1,padx=(8,0))
            logo_actions = ttk.Frame(card)
            logo_actions.pack(fill='x')
            ttk.Button(logo_actions, text='Subir escudo…', command=lambda i=i: self.logo(i)).pack(side='left', fill='x', expand=True, padx=(0, 8))
            ttk.Button(logo_actions, text='Quitar escudo', command=lambda i=i: self.clear_logo(i)).pack(side='left')
            goals = ttk.Frame(card)
            goals.pack(fill='x', pady=(12, 0))
            ttk.Label(goals, text='Goles del partido · API', foreground='#b6a4c3').pack(side='left')
            label = ttk.Label(goals, text='0', font=('Segoe UI', 18, 'bold'))
            label.pack(side='right')
            self.score_labels.append(label)
        ttk.Label(teams, text='[GAME]: partido actual · [SERIE]: formato de la serie. Tiempo y goles sincronizados por la API.',
                  foreground='#b6a4c3', anchor='center').pack(fill='x', pady=(0, 16))
        ttk.Label(design, text='Colores', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 10))
        colorrow = ttk.Frame(design)
        colorrow.pack(fill='x', pady=(0, 10))
        for column in range(3):
            colorrow.columnconfigure(column, weight=1, uniform='palette-buttons')
        self.color_vars = {}
        for index, (key, title) in enumerate(self.palette_labels.items()):
            cell = ttk.Frame(colorrow)
            cell.grid(row=index//3, column=index%3, sticky='ew', padx=3, pady=4)
            ttk.Label(cell, text=title).pack(anchor='w')
            value = tk.StringVar(value=self.store.config['colors'][key])
            self.color_vars[key] = value
            entry = ttk.Entry(cell, textvariable=value, width=10)
            entry.pack(fill='x')
            entry.bind('<Return>', lambda event: self.apply())
        ttk.Label(design, text='Estilos, tipografía y escala', font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(12, 10))
        self.entry(design, 'Estilo', 'design', choices=DESIGNS)
        self.font_selector = self.entry(design, 'Tipografía', 'font', choices=self.font_choices())
        ttk.Button(self.font_selector.master, text='Importar fuente…', command=self.import_font).pack(side='left', padx=(8, 0))
        self.entry(design, 'Escala (%)', 'scale', numeric=(50, 150))
        for k, label in [('show_logos', 'Escudos de equipos'), ('show_players', 'Turbo de todos los jugadores'), ('show_boost', 'Turbo del jugador en cámara'), ('show_player_actions', 'Iconos de acciones'), ('show_goal_replay', 'Barra de repetición de gol'), ('auto_series', 'Sumar victorias automáticamente (API)')]:
            v = tk.BooleanVar(value=self.store.config[k])
            self.vars[k] = v
            ttk.Checkbutton(visibility, text='  '+label, variable=v, command=self.apply,
                            style='Marker.TCheckbutton').pack(anchor='w', pady=2)
        for key, label in [('show_stats_camera', 'Cámara estadísticas'),
                           ('show_players_cameras', 'Cámaras turbos'),
                           ('auto_replay_cameras', 'Mostrar cámaras turbos durante 6,5 s al terminar la repetición')]:
            variable = tk.BooleanVar(value=self.store.config[key])
            self.vars[key] = variable
            ttk.Checkbutton(camera_options, text='  '+label, variable=variable,
                            command=lambda key=key: self.change_camera_mode(key),
                            style='Marker.TCheckbutton').pack(anchor='w', pady=5)
        ttk.Label(cameras, text='Nombre del jugador en Rocket League y enlace de visualización OBS Ninja / VDO.Ninja.',
                  wraplength=600, font=('Segoe UI', 12, 'bold')).pack(anchor='w', pady=(0, 8))
        camera_fields = ttk.Frame(cameras)
        camera_fields.pack(fill='both', expand=True)
        camera_fields.columnconfigure(1, weight=1)
        ttk.Label(camera_fields, text='Jugador').grid(row=0, column=0, sticky='w')
        ttk.Label(camera_fields, text='Enlace (?view=...)').grid(row=0, column=1, sticky='w')
        self.camera_vars = []
        for index in range(8):
            camera = self.store.config['cameras'][index] if index < len(self.store.config['cameras']) else {}
            name = tk.StringVar(value=camera.get('name', ''))
            url = tk.StringVar(value=camera.get('url', ''))
            ttk.Entry(camera_fields, textvariable=name, width=22).grid(row=index+1, column=0, sticky='ew', padx=(0, 10), pady=5)
            ttk.Entry(camera_fields, textvariable=url, width=35).grid(row=index+1, column=1, sticky='ew', pady=5)
            self.camera_vars.append((name, url))
        stats_row = ttk.Frame(visibility)
        stats_row.pack(fill='x', pady=3)
        self.vars['show_stats'] = tk.BooleanVar(value=self.store.config['show_stats'])
        ttk.Checkbutton(stats_row, text='  Mostrar estadísticas', variable=self.vars['show_stats'],
                        command=self.apply, style='Marker.TCheckbutton').pack(side='left', padx=(0, 8))
        self.vars['stats_style'] = tk.StringVar(value=self.store.config['stats_style'])
        stats_selector = ttk.Combobox(stats_row, textvariable=self.vars['stats_style'],
                                     values=STATS_STYLES, state='readonly', width=18)
        stats_selector.pack(side='left', fill='x', expand=True)
        stats_selector.bind('<<ComboboxSelected>>', lambda event: self.apply())

        curtain_row = ttk.Frame(visibility)
        curtain_row.pack(fill='x', pady=3)
        self.vars['show_events'] = tk.BooleanVar(value=self.store.config['show_events'])
        ttk.Checkbutton(curtain_row, text='  Cortina de gol', variable=self.vars['show_events'],
                        command=self.apply, style='Marker.TCheckbutton').pack(side='left', padx=(0, 8))
        self.vars['goal_style'] = tk.StringVar(value=self.store.config['goal_style'])
        curtain_selector = ttk.Combobox(curtain_row, textvariable=self.vars['goal_style'],
                                       values=['Torneo Piruleta', 'Bigness League', 'RCS', 'RCK'], state='readonly', width=18)
        curtain_selector.pack(side='left', fill='x', expand=True)
        curtain_selector.bind('<<ComboboxSelected>>', lambda event: self.apply())
        ttk.Button(curtain_row, text='Probar cortina', style='PreviewControl.TButton',
                   command=self.preview_goal).pack(side='left', padx=(5, 0))
        camera_options.pack(fill='x', pady=(18, 0))
        advertising_options.pack(fill='x', pady=(18, 0))
        ttk.Label(teams, text='Los equipos se cargan desde Datos de los equipos al continuar al panel.',
                  foreground='#b6a4c3').pack(anchor='w', pady=8)

        api = ttk.LabelFrame(parent, text='Conexión de Rocket League')
        api.pack(fill='x', padx=4, pady=10)
        ttk.Label(api, text='Puerto de la Stats API').pack(side='left')
        ttk.Entry(api, textvariable=owner.vars['api_port'], width=9).pack(side='left', padx=8)
        ttk.Button(api, text='Reconectar', command=self.reconnect).pack(side='left')
        ttk.Label(api, text='Una sola conexión para marcador y estadísticas.').pack(side='left', padx=12)

    def apply(self):
        if not super().apply():
            return False
        self.sync_colors()
        self.owner.note.set('Marcador actualizado. Las animaciones conservan los equipos de la preparación.')
        return True

    def clear_teams(self):
        for team in self.team_vars:
            team['name'].set('')
            team['abbreviation'].set('')
        with self.store.lock:
            for team in self.store.config['teams']:
                team['logo'] = ''
        self.apply()

    def swap_teams(self):
        if self.apply():
            self.store.swap_marker_sides()
            self.sync()
            self.owner.note.set('Equipos de lado intercambiados. La victoria preparada sigue al equipo correcto.')

    def change_format(self, event=None):
        super().change_format(event)
        if self.format_var.get() == f"BO{self.store.config['bestof']}":
            self.store.config['format_selected'] = True
            self.owner.vars['bestof'].set(str(self.store.config['bestof']))
            self.owner.vars['format_selected'].set('True')
            if hasattr(self.owner,'setup_format'):
                self.owner.setup_format.set(self.format_var.get())
            if self.owner.profile:
                self.owner.profile.update(bestof=self.store.config['bestof'], format_selected=True)
                from studio import fingerprint
                self.owner.profile_fingerprints.add(fingerprint(self.owner.profile))
                self.owner.legacy_fingerprints.add(fingerprint(self.owner.profile, include_stadium=False))
            self.draw()

    def reset_series(self):
        self.store.reset_series()
        self.sync()
        self.owner.note.set('Serie reiniciada. Las animaciones preparadas se conservan.')

    def preview_goal(self):
        from urllib.parse import urlencode
        styles = {'Torneo Piruleta': 'piruleta', 'Bigness League': 'bigness', 'RCS': 'rcs', 'RCK': 'rck'}
        query = urlencode(dict(preview=1, goal=1, curtain=styles[self.vars['goal_style'].get()]))
        self.open_browser(self.owner.url + '/overlay?' + query)

    def sync_colors(self):
        for key, value in self.color_vars.items():
            value.set(self.store.config['colors'][key])

    def sync(self):
        super().sync()
        self.sync_colors()
        if not self.store.config.get('format_selected'):
            self.format_var.set('')
        for index, (name, url) in enumerate(self.camera_vars):
            camera = self.store.config['cameras'][index] if index < len(self.store.config['cameras']) else {}
            name.set(camera.get('name', ''))
            url.set(camera.get('url', ''))
        self.owner.refresh_metric_controls()
        if hasattr(self.owner, 'prematch_panel'):
            self.owner.prematch_panel.sync(reconnect=True)
        if hasattr(self.owner,'mvp_delay'):
            self.owner.mvp_delay.set(str(self.store.config.get('mvp_delay',3)))

    def setup_game_api(self):
        from vendor.overlay.api_config import find_stats_ini, enable_stats_api
        folder = filedialog.askdirectory(parent=self.root, title='Selecciona la instalación de Rocket League')
        if not folder:
            return
        try:
            path = find_stats_ini(folder)
            if path is None:
                raise ValueError('No se encuentra TAStatsAPI.ini ni DefaultStatsAPI.ini en TAGame/Config.')
            backup, port = enable_stats_api(path)
            self.owner.vars['api_port'].set(str(port))
            self.reconnect()
            detail = f'\nCopia de seguridad: {backup}' if backup else ''
            messagebox.showinfo('Conexión preparada', 'Reinicia Rocket League para aplicar la configuración.' + detail, parent=self.root)
        except (OSError, ValueError) as exc:
            self.owner.error(exc)

    def reconnect(self):
        try:
            port = int(self.owner.vars['api_port'].get())
            if not 1 <= port <= 65535:
                raise ValueError('Puerto fuera de rango.')
            with self.store.lock:
                self.store.config['api_port'] = port
            self.connection.connect(port)
        except Exception as exc:
            self.owner.error(exc)

    def draw(self):
        self.refresh_match_controls()

    def refresh(self):
        self.refresh_match_controls()

    def refresh_match_controls(self):
        snapshot = self.store.snapshot()
        c, m = snapshot['config'], snapshot['match']
        for i in range(2):
            source = c['teams'][i]['logo']
            if self.logo_sources.get(i) != source:
                self.logo_sources[i] = source
                self.logo_images.pop(i, None)
                try:
                    image = tk.PhotoImage(master=self.root, data=source.split(',', 1)[1]) if source else None
                    if image:
                        image = image.subsample(max(1, math.ceil(max(image.width(), image.height()) / 64)))
                        self.logo_images[i] = image
                    self.logo_labels[i].configure(image=image or '', text='' if image else 'Sin escudo', width=0 if image else 12)
                except (tk.TclError, IndexError):
                    self.logo_labels[i].configure(image='', text='Escudo cargado', width=14)
            self.score_labels[i].configure(text=str(m['scores'][i]))
            self.win_labels[i].configure(text=f"Serie {c['teams'][i]['wins']}")
