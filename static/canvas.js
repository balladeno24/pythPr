const AXIS = {
  pxPerMeter: 22,
  originX: () => drawCanv.width / 2,
  originY: () => drawCanv.height / 2
};
let ACT_TOOL = null;
function selectTheArrowTool() {
  ACT_TOOL = 'arrow';
}
  console.log('hhhh')
  
  const curveView = {
    minX: 0,
    minY: 0,
    maxX: () => drawCanv.width,
    maxY: () => drawCanv.height
  };
  
  const crveLimits = {
    mxHfWdth: 300
  };
  
  let plcCurve = false;
  const curves = [];
  let pendBox = null;
  const activeSimSystems = new Set();
  let sliderInteracting = false;
  let actBlId = null;
  let actTool = null;
  const drawCanv = document.querySelector('#draw-canv');
  const ctx = drawCanv.getContext('2d');
  
  let currId = 0;
  
  let mode = 'draw';
  
  let selShape = null;
  let isDrag = false;
  let drgOffset = { x: 0, y: 0 };
  
  let nearIncl = false;
  let snapInc = null;

  let startPoint = null;
  let mousePos = null;
  const shapes = [];
  
  let simDur = 2;

  

  function wToCanvas(wx, wy) {
      return {
        x: AXIS.originX() + wx * AXIS.pxPerMeter,
        y: AXIS.originY() - wy * AXIS.pxPerMeter
      };
  }

  function cToWorld(cx, cy) {
    return {
      x: (cx - AXIS.originX()) / AXIS.pxPerMeter,
      y: (AXIS.originY() - cy) / AXIS.pxPerMeter
    }
  } 

  function syncWorldFromCanvas(shape) {
   if (!shape || shape.systemId == null) return;

  const sysId = shape.systemId;

  // 🔹 Ensure the passed shape is included
  const targets = shapes.includes(shape)
    ? shapes
    : [...shapes, shape];

  for (const s of targets) {
    if (s.systemId !== sysId) continue;

    if (s.type === 'curve') {
      const w = cToWorld(s.x, s.y);
      s.wx = w.x;
      s.wy = w.y;
      continue;
    }

    const w1 = cToWorld(s.x1, s.y1);
    const w2 = cToWorld(s.x2, s.y2);

    s.wx1 = w1.x;
    s.wy1 = w1.y;
    s.wx2 = w2.x;
    s.wy2 = w2.y;

    s.wWidth  = Math.abs(w2.x - w1.x);
    s.wHeight = Math.abs(w2.y - w1.y);
  }
  }
  
  function playFrames(blockId, frames) {
  const shape = getShapeById(blockId);
  if (!shape || !frames || frames.length === 0) {
    if (shape) {
      return;
    }
  }

  const fRm = frames[0];
  const fLast = frames[frames.length - 1];

  const noMotion =
    Math.abs(fRm.wx - fLast.wx) < 1e-6 &&
    Math.abs(fRm.wy - fLast.wy) < 1e-6 &&
    Math.abs((fRm.rotation ?? 0) - (fLast.rotation ?? 0)) < 1e-6;
  
    if (noMotion) {
      return;
    }
  activeSimSystems.add(shape.systemId);

  const sysId = shape.systemId;

  const halfW = shape.wWidth / 2;
  const halfH = shape.wHeight / 2;

  let frameIndex = 0;
  let lastTime = null;
  const physicsDt = 50; // ms (matches backend dt)

  // -------------------------------------------------------
  // 🔴 CRITICAL FIX: ALIGN BACKEND FRAMES TO CURRENT SHAPE
  // -------------------------------------------------------

  // Current world position (frontend truth)
  const startWx = (shape.wx1 + shape.wx2) / 2;
  const startWy = (shape.wy1 + shape.wy2) / 2;

  // First backend frame (physics reference)
  const f0 = frames[0];

  // World-space offset to prevent teleport
  const dx0 = startWx - f0.wx;
  const dy0 = startWy - f0.wy;

  // -------------------------------------------------------

  function animate(timestamp) {
    if (!lastTime) lastTime = timestamp;
    const delta = timestamp - lastTime;

    // advance physics frame when enough time passed
    if (delta >= physicsDt) {
      const f = frames[frameIndex];

      // ---------------- END OF SIM ----------------
      if (!f) {
        activeSimSystems.delete(sysId);

        const lastFrame = frames[frames.length - 1];

        const cFinal = wToCanvas(
          lastFrame.wx + dx0,
          lastFrame.wy + dy0
        );

        const hwPx = (shape.wWidth / 2) * AXIS.pxPerMeter;
        const hhPx = (shape.wHeight / 2) * AXIS.pxPerMeter;

        shape.x1 = cFinal.x - hwPx;
        shape.x2 = cFinal.x + hwPx;
        shape.y1 = cFinal.y - hhPx;
        shape.y2 = cFinal.y + hhPx;

        shape.rotation = lastFrame.rotation ?? shape.rotation;

        delete shape.cx;
        delete shape.cy;

        syncWorldFromCanvas(shape);

        const payload = shapes
          .filter(s => s.systemId === sysId)
          .map(s => ({
            id: s.id,
            type: s.type,
            x1: s.x1,
            y1: s.y1,
            x2: s.x2,
            y2: s.y2,
            rotation: s.rotation,
            wx1: s.wx1,
            wy1: s.wy1,
            wx2: s.wx2,
            wy2: s.wy2,
            wWidth: s.wWidth,
            wHeight: s.wHeight,
            systemId: s.systemId,
            attachedTo: s.attachedTo
          }));

        fetch('/api/upd_blcks', {
          method: 'POST',
          headers: { 'Content-Type': 'application/json' },
          body: JSON.stringify({ blocks: payload })
        });

        return;
      }

      // -------------------------------------------------------
      // APPLY FRAME WITH OFFSET (NO TELEPORT)
      // -------------------------------------------------------

      const wx = f.wx + dx0;
      const wy = f.wy + dy0;

      const c = wToCanvas(wx, wy);

      shape.cx = c.x;
      shape.cy = c.y;

      if (f.rotation !== undefined) {
        shape.rotation = f.rotation;
      }

      redraw();

      frameIndex++;
      lastTime = timestamp;
    }

    requestAnimationFrame(animate);
  }

  requestAnimationFrame(animate);
}

  function curveBnds(curve) {
const maxHalf = crveLimits.mxHfWdth;

const xMin = curve.x - maxHalf;
const xMax = curve.x + maxHalf;

const yMin = curve.y - maxHalf;
const yMax = curve.y + maxHalf;

return { xMin, xMax, yMin, yMax };
}
  
  function getShapeById(id) {
    return shapes.find(s => s.id === id) || null;
  }

  function getCPos(e) {
    const rect = drawCanv.getBoundingClientRect();
    const scaleX = drawCanv.width / rect.width;
    const scaleY = drawCanv.height / rect.height;
    return {
      x: (e.clientX - rect.left) * scaleX,
      y: (e.clientY - rect.top) * scaleY
    };
  }
  
  function drawShape(s) {
    ctx.beginPath();
    ctx.moveTo(s.x1, s.y1);
    ctx.lineTo(s.x2, s.y2);
    ctx.stroke();
  }
  
  function drawArrow(s) {
    const headLen = 15;
    const angle = Math.atan2(s.y2 - s.y1, s.x2 - s.x1);
    
    // shaft
ctx.beginPath();
ctx.moveTo(s.x1, s.y1);
ctx.lineTo(s.x2, s.y2);
ctx.stroke();

// left head
ctx.beginPath();
ctx.moveTo(s.x2, s.y2);
ctx.lineTo(
s.x2 - headLen * Math.cos(angle - Math.PI / 6),
s.y2 - headLen * Math.sin(angle - Math.PI / 6)
);
ctx.stroke();

// right head
ctx.beginPath();
ctx.moveTo(s.x2, s.y2);
ctx.lineTo(
s.x2 - headLen * Math.cos(angle + Math.PI / 6),
s.y2 - headLen * Math.sin(angle + Math.PI / 6)
);
ctx.stroke();
  }
  
  function drawCurve(curve) {
const points = curve.points || curve._points;
if (!points || points.length < 2) return;

const sx = AXIS.pxPerMeter;
const sy = AXIS.pxPerMeter;
const maxHalf = crveLimits.mxHfWdth;

ctx.beginPath();
let started = false;

for (const p of points) {
const localX = p.x * sx;
if (localX < -maxHalf || localX > maxHalf) {
started = false;
continue;
}

const x = curve.x + localX;
const y = curve.y - p.y * sy;

if (!started) {
ctx.moveTo(x, y);
started = true;
} else {
ctx.lineTo(x, y);
}
}

ctx.stroke();
}

  function drawTria(s) {
    const x3 = s.x2;
    const y3 = s.y1;
    
    ctx.beginPath();
    ctx.moveTo(s.x1, s.y1);
    ctx.lineTo(s.x2, s.y1);
    ctx.lineTo(s.x2, s.y2);
    ctx.closePath();
    ctx.stroke();
  }
  
  function enforceSquare(box) {
    const cx = (box.x1 + box.x2) / 2;
    const cy = (box.y1 + box.y2) / 2;
  
    const w = Math.abs(box.x2 - box.x1);
    const h = Math.abs(box.y2 - box.y1);
  
    const s = Math.max(w, h); // ✅ ALWAYS DERIVED
  
    box.x1 = cx - s / 2;
    box.x2 = cx + s / 2;
    box.y1 = cy - s / 2;
    box.y2 = cy + s / 2;
  }  
  
  function boxMetrics(b) {
        const left = Math.min(b.x1, b.x2);
        const right = Math.max(b.x1, b.x2);
        const top = Math.min(b.y1, b.y2);
        const bottom = Math.max(b.y1, b.y2);
        
        return {
left,
right,
top,
bottom,
width: right - left,
height: bottom - top,
cx: (left + right) / 2,
cy: (top + bottom) / 2
};
  }
  
  function drawBox(s) {
  // 🔹 Derive dimensions from existing geometry (unchanged logic)
  const m = boxMetrics(s);

  ctx.save();

  /*
   -------------------------------------------------------
   CENTER HANDLING (CRITICAL FIX)
   -------------------------------------------------------
   - During simulation: use cx/cy provided by physics
   - During editing: fall back to x1/x2/y1/y2
   - This prevents rotation feedback glitches
  */
  const cx = (s.cx !== undefined)
    ? s.cx
    : m.cx;

  const cy = (s.cy !== undefined)
    ? s.cy
    : m.cy;

  ctx.translate(cx, cy);

  // -------------------------------------------------------
  // ROTATION (UNCHANGED, BUT NOW STABLE)
  // -------------------------------------------------------
  if (s.rotation) {
    ctx.rotate(s.rotation);
  }

  // -------------------------------------------------------
  // BOX OUTLINE (UNCHANGED)
  // -------------------------------------------------------
  ctx.strokeStyle = (s === selShape) ? 'red' : '#000';
  ctx.lineWidth = 3;

  ctx.beginPath();
  ctx.rect(
    -m.width / 2,
    -m.height / 2,
    m.width,
    m.height
  );
  ctx.stroke();

  // -------------------------------------------------------
  // REAL BOTTOM EDGE (SNAP / DEBUG VISUAL)
  // -------------------------------------------------------
  if (s === selShape && nearIncl) {
    ctx.strokeStyle = 'dodgerblue';
    ctx.lineWidth = 4;

    ctx.beginPath();
    ctx.moveTo(-m.width / 2, m.height / 2);
    ctx.lineTo( m.width / 2, m.height / 2);
    ctx.stroke();
  }

  ctx.restore();
}

  function dWArrow(block) {
const g = 9.81;
const force = block.mass * g;
const arrowLen = Math.min(force, 80);

const m = boxMetrics(block);

// bottom-center of box BEFORE rotation
const localX = 0;
const localY = m.height / 2;

// rotate bottom-center into world space
const cos = Math.cos(block.rotation || 0);
const sin = Math.sin(block.rotation || 0);

const worldX =
m.cx + localX * cos - localY * sin;
const worldY =
m.cy + localX * sin + localY * cos;

ctx.strokeStyle = 'orange';
ctx.lineWidth = 3;

// shaft (STRAIGHT DOWN)
ctx.beginPath();
ctx.moveTo(worldX, worldY);
ctx.lineTo(worldX, worldY + arrowLen);
ctx.stroke();

// arrow head
ctx.beginPath();
ctx.moveTo(worldX - 6, worldY + arrowLen - 10);
ctx.lineTo(worldX, worldY + arrowLen);
ctx.lineTo(worldX + 6, worldY + arrowLen - 10);
ctx.stroke();
}

       function closestPointOnCurve(px, py, curve) {
         const points = curve.points || curve._points;
         if (!points || points.length < 2) return null;
         
         const sx = AXIS.pxPerMeter;
         const sy = AXIS.pxPerMeter;
         
         let best = null;
         let minDist = Infinity;
         
         for (let i = 0; i < points.length - 1; i++) {
           const p1 = {
             x: curve.x + points[i].x * sx,
             y: curve.y - points[i].y * sy
           };
           const p2 = {
             x: curve.x + points[i + 1].x * sx,
             y: curve.y - points[i + 1].y * sy
           };
           
           const d = pointLineDistance(px, py, {
             x1: p1.x, y1: p1.y,
             x2: p2.x, y2: p2.y
           });
           
           if (d < minDist) {
             minDist = d;
             best = { p1, p2, dist: d };
           }
         }
         
         return best;
       }

  function snpInc(box, tri) {
const m = boxMetrics(box);

// incline vector
const vx = tri.x2 - tri.x1;
const vy = tri.y2 - tri.y1;
const len = Math.hypot(vx, vy);
const ux = vx / len;
const uy = vy / len;

// perpendicular (normal pointing "up" from incline)
const nx = -uy;
const ny = ux;

// bottom-center in LOCAL box space
const localBx = 0;
const localBy = m.height / 2;

// rotate bottom-center by box rotation
const cos = Math.cos(box.rotation);
const sin = Math.sin(box.rotation);

const rotBx = localBx * cos - localBy * sin;
const rotBy = localBx * sin + localBy * cos;

// project box center onto incline
const cx = m.cx;
const cy = m.cy;

const wx = cx - tri.x1;
const wy = cy - tri.y1;

const t = wx * ux + wy * uy;

const px = tri.x1 + t * ux;
const py = tri.y1 + t * uy;

// move box so rotated bottom-center touches incline
const newCx = px - rotBx;
const newCy = py - rotBy;

box.x1 += newCx - cx;
box.y1 += newCy - cy;
box.x2 += newCx - cx;
box.y2 += newCy - cy;
}


window.addFTBlock = function () {
  if (actBlId === null) {
    return;
  }

  const shape = getShapeById(actBlId);
  if (!shape) {
    return;
  }
  const tool = document.querySelector('.canv-tool');

  const fxInput = tool.querySelector('input[name="force_fx"]');
  const fyInput = tool.querySelector('input[name="force_fy"]');

  const fx = fxInput.valueAsNumber;
  const fy = fyInput.valueAsNumber;

  if (!Number.isFinite(fx) || !Number.isFinite(fy)) {
    return;
  }

  if (!shape.forces) {
    shape.forces = [];
  }

  shape.forces.push({
    id: 'f_' + Date.now(),
    fx,
    fy,
    enabled: true
  });
  console.log('Forces now: ', shape.forces);
}

 window.simBlock = function () {

if (actBlId === null) return;

const shape = getShapeById(actBlId);
if (!shape) return;

if (activeSimSystems.has(shape.systemId)) {
return;
}

// ✅ READ SLIDER VALUE FIRST
const tool = document.querySelector('.canv-tool');
const slider = tool ? tool.querySelector('.q-slider') : null;

const duration = slider
? Number(slider.getAttribute('aria-valuenow'))
: 2;

console.log('USING DURATION:', duration);

// ✅ NOW hide the tooltip

const cxWorld = (shape.cx !== undefined) 
  ? (shape.cx - AXIS.originX()) / AXIS.pxPerMeter
  : (shape.wx1 + shape.wx2) / 2;

const cyWorld = (shape.cy !== undefined)
  ? (AXIS.originY() - shape.cy) / AXIS.pxPerMeter
  : (shape.wy1 + shape.wy2) / 2;

if (tool) {
  const fricCheck = tool.querySelector('input[name="use_fric"]');
  const muInput = tool.querySelector('input[name="fric_mu"]');

  if (fricCheck && muInput) {
    shape.friction = {
      enabled: fricCheck.checked,
      mu: fricCheck.checked ? muInput.valueAsNumber : 0
    };
  }
}

hideCanvasTooltip();

fetch('/api/sim_block', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({
id: shape.id,
mass: shape.mass,
friction: shape.friction ?? { 
  enabled: false, 
  mu: 0
},
forces: shape.forces ?? [],
cx: cxWorld,
cy: cyWorld,
x1: shape.x1,
y1: shape.y1,
x2: shape.x2,
y2: shape.y2,
rotation: shape.rotation,
wx1: shape.wx1,
wy1: shape.wy1,
wx2: shape.wx2,
wy2: shape.wy2,
wWidth: shape.wWidth,
wHeight: shape.wHeight,
systemId: shape.systemId,
duration: duration
})
})
.then(res => res.json())
.then(data => {
if (data.frames) {
  if (!data.frames || data.frames.length === 0) {
    activeSimSystems.delete(shape.systemId);
    return;
  }
playFrames(shape.id, data.frames);
}
});
};

  window.saveMass = function () {
if (actBlId === null) {
console.warn('no block');
return;
}

const tool = document.querySelector('.canv-tool');
if (!tool) {
console.warn('tooltip not found');
return;
}

const massInput = tool.querySelector('input[name="mass"]');
const wChBox = tool.querySelector('input[name="show_weight"]');
const fricCheck = tool.querySelector('input[name="use_fric"]');

const muInput = tool.querySelector('input[name="fric_mu"]');

const useFric = fricCheck?.checked ?? false;
const mu = muInput ? muInput.valueAsNumber : 0;

if (useFric && !Number.isFinite(mu)) {
  console.log('invalid');
  return;
}

if (!massInput || !wChBox) return;

const mass = massInput.valueAsNumber;

const showWeight = wChBox.checked;

console.log('DEBUG mass value:', massInput.value);
console.log('DEBUG mass number:', mass);

if (!Number.isFinite(mass)) {
console.warn('invalid mass');
return;
}

fetch('/api/save_mass', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({
id: actBlId,
mass: mass,
show_weight: showWeight
})
})
.then(res => res.json())
.then(data => {
const shape = getShapeById(actBlId);

if (!shape) {
console.warn('saveMass: shape not found for id', actBlId);
return;
}

shape.mass = data.mass;
shape.show_weight = data.show_weight;

shape.friction = {
  enabled: useFric,
  mu: useFric ? mu : 0
};

hideCanvasTooltip();
actBlId = null;
redraw();
})
.catch(err => console.log('failed one', err));
};

  function hideCanvasTooltip() {
    const canvTool = document.querySelector('.canv-tool');
    canvTool.style.display = 'none';
  }

  function openAttachedTooltip(shape, pos) {
actBlId = shape.id;

const x = Math.max(shape.x1, shape.x2);
const y = Math.min(shape.y1, shape.y2);

const rect = drawCanv.getBoundingClientRect();
const screenX = rect.left + (x / drawCanv.width) * rect.width;
const screenY = rect.top  + (y / drawCanv.height) * rect.height;

const canvTool = document.querySelector('.canv-tool');

canvTool.style.left = (screenX + 10) + 'px';
canvTool.style.top = (screenY - 10) + 'px';
canvTool.style.display = 'block';

// 🔴 HARD RESET UI + LOCAL STATE (THIS IS CORRECT)
const massInput = canvTool.querySelector('input[name="mass"]');
const wChBox = canvTool.querySelector('input[name="show_weight"]');

const fricCheck = canvTool.querySelector('input[name="use_fric"]');
const muInput = canvTool.querySelector('input[name="fric_mu"]');

if (fricCheck) {
  fricCheck.checked = shape.friction?.enabled ?? false;
}

if (muInput) {
  muInput.value = shape.friction?.mu ?? 0;
}

if (massInput) massInput.value = shape.mass ?? 1;
if (wChBox) wChBox.checked = false;

shape.show_weight = false; // UI open never enables arrow

const payload = {
id: shape.id,
type: shape.type,
x1: shape.x1,
y1: shape.y1,
x2: shape.x2,
y2: shape.y2,
rotation: shape.rotation,
wx1: shape.wx1,
wy1: shape.wy1,
wx2: shape.wx2,
wy2: shape.wy2,
wWidth: shape.wWidth,
wHeight: shape.wHeight,
attachedTo: shape.hasAttachedBox,
systemId: shape.systemId
};

fetch('/api/open_block', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify(payload)
})
.then(res => res.json())
.then(data => {
// ✅ ONLY update mass
const s = getShapeById(shape.id);
if (s) {
s.mass = data.mass;
// ❌ DO NOT TOUCH show_weight HERE
}

redraw();
})
.catch(err => console.log('fail', err));
}
  
function squareFromAnchor(anchor, cursor) {
    const dx = cursor.x - anchor.x;
    const dy = cursor.y - anchor.y;
  
    const size = Math.max(Math.abs(dx), Math.abs(dy));
  
    const sx = dx >= 0 ? 1 : -1;
    const sy = dy >= 0 ? 1 : -1;
  
    return {
      x1: anchor.x,
      y1: anchor.y,
      x2: anchor.x + sx * size,
      y2: anchor.y + sy * size
    };
  }

  function hideArrowToolTip() {
    const el = document.querySelector('.arrow-tool');
    if (el) el.style.display = 'none';
  }

  document.addEventListener('pointerdown', e => {
    const arrowTool = document.querySelector('.arrow-tool');
    if (!arrowTool || arrowTool.style.display !== 'block') {
      return;
    }

    if (!arrowTool.contains(e.target) && !drawCanv.contains(e.target)) {
      hideArrowToolTip();
    }
  });
  
  function openTheArrowToolTip(shape, pos) {
    actBlId = shape.id;

    if (shape.attachedTo !== null) {
      const box = getShapeById(shape.attachedTo);
      if (box) {
        if (!box.forces) {
          box.forces = [];
        }
        let force = box.forces.find(f => f.id === shape.forceId);

        if (!force) {
          force = {
            id: 'f_' + Date.now(),
            fx: 0,
            fy: 0,
            enabled: true
          };
          box.forces.push(force);
          shape.forceId = force.id;
        }
        shape.magnitude = Math.hypot(force.fx, force.fy);
        shape.angleDeg = Math.atan2(force.fy, force.fx) * 180 / Math.PI;
      }
    }

    const rect = drawCanv.getBoundingClientRect();
  const screenX = rect.left + (pos.x / drawCanv.width) * rect.width;
  const screenY = rect.top  + (pos.y / drawCanv.height) * rect.height;

  const tool = document.querySelector('.arrow-tool');
  if (!tool) return;

  tool.style.left = (screenX + 10) + 'px';
  tool.style.top  = (screenY + 10) + 'px';
  tool.style.display = 'block';

  // populate fields from shape (future-proof)
  const angleInput = document.getElementById('arrow-angle');
  if (angleInput) angleInput.value = shape.angle ?? '';

  hideCanvasTooltip(); // NEVER show both
  }

  function redraw() {
    ctx.setLineDash([]);
    ctx.clearRect(0, 0, drawCanv.width, drawCanv.height);

    ctx.strokeStyle = '#000';
    ctx.lineWidth = 3;
    for (const s of shapes) {
      if (selShape && s.systemId === selShape.systemId) {
        ctx.strokeStyle = 'red';
      } else {
        ctx.strokeStyle = '#000';
      }
      if (s.type === 'line') {
        drawShape(s);
      }
      
      if (s.type === 'arrow') {
        drawArrow(s);
      }
      
      if (s.type === 'triangle') {
        drawTria(s);
      }
      
      if (s.type === 'box') {
        drawBox(s);
        
        if (s.show_weight === true) {
          dWArrow(s);
        }
      }
      
      if (s.type === 'curve') {
        drawCurve(s);
      }
    }

    if (actTool === 'line' && startPoint && mousePos) {
      ctx.setLineDash([6, 6]);
      drawShape({
        x1: startPoint.x,
        y1: startPoint.y,
        x2: mousePos.x,
        y2: mousePos.y
      });
      ctx.setLineDash([]);
    }
    
    if (actTool === 'arrow' && startPoint && mousePos) {
      ctx.setLineDash([6, 6]);
      drawArrow({
        x1: startPoint.x,
        y1: startPoint.y,
        x2: mousePos.x,
        y2: mousePos.y
      });
      ctx.setLineDash([]);
    }

    if (actTool === 'arrow' && startPoint && arAnBffr) {
      ctx.save();
      ctx.fillStyle = 'black';
      ctx.font = '16px monospace';
      ctx.fillText(
        `θ = ${arAnBffr}°`,
        startPoint.x + 10,
        startPoint.y - 10
      );
      ctx.restore();
    }
    
     if (actTool === 'triangle' && startPoint && mousePos) {
    ctx.setLineDash([6, 6]);
    drawTria({
      x1: startPoint.x,
      y1: startPoint.y,
      x2: mousePos.x,
      y2: mousePos.y
    });
    ctx.setLineDash([]);
  }
  
    if (actTool === 'box' && startPoint && mousePos) {
          ctx.setLineDash([6, 6]);
          
          pendBox = squareFromAnchor(startPoint, mousePos);
          drawBox(pendBox);
          
          ctx.setLineDash([]);
    }
    
    if (plcCurve && actTool === 'curve' && mousePos && curves.length) {
      const baseCurve = curves[curves.length - 1];
      
     drawCurve({
type: 'curve',
points: baseCurve.points,
x: mousePos.x,
y: mousePos.y
});

    }
  }


  drawCanv.addEventListener('click', e => {
const pos = getCPos(e);

if (plcCurve && actTool === 'curve') {
const newId = currId++;

const baseCurve = curves[curves.length - 1];

const curveShape = {
id: newId,
type: 'curve',
equation: baseCurve.equation,
coefficients: baseCurve.coefficients,
xmin: baseCurve.xmin,
xmax: baseCurve.xmax,
points: baseCurve.points,
x: pos.x,
y: pos.y,
systemId: newId
};

shapes.push(curveShape);
syncWorldFromCanvas(curveShape);

fetch('/api/create_ob', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify(curveShape)
});

plcCurve = false;
actTool = null;
redraw();
return;
}

// ---------- SELECT MODE ----------
if (mode === 'select') {
if (!isDrag) {
const hit = hitTest(pos);

if (hit && activeSimSystems.has(hit.systemId)) {
return;
}

// click on empty space
if (!hit) {
hideCanvasTooltip();
redraw();
return;
}

// click on attached block
if (hit.type === 'box' && hit.attachedTo !== null) {
openAttachedTooltip(hit, pos);
redraw();
return;
}

if (hit.type === 'arrow') {
  openTheArrowToolTip(hit, pos);
  redraw();
  return;
}

// normal select + drag
selShape = hit;
isDrag = true;

if (hit.type === 'curve') {
drgOffset.x = pos.x - hit.x;
drgOffset.y = pos.y - hit.y;
} else {
drgOffset.x = pos.x - hit.x1;
drgOffset.y = pos.y - hit.y1;
}

} else {
if (!selShape) {
isDrag = false;
redraw();
return;
}
// drop after drag
if (selShape && selShape.type === 'box' && nearIncl && snapInc) {
if (snapInc.type === 'triangle') {
snpInc(selShape, snapInc);

let angle = Math.atan2(
snapInc.y2 - snapInc.y1,
snapInc.x2 - snapInc.x1
);

if (snapInc.y2 < snapInc.y1) {
angle += Math.PI;
}

selShape.rotation = angle;
enforceSquare(selShape);
syncWorldFromCanvas(selShape);

const targSys = snapInc.systemId;
const srSys = selShape.systemId;

for (const s of shapes) {
if (s.systemId === srSys) {
  s.systemId = targSys;
}
}

fetch('/api/merge_sys', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({
  sourceSys: srSys,
  targetSys: targSys
})
});

selShape.systemId = targSys;

const payload = shapes
.filter(s => s.systemId === targSys)
.map(s => {
  if (s.type === 'curve') {
    return {
      id: s.id,
      type: 'curve',
      x: s.x,
      y: s.y,
      wx: s.wx,
      wy: s.wy,
      systemId: s.systemId
    };
  }
  return {
    id: s.id,
    type: s.type,
    x1: s.x1,
    y1: s.y1,
    x2: s.x2,
    y2: s.y2,
    rotation: s.rotation,
    wx1: s.wx1,
    wy1: s.wy1,
    wx2: s.wx2,
    wy2: s.wy2,
    wWidth: s.wWidth,
    wHeight: s.wHeight,
    systemId: s.systemId,
    attachedTo: s.attachedTo
  };
});

fetch('/api/upd_blcks', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ blocks: payload })
});

selShape.attachedTo = snapInc.id;
snapInc.hasAttachedBox = true;
}

if (snapInc.curve) {
const curve = snapInc.curve;
const seg = snapInc.seg;

const m = boxMetrics(selShape);

const px = (seg.p1.x + seg.p2.x) / 2;
const py = (seg.p1.y + seg.p2.y) / 2;

const dx = px - m.cx;
const dy = py - (m.cy + m.height / 2);

selShape.x1 += dx;
selShape.x2 += dx;
selShape.y1 += dy;
selShape.y2 += dy;

const angle = Math.atan2(
seg.p2.y - seg.p1.y,
seg.p2.x - seg.p1.x
);

selShape.rotation = angle;
enforceSquare(selShape);
syncWorldFromCanvas(selShape);

const targSys = curve.systemId;
const srSys = selShape.systemId;

for (const s of shapes) {
if (s.systemId === srSys) {
  s.systemId = targSys;
}
}

fetch('/api/merge_sys', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({
  sourceSys: srSys,
  targetSys: targSys
})
});

selShape.systemId = targSys;

selShape.attachedTo = curve.id;
selShape.hasAttachedBox = true;

const payload = [{
id: selShape.id,
type: 'box',
x1: selShape.x1,
y1: selShape.y1,
x2: selShape.x2,
y2: selShape.y2,
rotation: selShape.rotation,

wx1: selShape.wx1,
wy1: selShape.wy1,
wx2: selShape.wx2,
wy2: selShape.wy2,
wWidth: selShape.wWidth,
wHeight: selShape.wHeight,
systemId: targSys,
attachedTo: selShape.attachedTo
}];

fetch('/api/upd_blcks', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ blocks: payload })
});
}
}

const sysId = selShape.systemId;

syncWorldFromCanvas(selShape);

const payload = shapes
.filter(s => s.systemId === sysId)
.map(s => {
// ✅ CURVE UPDATE
if (s.type === 'curve') {
return {
id: s.id,
type: 'curve',
x: s.x,
y: s.y,
wx: s.wx,
wy: s.wy,
systemId: s.systemId
};
}

// ✅ ALL OTHER SHAPES
return {
id: s.id,
type: s.type,
x1: s.x1,
y1: s.y1,
x2: s.x2,
y2: s.y2,
rotation: s.rotation,
wx1: s.wx1,
wy1: s.wy1,
wx2: s.wx2,
wy2: s.wy2,
wWidth: s.wWidth,
wHeight: s.wHeight,
systemId: s.systemId,
attachedTo: s.attachedTo
};
});

fetch('/api/upd_blcks', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ blocks: payload })
});

// RESET DRAG STATE
isDrag = false;
selShape = null;
nearIncl = false;
snapInc = null;

redraw();
return;
}
}

// ---------- DRAW MODE ----------
if (!actTool) return;

// 🔵 Arrow tool: snap start to nearest highlighted face
if (
  mode === 'draw' &&
  actTool === 'arrow' &&
  startPoint === null   // 👈 explicit
) {
  const face = nearestBoxFace(pos.x, pos.y);
  startPoint = face
    ? { x: face.px, y: face.py }
    : pos;

  return; // ONLY first click exits
}

// fallback for all other tools
if (
  mode === 'draw' &&
  actTool &&
  actTool !== 'arrow' &&
  startPoint === null
) {
  startPoint = pos;
  return;
}

const newId = currId++;
let shape;

// ✅ FORCE SQUARE FOR BOX TOOL
if (actTool === 'box') {
    if (!pendBox) return;

shape = {
id: newId,
type: 'box',
x1: pendBox.x1,
y1: pendBox.y1,
x2: pendBox.x2,
y2: pendBox.y2,
rotation: 0,
attachedTo: null,
hasAttachedBox: false,
systemId: newId,
show_weight: false,
mass: 1,
friction: {
  enabled: false,
  mu: 0.0
},
forces: []
};
pendBox = null;
startPoint = null;
mousePos = null;
} else if (actTool === 'curve' && isDrag) {
const pos = getCPos(e);

const newId = currId++;

const baseCurve = curves[curves.length - 1];

const curveShape = {
id: newId,
type: 'curve',
equation: baseCurve.equation,
coefficients: baseCurve.coefficients,
xmin: baseCurve.xmin,
xmax: baseCurve.xmax,
x: pos.x,
y: pos.y,
systemId: newId
};

syncWorldFromCanvas(curveShape);

shapes.push(curveShape);

fetch('/api/create_ob', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify(curveShape)
});

isDrag = false;
actTool = null;
startPoint = null;
mousePos = null;

redraw();
return;
} else {
  let systemId = newId;
  let attachedTo = null;

  let x2 = pos.x;
  let y2 = pos.y;

  if (actTool === 'arrow') {
    const face = nearestBoxFace(startPoint.x, startPoint.y);

    if (face && face.box) {
      systemId = face.box.systemId;
      attachedTo = face.box.id;

      const angleDeg = Number(arAnBffr || 0);
      const theta = angleDeg * Math.PI / 180;

      const nx = face.nx;
      const ny = face.ny;

      const dx = pos.x - startPoint.x;
      const dy = pos.y - startPoint.y;

      const cross = nx * dy - ny * dx;
      const sgnTheta = cross >= 0 ? theta : -theta;

      const dir =  rotateVec(nx, ny, sgnTheta);

      const len = 60;
      x2 = startPoint.x + dir.x * len;
      y2 = startPoint.y + dir.y * len;
    }
  }

  shape = {
    id: newId,
    type: actTool,
    x1: startPoint.x,
    y1: startPoint.y,
    x2: x2,
    y2: y2,
    rotation: 0,
    attachedTo,
    hasAttachedBox: false,
    forceId: null,
    magnitude: 0,
    angleDeg: 0,
    systemId
  };
}

syncWorldFromCanvas(shape);

shapes.push(shape);

fetch('/api/create_ob', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify(shape)
});

// ✅ HARD RESET DRAW STATE (IMPORTANT)
startPoint = null;
mousePos = null;
arAnBffr = '';

redraw();
});

window.svArrFrce = function () {
  if (actBlId === null) {
    return;
  }
  const arrow = getShapeById(actBlId);
  if (!arrow || arrow.attachedTo === null) {
    return;
  }
  const box = getShapeById(arrow.attachedTo);
  if (!box) {
    return;
  }
  if (!box.forces) {
    box.forces = [];
  }
  const tool = document.querySelector('.arrow-tool');
  if (!tool) {
    return;
  }
  const magInput = tool.querySelector('input[name="force"]');
  const raw = magInput.value;
  const parsed = parseForceExpression(raw);

  if (!parsed) {
    alert('Invalid force was in the input');
    return;
  }

  const { coef, power } = parsed;

  const dx = arrow.x2 - arrow.x1;
  const dy = arrow.y2 - arrow.y1;

  const len = Math.hypot(dx, dy);
  if (len < 1e-6) {
    return;
  }

  const ux = dx / len;
  const uy = dy / len;

  let force = box.forces.find(f => f.id === arrow.forceId);

  if (!force) {
    force = {
      id: 'f_' + Date.now(),
      enabled: true
    };
    box.forces.push(force);
    arrow.forceId = force.id;
  }

  if (power === 0) {
    force.type = 'constant';
    force.fx = coef * ux;
    force.fy = -coef * uy;

    delete force.coef;
    delete force.power;
    delete force.ux;
    delete force.uy;
  } else {
    force.type = 'velocity';

    force.coef = coef;
    force.power = power;

    force.ux = ux;
    force.uy = -uy;

    delete force.fx;
    delete force.fy;
  }
  arrow.magnitude = coef;

  hideArrowToolTip();
  redraw();
};

window.delArrow = function () {
  if (actBlId === null) {
    return;
  }

  const idx = shapes.findIndex(s => s.id === actBlId);
  if (idx === -1) {
    return;
  }

  const sysId = shapes[idx].systemId;
  shapes.splice(idx, 1);

  fetch('/api/del_sys', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({ systemId: sysId })
  });

  actBlId = null;
  hideArrowToolTip();
  redraw();
}

document.addEventListener('pointerdown', e => {
const canvTool = document.querySelector('.canv-tool');
if (!canvTool || canvTool.style.display !== 'block') return;

// if click starts outside tooltip AND outside canvas → close
if (!canvTool.contains(e.target) && !drawCanv.contains(e.target)) {
hideCanvasTooltip();
}
});

window.addEventListener('resize', () => {
hideCanvasTooltip();
});

function rotateVec(x, y, ang) {
  const c = Math.cos(ang);
  const s = Math.sin(ang);
  return {
    x: x * c - y * s,
    y: x * s + y * c
  };
}

function parseForceExpression(raw) {
  const s = raw.trim();

  const re = /^([+-]?\d*\.?\d+)?(?:v(?:\^([+-]?\d*\.?\d+))?)?$/;
  const m = s.match(re);

  if (!m) {
    return null;
  }

  let coef;
  if (m[1] !== undefined) {
    coef = Number(m[1]);
  } else if (s.includes('v')) {
    coef = 1;
  } else {
    coef = 0;
  }

  let power;
  if (m[2] !== undefined) {
    power = Number(m[2]);
  } else if (s.includes('v')) {
    power = 1;
  } else {
    power = 0;
  }

  if (!Number.isFinite(coef) || !Number.isFinite(power)) {
    return null;
  }
  return { coef, power };
}

function boxFaces(box) {
  const m = boxMetrics(box);
  const theta = box.rotation || 0;

  const cos = Math.cos(theta);
  const sin = Math.sin(theta);

  const hw = m.width / 2;
  const hh = m.height / 2;

  // LOCAL face centers and their LOCAL normals
  const faces = [
    { cx: 0,  cy: -hh, nx:  0, ny: -1 }, // top
    { cx: 0,  cy:  hh, nx:  0, ny:  1 }, // bottom
    { cx: hw, cy:  0,  nx:  1, ny:  0 }, // right
    { cx:-hw, cy:  0,  nx: -1, ny:  0 }  // left
  ];

  return faces.map(f => {
    // rotate face center
    const px = m.cx + f.cx * cos - f.cy * sin;
    const py = m.cy + f.cx * sin + f.cy * cos;

    // rotate normal
    const nx = f.nx * cos - f.ny * sin;
    const ny = f.nx * sin + f.ny * cos;

    return { px, py, nx, ny };
  });
}

function nearestBoxFace(mx, my) {
  let best = null;
  let bestDist = Infinity;

  for (const s of shapes) {
    if (s.type !== 'box') continue;

    for (const f of boxFaces(s)) {
      const dx = mx - f.px;
      const dy = my - f.py;
      const d = Math.hypot(dx, dy);

      if (d < 18 && d < bestDist) {
        bestDist = d;
        best = {
          ...f,        // 👈 flatten face back
          box: s
        };
      }
    }
  }
  return best;
}

let arAnBffr = '';

window.addEventListener('keydown', e => {
  if (actTool !== 'arrow' || !startPoint) {
    return;
  }

  if (/^[0-9.\-]$/.test(e.key)) {
    arAnBffr += e.key;
    redraw();
    return;
  }

  if (e.key === 'Escape') {
    startPoint = null;
    arAnBffr = '';
    redraw();
  }
});

  drawCanv.addEventListener('mousemove', e => {
const pos = getCPos(e);

if (
mode === 'select' &&
isDrag &&
selShape &&
selShape.type !== 'curve' && // ✅ curves ignore physics lock
activeSimSystems.has(selShape.systemId)
) {
return;
}

// ---------- DRAG MODE ----------
if (mode === 'select' && isDrag && selShape) {
hideCanvasTooltip();
nearIncl = false;
const w = selShape.x2 - selShape.x1;
const h = selShape.y2 - selShape.y1;

const oldX = selShape.x1;
const oldY = selShape.y1;

let dx, dy;

if (selShape.type === 'curve') {
dx = pos.x - drgOffset.x - selShape.x;
dy = pos.y - drgOffset.y - selShape.y;
} else {
dx = pos.x - drgOffset.x - selShape.x1;
dy = pos.y - drgOffset.y - selShape.y1;
}

const sysId = selShape.systemId;

for (const s of shapes) {
  if (s.systemId !== sysId) continue;

  if (s.type === 'curve') {
    s.x += dx;
    s.y += dy;
  } else {
    s.x1 += dx;
    s.y1 += dy;
    s.x2 += dx;
    s.y2 += dy;

    if (s.type === 'box') {
      enforceSquare(s);
    }
  }
}

syncWorldFromCanvas(selShape)
console.log(
  'LIVE WORLD',
  selShape.wx1,
  selShape.wy1,
  selShape.wx2,
  selShape.wy2
);
// ---- PROXIMITY CHECK (TRIANGLE + CURVE) ----
if (selShape.type === 'box') {
const cx = (selShape.x1 + selShape.x2) / 2;
const cy = (selShape.y1 + selShape.y2) / 2;

nearIncl = false;
snapInc = null;

for (const s of shapes) {

// 🔺 TRIANGLE SNAP (existing behavior)
if (s.type === 'triangle') {
const hyp = triangleHypotenuse(s);
const d = pointLineDistance(cx, cy, hyp);

if (d < 40) {
nearIncl = true;
snapInc = s;
break;
}
}

// ∿ CURVE SNAP (new)
if (s.type === 'curve') {
const hit = closestPointOnCurve(cx, cy, s);
if (hit && hit.dist < 40) {
console.log('Near curve');
nearIncl = true;
snapInc = { curve: s, seg: hit };
break;
}
}
}
}
redraw();
return;
}

if (plcCurve && actTool === 'curve') {
mousePos = pos;
redraw();
return;
}
if (mode === 'draw' &&
  actTool === 'arrow' &&
  !startPoint
) {
  redraw();
  const face = nearestBoxFace(pos.x, pos.y);
  if (face) {
    redraw();
    ctx.save();
    ctx.strokeStyle = 'dodgerblue';
    ctx.lineWidth = 4;

    const box = shapes.find(s => s.type === 'box'); // or pass box directly
const m = boxMetrics(box);

// determine side length based on normal direction
const sideLen = Math.abs(face.nx) > Math.abs(face.ny)
  ? m.height   // left/right face → vertical side
  : m.width;   // top/bottom face → horizontal side

const half = sideLen / 2;

// tangent vector (already correct)
const tx = -face.ny;
const ty =  face.nx;

// start corner
const x1 = face.px - tx * half;
const y1 = face.py - ty * half;

// end corner
const x2 = face.px + tx * half;
const y2 = face.py + ty * half;

ctx.beginPath();
ctx.moveTo(x1, y1);
ctx.lineTo(x2, y2);
ctx.stroke();

    ctx.restore();
  }
}
// ---------- DRAW PREVIEW ----------
if (mode === 'draw' && actTool && startPoint) {
mousePos = pos;
redraw();
}
});

const slider = document.querySelector('.q-slider');

if (slider) {
slider.addEventListener('mousedown', () => {
sliderInteracting = true;
});

function handleLineDrawing() {
  let drawing = false;
  let lastPoint = null;

  drawCanv.addEventListener('pointerdown', e => {
    if (mode !== 'draw' || actTool !== 'pen') return;

    drawing = true;
    lastPoint = getCPos(e);
  });

  drawCanv.addEventListener('pointermove', e => {
    if (!drawing || actTool !== 'pen') return;

    const pos = getCPos(e);

    const newId = currId++;

    const shape = {
      id: newId,
      type: 'line',
      x1: lastPoint.x,
      y1: lastPoint.y,
      x2: pos.x,
      y2: pos.y,
      rotation: 0,
      systemId: newId
    };

    syncWorldFromCanvas(shape);
    shapes.push(shape);

    fetch('/api/create_ob', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(shape)
    });

    lastPoint = pos;
    redraw();
  });

  drawCanv.addEventListener('pointerup', () => {
    drawing = false;
    lastPoint = null;
  });
}

handleLineDrawing();

document.addEventListener('mouseup', () => {
// allow click event to finish first
setTimeout(() => {
sliderInteracting = false;
}, 0);
});
}

  const toolItems = document.querySelectorAll('.tool-item');
  
function setATool(tool, el) {
  if (isDrag) return;

  actTool = tool;

  // 🔴 HARD RESET — prevents dashed preview leaks
  startPoint = null;
  mousePos = null;
  arAnBffr = '';

  toolItems.forEach(i => i.classList.remove('active'));
  if (el) el.classList.add('active');

  redraw();
}

window.sendCurve = function () {
const cOverl = document.querySelector('.c-overl');
if (!cOverl) {
alert('overlay not found');
return;
}

// Quasar inputs → always use .q-field__native
const inputs = cOverl.querySelectorAll('.q-field__native');

if (inputs.length < 3) {
return;
}

const eq = inputs[0].value;
const xmin = Number(inputs[1].value);
const xmax = Number(inputs[2].value);

fetch('/api/create_c', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ equation: eq, xmin, xmax })
})
.then(res => res.json())
.then(data => {
console.log('RAW RESPONSE:', data);

if (data.error) {
console.error('BACKEND ERROR:', data.error);
return;
}

const curve = {
id: 'curve_' + (curves.length + 1),
equation: data.equation,
coefficients: data.coefficients,
xmin: data.xmin,
xmax: data.xmax,
points: data.points
};

curves.push(curve);

actTool = 'curve';
plcCurve = true;
mode = 'draw';

closeCurveToolOverlay();
})
.catch(err => console.error('FETCH ERROR:', err));
};

window.openCurveToolOverlay = function () {
const cOverl = document.querySelector('.c-overl');
const backDrop = document.querySelector('.back-drop');

if (cOverl && backDrop) {
cOverl.style.display = 'flex';
backDrop.style.display = 'block';
}
}

window.closeCurveToolOverlay = function () {
const cOverl = document.querySelector('.c-overl');
const backDrop = document.querySelector('.back-drop');
if (cOverl && backDrop) {
cOverl.style.display = 'none';
backDrop.style.display = 'none';
}
}


  // Line tool
document.querySelectorAll('.tool-item')[0]
.addEventListener('click', e => setATool('line', e.target));

// Joint tool (placeholder for now)
document.querySelectorAll('.tool-item')[1]
.addEventListener('click', e => setATool('arrow', e.target));

document.querySelectorAll('.tool-item')[2]
.addEventListener('click', e => setATool('triangle', e.target));

document.querySelectorAll('.tool-item')[3]
.addEventListener('click', e => setATool('box', e.target));

document.querySelectorAll('.tool-item')[4]
.addEventListener('click', e => openCurveToolOverlay());

document.querySelectorAll('.tool-item')[5]
  .addEventListener('click', e => setATool('pen', e.currentTarget));

function shpBound(s) {
return {
xMin: Math.min(s.x1, s.x2),
xMax: Math.max(s.x1, s.x2),
yMin: Math.min(s.y1, s.y2),
yMax: Math.max(s.y1, s.y2),
};
}

function hitTest(pos) {
for (let i = shapes.length - 1; i >= 0; i--) {
const s = shapes[i];
const b = (s.type === 'curve')
? curveBnds(s)
: shpBound(s);

if (
pos.x >= b.xMin &&
pos.x <= b.xMax &&
pos.y >= b.yMin &&
pos.y <= b.yMax
) {
return s;
}
}
return null;
}

function pointLineDistance(px, py, line) {
const vx = line.x2 - line.x1;
const vy = line.y2 - line.y1;

const wx = px - line.x1;
const wy = py - line.y1;

const lenSq = vx * vx + vy * vy;
const t = Math.max(0, Math.min(1, (wx * vx + wy * vy) / lenSq));

const projX = line.x1 + t * vx;
const projY = line.y1 + t * vy;

const dx = px - projX;
const dy = py - projY;

return Math.sqrt(dx * dx + dy * dy);
}

function triangleHypotenuse(tri) {
return {
x1: tri.x1,
y1: tri.y1,
x2: tri.x2,
y2: tri.y2
};
}
window.addEventListener('keydown', e => {
if (e.key === 's') {
mode = 'select';
actTool = null;
startPoint = null;
mousePos = null;
isDrag = false;
selShape = null;
redraw();
}
if (e.key === 'd') {
mode = 'draw';

redraw();
}

if (
(e.key === 'Delete' || e.key === 'Backspace') && mode === 'select'
&& isDrag &&
selShape && !activeSimSystems.has(selShape.systemId)
) {
const sysId = selShape.systemId;

for (let i = shapes.length - 1; i >= 0; i--) {
if (shapes[i].systemId === sysId) {
shapes.splice(i, 1);
}
}

fetch('/api/del_sys', {
method: 'POST',
headers: { 'Content-Type': 'application/json' },
body: JSON.stringify({ systemId: sysId })
});

selShape = null;
isDrag = false;
nearIncl = false;
snapInc = null;
actBlId = null;

hideCanvasTooltip();
redraw();

return;
}
});

const canvTool = document.querySelector('.canv-tool');

if (canvTool) {
canvTool.addEventListener('click', e => {
e.stopPropagation();
});

canvTool.addEventListener('mousedown', e => {
e.stopPropagation();
});

canvTool.addEventListener('mouseup', e => {
e.stopPropagation();
});
}