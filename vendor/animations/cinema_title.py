"""Tournament intro layout and motion shared by preview and both exporters."""
import math
from pathlib import Path


def ensure_intro(project):
    from .cinema import layer, rectangle
    title = next((e for e in project['elements'] if e.get('layout_role') == 'tournament_title'), None)
    if title is None:
        title = next((e for e in project['elements'] if e['kind']=='text' and e.get('text')=='{torneo}'), None)
    first = bool(title and title.get('layout_role') != 'tournament_title')
    if title:
        title['layout_role'] = 'tournament_title'
    options = project.setdefault('intro', {})
    options.setdefault('relief', True)
    options.setdefault('motion', True)
    if first:
        title['fade'] = min(.6, (title['end']-title['start'])/2)
    logo = next((e for e in project['elements'] if e.get('layout_role')=='tournament_logo'), None)
    if logo is None and len(project['elements']) < 40:
        logo = layer('image', 'Logo del torneo', start=6, end=project['duration'], enabled=False)
        logo['layout_role'] = 'tournament_logo'
        logo['keys'] = [dict(time=0, corners=rectangle(45.5, 79, 9, 16))]
        project['elements'].append(logo)
    if options.get('layout_version', 0) < 2:
        if title:
            title['keys'] = [dict(time=0, corners=rectangle(8, 30, 84, 37.333333))]
        if logo:
            logo['keys'] = [dict(time=0, corners=rectangle(45.5, 79, 9, 16))]
        options['layout_version'] = 2
    round_title = next((e for e in project['elements'] if e.get('layout_role')=='round_title' or (e['kind']=='text' and e.get('text')=='{ronda}')),None)
    if round_title is None and len(project['elements']) < 40:
        round_title = layer('text','Ronda',text='{ronda}',start=3,end=5.7)
        project['elements'].append(round_title)
    if round_title and round_title.get('layout_role') != 'round_title':
        round_title.update(layout_role='round_title',start=3,end=5.7,fade=.6,
            font_size=100,alignment='center',font_style='bold',
            keys=[dict(time=0,corners=rectangle(8,30,84,37.333333))])
    for item in project['elements']:
        if item.get('layout_role') in ('tournament_title', 'opening_text', 'round_title'):
            item.setdefault('font_size', 100 if item is title else 54)
            item.setdefault('alignment', 'center')
            item.setdefault('font_style', 'bold' if item is title else 'regular')
            item['title_relief'] = bool(options['relief'])
            item['entry_motion'] = bool(options['motion'])
    if logo:
        from .stadium_layout import projected_keys
        signature = [4, project['stadium']]
        if logo.get('league_layout') != signature:
            # Place the competition mark beyond the ball on the midfield line.
            logo['keys'] = projected_keys(project['stadium'], 'C', 2200, 1400, 1610)
            logo['league_layout'] = signature
        teams = [e for e in project['elements'] if e.get('layout_role') in ('team_a','team_b') or e.get('name') in ('Escudo A','Escudo B')]
        start = min((e['start'] for e in teams), default=6)
        end = project['duration']
        logo.update(start=start, end=end, fade=min(.6,max(0,(end-start)/2)), entry_motion=False)
    return project


def motion_offset(item, seconds):
    if not item.get('entry_motion'):
        return 0
    duration = min(.7, (item['end']-item['start'])/2)
    u = min(1, max(0, (seconds-item['start'])/max(duration, .001)))
    return 5*(1-u)**3


def motion_corners(item, seconds):
    from .cinema import corners_at
    offset = motion_offset(item, seconds)
    return [[x, y+offset] for x, y in corners_at(item, seconds)]


def motion_keys(item, fps):
    if not item.get('entry_motion'):
        return item['keys']
    duration = min(.7, (item['end']-item['start'])/2)
    times = {float(k['time']) for k in item['keys']}
    times.update(item['start']+i/fps for i in range(math.ceil(duration*fps)+1) if i/fps<=duration)
    times.add(item['start']+duration)
    return [dict(time=t, corners=motion_corners(item, t)) for t in sorted(times)]


def title_image(item, variables):
    from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageColor
    from .cinema import text_value
    import textwrap
    text = text_value(item['text'], variables)
    lines = []
    for line in text.splitlines() or ['']:
        lines.extend(textwrap.wrap(line, width=60, break_long_words=False, break_on_hyphens=False) or [''])
    width, height = 1600, 400
    style = item.get('font_style','bold')
    font_path = Path('C:/Windows/Fonts')/('arialbd.ttf' if style=='bold' else 'arial.ttf')
    size = max(16, min(200, int(item.get('font_size',100))))
    def font_at(size):
        return ImageFont.truetype(str(font_path), size) if font_path.is_file() else ImageFont.load_default(size=size)
    font = font_at(size)
    image = Image.new('RGBA', (width, height))
    draw = ImageDraw.Draw(image)
    while (max(draw.textlength(line, font=font) for line in lines)>width-100 or size*1.25*len(lines)>height-40) and size>16:
        size -= 1
        font = font_at(size)
    spacing = size*1.25
    alignment = item.get('alignment','center')
    x, anchor = (50,'lm') if alignment=='left' else ((width-50,'rm') if alignment=='right' else (width/2,'mm'))
    color = ImageColor.getrgb(item['color'])
    if item.get('title_relief'):
        shadow = Image.new('RGBA', image.size)
        pen = ImageDraw.Draw(shadow)
        for i,line in enumerate(lines):
            y = height/2+(i-(len(lines)-1)/2)*spacing
            pen.text((x+8,y+13),line,font=font,anchor=anchor,fill=(0,0,0,200),stroke_width=4)
        image = Image.alpha_composite(image, shadow.filter(ImageFilter.GaussianBlur(6)))
        draw = ImageDraw.Draw(image)
        for i,line in enumerate(lines):
            y = height/2+(i-(len(lines)-1)/2)*spacing
            for depth in range(7,0,-1):
                draw.text((x+depth*.55,y+depth),line,font=font,anchor=anchor,fill=tuple(int(v*.18) for v in color)+(255,),stroke_width=2)
    for i,line in enumerate(lines):
        y = height/2+(i-(len(lines)-1)/2)*spacing
        draw.text((x,y),line,font=font,anchor=anchor,fill=color+(255,),stroke_width=2,stroke_fill=(0,0,0,180))
    return image


def square_logo(path):
    from PIL import Image, ImageOps
    with Image.open(path) as image:
        image = ImageOps.exif_transpose(image).convert('RGBA')
        image.thumbnail((1024,1024), Image.Resampling.LANCZOS)
        size = max(image.size)
        canvas = Image.new('RGBA',(size,size))
        canvas.paste(image,((size-image.width)//2,(size-image.height)//2))
        return canvas


def prepare_intro_assets(project, folder):
    folder = Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    for item in project['elements']:
        if not item.get('enabled',True):
            continue
        if item.get('layout_role') in ('tournament_title','opening_text','round_title'):
            image = title_image(item, project['variables'])
        elif item.get('layout_role')=='tournament_logo' and item.get('path'):
            image = square_logo(item['path'])
        else:
            continue
        path = folder/(item['id']+'_intro.png')
        image.save(path)
        item['prepared_image'] = str(path.resolve())
