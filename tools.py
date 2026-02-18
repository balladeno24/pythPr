from nicegui import ui, app
from fastapi import Request
import math
import re
from sympy import symbols, diff, sympify
from sympy.printing import pretty

ui.add_head_html("""
  <style>
    .page-wrap {
  margin-top: 80px;
  width: 100%;

  display: flex;
  flex-direction: column;
  align-items: center;   /* ← REQUIRED */
}

.tool-card {
  width: 80%;
  max-width: 900px;

  height: 160px;
  border: 1px solid white;
  border-radius: 10px;
  cursor: pointer;

  display: flex;
  justify-content: center;
  align-items: center;
  flex-direction: column;
  gap: 10px;
}

.tool-title {
  font-size: 20px;
  font-weight: bold;
  color: white;
}

.side-btn {
  position: fixed;
  top: 50%;
  right: 0;
  transform: translateY(-50%);
  
  width: 50px;
  height: 50px;
  
  background: #1e1e1e;
  color: white;
  border:8px 0 0 8px;
  
  display: flex;
  align-items: center;
  justify-content: center;
  z-index: 1000;
  cursor: pointer;
}

.side-btn:hover {
  opacity: 0.8;
}

.side-menu {
  position: fixed;
  top: 80px;
  right: 0;
  
  width: 260px;
  height: calc(100vh - 80px);
  
  background: gray;
  border-radius: 10px;
  display: flex;
  flex-direction: column;
  align-items: center;
  
  z-index: 900;
}

.side-title {
  text-align: center;
  color: white;
  font-size: 20px;
  font-weight: bold;
  margin-bottom: 20px;
}

.tool-grid {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.tool-item {
  background: black;
  border-radius: 5px;
  width: 50px;
  height: 50px;
  display: flex;
  align-items: center;
  justify-content: center;
  text-align: center;
  border: 1px solid black;
  cursor: pointer;
}

.tool-item.active {
  border: 2px solid red;
}
.mass_input .q-field__control {
  height: 56px;
}

.mass_input input {
  color: white;
  font-size: 20px;
  text-align: center;
}

.back-drop {
  position: fixed;
  left: 0;
  top: 0;
  width: 100%;
  height: 100%;
  background: rgba(0, 0, 0, 0.45);
  display: none;
  z-index: 99999;
}

.c-overl {
  position: fixed;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  width: 80%;
  max-width: 800px;
  height: auto;
  background: #1e1e1e;
  color: white;
  border-radius: 10px;
  z-index: 100000;
  display: none;
  font-size: 20px;
  font-weight: bold;
  letter-spacing: 1px;
  flex-direction: column;
  align-items: center;
  gap: 20px;
}

.c-curve {
  font-size: 24px;
  font-weight: bold;
}

.close-curve {
  position: absolute;
  right: 20px;
  top: 20px;
  font-size: 20px;
  cursor: pointer;
}

.close-curve:hover {
  opacity: 0.8;
}
  </style>
""", shared=True)

def top_bar(on_logo_click=None):
    with ui.element('div').classes('top-bar'):
        ui.label('MECH.VIS') \
          .classes('logo') \
          .on('click', on_logo_click if on_logo_click else lambda: ui.navigate.to('/'))
        ui.html('☰', sanitize=False).classes('hamburger')

        with ui.element('div').classes('menu'):
            ui.label('Learn').classes('menu-item')
            ui.label('Tools').classes('menu-item') \
                .on('click', lambda: ui.navigate.to('/tools'))
            ui.label('Projects').classes('menu-item')
            ui.label('About').classes('menu-item')

curr_open = False

def check_menu(menu):
    menu.visible = not menu.visible

def extract_world_fields(payload: dict):
    return {
        k: payload[k]
        for k in payload
        if k.startswith('w')
    }

@ui.page('/tools')
def tools_page():
    top_bar()

    with ui.element('div').classes('page-wrap'):
        with ui.element('div').classes('tool-card') as card:
            card.on('click', lambda: ui.navigate.to('/canvas'))

            ui.label('Canvas').classes('tool-title').style('color: red')
            ui.label('Click to open').classes('tool-text')

blocks = {}

curr_id = None

def get_blocks():
    if 'blocks' not in app.storage.user:
        app.storage.user['blocks'] = {}
    return app.storage.user['blocks']

@app.post('/api/create_ob')
async def create_ob(request: Request):
    payload = await request.json()
    blocks = get_blocks()

    obj_id = int(payload['id'])
    obj_type = payload['type']



    if obj_type == 'curve':
        blocks[obj_id] = {
            'id': obj_id,
            'type': 'curve',
            'equation': payload['equation'],
            'coefficients': payload['coefficients'],
            'xmin': payload['xmin'],
            'xmax': payload['xmax'],
            'x': payload['x'],
            'y': payload['y'],
            'wx': payload.get('wx'),
            'wy': payload.get('wy'),
            'systemId': payload['systemId']
        }
    else:
        blocks[obj_id] = {
        'id': obj_id,
        'type': payload['type'],
        'x1': payload['x1'],
        'y1': payload['y1'],
        'x2': payload['x2'],
        'y2': payload['y2'],
        'rotation': payload.get('rotation', 0),
        'wx1': payload.get('wx1'),
        'wy1': payload.get('wy1'),
        'wx2': payload.get('wx2'),
        'wy2': payload.get('wy2'),
        'wWidth': payload.get('wWidth'),
        'wHeight': payload.get('wHeight'),
        'attachedTo': payload.get('attachedTo'),
        'systemId': payload['systemId'],
        'mass': payload.get('mass', 1.0),
        'show_weight': False
    }

    print('The created object: ', blocks[obj_id])
    print('All blocks: ', blocks)

    return {'ok': True}

@app.post('/api/save_mass')
async def sv_mss_api(request: Request):
    print('save')
    payload = await request.json()

    blocks = get_blocks()

    block_id = int(payload['id'])
    raw_mass = payload.get('mass')
    raw_show = payload.get('show_weight', False)

    if raw_mass is None:
        return {'error': 'no mass'}

    mass = float(raw_mass)

    show_weight = raw_show is True

    if block_id in blocks:
        blocks[block_id]['mass'] = mass
        blocks[block_id]['show_weight'] = show_weight

    print(blocks)

    return {
        'id': block_id,
        'mass': blocks[block_id]['mass'],
        'show_weight': blocks[block_id]['show_weight']
    }

def print_simulation_maths(sim_type, attached_shape, duration):
    print('Simulation mathematics')
    print(f'Simulation duration time: {duration:.2f} s')

    if sim_type == 'curve':
        x = symbols('x')

        expr = 0
        for power, coef in attached_shape['coefficients'].items():
            expr += float(coef) * x ** int(power)
        
        d_expr = diff(expr, x)

        print('Curving equation')
        print(pretty(expr))

        print('\nDerivative (slope / tangent):')
        print(pretty(d_expr))

@app.post('/api/open_block')
async def open_bl_api(request: Request):
    payload = await request.json()
    print('Raw', payload)

    blocks = get_blocks()
    block_id = int(payload['id'])

    if block_id not in blocks:
        blocks[block_id] = {
            'mass': 1.0,
            'type': payload['type'],
            'id': payload['id'],
            'x1': payload['x1'],
            'y1': payload['y1'],
            'x2': payload['x2'],
            'y2': payload['y2'],
            'rotation': payload['rotation'],
            'attachedTo': payload['attachedTo'],
            'systemId': payload['systemId']
        }
    print('sess id', id(app.storage.user))
    print(blocks)
    # ✅ Return canonical backend state
    return {
        'systemId': block_id,
        'mass': blocks[block_id]['mass'],
        'show_weight': blocks[block_id].get('show_weight', False)
    }

px_per_m_ = 1.0

def sum_forces(forces):
    Fx = 0.0
    Fy = 0.0
    for f in forces:
        try: 
            Fx += float(f.get('fx', 0.0))
            Fy += float(f.get('fy', 0.0))
        except Exception: 
            pass
    return Fx, Fy

@app.post('/api/sim_block')
async def sim_block(request: Request):
    payload = await request.json()
    blocks = get_blocks()

    friction = payload.get('friction', {})
    mu = float(friction.get('mu', 0.0)) if friction.get('enabled') else 0.0
    
    forces = payload.get('forces', [])
    print('RAW forces payload:', forces)
    print('mu', mu)
    block_id = int(payload['id'])
    if block_id not in blocks:
        return {'error': 'not found'}

    blk = blocks[block_id]

    attached_to = blk.get('attachedTo')
    attached_shape = blocks.get(attached_to) if attached_to is not None else None
    print('attached to', attached_to, 'attached shape', attached_shape)

    sim_type = 'free'
    if attached_shape:
        if attached_shape['type'] == 'triangle':
            sim_type = 'incline'
        elif attached_shape['type'] == 'curve':
            sim_type = 'curve'

    print('SIM TYPE:', sim_type)

    # -------------------------------
    # Common simulation parameters
    # -------------------------------
    duration = float(payload.get('duration', 3.0))
    g = 9.81
    dt = 0.05

    duration = max(1.0, min(duration, 20.0))
    steps = int(duration / dt)

    frames = []

    half_h = min(blk['wWidth'], blk['wHeight']) / 2

    print_simulation_maths(sim_type, attached_shape, duration)
    # -------------------------------
    # INCLINED PLANE (WORLD SPACE)
    # -------------------------------
    if sim_type == 'incline':

        x1 = attached_shape['wx1']
        y1 = attached_shape['wy1']
        x2 = attached_shape['wx2']
        y2 = attached_shape['wy2']

        dx = x2 - x1
        dy = y2 - y1
        L = math.hypot(dx, dy)

        if L < 1e-6:
            return {'id': block_id, 'frames': []}

    # Unit tangent (DOWN the incline)
        tx = dx / L
        ty = dy / L
        if ty > 0:
            tx = -tx
            ty = -ty

    # Incline angle (constant)
        theta = math.atan2(-ty, tx)

    # Unit normal (up from plane)
        nx = -ty
        ny = tx

    # Initial center
        cx0 = float(payload['cx'])
        cy0 = float(payload['cy'])

        rel_x = cx0 - x1
        rel_y = cy0 - y1
        s = rel_x * tx + rel_y * ty

        v = 0.0
        Fg_prll = blk['mass'] * g * math.sin(theta)
        Ng = blk['mass'] * g * math.cos(theta)
        
        const_forces = []
        vari_forces = []

        for f in forces:
            if f.get('type') == 'velocity':
                vari_forces.append(f)
            else:
                const_forces.append(f)

        Fx_const = sum(float(f.get('fx', 0.0)) for f in const_forces)
        Fy_const = sum(float(f.get('fy', 0.0)) for f in const_forces)

        print(
            f'External forces for this here: '
            f'Fx={Fx_const:.3f}, Fy={Fy_const:.3f}'
        )

        print(
            f'External forces (world): '
            f'Fx={Fx_const:.3f}, Fy={Fy_const:.3f}'
        )

        Fext_prll = Fx_const * tx + Fy_const * ty
        Fext_N = Fx_const * nx + Fy_const * ny

        N = Ng + Fext_N

        F_fric_max = mu * N

        F_parallel_base = Fg_prll + Fext_prll

        print(
    "wHeight:", blk['wHeight'],
    half_h
)
         
        print("SIM START cx0/cy0:", cx0, cy0)
        print("PLANE x1/y1:", x1, y1)
        print("s initial:", s)

        for _ in range(steps):
            F_vr_prll = 0.0
            if vari_forces:
                speed = abs(v)

                for f in vari_forces:
                    coef = float(f.get('coef', 0.0))
                    power = float(f.get('power', 1.0))

                    mag = coef * (speed ** power)

                    ux = float(f.get('ux', 0.0))
                    uy = float(f.get('uy', 0.0))

                    dir_prll = ux * tx + uy * ty
                    F_vr_prll += mag * dir_prll
            
            F_parallel = F_parallel_base + F_vr_prll
            
            if abs(F_parallel) <= F_fric_max and abs(v) < 1e-6:
                a = 0.0
                v = 0.0
            else:
                F_fric = -math.copysign(F_fric_max, F_parallel)
                F_net = F_parallel + F_fric
                a = F_net / blk['mass']
            
            print(
            f'Fg_prll={Fg_prll:.4f}, '
            f'N={N:.4f}, '
            f'F_fric={F_fric:.4f}, '
            f'F_net={F_net:.4f}, '
            f'a={a:.4f}, '
            f'v={v:.4f}, '
        )
            v += a * dt
            s += v * dt

    # Clamp instead of breaking

            px = x1 + tx * s
            py = y1 + ty * s

            cx = px + nx * half_h
            cy = py + ny * half_h

            frames.append({
                'wx': cx,
                'wy': cy,
                'rotation': theta
            })

        print('SIM (incline, world)', duration, 'frames', len(frames))

    # -------------------------------
    # CURVE (WORLD SPACE)
    # -------------------------------
    elif sim_type == 'curve':
        curve = attached_shape

        sx = 0.5
        sy = 0.2

        curve_wx = float(curve.get('wx', 0.0))
        curve_wy = float(curve.get('wy', 0.0))

        coeffs = curve['coefficients']
        xmin = float(curve['xmin'])
        xmax = float(curve['xmax'])

        samples_per_unit = 10
        samples = int((xmax - xmin) * samples_per_unit)
        samples = max(200, min(samples, 5000))

        prev_tx = None
        prev_ty = None

        dx = (xmax - xmin) / samples
        # curve points in WORLD
        points = []
        for i in range(samples + 1):
            lx = xmin + i * dx

            ly = 0.0
            for power, coef in coeffs.items():
                ly += float(coef) * (lx ** int(power))

    # APPLY SAME SCALE AS FRONTEND
            wx = curve_wx + lx 
            wy = curve_wy + ly 

            points.append({'x': wx, 'y': wy})

        if len(points) < 2:
            return {'id': block_id, 'frames': []}
        
        arc = [0.0]
        for i in range(len(points) - 1):
            dx = points[i + 1]['x'] - points[i]['x']
            dy = points[i + 1]['y'] - points[i]['y']
            arc.append(arc[-1] + math.hypot(dx, dy))

        # initial center (WORLD)
        cx = float(payload['cx'])
        cy = float(payload['cy'])

        # find closest curve segment
        best_i = 0
        best_d = float('inf')

        for i in range(len(points) - 1):
            mx = (points[i]['x'] + points[i + 1]['x']) / 2
            my = (points[i]['y'] + points[i + 1]['y']) / 2
            d = (cx - mx) ** 2 + (cy - my) ** 2
            if d < best_d:
                best_d = d
                best_i = i

        seg_i = best_i
        s = arc[best_i]
        v = 0.0

        for _ in range(steps):
            if seg_i >= len(points) - 1:
                break

            while seg_i < len(arc) - 2 and arc[seg_i + 1] < s:
                seg_i += 1
            
            while seg_i > 0 and arc[seg_i] > s:
                seg_i -= 1
            
            seg_len = arc[seg_i + 1] - arc[seg_i]

            if seg_len < 1e-6:
                seg_i += 1
                seg_t = 0.0
                continue

            p1 = points[seg_i]
            p2 = points[seg_i + 1]

            seg_t = (s - arc[seg_i]) / seg_len

            seg_dx = p2['x'] - p1['x']
            seg_dy = p2['y'] - p1['y']

            tx = seg_dx / seg_len
            ty = seg_dy / seg_len

            if prev_tx is not None:
                dot = tx * prev_tx + ty * prev_ty
                if dot < 0:
                    tx = -tx
                    ty = -ty
            prev_tx = tx
            prev_ty = ty
            theta = math.atan2(-ty, tx)

            a = g * (-ty)

            ds = v * dt + 0.5 * a * dt * dt
            v += a * dt

            s += ds
            s = max(0.0, min(s, arc[-1]))

            px = p1['x'] + seg_dx * seg_t
            py = p1['y'] + seg_dy * seg_t

            nx = -ty
            ny = tx   
            if ny < 0:
                nx = -nx
                ny = -ny                 

            offset_x = nx * half_h
            offset_y = ny * half_h
            
            cx = px + offset_x
            cy = py + offset_y

            frames.append({
                'wx': cx,
                'wy': cy,
                'rotation': theta
            })

        print('SIM (curve, world)', duration, 'frames', len(frames))

    else:
        print('SIM skipped: block not attached')

    return {
        'id': block_id,
        'frames': frames
    }

@app.post('/api/del_sys')
async def del_sys(request: Request):
    payload = await request.json()
    blocks = get_blocks()

    system_id = int(payload['systemId'])

    to_delete = [
        bid for bid, blk in blocks.items()
        if blk.get('systemId') == system_id
    ]

    for bid in to_delete:
        del blocks[bid]

    print(f'The deleted system {system_id}, blocks: {to_delete}')
    print(f'Remaining blocks then: {blocks}')

    return {
        'del_sys': system_id,
        'del_b': to_delete
    }

@app.post('/api/merge_sys')
async def merge_sys(request: Request):
    payload = await request.json()
    blocks = get_blocks()

    source_sys = int(payload['sourceSys'])
    target_sys = int(payload['targetSys'])

    for blk in blocks.values():
        if blk.get('systemId') == source_sys:
            blk['systemId'] = target_sys
    print(f'Merged system we have now is: {source_sys} -> {target_sys}')
    print('Blocks now: ', blocks)

    return {
        'merged_from': source_sys,
        'merged_into': target_sys
    }

@app.post('/api/upd_blcks')
async def upd_blcks(request: Request):
    payload = await request.json()
    blocks = get_blocks()

    for blk in payload['blocks']:
        bid = int(blk['id'])
        if bid not in blocks:
            continue

        if blocks[bid]['type'] == 'curve':
            if 'x' in blk and 'y' in blk:
                blocks[bid].update({
                    'x': blk['x'],
                    'y': blk['y'],
                    'wx': blk.get('wx'),
                    'wy': blk.get('wy'),
                    'systemId': blk['systemId']
                })
            continue
        else:
            blocks[bid].update({
            'x1': blk['x1'],
            'y1': blk['y1'],
            'x2': blk['x2'],
            'y2': blk['y2'],
            'rotation': blk.get('rotation', blocks[bid].get('rotation')),
            'wx1': blk.get('wx1'),
            'wy1': blk.get('wy1'),
            'wx2': blk.get('wx2'),
            'wy2': blk.get('wy2'),
            'wWidth': blk.get('wWidth'),
            'wHeight': blk.get('wHeight'),
            'systemId': blk['systemId'],
            'attachedTo': blk.get('attachedTo')
        })
    print('Updated block positions: ', blocks)

    return {'status': 'ok'}

FULL_RE = re.compile(
    r'^([+-]?(\d+(\.\d+)?)?x(\^\d+)?|[+-]?\d+(\.\d+)?)+$'
)

def parse_polynomial(eq: str):
    eq = eq.replace('-', '+-')
    if eq.startswith('+-'):
        eq = eq[1:]

    terms = eq.split('+')
    coeffs = {}

    for t in terms:
        if 'x' in t:
            if '^' in t:
                coef, power = t.split('x^')
                power = int(power)
            else:
                coef = t.replace('x', '')
                power = 1

            coef = coef.strip()
            coef = 1 if coef == '' else -1 if coef == '-' else float(coef)
        else:
            coef = float(t)
            power = 0

        coeffs[power] = coeffs.get(power, 0) + coef

    return coeffs

@app.post('/api/create_c')
async def create_c(request: Request):
    payload = await request.json()

    eq = payload.get('equation', '').strip()
    xmin = float(payload.get('xmin'))
    xmax = float(payload.get('xmax'))

    if not eq:
        return {'error': 'empty'}

    eq = eq.replace(' ', '').lower()

    if not FULL_RE.match(eq):
        return {'error': 'only polynomials allowed here in x form'}

    if xmin >= xmax:
        return {'error': 'invalid range'}

    coeffs = parse_polynomial(eq)

    print(coeffs)

    # ---- FIX 1: dynamic sampling based on range ----
    samples_per_unit = 10
    samples = int((xmax - xmin) * samples_per_unit)
    samples = max(200, min(samples, 5000))

    dx = (xmax - xmin) / samples

    # ---- FIX 2: clamp runaway y-values ----
    MAX_Y = 1e5

    points = []
    for i in range(samples + 1):
        x = xmin + i * dx
        y = 0.0

        for power, coef in coeffs.items():
            y += coef * (x ** power)

        # Clamp extreme growth to keep curve drawable
        if y > MAX_Y:
            y = MAX_Y
        elif y < -MAX_Y:
            y = -MAX_Y

        points.append({
            'x': float(x),
            'y': float(y)
        })

    return {
        'equation': eq,
        'coefficients': coeffs,
        'xmin': xmin,
        'xmax': xmax,
        'points': points
    }

@app.post('/api/sample_c')
async def sample_c(request: Request):
    payload = await request.json()

    coeffs = payload['coefficients']
    xmin = float(payload['xmin'])
    xmax = float(payload['xmax'])

    samples_p_u = 10
    samples = int((xmax - xmin) * samples_p_u)
    samples = max(200, min(samples, 5000))

    dx = (xmax - xmin) / samples
    max_y = 1e5

    points = []
    for i in range(samples + 1):
        x = xmin + i * dx
        y = 0.0
        for power, coef in coeffs.items():
            y += coef * (x ** int(power))

        y = max(-max_y, min(max_y, y))
        points.append({'x': x, 'y': y})
    return { 'points': points }

@ui.page('/canvas')
def canv_page():
    print('look')
    app.storage.user['blocks'] = {}
    top_bar()

    back_drop = ui.element('div').classes('back-drop')

    c_overl = ui.element('div') \
      .classes('c-overl')

    with c_overl:
        ui.label('Create Curve').classes('c-curve')

        ui.label('y =')
        eq_input = ui.input().props('name=equation')

        ui.label('x range')
        with ui.row():
            xmin = ui.number(value=-200).props('name=xmax')
            xmax = ui.number(value=200).props('name=xmax')

        ui.button(
            'Create',
            on_click=lambda: ui.run_javascript("sendCurve()")
        )
        ui.button(
            'X',
            on_click=lambda: ui.run_javascript('closeCurveToolOverlay()')
        ).classes('close-curve')

    # ---- SIDE MENU (starts hidden) ----
    side_menu = ui.element('div') \
        .classes('side-menu')
    side_menu.visible = False

    with side_menu:
        ui.label('Tools').classes('side-title')
        with ui.element('div').classes('tool-grid'):
            ui.label('─').classes('tool-item')
            ui.label('➝').classes('tool-item')
            ui.label('◢').classes('tool-item')
            ui.label('□').classes('tool-item')
            ui.label('∿').classes('tool-item')
            ui.label('/').classes('tool-item')

    # ---- SIDE BUTTON ----
    ui.element('div') \
        .classes('side-btn') \
        .on('click', lambda: check_menu(side_menu))

    # ---- CANVAS LAYOUT ----
    with ui.element('div').style(
        '''
        margin-top: 80px;
        width: 100%;
        height: calc(100vh - 80px);
        display: flex;
        justify-content: center;
        '''
    ):
        with ui.element('div').style(
            '''
            width: 100%;
            max-width: 1180px;
            padding: 0 16px;
            box-sizing: border-box;
            '''
        ):
            ui.html(
                '''
                <canvas id="draw-canv"
                  width="1100"
                  height="700"
                  style="
                    display: block;
                    margin: 20px auto 0 auto;
                    width: 100%;
                    height: auto;
                    background: white;
                    border-radius: 8px;
                    box-shadow: 0 0 0 1px #333;
                  ">
                </canvas>
                ''',
                sanitize=False
            )
            arrow_tool = ui.element('div') \
              .classes('arrow-tool') \
              .style('''
                       position: fixed;
                     background: black;
                     color: white;
                     width: 200px;
                 
                     border-radius: 6px;
                     font-size: 16px;
                     display: none;
                     z-index: 9999;
                     padding: 10px;
''')
            with arrow_tool:
                ui.element('div') \
                  .classes('arr-cross') \
                  .style('''
                            position: absolute;
                         top: 10px;
                         right: 10px;
                         font-size: 20px;
                         color: white;
                         font-weight: bold;
                         cursor: pointer;
                           ''') \
                           .props('innerText=X') \
                           .on('click', lambda: ui.run_javascript('hideArrowToolTip()'))
                ui.label('Arrow').style('font-weight: bold; font-size: 18px')

                ui.label('Force (N)').style('font-weight: bold')

                ui.input(
                    value=0,
                    placeholder='e.g. 5, -0.5v, 5v^2'
                ).props('name=force') \
                .style('background: white; color: black;')

                ui.button(
                    'save',
                    on_click=lambda: ui.run_javascript('svArrFrce()')
                )

                ui.button(
                    'Delete',
                    on_click=lambda: ui.run_javascript('delArrow()')
                )
            tooltip = ui.element('div') \
              .classes('canv-tool') \
              .style('''
                position: fixed;
    background: #222;
    color: white;
    width: 220px;
    max-height: 70vh;
    border-radius: 6px;
    font-size: 18px;
    display: none;
    z-index: 9999;
    overflow-y: auto;
    overflow-x: hidden;
                     padding-bottom: 20px;
              ''')
            with tooltip:
                with ui.element('div').style('''
                  width: 100%;
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: flex-start;
  text-align: center;
  gap: 10px;
  padding: 10px 6px;
                '''):
                  ui.label('Mass (kg)').style('font-weight: bold')

                  mass_input = ui.number(
                    value = 1,
                    step = 0.1
                ).props('name=mass')
                  mass_input.classes('mass_input')

                  show_weight = ui.checkbox('Show weight arrow').props('name=show_weight')

                  ui.checkbox(
                      'Enable friction'
                  ).props('name=use_fric')

                  ui.number(
                      value=0,
                      step=0.05,
                      min=0
                  ).props('name=fric_mu') \
                    .style('width: 80%') \
                    .tooltip('Coefficient of friction μ')
                  
                  ui.label('External forces').style('font-weight: bold; margin-top: 10px;')

                  ui.number(
                      label='Force X (N)',
                      value=0,
                      step=0.5
                  ).props('name=force_fx')

                  ui.number(
                      label='Force Y (N)',
                      value=0,
                      step=0.5
                  ).props('name=force_fy')

                  ui.button(
                      'Add force',
                      on_click=lambda: ui.run_javascript('addFTBlock()')
                  )

                  ui.element('div').props('id=force-list')

                  ui.label('Duration (s)').style('''
                    font-weight: bold;
                    font-size: 20px;
                  ''')

                  dur_input = ui.slider(
                      min=1,
                      max=20,
                      step=0.5,
                      value=2
                  ).props('name=duration').style('''
                    width: 80%;
                  ''')

                  ui.button('Save', on_click=lambda: ui.run_javascript('saveMass()'))

                  ui.button(
                      'Simulate',
                       on_click=lambda: ui.run_javascript('simBlock()')
                  )

            ui.timer(0, lambda: ui.run_javascript('''
  console.log('FORCING canvas.js reload');

  const old = document.querySelector('script[data-canvas]');
  if (old) old.remove();

  const script = document.createElement('script');
  script.src = '/static/canvas.js?v=' + Date.now();
  script.defer = true;
  script.dataset.canvas = 'true';

  script.onload = () => console.log('canvas.js LOADED');
  script.onerror = () => console.error('canvas.js FAILED');

  document.head.appendChild(script);
'''), once=True)
            

