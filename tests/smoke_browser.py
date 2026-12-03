"""Optional real-browser smoke check; run directly on Windows with Edge installed."""
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import subprocess
import tempfile
import threading
import sys
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from vendor.postmatch.app import preview_snapshot
from studio import Studio

ROOT = Path(__file__).resolve().parents[1]


def main():
    state = preview_snapshot(Studio())
    state['media'] = {}
    state['overlay_visible'] = True
    state['studio'] = dict(phase='game', revision=1, gameplay=True)
    state['config']['colors']['pink'] = '#00ff00'
    state['config']['colors']['yellow'] = '#0077ff'
    # Frozen result intentionally retains different colors.
    state['postmatch']['config']['colors']['pink'] = '#ff0000'
    program = (ROOT/'program.html').read_text(encoding='utf-8')
    program = program.replace('setTimeout(poll,50)', '')
    checks = '''
<script>
window.addEventListener('error',e=>document.body.dataset.error=e.message);
const wait=ms=>new Promise(r=>setTimeout(r,ms));
(async()=>{try{
 for(let n=0;n<100&&revision<0;n++)await wait(50);
 await wait(750);
 // Advance compositor animations explicitly in headless virtual time.
 for(let n=0;n<3;n++){if(blackAnimation)blackAnimation.finish();await wait(10)}
 if(getComputedStyle(document.getElementById('game')).opacity!=='1')throw Error('Initial game');
 let previous='game';
 for(const p of ['field','pre','stats','victory0','victory1','game','end']){
  const change=showScene(p),black=document.getElementById('fade');
  const outgoing=document.getElementById(previous);
  if(!outgoing.classList.contains('active'))throw Error('Outgoing replaced before black');
  if(blackAnimation.effect.getTiming().duration!==300)throw Error('Fade out duration');
  blackAnimation.pause();blackAnimation.currentTime=150;
  const darkening=Number(getComputedStyle(black).opacity);
  if(!(darkening>0&&darkening<1))throw Error('Missing darkening');
  blackAnimation.finish();await wait(10);
  blackAnimation.pause();
  if(blackAnimation.effect.getTiming().duration!==200)throw Error('Black hold duration');
  blackAnimation.currentTime=100;
  if(Number(getComputedStyle(black).opacity)!==1)throw Error('Black hold opacity');
  if(!outgoing.classList.contains('active'))throw Error('Replaced before hold finished');
  blackAnimation.finish();await wait(10);
  if(!document.getElementById(p).classList.contains('active'))throw Error('Missing switch at black');
  if(getComputedStyle(black).backgroundColor!=='rgb(0, 0, 0)')throw Error('Not black');
  blackAnimation.pause();blackAnimation.currentTime=0;
  if(Number(getComputedStyle(black).opacity)!==1)throw Error('Not fully black at midpoint');
  if(blackAnimation.effect.getTiming().duration!==300)throw Error('Fade in duration');
  blackAnimation.currentTime=150;
  const revealing=Number(getComputedStyle(black).opacity);
  if(!(revealing>0&&revealing<1))throw Error('Missing reveal');
  blackAnimation.finish();await change;
  if(Number(getComputedStyle(black).opacity)!==0)throw Error('Black layer remained');
  for(const id of ids){if(id!==p&&getComputedStyle(document.getElementById(id)).visibility!=='hidden')throw Error('Outgoing '+id)}
  if(!location.search.includes('noautoplay')&&p==='pre'&&document.getElementById('engine').paused)throw Error('Engine audio did not start in pre');
  if(p!=='pre'&&!document.getElementById('engine').paused)throw Error('Engine audio outside pre');
  previous=p;
 }
 const sample=await(await fetch('/state')).json(),overlay=document.getElementById('game').contentWindow;
 for(const [phase,gameplay,expected] of [['game',true,'visible'],['game',false,'hidden'],['pre',true,'hidden'],['stats',true,'hidden'],['victory0',true,'hidden'],['complete',true,'hidden']]){
  sample.overlay_visible=phase==='game'&&gameplay;overlay.render(sample);
  if(overlay.getComputedStyle(overlay.document.getElementById('stage')).visibility!==expected)throw Error('Marker visibility '+phase+' '+gameplay);
 }
 sample.overlay_visible=true;overlay.render(sample);
 if(overlay.document.getElementById('stage').className!=='rounded')throw Error('Rounded default');
 if(overlay.document.getElementById('stage').style.fontFamily!=='Verdana')throw Error('Verdana default');
 const rect=id=>overlay.document.getElementById(id).getBoundingClientRect();
 if(Math.abs(rect('series0').left-rect('logo0').left)>1)throw Error('Left pips alignment');
 if(Math.abs(rect('series1').right-rect('logo1').right)>1)throw Error('Right pips alignment');
 const engine=document.getElementById('engine');
 if(engine.duration!==8)throw Error('Engine audio did not decode: '+engine.duration);
 const frame=document.getElementById('stats').contentDocument;
 const stage=frame.getElementById('stage');
 if(!frame.getElementById('rows').textContent.includes('TURBO USADO'))throw Error('Missing new boost row');
 if(frame.getElementById('rows').textContent.includes('DEMOLICIONES'))throw Error('Old demolition row');
 if(!frame.getElementById('rows').textContent.replace(/[^0-9]/g,'').includes('1420'))throw Error('Boost totals not displayed');
 if(stage.style.getPropertyValue('--pink')!=='#00ff00')throw Error('Stats live color');
 if(stage.style.getPropertyValue('--yellow')!=='#0077ff')throw Error('Stats second color');
 const statsWindow=document.getElementById('stats').contentWindow;
 sample.config.metrics=['BoostUsed'];statsWindow.render(sample);
 if(frame.querySelectorAll('.row').length!==1||!frame.getElementById('rows').classList.contains('compact'))throw Error('Single compact statistic');
 sample.config.metrics=['Demos','Touches'];statsWindow.render(sample);
 if(frame.querySelectorAll('.row').length!==2||!frame.getElementById('rows').textContent.includes('DEMOLICIONES'))throw Error('Basic metric selection');
 sample.config.scoreboard_gradient=false;sample.config.panel_colors.boost1='pink';
 sample.match.players=[{Name:'Observed',TeamNum:1,Boost:50}];sample.match.target='Observed';overlay.render(sample);
 if(!overlay.document.getElementById('stage').classList.contains('flat'))throw Error('Flat scoreboard');
 if(overlay.document.getElementById('stage').style.getPropertyValue('--boost-bg')!==sample.config.colors.pink)throw Error('Side-specific boost background');
 const roster=sample.postmatch.match.players;
 for(const size of [1,2,3]){
  sample.postmatch.match.players=[0,1].flatMap(t=>roster.filter(p=>p.TeamNum===t).slice(0,size));
  statsWindow.render(sample);
  if(stage.style.getPropertyValue('--team-size')!==String(size))throw Error('Roster layout '+size);
  if(frame.querySelectorAll('.names .player').length!==size*2)throw Error('Roster player count '+size);
 }
 sample.postmatch.match.players=roster;
 sample.studio={phase:'game',gameplay:true};sample.overlay_visible=true;
 sample.config.show_events=true;sample.goal_effect={id:1,remaining:3000,team:1};overlay.render(sample);
 if(!overlay.document.getElementById('stage').classList.contains('goal-playing'))throw Error('Goal curtain');
 if(overlay.document.getElementById('goalcurtain').style.getPropertyValue('--goal-color')!==sample.config.colors.yellow)throw Error('Goal team color');
 sample.goal_effect.remaining=0;overlay.render(sample);
 if(overlay.document.getElementById('stage').classList.contains('goal-playing'))throw Error('Goal curtain cleanup');
 sample.config.design='RCK';sample.config.font='Montserrat';sample.config.goal_style='RCK';
 sample.config.event='PARTIDO [GAME]';sample.config.round='BO[SERIE]';
 sample.series.game=2;sample.config.bestof=5;sample.goal_effect={id:2,remaining:3000,team:0};
 overlay.render(sample);
 const overlayDoc=overlay.document;
 if(!overlayDoc.getElementById('stage').classList.contains('RCK'))throw Error('RCK design');
 if(!overlayDoc.getElementById('stage').style.fontFamily.includes('Montserrat'))throw Error('Montserrat');
 if(overlayDoc.getElementById('event').textContent!=='PARTIDO 2'||overlayDoc.getElementById('subtitle').textContent!=='BO5')throw Error('Series tokens');
 if(overlayDoc.getElementById('goallogo').getAttribute('src')!=='/assets/rck.png')throw Error('RCK goal logo');
 sample.goal_effect.remaining=0;sample.goal_replay_active=true;overlay.render(sample);
 if(overlay.getComputedStyle(overlayDoc.getElementById('scoreboard')).visibility!=='hidden')throw Error('Replay graphics visible');
 sample.goal_replay_active=false;sample.config.auto_replay_cameras=true;sample.auto_camera_remaining=0;
 sample.config.cameras=[{name:'Observed',url:'https://vdo.ninja/?view=qa084'}];
 overlay.render(sample);
 const camera=overlayDoc.querySelector('.player-camera');
 if(!camera||!camera.classList.contains('preloading'))throw Error('Camera preload');
 sample.auto_camera_remaining=6500;overlay.render(sample);
 if(camera.classList.contains('preloading')||!camera.parentElement.classList.contains('has-camera'))throw Error('Temporary camera');
 if(Math.abs(parseFloat(camera.style.width)-camera.parentElement.clientWidth)>1)throw Error('Full width RCK camera');
 if(!overlayDoc.getElementById('stage').classList.contains('temporary-camera-active'))throw Error('Automatic camera state');
 sample.auto_camera_remaining=0;overlay.render(sample);
 if(!camera.classList.contains('preloading'))throw Error('Camera timeout');
 sample.config.bestof=4;sample.series.slots=4;overlay.render(sample);
 if(overlayDoc.querySelectorAll('#series0 .pip').length!==4)throw Error('BO4 slots');
 sample.config.design='angular';sample.goal_replay_active=false;sample.goal_replay=null;
 sample.config.show_players_cameras=true;sample.config.show_stats_camera=false;
 sample.config.show_players=true;sample.config.show_boost=true;
 sample.match.players=Array.from({length:6},(_,i)=>({Name:'QA'+i,TeamNum:i<3?0:1,Boost:50}));
 sample.match.target='QA0';
 sample.config.cameras=sample.match.players.map(p=>({name:p.Name,url:location.origin+'/camera'}));
 overlay.render(sample);
 const fullScale=sample.config.panels.boost[2]/100*1.25;
 const smallScale=Number(overlayDoc.getElementById('boost').style.transform.match(/scale\\(([^)]+)/)[1]);
 if(!(smallScale<fullScale))throw Error('Six camera boost scale');
 const subStyle=overlay.getComputedStyle(overlayDoc.querySelector('.sub'));
 if(subStyle.clipPath==='none')throw Error('Angular lower bar');
 sample.config.show_players_cameras=false;sample.config.show_stats_camera=true;overlay.render(sample);
 const focusScale=Number(overlayDoc.getElementById('boost').style.transform.match(/scale\\(([^)]+)/)[1]);
 if(focusScale!==fullScale)throw Error('Stats camera changed boost size');
 sample.config.show_player_actions=true;sample.player_actions=[{Name:'QA0',TeamNum:0,kind:'save',id:900,remaining:4500}];
 overlay.render(sample);
 const action=overlayDoc.querySelector('.player-action:not(.hidden)');
 if(!action||action.getAttribute('aria-label')!=='Parada')throw Error('Action icon');
 sample.player_actions=[{Name:'QA0',TeamNum:0,kind:'shot',id:901,remaining:4500},{Name:'QA0',TeamNum:0,kind:'goal',id:902,remaining:4500}];overlay.render(sample);
 if(overlayDoc.querySelectorAll('#players0 .player:first-child .action-icon').length!==2)throw Error('Shot and goal together');
 const line=overlayDoc.querySelector('#players0 .playerline');
 if(line.lastElementChild!==line.querySelector('.player-action'))throw Error('Actions at opposite end');
 sample.player_actions=[{Name:'QA3',TeamNum:1,kind:'demo-victim',attacker:{Name:'QA0',TeamNum:0},id:903,remaining:4500}];overlay.render(sample);
 const notice=overlayDoc.querySelector('#players1 .player:first-child .demo-banner');
 if(notice.classList.contains('hidden')||!notice.textContent.includes('QA0')||!notice.textContent.includes('QA3'))throw Error('Demolition victim banner');
 const card=notice.parentElement;
 if(card.style.getPropertyValue('--action-color')!==sample.config.colors.pink)throw Error('Attacker color');
 sample.player_actions=[];overlay.render(sample);
 if(overlayDoc.querySelector('.player-action:not(.hidden)'))throw Error('Action cleanup');
 sample.prematch=null;sample.postmatch.visible=true;
 sample.postmatch.match.players=[{Name:'A1',TeamNum:0,Shots:1,Saves:2,Assists:0},{Name:'A2',TeamNum:0,Shots:3,Saves:0,Assists:2},{Name:'B1',TeamNum:1,Shots:2,Saves:1,Assists:1}];
 sample.config.metrics=['Shots'];statsWindow.render(sample);
 if(frame.querySelector('.team-totals'))throw Error('Removed header totals still present');
 sample.config.team_mode='none';statsWindow.render(sample);
 if(!stage.classList.contains('no-comparison'))throw Error('Post comparison mode');
 if([...frame.querySelectorAll('#rows .compare,#rows .comparison-totals')].some(el=>statsWindow.getComputedStyle(el).display!=='none'))throw Error('Comparison still visible');
 if(statsWindow.getComputedStyle(frame.querySelector('#rows .label')).justifyContent!=='center')throw Error('Metric label not centered');
 sample.config.team_mode='total';statsWindow.render(sample);
 const preConfig=JSON.parse(JSON.stringify(sample.config));
 preConfig.teams[0].name='Alpha database';preConfig.teams[1].name='Beta database';
 preConfig.event='Liga';preConfig.round='Final';
 preConfig.teams.forEach(team=>team.logo='/assets/torneo.png');
 const prePlayers=[{Name:'Alpha database',TeamNum:0,Shots:10},{Name:'Beta database',TeamNum:1,Shots:8}];
 sample.prematch={kind:'prematch',visible:true,config:preConfig,match:{players:prePlayers,scores:['—','—']},statistics:{match:[prePlayers,[{Shots:10},{Shots:8}]]},metrics:['Shots'],team_mode:'total',individual:false,period:'tournament'};
 statsWindow.render(sample);
 if(!stage.classList.contains('prematch')||frame.querySelector('.versus>b').textContent!=='CARA A CARA')throw Error('Prematch layout');
 if(frame.getElementById('name0').textContent!=='Alpha database')throw Error('Prematch independent identity');
 if(frame.getElementById('game').textContent!=='Final · BO4')throw Error('Prematch round');
 sample.prematch.team_mode='none';statsWindow.render(sample);
 if(!stage.classList.contains('no-comparison'))throw Error('Pre comparison mode');
 sample.prematch.team_mode='total';statsWindow.render(sample);
 if(stage.classList.contains('no-comparison'))throw Error('Comparison restore');
 const preScale=stage.getBoundingClientRect().width/1920;
 const preNames=frame.querySelectorAll('#names .player'),preLabel=frame.querySelector('#rows .label').getBoundingClientRect();
 const leftName=preNames[0].getBoundingClientRect(),rightName=preNames[1].getBoundingClientRect();
 const leftLine=parseFloat(statsWindow.getComputedStyle(preNames[0],'::after').width);
 const rightLine=parseFloat(statsWindow.getComputedStyle(preNames[1],'::after').width);
 if(Math.abs(leftName.left+leftLine*preScale-preLabel.left)>2)throw Error('Left crest line misses data');
 if(Math.abs(rightName.right-rightLine*preScale-preLabel.right)>2)throw Error('Right crest line misses data');

 // Latest Overlay: rectangular/compact focus, replay assistance and advertising.
 sample.prematch=null;sample.overlay_visible=true;sample.goal_replay_active=false;
 sample.config.design='rounded';sample.config.show_stats=true;sample.config.show_boost=true;
 sample.config.show_players_cameras=false;sample.config.show_stats_camera=false;
 sample.config.stats_style='Barra compacta';sample.overtime_remaining=0;
 sample.config.sponsors.rotation1={name:'Sponsor Alpha',logo:''};
 sample.config.show_sponsor_rotation=true;sample.goal_effect.remaining=0;
 overlay.render(sample);
 if(!overlayDoc.getElementById('focus').classList.contains('stats-compact'))throw Error('Compact focus stats');
 if(overlayDoc.getElementById('sponsor-rotation').classList.contains('hidden'))throw Error('Rotating sponsor');
 sample.config.sponsor_rotation_side='Ambos';overlay.render(sample);
 const sponsorLeft=overlayDoc.getElementById('sponsor-rotation'),sponsorRight=overlayDoc.getElementById('sponsor-rotation-right');
 if(sponsorLeft.classList.contains('hidden')||sponsorRight.classList.contains('hidden'))throw Error('Both sponsor sides');
 if(sponsorLeft.textContent!==sponsorRight.textContent)throw Error('Sponsor rotation desynchronised');
 sample.config.sponsor_rotation_side='Derecha';overlay.render(sample);
 if(!sponsorLeft.classList.contains('hidden')||sponsorRight.classList.contains('hidden'))throw Error('Right sponsor side');
 sample.config.sponsor_rotation_side='Izquierda';
 sample.config.teams[0].name='Nombre de club extremadamente largo que no cabe en este marcador';sample.config.teams[0].abbreviation='SIG';
 overlay.render(sample);
 if(overlayDoc.getElementById('name0').textContent!=='SIG')throw Error('Team abbreviation fallback');
 sample.config.teams[0].name='QA';overlay.render(sample);
 if(overlayDoc.getElementById('name0').textContent!=='QA')throw Error('Team name restoration');

 sample.config.sponsors.overtime={name:'Overtime Sponsor',logo:''};
 sample.config.show_sponsor_overtime=true;sample.overtime_remaining=3000;
 overlay.render(sample);
 if(!overlayDoc.getElementById('stage').classList.contains('overtime-sponsor-active'))throw Error('Overtime sponsor');
 if(overlayDoc.getElementById('sponsor-event').dataset.event!=='overtime')throw Error('Overtime event layout');
 sample.overtime_remaining=0;sample.goal_replay_active=true;
 sample.goal_replay={name:'Scorer',assist_name:'Assistant',team:1,speed_kmh:104};
 sample.config.sponsors.replay={name:'Replay Sponsor',logo:''};sample.config.show_sponsor_replay=true;
 overlay.render(sample);
 if(overlayDoc.getElementById('replay-assister').textContent!=='Assistant')throw Error('Replay assist');
 if(overlayDoc.getElementById('replay-speed').textContent!=='104 km/h')throw Error('Replay speed');
 if(overlayDoc.getElementById('sponsor-event').dataset.event!=='replay')throw Error('Replay sponsor');
 sample.config.sponsor_replay_side='Izquierda';overlay.render(sample);
 if(overlayDoc.getElementById('sponsor-event').style.left!=='35px')throw Error('Replay sponsor side');
 sample.goal_replay.assist_name='';overlay.render(sample);
 if(!overlayDoc.getElementById('replay-assist').classList.contains('hidden'))throw Error('Unassisted goal');
 sample.config.design='Compacto';sample.goal_replay_active=false;sample.goal_replay=null;overlay.render(sample);
 if(!overlayDoc.getElementById('stage').classList.contains('minimal'))throw Error('Compact scoreboard');
 sample.prematch=null;sample.config.metrics=['BoostCollected','BoostingTime','BoostZeroTime','Demos','DemosReceived'];
 sample.postmatch.match.players.forEach(p=>Object.assign(p,{BoostCollected:112,BoostingTime:15.5,BoostZeroTime:20,Demos:2,DemosReceived:1}));
 statsWindow.render(sample);
 if(frame.querySelectorAll('.grid.row').length!==5)throw Error('New postmatch metrics count');
 if(!frame.getElementById('rows').textContent.includes('TURBO RECOGIDO'))throw Error('New postmatch metrics labels');
 document.body.dataset.qa='PASS';
}catch(e){document.body.dataset.qa='FAIL: '+e.message}})();
</script>
'''
    program = program.replace('</html>', checks+'</html>')

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            route = self.path.split('?')[0]
            if route == '/metrics':
                from vendor.postmatch.data_sources import PRE_CATALOG as CATALOG
                data, kind = json.dumps(CATALOG).encode(), 'application/json'
            elif route == '/state':
                data, kind = json.dumps(state).encode(), 'application/json'
            elif route == '/program':
                data, kind = program.encode(), 'text/html'
            elif route == '/overlay':
                data, kind = (ROOT/'vendor/overlay/overlay.html').read_bytes(), 'text/html'
            elif route == '/team-totals.js':
                data, kind = (ROOT/'vendor/postmatch/team-totals.js').read_bytes(), 'application/javascript'
            elif route == '/overlay-visibility.js':
                data, kind = (ROOT/'vendor/postmatch/overlay-visibility.js').read_bytes(), 'application/javascript'
            elif route == '/boost-animation.js':
                data, kind = (ROOT/'vendor/overlay/boost-animation.js').read_bytes(), 'application/javascript'
            elif route == '/audio/engine-start.wav':
                data, kind = (ROOT/'vendor/audio/engine-start.wav').read_bytes(), 'audio/wav'
            elif route in ('/assets/torneo.png', '/assets/rck.png', '/assets/montserrat.ttf'):
                data = (ROOT/'vendor/overlay'/route.lstrip('/')).read_bytes()
                kind = 'font/ttf' if route.endswith('.ttf') else 'image/png'
            elif route == '/postmatch':
                data, kind = (ROOT/'vendor/postmatch/postmatch.html').read_bytes(), 'text/html'
            else:
                data, kind = b'', 'text/html'
            self.send_response(200)
            self.send_header('Content-Type', kind+';charset=utf-8')
            self.send_header('Content-Length', str(len(data)))
            self.end_headers()
            self.wfile.write(data)

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    threading.Thread(target=server.serve_forever, daemon=True).start()
    try:
        if '--serve' in sys.argv:
            print(f'http://127.0.0.1:{server.server_port}/program', flush=True)
            threading.Event().wait()
            return
        with tempfile.TemporaryDirectory() as profile:
            result = subprocess.run([
                r'C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe',
                '--headless', '--autoplay-policy=no-user-gesture-required', '--disable-gpu', '--no-first-run', '--no-default-browser-check',
                '--disable-background-networking', '--disable-component-update',
                '--user-data-dir='+profile, '--virtual-time-budget=5000', '--dump-dom',
                f'http://127.0.0.1:{server.server_port}/program'],
                capture_output=True, timeout=40)
            output = result.stdout.decode(errors='replace')
            if 'data-qa="PASS"' not in output:
                import re
                raise AssertionError(re.findall(r'data-(?:qa|error)="[^"]*"', output) or f'Edge exit={result.returncode}; stdout={len(result.stdout)}; stderr='+result.stderr.decode(errors='replace')[-1000:])
            print('PASS: real browser 800 ms black transition, marker visibility/alignment, audio decode and statistics palette')
    finally:
        server.shutdown()
        server.server_close()


if __name__ == '__main__':
    main()

