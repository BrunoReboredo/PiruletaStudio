"""Project team graphics onto the pitch along the three recorded camera paths."""
import math
def camera_position(t, stadium):
    points = [(0, (-6500, 0, 3500)), (3, (-6200, -1200, 3300)),
              (6, (-4800, -3500, 2700)), (9, (-6200, -4000, 4300)),
              (12, (-3600, -1600, 6800)), (15, (-800, 0, 7900))]
    if stadium == 'Mannfield':
        points[3:5] = [(9, (-3800, -3000, 4300)), (12, (-2000, -800, 6800))]
    if t <= 0:
        return points[0][1]
    if t >= 15:
        return points[-1][1]
    i = next(i for i in range(5) if points[i][0] <= t < points[i+1][0])
    a, b = points[i:i+2]
    dt = b[0]-a[0]
    u = (t-a[0])/dt
    def tangent(j, k):
        if j in (0, 5):
            return 0
        return (points[j+1][1][k]-points[j-1][1][k])/(points[j+1][0]-points[j-1][0])
    return tuple((2*u**3-3*u**2+1)*a[1][k]+(u**3-2*u**2+u)*dt*tangent(i, k)
                 +(-2*u**3+3*u**2)*b[1][k]+(u**3-u**2)*dt*tangent(i+1, k) for k in range(3))


def projected_keys(stadium, side, center_x, width, height):
    center_y = {'A': -2700, 'B': 2700, 'C': 0}[side]
    plane = [(center_x+height/2, center_y-width/2, 8), (center_x+height/2, center_y+width/2, 8),
             (center_x-height/2, center_y-width/2, 8), (center_x-height/2, center_y+width/2, 8)]
    keys = []
    for frame in range(151):
        t = frame/10
        cam = camera_position(t, stadium)
        forward = [-cam[0], -cam[1], 40-cam[2]]
        length = math.sqrt(sum(x*x for x in forward))
        forward = [x/length for x in forward]
        right = [-forward[1], forward[0], 0]
        length = math.hypot(*right[:2])
        right = [x/length for x in right]
        up = [forward[1]*right[2]-forward[2]*right[1],
              forward[2]*right[0]-forward[0]*right[2], forward[0]*right[1]-forward[1]*right[0]]
        corners = []
        for p in plane:
            v = [a-b for a, b in zip(p, cam)]
            depth = sum(a*b for a, b in zip(v, forward))
            corners.append([50+50*sum(a*b for a, b in zip(v, right))/depth,
                            50-50*(1920/1080)*sum(a*b for a, b in zip(v, up))/depth])
        keys.append(dict(time=t, corners=corners))
    return keys


def apply_team_layout(project):
    # Square 600px assets stay within the grass of each half: midfield clearance
    # 1150 units, goal-line clearance 870 units, side-wall clearance 2546 units.
    project['elements'] = [e for e in project['elements']
        if e.get('layout_role') not in ('players_a', 'players_b')
        and e.get('name') not in ('Jugadores A', 'Jugadores B')]
    for key in ('jugadores_a', 'jugadores_b'):
        project['variables'].pop(key, None)
    for side in ('A', 'B'):
        signature = [6, project['stadium'], 'square600']
        logo = next((x for x in project['elements'] if x['kind'] == 'image' and x['name'] == 'Escudo '+side), None)
        if logo is None:
            continue
        if logo.get('team_layout') != signature:
            logo['keys'] = projected_keys(project['stadium'], side, 0, 3100, 3100)
            logo['team_layout'] = signature
    return project
