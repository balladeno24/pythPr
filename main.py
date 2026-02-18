from nicegui import ui, app
import os
import sys
import tools
from fastapi.staticfiles import StaticFiles

STATIC_DIR = os.path.join(os.path.dirname(__file__), 'static')
print('STATIC DIR', STATIC_DIR)
app.mount(
    '/static',
    StaticFiles(directory=STATIC_DIR),
    name='static'
)
# app.add_static_files('/static', os.path.join(BASE_DIR, 'static'))
ui.add_head_html("""
<style>
  body {
    background-color: black;
    color: white;
    margin: 0;
    width: 100%;
    height: 100%;
  }

  .top-bar {
    position: fixed;
    top: 0;
    left: 0;
    z-index: 1000;
    background-color: black;
    display: flex;
    flex-direction: row;
    justify-content: space-between;
    align-items: center;
    padding: 16px 32px;
    border-bottom: 1px solid white;
    width: 100%;
  }

  .logo {
    font-size: 20px;
    font-weight: bold;
    letter-spacing: 0.15em;
    cursor: pointer;
  }

  .menu {
    display: flex;
    flex-direction: row;
    gap: 24px;
  }

  .menu-item {
    cursor: pointer;
    color: white;
  }

  .menu-item:hover {
    color: red;
  }
  
  .hamburger {
    display: none;
    font-size: 30px;
    font-weight: bold;
    cursor: pointer;
  }
  
  .hamburger:hover {
    opacity: 0.8;
  }
  
  @media (max-width: 768px) {
     .menu {
      display: none;
    }
    
    .hamburger {
      display: block;
    }
  }
  
  .home-sect {
     display: flex;
     flex-direction: column;
     align-items: center;
     margin-top: 80px;
     width: 100%;
  }
  
  .post-card {
    display: flex;
    flex-direction: column;
    align-items: center;
    border: 1px solid white;
    border-radius: 10px;
    width: 80%;
    height: auto;
    max-width: 800px;
    padding: 24px;
    box-sizing: border-box;
    
    transition:
      transform 0.25s ease,
      box-shadow 0.25s ease,
      opacity 0.25s ease;
  }
  
  .post-card:hover {
    transform: scale(1.04);
    opacity: 0.92;
    box-shadow: 0 20px 40px rgba(255, 255, 255, 0.12);
    cursor: pointer;
  }
  .post-title {
    font-size: 28px;
    font-weight: bold;
    color: white;
  }
  
  .main-cont {
     width: 100%;
     display: flex;
     justify-content: center;
     margin-top: 20px;
  }
                 
  .main-cont.simple-pend {
    margin-top: 110px;
                 }
  
  .main-cont canvas {
    pointer-events: auto;
  }
  
  .sim-view {
    width: 100%;
    min-height: calc(100vh - 80px);
    display: flex;
    justify-content: center;
    align-items: center;
  }
  
  .sim-inner {
    width: 90%;
    max-width: 1100px;
  }
  
  .sim-btn-wrap {
    display: flex;
    justify-content: center;
    margin-top: 20px;
  }
  
  .sim-btn {
    background: lightblue;
    color: white;
    border: 1px solid white;
    padding: 10px 32px;
    border-radius: 6px;
    cursor: pointer;
  }
  
  .sim-btn:hover {
    opacity: 0.8;
  }
  
  .sim-overlay {
    position: fixed;
    top: 0;
    left: 0;
    width: 100vw;
    height: 100vh;
    z-index: 2000;
    display: none;
  }
  
  .sim-overlay.active {
    display: block;
  }
  .sim-box {
    position: absolute;
    top: 50%;
    left: 50%;
    transform: translate(-50%, -50%);
    background: white;
    width: min(900px, 90vw);
    height: min(700px, 85vh);
    height: 700px;
    border-radius: 8px;
      }
  
  .sim-cross {
    position: absolute;
    right: 20px;
    top: 20px;
    background: none;
    font-size: 40px;
    color: black;
    cursor: pointer;
  }
  
  .sim-st-btn {
    position: absolute;
    bottom: 20px;
    left: 50%;
    transform: translateX(-50%);
    background: lightblue;
    color: white;
    padding: 11px 35px;
    font-size: 18px;
    cursor: pointer;
  }
  
  .sim-st-btn:hover {
    opacity: 0.8;
  }
  
  .sim-v-txt {
    position: absolute;
    top: 20px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 20px;
    font-weight: bold;
    color: black;
  }
  
  .sim-a-txt {
    position: absolute;
    top: 40px;
    left: 50%;
    transform: translateX(-50%);
    font-size: 20px;
    font-weight: bold;
    color: black;
  }
  
  .exp-sect {
    display: flex;
    flex-direction: column;
    align-items: center;
    width: 100%;
    margin-top: 70px;
  }
  
  .exp-title {
    width: 100%;
    font-size: 50px;
    font-weight: bold;
    margin-bottom: 30px;
    text-align: center;
  }
  
  .exp-cont {
    display: flex;
    flex-direction: column;
    align-items: center;
    font-size: 18px;
    width: 100%;
    max-width: 900px;
    }
  
  .c-tooltip {
    position: fixed;
    background: white;
    color: black;
    display: flex;
    align-items: center;
    justify-content: center;
    font-weight: bold;
    padding: 6px 10px;
    font-size: 20px;
    border-radius: 4px;
    pointer-events: none;
    z-index: 4000;
    width: 180px;
    height: 100px;
    white-space: nowrap;
    opacity: 0;
    visibility: hidden;
  }
  
  .c-tooltip.show {
    opacity: 1;
    visibility: visible;
  }
  
  .deri-canv {
    margin: 32px 0;
    display: flex;
    justify-content: center;
  }
  
.deri-row {
  display: grid;
  grid-template-columns: clamp(90px, 14vw, 160px) 1fr;
  align-items: baseline;
  gap: clamp(12px, 3vw, 28px);
  margin: clamp(4px, 1vw, 8px) 0;
}
                 
                 .pend-eq-row {
  width: 100%;
  max-width: 900px;
  margin: 8px 0;
  text-align: center;
}
                 
.deri-t-row {
  max-width: 900px;
  font-size: clamp(18px, 2.6vw, 30px);
  line-height: 1.2;
  text-align: center;   /* center the text itself */
  margin: 12px 0;                          
                 }

.deri-vis {
  width: clamp(90px, 14vw, 160px);
  height: clamp(70px, 12vw, 120px);
}
                 
                 .pend-eq-row mjx-container {
  font-size: clamp(22px, 3vw, 42px) !important;
}
  
.deri-eq {
  font-size: clamp(18px, 2.6vw, 30px);
  line-height: 1.15;
  text-align: left;
  justify-self: start;
}

 .pend-eq-row mjx-container,
.deri-eq mjx-container {
  font-size: clamp(22px, 3vw, 48px) !important;
}

.dela-overl {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.85);
  z-index: 5000;
  display: none;
  align-items: center;
  justify-content: center;
}

.dela-overl.active {
  display: flex;
}

.dela-box {
  position: relative;
  background: lightgray;
  color: black;
  padding: 42px 48px;
  border-radius: 12px;

  width: min(640px, 92vw);   /* wider */
  max-height: 85vh;          /* prevents overflow */
  overflow-y: auto;          /* scroll if needed */

  display: flex;
  flex-direction: column;
}

.dela-cross {
  position: absolute;
  top: 20px;
  right: 20px;
  color: black;
  font-size: 32px;
  font-weight: bold;
  cursor: pointer;
}

.dela-cross:hover {
  opacity: 0.7;
}

.dela-title {
  font-size: 26px;
  font-weight: bold;
  margin-bottom: 16px;
}

.surv-ques {
  display: flex;
  flex-direction: column;
  gap: 5px;
}

.surv-optns {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.surv-op {
  text-align: left;
  padding: 14px 18px;
  border-radius: 8px;
  border: 1px solid #ccc;
  background: white;
  font-size: 16px;
  cursor: pointer;

  transition: background 0.2s ease, transform 0.15s ease;
}

.surv-wrap {
  display: flex;
  flex-direction: column;
  gap: 5px;
  width: 100%;
}

.surv-dots {
  display: flex;
  justify-content: center;
  gap: 10px;
  margin-top: 22px;
}

.surv-dot {
  width: 10px;
  height: 10px;
  border-radius: 50%;
  background: #bbb;
  transition: background 0.25s ease, transform 0.25s ease;
}

.surv-dot.active {
  background: #111;
  transform: scale(1.18);
}
  
</style>

<script>
  let ACTIVE_VIEW = 'posts';
  let CURR_SIM = null;
  let oppHeightFactor = 0.4;
  let TRIA_ANGLE = Math.atan(oppHeightFactor);
  let MAIN_T_ANGLE = Math.PI / 6
  let simCanvas = null;
  
  let pendArrowData = null;
  let pendArrowCanvas = null;
  let pendHover = null;
                 
  let currentSimCont = null;
  
  let redArrow = null;
  let redArrowCanvas = null;
  let isHoveringRedArrow = false;
  
  function drawTria(mainCont) {
  if (!mainCont) return;

  // Clear previous content
  mainCont.innerHTML = '';

  // Create canvas
  const canvas = document.createElement('canvas');
  mainCont.appendChild(canvas);

  // Responsive canvas size
  const rect = mainCont.getBoundingClientRect();
  canvas.width = rect.width;
  canvas.height = 0.5 * rect.width;

  const ctx = canvas.getContext('2d');
  ctx.strokeStyle = 'white';
  ctx.lineWidth = Math.max(2, canvas.width * 0.005);
  ctx.lineJoin = 'round';

  const w = canvas.width;
  const h = canvas.height;

  const cx = 0.5 * w;

  const base_len = 0.6 * w;
  const height_len = base_len * Math.tan(MAIN_T_ANGLE);

  const bottom_y = 0.75 * h;
  const top_y = bottom_y - height_len;
  const half_base = base_len / 2;

  // Draw right-angled triangle
  ctx.beginPath();
  ctx.moveTo(cx - half_base, bottom_y); // A
  ctx.lineTo(cx - half_base, top_y);    // B (right angle)
  ctx.lineTo(cx + half_base, bottom_y); // C
  ctx.closePath();
  ctx.stroke();

  // ---- BOX ON HYPOTENUSE ----

  // Hypotenuse endpoints (B → C)
  const xB = cx - half_base;
  const yB = top_y;

  const xC = cx + half_base;
  const yC = bottom_y;

  // Position along incline (0 = top, 1 = bottom)
  const s = 0.5;

  // Parametric position on incline
  const box_x = xB + s * (xC - xB);
  const box_y = yB + s * (yC - yB);

  // Box size (relative)
  const box_size = 0.06 * w;

  const theta = MAIN_T_ANGLE;

  // Unit normal to incline
  const nx = Math.sin(theta);
  const ny =  -Math.cos(theta);

  // Offset box so it sits ON the plane
  const offset = box_size / 2;
  const box_x_off = box_x + offset * nx;
  const box_y_off = box_y + offset * ny;

  // Draw rotated box
  ctx.save();
  ctx.translate(box_x_off, box_y_off);
  ctx.rotate(theta);

  ctx.fillStyle = 'white';
  ctx.fillRect(
    -box_size / 2,
    -box_size / 2,
    box_size,
    box_size
  );

  ctx.restore();
  
  const arrowLength = 0.5 * h;
const arrowHeadSize = 0.03 * h;

// Arrow start (box centre, offset position)
const ax0 = box_x_off;
const ay0 = box_y_off;

// Arrow end (straight down)
const ax1 = ax0;
const ay1 = ay0 + arrowLength;

redArrow = {
  x0: ax0,
  y0: ay0,
  x1: ax1,
  y1: ay1,
  radius: 10
}                

redArrowCanvas = canvas;

// Draw arrow shaft
ctx.strokeStyle = isHoveringRedArrow ? '#ff6666' : 'red';
ctx.lineWidth = isHoveringRedArrow
  ? Math.max(3, canvas.width * 0.006)
  : Math.max(2, canvas.width * 0.004);

ctx.beginPath();
ctx.moveTo(ax0, ay0);
ctx.lineTo(ax1, ay1);
ctx.stroke();

// Draw arrow head
ctx.beginPath();
ctx.moveTo(ax1, ay1);
ctx.lineTo(ax1 - arrowHeadSize * 0.5, ay1 - arrowHeadSize);
ctx.moveTo(ax1, ay1);
ctx.lineTo(ax1 + arrowHeadSize * 0.5, ay1 - arrowHeadSize);
ctx.stroke();

const arcRadius = 0.08 * w;

ctx.strokeStyle = 'white';
ctx.lineWidth = Math.max(2, canvas.width * 0.004);

ctx.beginPath();

ctx.arc(
  xC, 
  yC,
  arcRadius,
  Math.PI,           // leftwards horizontal
  Math.PI + theta,   // incline direction
  false
);

ctx.stroke();

const textRadius = arcRadius * 1.5;
const textAngle = Math.PI + theta / 2;

const theta_x = xC + textRadius * Math.cos(textAngle);
const theta_y = yC + textRadius * Math.sin(textAngle);

ctx.fillStyle = 'white';
ctx.font = `${Math.max(20, 0.035 * w)}px serif`;
ctx.textAlign = 'center';
ctx.textBaseline = 'middle';

// Draw theta
ctx.fillText('θ', theta_x, theta_y);

const tx = Math.cos(theta);
const ty = Math.sin(theta);

// Air resistance acts UP the incline
const dragDir = -1;

// Arrow length
const dragLength = 0.18 * w;

// Offset slightly off the plane so it's visible
const dragOffset = box_size * 0.9;

const faceOffset = box_size / 2;

// Start arrow at the front face, slightly off the surface
const drag_x0 =
  box_x_off + faceOffset * tx + dragOffset * nx;
const drag_y0 =
  box_y_off + faceOffset * ty + dragOffset * ny;

const drag_x1 = drag_x0 + dragDir * tx * dragLength;
const drag_y1 = drag_y0 + dragDir * ty * dragLength;

// Draw arrow shaft
ctx.strokeStyle = '#3b82f6'; // clean physics blue
ctx.lineWidth = Math.max(2, canvas.width * 0.004);

ctx.beginPath();
ctx.moveTo(drag_x0, drag_y0);
ctx.lineTo(drag_x1, drag_y1);
ctx.stroke();

// ---- Arrow head ----
const headSize = 0.04 * w;
const headAngle = Math.PI / 7;

ctx.beginPath();
ctx.moveTo(drag_x1, drag_y1);
ctx.lineTo(
  drag_x1 + headSize * Math.cos(Math.atan2(drag_y0 - drag_y1, drag_x0 - drag_x1) + headAngle),
  drag_y1 + headSize * Math.sin(Math.atan2(drag_y0 - drag_y1, drag_x0 - drag_x1) + headAngle)
);
ctx.moveTo(drag_x1, drag_y1);
ctx.lineTo(
  drag_x1 + headSize * Math.cos(Math.atan2(drag_y0 - drag_y1, drag_x0 - drag_x1) - headAngle),
  drag_y1 + headSize * Math.sin(Math.atan2(drag_y0 - drag_y1, drag_x0 - drag_x1) - headAngle)
);
ctx.stroke();
}
                 
                   function drawPend(mainCont, theta = Math.PI / 6, mode = 'full') {               
    if (!mainCont) return;

    mainCont.innerHTML = '';
  
    const canvas = document.createElement('canvas');
    mainCont.appendChild(canvas);
  
    const rect = mainCont.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = 0.6 * rect.width;

    const ctx = canvas.getContext('2d');

    const w = canvas.width;
    const h = canvas.height;

    const cx = 0.5 * w;
    const cy = 0.18 * h;
    const L = 0.45 * h;
 
    const verticalOffset = 0;
  
    const arcRadiusOffset = 20;
    const thetaLabelOffsetX = 10;
    const thetaLabelOffsetY = 0;

    const x = cx + L * Math.sin(theta);
    const y = cy + L * Math.cos(theta);

    // =============================
    // FULL MODE ONLY (vertical + arc + theta)
    // =============================
    if (mode === 'full') {

        ctx.setLineDash([6, 6]);
        ctx.strokeStyle = 'white';
        ctx.lineWidth = Math.max(2, 0.004 * w);
        ctx.beginPath();
        ctx.moveTo(cx + verticalOffset, cy);
        ctx.lineTo(cx + verticalOffset, cy + L);
        ctx.stroke();
        ctx.setLineDash([]); // reset
    }

    // =============================
    // Rod (unchanged)
    // =============================
    ctx.strokeStyle = 'white';
    ctx.lineWidth = Math.max(4, 0.008 * w);
    ctx.lineCap = 'round';

    ctx.beginPath();
    ctx.moveTo(cx, cy);
    ctx.lineTo(x, y);
    ctx.stroke();

    // =============================
    // Pivot (unchanged)
    // =============================
    ctx.fillStyle = 'white';
    ctx.beginPath();
    ctx.arc(cx, cy, Math.max(6, 0.015 * w), 0, Math.PI * 2);
    ctx.fill();
    if (mode === 'simple') {

    const forceLen = 0.18 * h;
    const headSize = 0.04 * h;

    ctx.lineWidth = Math.max(2, 0.004 * w);

    // Store arrow geometry for hover detection
    pendArrowData = {
        rx: {
            x0: cx,
            y0: cy,
            x1: cx + forceLen,
            y1: cy
        },
        ry: {
            x0: cx,
            y0: cy,
            x1: cx,
            y1: cy - forceLen
        },
        radius: 10
    };

    pendArrowCanvas = canvas;

    // ---- RED (Ry upward) ----
    ctx.strokeStyle = pendHover === 'ry' ? '#ff6666' : 'red';
    ctx.fillStyle = ctx.strokeStyle;

    drawArrow(ctx, cx, cy, cx, cy - forceLen, headSize);

    // ---- BLUE (Rx right) ----
    ctx.strokeStyle = pendHover === 'rx' ? '#60a5fa' : '#3b82f6';
    ctx.fillStyle = ctx.strokeStyle;

    drawArrow(ctx, cx, cy, cx + forceLen, cy, headSize);
                 
    const midX = cx + (L / 2) * Math.sin(theta);
const midY = cy + (L / 2) * Math.cos(theta);

const weightLen = 0.2 * h;
const weightHead = 0.04 * h;

// Store mg arrow for hover detection
pendArrowData.mg = {
    x0: midX,
    y0: midY,
    x1: midX,
    y1: midY + weightLen
};

ctx.strokeStyle = pendHover === 'mg' ? '#86efac' : '#22c55e';
ctx.fillStyle = ctx.strokeStyle;

drawArrow(
    ctx,
    midX,
    midY,
    midX,
    midY + weightLen,
    weightHead
);
}
    const r = 0.12 * h;
  
    ctx.strokeStyle = 'white';
    ctx.lineWidth = Math.max(2, 0.004 * w);

    if (mode === 'full') {

        ctx.beginPath();
        ctx.arc(
            cx, 
            cy, 
            r, 
            Math.PI / 2, 
            Math.PI + theta, 
            theta < 0
        );
        ctx.stroke();
     
        const midAngle = Math.PI / 2 + theta / 2;

        let tx = cx + r * Math.cos(midAngle);
        let ty = cy + r * Math.sin(midAngle);

        const thetaOffsetX = 0.02 * w;
        const thetaOffsetY = 0.0 * w;

        tx += thetaOffsetX;
        ty += thetaOffsetY;

        ctx.font = `${Math.max(18, 0.035 * w)}px serif`;
        ctx.fillText('θ', tx, ty);
    }
}

  let isDraggingOpp = false;
  let dragCanvas = null;

  function drawTrianOverlay(s) {
    const box = document.querySelector('.sim-box');
    if (!box) return;
    
    let canvas = box.querySelector('canvas');
    
    if (!canvas) {
      canvas = document.createElement('canvas');
      box.appendChild(canvas);
    }
    
    simCanvas = canvas;
    
    const rect = box.getBoundingClientRect();
    canvas.width = rect.width;
    canvas.height = rect.height;
    
    const ctx = canvas.getContext('2d');
    ctx.strokeStyle = 'black';
    ctx.lineWidth = Math.max(2, canvas.width * 0.004);
    ctx.lineJoin = 'round';
    
    const w = canvas.width;
    const h = canvas.height;
    
    const cx = 0.5 * w;

    const base_len = 0.6 * w;
    const height_len = oppHeightFactor * h;
    const theta = Math.atan(height_len / base_len);
    TRIA_ANGLE = theta;

    const bottom_y = 0.75 * h;
    const top_y = bottom_y - height_len;
    const half_base = base_len / 2;

    
    ctx.beginPath();
    ctx.moveTo(cx - half_base, bottom_y);
    ctx.lineTo(cx - half_base, top_y);
    ctx.lineTo(cx + half_base, bottom_y);
    ctx.closePath();
    ctx.stroke();
    
    const xB = cx - half_base;
    const yB = top_y;
    const xC = cx + half_base;
    const yC = bottom_y;
    
    const box_x = xB + s * (xC - xB);
    const box_y = yB + s * (yC - yB);
    const box_size = 0.08 * w;
    
    const nx = Math.sin(theta);
    const ny = -Math.cos(theta);
    
    const box_x_off = box_x + (box_size / 2) * nx;
    const box_y_off = box_y + (box_size / 2) * ny;
    
    ctx.save();
    ctx.translate(box_x_off, box_y_off);
    ctx.rotate(theta);
    ctx.fillStyle = 'black';
    ctx.fillRect(-box_size / 2, -box_size / 2, box_size, box_size);
    ctx.restore();
  }
  
  let simState = 'idle';
  let lastTime = null;
  
  let s = 0.1;
  let v = 0;
  
  const g = 4.0;
  const b = 2;
  const m = 1.8;
  
  function resetSim() {
    simState = 'idle';
    lastTime = null;
    
    s = 0.1;
    v = 0;
    
    const simVTxt = document.querySelector('.sim-v-txt');
    const simATxt = document.querySelector('.sim-a-txt');
    const simStBtn = document.querySelector('.sim-st-btn');
    
    if (simVTxt) simVTxt.textContent = 'v = 0.00';
    if (simATxt) simATxt.textContent = 'a = 0.00';
    if (simStBtn) simStBtn.textContent = 'Start';
    
    drawTrianOverlay(s);
  }
  
  function startSim() {
    ACTIVE_VIEW = 'sim';
    drawTrianOverlay(s);
    const simStBtn = document.querySelector('.sim-st-btn');
    if (!simStBtn) return;
    
    if (simState === 'idle') {
      simState = 'running';
      simStBtn.textContent = 'Stop';
      lastTime = null;
      requestAnimationFrame(animateSim);
      return;
    }
    
    if (simState === 'running') {
      resetSim();
      return;
    }
    
    if (simState === 'finished') {
      resetSim();
      return;
    }
  }
  
  function animateSim(timestamp) {
  if (!simState) return;

  if (!lastTime) lastTime = timestamp;
  const dt = (timestamp - lastTime) / 1000;
  lastTime = timestamp;

  const a = g * Math.sin(TRIA_ANGLE) - (b / m) * v;
  v += a * dt;
  s += v * dt;

  if (s >= 1) {
    s = 1;
    simState = 'finished';
  } else if (s <= 0) {
    s = 0;
  }
  
  const simVTxt = document.querySelector('.sim-v-txt');
  const simATxt = document.querySelector('.sim-a-txt');
  if (simVTxt) {
    simVTxt.textContent = `v = ${v.toFixed(2)}`;
  }
  
  if (simATxt) {
    simATxt.textContent = `a = ${a.toFixed(2)}`;
  }

  drawTrianOverlay(s);

  requestAnimationFrame(animateSim);
}
  
function drawBlogPreviews() {
  document.querySelectorAll('.post-card').forEach(card => {
    const postId = card.dataset.post;
    const cont = card.querySelector('.main-cont');
    if (!cont) return;

    if (postId === 'inclined_drag') {
      drawTria(cont);
    }

    if (postId === 'comp_pend') {
      drawPend(cont, Math.PI / 6, 'full');
    }
  });
}
                 
window.addEventListener('load', drawBlogPreviews);
window.addEventListener('resize', () => {

  if (ACTIVE_VIEW === 'posts') {
    drawBlogPreviews();
    return;
  }

  if (ACTIVE_VIEW === 'sim') {

    const canvases = document.querySelectorAll('.deri-vis');

  if (canvases.length > 0) {
    drawForceArrow(canvases[0], {
      color: 'red',
      angle: Math.PI / 2,
      length: 0.75
    });
  }

  if (canvases.length > 1) {
    drawForceArrow(canvases[1], {
      color: '#22c55e',
      angle: Math.PI / 2 - Math.atan(oppHeightFactor),
      length: 0.7
    });
  }

  if (canvases.length > 2) {
    drawForceArrow(canvases[2], {
      color: '#f97316',
      angle: Math.atan(oppHeightFactor),
      length: 0.7
    });
  }

  }
});
  
  document.addEventListener('mousedown', (e) => {
    if (!simCanvas) return;
    
    const rect = simCanvas.getBoundingClientRect();
    const scaleX = simCanvas.width / rect.width;
const scaleY = simCanvas.height / rect.height;

const mx = (e.clientX - rect.left) * scaleX;
const my = (e.clientY - rect.top) * scaleY;
    
    const w = simCanvas.width;
    const h = simCanvas.height;
    const cx = 0.5 * w;
  const base_len = 0.6 * w;
  const height_len = oppHeightFactor * h;

  const bottom_y = 0.75 * h;
  const top_y = bottom_y - height_len;
  const half_base = base_len / 2;

  const xB = cx - half_base;
  const yB = top_y;

  const hitRadius = 20; // px
  const dx = mx - xB;
  const dy = my - yB;

  if (dx * dx + dy * dy < hitRadius * hitRadius) {
    isDraggingOpp = true;
    dragCanvas = simCanvas;
  }
  console.log('hit', dx * dx + dy * dy);
  });
  
  document.addEventListener('mousemove', (e) => {
    if (!isDraggingOpp || !dragCanvas) return;
    
    const rect = dragCanvas.getBoundingClientRect();
    const my = e.clientY - rect.top;

  const h = dragCanvas.height;
  const bottom_y = 0.75 * h;

  // Convert mouse Y → height factor
  let newHeight = bottom_y - my;

  // Clamp (important)
  const minH = 0.1 * h;
  const maxH = 0.6 * h;
  newHeight = Math.max(minH, Math.min(maxH, newHeight));

  oppHeightFactor = newHeight / h;
  TRIA_ANGLE = Math.atan((oppHeightFactor * h) / (0.6 * dragCanvas.width));

  drawTrianOverlay(s);
  });
  
  document.addEventListener('mouseup', () => {
    isDraggingOpp = false;
    dragCanvas = null;
});

  document.addEventListener('mousemove', (e) => {
  if (!redArrow || !redArrowCanvas) return;

  const rect = redArrowCanvas.getBoundingClientRect();

  const mx = e.clientX - rect.left;
  const my = e.clientY - rect.top;

  const dx = redArrow.x1 - redArrow.x0;
  const dy = redArrow.y1 - redArrow.y0;

  const t = Math.max(
    0,
    Math.min(
      1,
      ((mx - redArrow.x0) * dx + (my - redArrow.y0) * dy) /
      (dx * dx + dy * dy)
    )
  );

  const px = redArrow.x0 + t * dx;
  const py = redArrow.y0 + t * dy;

  const dist = Math.hypot(mx - px, my - py);

  const cTooltip = document.querySelector('.c-tooltip');
  if (!cTooltip) return;
  
  console.log('tooltip', cTooltip);

  if (dist < redArrow.radius) {
    if (!isHoveringRedArrow) {
      isHoveringRedArrow = true;
      drawTria(mainCont);
    }

    cTooltip.classList.add('show')
    cTooltip.style.left = e.clientX + 12 + 'px';
    cTooltip.style.top = e.clientY + 12 + 'px';
  } else {
    if (isHoveringRedArrow) {
      isHoveringRedArrow = false;
      drawTria(mainCont);
    }

    cTooltip.classList.remove('show');
  }
});
                 
                 document.addEventListener('mousemove', (e) => {

    if (!pendArrowData || !pendArrowCanvas) return;

    const rect = pendArrowCanvas.getBoundingClientRect();

    const mx = e.clientX - rect.left;
    const my = e.clientY - rect.top;

    const hitTest = (arrow) => {
        const dx = arrow.x1 - arrow.x0;
        const dy = arrow.y1 - arrow.y0;

        const t = Math.max(
            0,
            Math.min(
                1,
                ((mx - arrow.x0) * dx + (my - arrow.y0) * dy) /
                (dx * dx + dy * dy)
            )
        );

        const px = arrow.x0 + t * dx;
        const py = arrow.y0 + t * dy;

        return Math.hypot(mx - px, my - py);
    };

    let hovered = null;

    if (hitTest(pendArrowData.rx) < pendArrowData.radius) {
        hovered = 'rx';
    }

    if (hitTest(pendArrowData.ry) < pendArrowData.radius) {
        hovered = 'ry';
    }
    
    if (pendArrowData.mg && hitTest(pendArrowData.mg) < pendArrowData.radius) {
    hovered = 'mg';
}

    const tooltip = document.querySelector('.c-tooltip');
    if (!tooltip) return;

    if (hovered) {

        pendHover = hovered;

       if (hovered === 'rx') tooltip.textContent = 'Rx';
if (hovered === 'ry') tooltip.textContent = 'Ry';
if (hovered === 'mg') tooltip.textContent = 'mg';
        tooltip.classList.add('show');
        tooltip.style.left = e.clientX + 12 + 'px';
        tooltip.style.top = e.clientY + 12 + 'px';

        drawPend(pendArrowCanvas.parentElement, MAIN_T_ANGLE, 'simple');

    } else {

        if (pendHover !== null) {
            pendHover = null;
            drawPend(pendArrowCanvas.parentElement, MAIN_T_ANGLE, 'simple');
        }

        tooltip.classList.remove('show');
    }
});

// =====================
// Arrow helper
// =====================
function drawArrow(ctx, x0, y0, x1, y1, headSize) {
  const angle = Math.atan2(y1 - y0, x1 - x0);

  ctx.beginPath();
  ctx.moveTo(x0, y0);
  ctx.lineTo(x1, y1);
  ctx.stroke();

  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(
    x1 - headSize * Math.cos(angle - Math.PI / 7),
    y1 - headSize * Math.sin(angle - Math.PI / 7)
  );
  ctx.lineTo(
    x1 - headSize * Math.cos(angle + Math.PI / 7),
    y1 - headSize * Math.sin(angle + Math.PI / 7)
  );
  ctx.closePath();
  ctx.fill();
}


// =====================
// Derivation block draw
// =====================
function drawDerivationBlock() {
  const deriCanv = document.querySelector('.deri-canv');
  if (!deriCanv) return;

  deriCanv.innerHTML = '';

  const canvas = document.createElement('canvas');
  deriCanv.appendChild(canvas);

  const rect = deriCanv.getBoundingClientRect();
  canvas.width = rect.width;
  canvas.height = Math.max(420, rect.width * 0.95);

  const ctx = canvas.getContext('2d');

  const w = canvas.width;
  const h = canvas.height;

  const theta = Math.atan(oppHeightFactor);

  // ---- Block ----
  const blockSize = 0.18 * w;
  const cx = 0.5 * w;
  const cy = 0.35 * h;

  ctx.fillStyle = 'white';
  ctx.save();
  ctx.translate(cx, cy);
  ctx.rotate(theta);
  ctx.fillRect(
    -blockSize / 2,
    -blockSize / 2,
    blockSize,
    blockSize
  );
  ctx.restore();

  // ---- Arrow sizing ----
  const arrowLen = 0.6 * h;
  const headSize = 0.12 * arrowLen;
  ctx.lineWidth = Math.max(3, 0.012 * w);

  // =====================
  // WEIGHT — RED
  // =====================
  ctx.strokeStyle = 'red';
  ctx.fillStyle = 'red';
  drawArrow(ctx, cx, cy, cx, cy + arrowLen, headSize);

  // =====================
  // NORMAL — GREEN
  // =====================
  const nx = Math.sin(theta);
  const ny = -Math.cos(theta);

  const nLen = arrowLen * Math.cos(theta);
  const nx1 = cx - nx * nLen;
  const ny1 = cy - ny * nLen;

  ctx.strokeStyle = '#22c55e';
  ctx.fillStyle = '#22c55e';
  drawArrow(ctx, cx, cy, nx1, ny1, headSize);

  // =====================
  // TANGENTIAL — ORANGE
  // =====================
  const tx = Math.cos(theta);
  const ty = Math.sin(theta);

  const tLen = arrowLen * Math.sin(theta);
  const tx1 = nx1 + tx * tLen;
  const ty1 = ny1 + ty * tLen;

  ctx.strokeStyle = '#f97316';
  ctx.fillStyle = '#f97316';
  drawArrow(ctx, nx1, ny1, tx1, ty1, headSize);

  // =====================
  // BLUE FORCE (unchanged)
  // =====================
  ctx.strokeStyle = '#2563eb';
  ctx.fillStyle = '#2563eb';

  const ux = Math.cos(theta);
  const uy = Math.sin(theta);
  const fx = Math.sin(theta);
  const fy = -Math.cos(theta);

  const faceOutOffset  = -0.4;
  const faceDownOffset = 2.9;
  const faceArrowLen   = 2;

  const faceCX = cx + fx * (blockSize / 2);
  const faceCY = cy + fy * (blockSize / 2);

  const startX =
    faceCX + fx * blockSize * faceOutOffset +
    ux * blockSize * faceDownOffset;

  const startY =
    faceCY + fy * blockSize * faceOutOffset +
    uy * blockSize * faceDownOffset;

  const endX = startX - ux * blockSize * faceArrowLen;
  const endY = startY - uy * blockSize * faceArrowLen;

  drawArrow(ctx, startX, startY, endX, endY, headSize * 0.6);

  // =====================
  // θ LABEL — CORRECTLY BETWEEN FORCES
  // =====================

  // Weight direction (down)
  const wdx = 0;
  const wdy = 1;

  // Normal direction (down-normal)
  const ndx = -nx;
  const ndy = -ny;

  // Angle bisector (normalize sum)
  let bx = wdx + ndx;
  let by = wdy + ndy;
  const mag = Math.hypot(bx, by);
  bx /= mag;
  by /= mag;

  // Place just below block
  const thetaDist = blockSize * 0.9;
  const thetaX = cx + bx * thetaDist;
  const thetaY = cy + by * thetaDist;

  ctx.fillStyle = 'white';
  ctx.font = `${Math.max(22, 0.045 * w)}px serif`;
  ctx.textAlign = 'center';
  ctx.textBaseline = 'middle';
  ctx.fillText('θ', thetaX, thetaY);
}

function drawForceArrow(canvas, options) {
  const ctx = canvas.getContext('2d');
  const w = canvas.width;
  const h = canvas.height;

  ctx.clearRect(0, 0, w, h);

  const {
    color = 'red',
    angle = Math.PI / 2,   // radians (π/2 = straight down)
    length = 0.7,
    thickness = 4
  } = options;

  const cx = w / 2;
  const cy = h / 2;

  const L = length * Math.min(w, h) * 0.45;

  const dx = Math.cos(angle);
  const dy = Math.sin(angle);

  const x1 = cx + dx * L;
  const y1 = cy + dy * L;

  ctx.strokeStyle = color;
  ctx.fillStyle = color;
  ctx.lineWidth = thickness;

  // Shaft
  ctx.beginPath();
  ctx.moveTo(cx, cy);
  ctx.lineTo(x1, y1);
  ctx.stroke();

  // Arrow head
  const head = Math.min(w, h) * 0.11;
  const a = Math.atan2(y1 - cy, x1 - cx);

  ctx.beginPath();
  ctx.moveTo(x1, y1);
  ctx.lineTo(
    x1 - head * Math.cos(a - Math.PI / 6),
    y1 - head * Math.sin(a - Math.PI / 6)
  );
  ctx.lineTo(
    x1 - head * Math.cos(a + Math.PI / 6),
    y1 - head * Math.sin(a + Math.PI / 6)
  );
  ctx.closePath();
  ctx.fill();
}
</script>
""", shared=True)

ui.add_head_html("""
<script src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
""", shared=True)

def posts_back():
    show_posts()
    ui.timer(0, lambda: ui.run_javascript("""
        ACTIVE_VIEW = 'posts';
        drawBlogPreviews();

        if (window.derivationTimer) {
          clearTimeout(window.derivationTimer);
          window.derivationTimer = null;
        }

        const overlay = document.querySelector('.dela-overl');
        if (overlay) {
          overlay.classList.remove('active');
        }
    """), once=True)


def dial_open():
    sim_overlay.classes(add='active')
    ui.timer(0, lambda: ui.run_javascript("""
        simState = 'idle';
        lastTime = null;
        v = 0;
        s = 0.1;

        drawTrianOverlay(s);

        const simVTxt = document.querySelector('.sim-v-txt');
        const simATxt = document.querySelector('.sim-a-txt');
        const simStBtn = document.querySelector('.sim-st-btn');

        if (simVTxt) simVTxt.textContent = 'v = 0.00';
        if (simATxt) simATxt.textContent = 'a = 0.00';
        if (simStBtn) simStBtn.textContent = 'Start';
    """), once=True)


def start_sim():
    ui.run_javascript('startSim();')


def latx_prt(tex: str):
    with ui.element('div').classes('math-block'):
        ui.label(f'$$ {tex} $$')


def deri_row(eq_tex: str):
    with ui.element('div').classes('deri-row'):
        canv = ui.element('canvas').classes('deri-vis')
        canv.props('width=300 height=300')
        with ui.element('div').classes('deri-eq'):
            ui.label(f'$$ {eq_tex} $$')

def eq_row(eq_tex: str):
    with ui.element('div').classes('pend-eq-row'):
        ui.label(f'$$ {eq_tex} $$')

def text_row(text: str):
    with ui.element('div').classes('deri-t-row'):
        ui.label(text) 

def on_post_click(post_id: str):
    post_cont.clear()

    if post_id == "inclined_drag":
        with post_cont:
            with ui.element('div').classes('sim-view'):
                with ui.element('div').classes('sim-inner'):
                    ui.element('div').classes('main-cont')

                    with ui.element('div').classes('sim-btn-wrap'):
                        ui.button('Simulate', on_click=dial_open).classes('sim-btn')

                    with ui.element('div').classes('exp-sect'):
                        ui.label('The Full Derivation').classes('exp-title')

                        with ui.element('div').classes('exp-cont'):
                            ui.element('div').classes('deri-canv')

                            deri_row(r'W = mg')
                            deri_row(r'mg\cos\theta')
                            deri_row(r'mg\sin\theta')
                            deri_row(r'ma_t = mg\sin\theta - bv_t')
                            deri_row(r'a_t = g\sin\theta - \frac{b}{m}v_t')
                            deri_row(r'\frac{dv_t}{dt} = g\sin\theta - \frac{b}{m}v_t')
                            deri_row(r'dv_t = \left(g\sin\theta - \frac{b}{m}v_t\right) dt')
                            deri_row(r'\frac{dv_t}{g\sin\theta - \frac{b}{m}v_t} = dt')
                            deri_row(
                            r'\int_{0}^{v_t}'
                            r'\frac{dv}{g\sin\theta - \frac{b}{m}v}'
                            r'='
                            r'\int_{0}^{t} dt'
                        )
                            deri_row(
                            r'\left['
                            r'-\frac{m}{b}'
                            r'\ln\!\left(g\sin\theta - \frac{b}{m}v\right)'
                            r'\right]_{0}^{v_t}'
                            r'='
                            r'\left[ t \right]_{0}^{t}'
                        )
                            deri_row(
                            r'-\frac{m}{b}'
                            r'\ln\!\left(g\sin\theta - \frac{b}{m}v_t\right)'
                            r'+'
                            r'\frac{m}{b}'
                            r'\ln\!\left(g\sin\theta\right)'
                            r'='
                            r't'
                        )
                            deri_row(
                            r'\frac{m}{b}'
                            r'\left['
                            r'\ln\!\left(g\sin\theta\right)'
                            r'-'
                            r'\ln\!\left(g\sin\theta - \frac{b}{m}v_t\right)'
                            r'\right]'
                            r'='
                            r't'
                        )
                            deri_row(
                            r'\frac{m}{b}'
                            r'\ln\!\left('
                            r'\frac{g\sin\theta}'
                            r'{g\sin\theta - \frac{b}{m}v_t}'
                            r'\right)'
                            r'='
                            r't'
                        )
                            deri_row(
                            r'\ln\!\left('
                            r'\frac{g\sin\theta}'
                            r'{g\sin\theta - \frac{b}{m}v_t}'
                            r'\right)'
                            r'='
                            r'\frac{b}{m}t'
                        )
                            deri_row(
                            r'\frac{g\sin\theta}'
                            r'{g\sin\theta - \frac{b}{m}v_t}'
                            r'='
                            r'e^{\frac{b}{m}t}'
                        )
                            deri_row(
                            r'g\sin\theta'
                            r'='
                            r'e^{\frac{b}{m}t}'
                            r'\left('
                            r'g\sin\theta - \frac{b}{m}v_t'
                            r'\right)'
                        )
                            deri_row(
                            r'g\sin\theta'
                            r'='
                            r'g\sin\theta\, e^{\frac{b}{m}t}'
                            r'-'
                            r'\frac{b}{m}v_t\, e^{\frac{b}{m}t}'
                        )
                            deri_row(
                            r'\frac{b}{m}v_t\, e^{\frac{b}{m}t}'
                            r'='
                            r'g\sin\theta\, e^{\frac{b}{m}t}'
                            r'-'
                            r'g\sin\theta'
                        )
                            deri_row(
                            r'\frac{b}{m}v_t\, e^{\frac{b}{m}t}'
                            r'='
                            r'g\sin\theta'
                            r'\left('
                            r'e^{\frac{b}{m}t}'
                            r'-'
                            r'1'
                            r'\right)'
                        )
                            deri_row(
                            r'\frac{b}{m}v_t'
                            r'='
                            r'g\sin\theta'
                            r'\left('
                            r'1'
                            r'-'
                            r'e^{-\frac{b}{m}t}'
                            r'\right)'
                        )

                            deri_row(
                            r'v_t'
                            r'='
                            r'\frac{mg\sin\theta}{b}'
                            r'\left('
                            r'1 - e^{-\frac{b}{m}t}'
                            r'\right)'
                        )
                            deri_row(
                            r'\dot v_t(t)'
                            r'='
                            r'\frac{mg\sin\theta}{b}'
                            r'\left('
                            r'\frac{b}{m}'
                            r'e^{-\frac{b}{m}t}'
                            r'\right)'
                            )
                            deri_row(
                            r'a_t(t)'
                            r'='
                            r'g\sin\theta\, e^{-\frac{b}{m}t}'
                        )
                ui.run_javascript("""
                    ACTIVE_VIEW = 'sim';
                    CURR_SIM = 'inclined';
                    const cont = document.querySelector('.sim-view .main-cont');
                           
                    drawTria(cont);
                    drawDerivationBlock();
                          """)
    elif (post_id == "comp_pend"):
        with post_cont:
            with ui.element('div').classes('sim-view'):
              with ui.element('div').classes('sim-inner'):
                  ui.label('Rigid pendulum').classes('post-title')
                  full_cont = ui.element('div').classes('main-cont full-pend')

                  with ui.element('div').classes('sim-btn-wrap'):
                      ui.button('Simulate', on_click=dial_open).classes('sim-btn')
                  simple_cont = ui.element('div').classes('main-cont simple-pend')
                  with ui.element('div').classes('exp-sect'):
                      ui.label('Force balance (centre of mass)').classes('exp-title')

                      with ui.element('div').classes('exp-cont'):
                          text_row("Get the centre of mass positions")
                          eq_row(r'x_{cm} = \frac{L}{2}\sin\theta')
                          eq_row(r'y_{cm} = -\frac{L}{2}\cos\theta')
                          text_row("Differentiate with respect to time for velocities")
                          eq_row(r'\dot{x}_{cm} = \frac{L}{2}\dot{\theta}\cos\theta')
                          eq_row(r'\dot{y}_{cm} = \frac{L}{2}\dot{\theta}\sin\theta')
                          text_row("Differentiate again for accelerations")
                          eq_row(
    r'\ddot{x}_{cm} = '
    r'\frac{L}{2}\ddot{\theta}\cos\theta '
    r'- \frac{L}{2}\dot{\theta}^2\sin\theta'
)

                          eq_row(
    r'\ddot{y}_{cm} = '
    r'\frac{L}{2}\ddot{\theta}\sin\theta '
    r'+ \frac{L}{2}\dot{\theta}^2\cos\theta'
)
                          text_row("We can get the moment of inertia about the centre of mass for a rigid rod of length L and uniform mass m")
                          eq_row(
                              r'I_{cm} = \frac{1}{12}mL^2'
                          )
                          text_row("Use the parallel axis theorem for the moment of inertia about the pivot O")
                          eq_row(
                              r'I_O = I_{cm} + md^2'
                          )
                          eq_row(
                                  r'I_O = \frac{1}{12}mL^2 + m\left(\frac{L}{2}\right)^2'

                          )
                          
                          eq_row(
    r'I_O = \frac{1}{3}mL^2'
)
                          text_row("The sum of torques about a point equals the moment of inertia about that point multiplied by the angular acceleration about it")
                          eq_row(
                              r'\sum \tau_O = I_O \ddot{\theta}'
                          )
                          text_row("If we resolve anti clockwise we can see only gravity produces a torque about O. It is negative as gravity pulls it clockwise as we can see in the force diagram")
                          eq_row(
    r'\tau_O = -mg\frac{L}{2}\sin\theta'
)
                          eq_row(
                              r'-mg\frac{L}{2}\sin\theta = I_O \ddot{\theta}'
                          )
                          eq_row(
                              r'-mg\frac{L}{2}\sin\theta = \frac{1}{3}mL^2 \ddot{\theta}'
                          )
                          eq_row(
                              r'\ddot{\theta} + \frac{3g}{2L}\sin\theta = 0'
                          )
                          text_row("Then using the chain rule")
                          eq_row(
                              r'\ddot{\theta} = \frac{d\dot{\theta}}{dt}'
                          )
                          eq_row(
                              r'\ddot{\theta} = \frac{d\dot{\theta}}{d\theta}\frac{d\theta}{dt}'
                          )
                          eq_row(
                              r'\ddot{\theta} = \dot{\theta}\frac{d\dot{\theta}}{d\theta}'
                          )
                          text_row("Substitute into the equation of motion")
                          eq_row(
                              r'\dot{\theta}\frac{d\dot{\theta}}{d\theta} + \frac{3g}{2L}\sin\theta = 0'
                          )
                          text_row("Rearrange and separate variables")
                          eq_row(
                              r'\dot{\theta}\frac{d\dot{\theta}}{d\theta} = -\frac{3g}{2L}\sin\theta'
                          )
                          eq_row(
                              r'\dot{\theta}\, d\dot{\theta} = -\frac{3g}{2L}\sin\theta\, d\theta'
                          )
                          text_row("Then we integrate both sides")
                          eq_row(
                            r'\int \dot{\theta}\, d\dot{\theta} = -\frac{3g}{2L} \int \sin\theta\, d\theta'
                          )
                          eq_row(
                              r'\frac{1}{2}\dot{\theta}^2 = \frac{3g}{2L}\cos\theta + C'
                          )
                          text_row("Assume the pendulum is released from rest at θ₀")
                          eq_row(r'\theta(0) = \theta_0')
                          eq_row(r'\dot{\theta}(0) = 0')
                          text_row("Apply these initial conditions")
                          eq_row(
                              r'0 = \frac{3g}{2L}\cos\theta_0 + C'
                          )
                          eq_row(
                              r'C = -\frac{3g}{2L}\cos\theta_0'
                          )
                          eq_row(
                              r'\frac{1}{2}\dot{\theta}^2 = \frac{3g}{2L}(\cos\theta - \cos\theta_0)'
                          )
                          eq_row(
                              r'\dot{\theta}^2 = \frac{3g}{L}(\cos\theta - \cos\theta_0)'
                          )
                          text_row("Take the square root of it")
                          eq_row(
                              r'\dot{\theta} = \pm \sqrt{\frac{3g}{L}(\cos\theta - \cos\theta_0)}'
                          )
                          eq_row(
    r'\dot{\theta} = \frac{d\theta}{dt}'
)
                          eq_row(
    r'\frac{d\theta}{dt} = '
    r'\sqrt{\frac{3g}{L}(\cos\theta - \cos\theta_0)}'
)
                          text_row("Separate the variables")
                        
                          eq_row(
                              r'\frac{d\theta}{\sqrt{\cos\theta - \cos\theta_0}}'
    r'= \sqrt{\frac{3g}{L}}\, dt'
                          )
                          text_row("Integrate both sides")
                          eq_row(
                                r'\int \frac{d\theta}{\sqrt{\cos\theta - \cos\theta_0}}'
                                r'= \sqrt{\frac{3g}{L}} \int dt'
                          )
                        
                          eq_row(
                              r'\int_{\theta_0}^{\theta}'
                              r'\frac{d\phi}{\sqrt{\cos\phi - \cos\theta_0}}'
                              r'= \sqrt{\frac{3g}{L}}\, t'
                          )
                
                          eq_row(
                            r't = \sqrt{\frac{L}{3g}}'
                            r'\int_{\theta_0}^{\theta}'
                            r'\frac{d\phi}{\sqrt{\cos\phi - \cos\theta_0}}'
                          )
        ui.run_javascript("""
          ACTIVE_VIEW = 'sim';
          CURR_SIM = 'compend';
          
          const fullCont = document.querySelector('.full-pend');
          const simpleCont = document.querySelector('.simple-pend');
                          
          if (fullCont) {
                            drawPend(fullCont, Math.PI / 6, 'full');
                          }
              if (simpleCont) {
              drawPend(simpleCont, Math.PI / 6, 'simple');
                          }
""")

    ui.run_javascript("""
        const canvases = document.querySelectorAll('.deri-vis');

        // --- Weight (red, straight down)
        if (canvases.length > 0) {
          drawForceArrow(canvases[0], {
            color: 'red',
            angle: Math.PI / 2,
            length: 0.75
          });
        }

        // --- Normal component (green)
        if (canvases.length > 1) {
          drawForceArrow(canvases[1], {
            color: '#22c55e',
            angle: Math.PI / 2 - Math.atan(oppHeightFactor),
            length: 0.7
          });
        }

        // --- Tangential component (orange, along incline)
        if (canvases.length > 2) {
          drawForceArrow(canvases[2], {
            color: '#f97316',
            angle: Math.atan(oppHeightFactor),
            length: 0.7
          });
        }

        // --- MathJax re-typeset
        setTimeout(() => {
          if (window.MathJax) {
            MathJax.typesetPromise();
          }
        }, 0);

        // --- Delayed survey overlay (unchanged)
        if (!window.hasShownDerivationOverlay) {
          window.hasShownDerivationOverlay = true;

          if (window.derivationTimer) {
            clearTimeout(window.derivationTimer);
          }

          window.derivationTimer = setTimeout(() => {
            const overlay = document.querySelector('.dela-overl');
            if (overlay) overlay.classList.add('active');
          }, 5000);
        }
                      
    """)

def show_posts():
    post_cont.clear()
    with post_cont:
        for post in POSTS:
            with ui.element('div')\
                .classes('post-card')\
                .props(f'data-post="{post["id"]}"')\
                .on('click', post["on_click"]):

                ui.label(post["title"]).classes('post-title')
                ui.element('div').classes('main-cont')
def go_next():
        global curr_indx
        curr_indx += 1

        first_page.set_visibility(False)
        sec_page.set_visibility(False)

        if curr_indx == 1:
            sec_page.set_visibility(True)

            for i, dot in enumerate(dot_elems):
                if i == curr_indx:
                    dot.classes(add='active')
                else:
                    dot.classes(remove='active')

            if curr_indx >= len(surv_ques) - 1:
                next_btn.set_visibility(False)

# =========================================================
# HOME PAGE (WRAP EVERYTHING)
# =========================================================

POSTS = [
    {
        "id": "inclined_drag",
        "title": "Inclined plane with linear drag",
        "on_click": lambda: on_post_click("inclined_drag"),
    },
    {
        "id": "comp_pend",
        "title": "Compound pendulum",
        "on_click": lambda: on_post_click("comp_pend"),
    },
]

@ui.page('/')
def home():
    global sim_overlay, dela_overl, post_cont
    global surv_ques, answers, curr_indx
    global first_page, sec_page, dot_elems, next_btn

    # ===== TOP BAR =====
    with ui.element('div').classes('top-bar'):
        ui.label('MECH.VIS').classes('logo').on('click', posts_back)
        ui.html('☰', sanitize=False).classes('hamburger')

        with ui.element('div').classes('menu'):
            ui.label('Learn').classes('menu-item')
            ui.label('Tools').classes('menu-item').on(
                'click', lambda: ui.navigate.to('/tools')
            )
            ui.label('Projects').classes('menu-item')
            ui.label('About').classes('menu-item')

    # ===== OVERLAYS =====
    sim_overlay = ui.element('div').classes('sim-overlay')
    dela_overl = ui.element('div').classes('dela-overl')

    # ===== SURVEY DATA =====
    surv_ques = [
        {
            "id": "role",
            "question": "Which best describes you?",
            "options": [
                "🎓 Student",
                "🧑‍🏫 Teacher / Educator",
                "🧠 Self-learner",
                "💼 Engineer / Professional",
                "👀 Just browsing",
            ],
            "required": True
        },
        {
            "id": "type",
            "question": "What are you looking for?",
            "options": [
                "📚 Understanding concepts",
                "🧮 Exam / coursework help",
                "💻 Simulation & intuition",
                "🔬 Revising fundamentals",
                "🎯 Curiosity",
            ],
            "required": False
        }
    ]

    answers = {}
    curr_indx = 0

    # ===== SURVEY OVERLAY =====
    with dela_overl:
        with ui.element('div').classes('dela-box'):
            ui.html('✕', sanitize=False).classes('dela-cross').on(
                'click',
                lambda: ui.run_javascript("""
                    document.querySelector('.dela-overl')?.classList.remove('active');
                """)
            )

            surv_intro = ui.element('div').classes('surv_intro')
            first_page = ui.element('div').classes('first-page')
            sec_page = ui.element('div').classes('sec-page')

            first_page.set_visibility(False)
            sec_page.set_visibility(False)

            dot_elems = [ui.element('div').classes('surv-dot') for _ in surv_ques]

            next_btn = ui.button("Next").classes('next-btn')
            next_btn.on_click(go_next)
            next_btn.set_visibility(False)

            with ui.element('div').classes('surv-wrap'):
                with surv_intro:
                    ui.label('If you have time please help us with a quick survey').classes('dela-title')
                    ui.label('We want to make this website as helpful as possible').classes('dela-dub')
                    ui.button(
                        'Continue',
                        on_click=lambda: (
                            surv_intro.set_visibility(False),
                            first_page.set_visibility(True),
                            next_btn.set_visibility(True),
                            dot_elems[0].classes(add='active')
                        )
                    )

                with first_page:
                    ui.label(surv_ques[0]["question"]).classes('surv-ques')
                    for opt in surv_ques[0]["options"]:
                        ui.button(
                            opt,
                            on_click=lambda o=opt: answers.update({surv_ques[0]["id"]: o})
                        ).classes('surv-op')

                with sec_page:
                    ui.label(surv_ques[1]["question"]).classes('surv-ques')
                    for opt in surv_ques[1]["options"]:
                        ui.button(
                            opt,
                            on_click=lambda o=opt: answers.update({surv_ques[1]["id"]: o})
                        ).classes('surv-op')

    # ===== SIM OVERLAY =====
    with sim_overlay:
        with ui.element('div').classes('sim-box'):
            ui.label('v = 0.00').classes('sim-v-txt')
            ui.label('a = 0.0').classes('sim-a-txt')
            ui.label('✕').classes('sim-cross').on(
                'click',
                lambda: (
                    sim_overlay.classes(remove='active'),
                    ui.run_javascript("simState='idle'; lastTime=null;")
                )
            )
            ui.button('Start', on_click=start_sim).classes('sim-st-btn')

    # ===== POSTS =====
    post_cont = ui.element('div').classes('home-sect')

    ui.element('div').classes('c-tooltip')

    show_posts()

print(">>> ABOUT TO CALL ui.run()")
print("ui id at run:", id(ui))

ui.run(
        host='0.0.0.0',
        port=8080,
        storage_secret='dev-secret-change-me-later',
        reload=False,   # Windows safe
    )

