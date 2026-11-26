import base64
import binascii
import json
import mimetypes
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlsplit, parse_qs, unquote
from vendor.postmatch.data_sources import PRE_CATALOG as CATALOG
from vendor.overlay.app import FONT_DIRECTORY, FONT_TYPES, MAX_FONT_BYTES, preview_snapshot

ROOT = Path(__file__).resolve().parent
OVERLAY_ASSETS = ROOT/'vendor/overlay/assets'
ASSETS = {f'/assets/{name}': OVERLAY_ASSETS/name for name in
          ('torneo.png', 'bigness-league.png', 'rcs.png', 'rck.png', 'montserrat.ttf',
           'patrocinate-aqui.png', 'action-goal.png', 'action-assist.png', 'action-save.png', 'action-shot.png', 'action-demo.png')}


def make_server(store, media, port=18767):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_HEAD(self):
            self.do_GET(head=True)

        def do_GET(self, head=False):
            route = urlsplit(self.path).path
            if route.startswith('/sponsor/'):
                slot = route.removeprefix('/sponsor/')
                with store.lock:
                    logo = store.config['sponsors'].get(slot, {}).get('logo', '')
                header, _, encoded = logo.partition(',')
                if header not in ('data:image/png;base64', 'data:image/jpeg;base64'):
                    self.send_error(404)
                    return
                try:
                    data = base64.b64decode(encoded, validate=True)
                except (ValueError, binascii.Error):
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header('Content-Type', header[5:-7])
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                if not head:
                    self.wfile.write(data)
                return
            if route.startswith('/prematch-logo/'):
                identity = route.removeprefix('/prematch-logo/')
                with store.lock:
                    logo = store.prematch_logos.get(identity)
                if logo is None:
                    self.send_error(404)
                    return
                data, mime = logo
                self.send_response(200)
                self.send_header('Content-Type', mime)
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                if not head:
                    self.wfile.write(data)
                return
            if route in ('/state', '/preview-state', '/metrics'):
                state = preview_snapshot(store, parse_qs(urlsplit(self.path).query).get('replay') == ['1'], parse_qs(urlsplit(self.path).query).get('overtime') == ['1']) if route == '/preview-state' else store.snapshot()
                if route == '/preview-state':
                    state['prematch'] = None
                    if parse_qs(urlsplit(self.path).query).get('prematch') == ['1']:
                        try:
                            state['prematch'] = store.prematch_preview()
                        except ValueError as exc:
                            self.send_error(409, str(exc).encode('ascii', 'replace').decode())
                            return
                    state['overlay_visible'] = True
                    value=parse_qs(urlsplit(self.path).query).get('players',['3'])[0]
                    size=int(value) if value in ('1','2','3') else 3
                    for match in (state['match'], (state.get('postmatch') or {}).get('match', {})):
                        if 'players' in match:
                            match['players']=[p for t in (0,1) for p in [q for q in match['players'] if q['TeamNum']==t][:size]]
                if route == '/preview-state' and state.get('postmatch'):
                    state['postmatch']['visible'] = True
                state['media'] = {key: '/media/'+key+'?v='+media.get('version', media['fingerprint']) for key in media.get('files', {})}
                for slot, sponsor in state['config']['sponsors'].items():
                    if sponsor['logo']:
                        sponsor['logo'] = f"/sponsor/{slot}?v={hash(sponsor['logo'])}"
                data = json.dumps(CATALOG if route == '/metrics' else state, ensure_ascii=False).encode()
                self.send_response(200)
                self.send_header('Content-Type', 'application/json; charset=utf-8')
                self.send_header('Cache-Control', 'no-store')
                self.send_header('Content-Length', str(len(data)))
                self.end_headers()
                if not head:
                    self.wfile.write(data)
                return
            routes = {'/': ROOT/'program.html', '/program': ROOT/'program.html',
                      '/overlay': ROOT/'vendor/overlay/overlay.html',
                      '/team-totals.js': ROOT/'vendor/postmatch/team-totals.js',
                      '/postmatch': ROOT/'vendor/postmatch/postmatch.html',
                      '/audio/engine-start.wav': ROOT/'vendor/audio/engine-start.wav',
                      '/overlay-visibility.js': ROOT/'vendor/postmatch/overlay-visibility.js',
                      '/boost-animation.js': ROOT/'vendor/overlay/boost-animation.js',
                      **ASSETS}
            if route.startswith('/fonts/'):
                self.send_font(unquote(route.removeprefix('/fonts/')), head)
                return
            path = routes.get(route)
            if route.startswith('/media/'):
                value = media.get('files', {}).get(route[len('/media/'):])
                path = Path(value) if value else None
            if path is None or not path.is_file():
                self.send_error(404)
                return
            size = path.stat().st_size
            start, end = 0, size-1
            partial = False
            if self.headers.get('Range'):
                import re
                match = re.fullmatch(r'bytes=(\d*)-(\d*)', self.headers['Range'])
                if match and any(match.groups()):
                    a, b = match.groups()
                    if a:
                        start, end = int(a), min(int(b), size-1) if b else size-1
                    else:
                        start = max(0, size-int(b))
                    partial = True
                else:
                    start = size
                if start > end or start >= size:
                    self.send_response(416)
                    self.send_header('Content-Range', f'bytes */{size}')
                    self.end_headers()
                    return
            self.send_response(206 if partial else 200)
            self.send_header('Content-Type', mimetypes.guess_type(path.name)[0] or 'application/octet-stream')
            self.send_header('Content-Length', str(end-start+1))
            self.send_header('Accept-Ranges', 'bytes')
            self.send_header('Cache-Control', 'no-cache')
            if partial:
                self.send_header('Content-Range', f'bytes {start}-{end}/{size}')
            self.end_headers()
            if not head:
                try:
                    with path.open('rb') as file:
                        file.seek(start)
                        remaining = end-start+1
                        while remaining:
                            chunk = file.read(min(262144, remaining))
                            if not chunk:
                                break
                            self.wfile.write(chunk)
                            remaining -= len(chunk)
                except (ConnectionError, BrokenPipeError):
                    pass
        def send_font(self, filename, head):
            font = FONT_DIRECTORY / filename
            kind = FONT_TYPES.get(font.suffix.lower())
            if not kind or any(c in filename for c in '/\\:\0') or font.is_symlink():
                self.send_error(404)
                return
            try:
                with font.open('rb') as file:
                    data = file.read(MAX_FONT_BYTES + 1)
            except OSError:
                self.send_error(404)
                return
            mime, signatures = kind
            if len(data) > MAX_FONT_BYTES or not data.startswith(signatures):
                self.send_error(404)
                return
            self.send_response(200)
            self.send_header('Content-Type', mime)
            self.send_header('Content-Length', str(len(data)))
            self.send_header('Cache-Control', 'no-cache')
            self.end_headers()
            if not head:
                try:
                    self.wfile.write(data)
                except ConnectionError:
                    pass

    try:
        return ThreadingHTTPServer(('127.0.0.1', port), Handler)
    except OSError:
        return ThreadingHTTPServer(('127.0.0.1', 0), Handler)
