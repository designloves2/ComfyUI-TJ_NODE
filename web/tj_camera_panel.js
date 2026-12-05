// web/tj_camera_panel.js
// Camera Control (TJ) - 3D camera panel. The state lives in the hidden `camera_state` widget;
// the prompt text is assembled only in Python (nodes/utility/camera_panel.py) and previewed through
// POST /tj/camera/preview. The 3D scene follows the ANGLE panel of the author's ONE STUDIO pack.
// canvas 2D only, no external libraries.

import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const NODE_CLASS = "TJ_CameraPanel";
const OUTPUT_NAMES = ["image", "full_prompt", "camera_prompt"];

const COL_H = "#e91e8c", COL_V = "#00e5c8", COL_Z = "#ffd740", COL_Y = "#ff8c1a", ACCENT = "#7612DA";

const DEFAULT_STATE = {
    version: 1, azimuth: 0, subject_heading: 0, height: "standing", angle: "eye",
    lateral: "center", distance: "waist", frame_pos: "none", lens: "50", focus: "none",
};

const HEIGHTS = [["ground", "ground"], ["waist", "waist", true], ["seated", "seated eye"], ["standing", "standing eye"], ["above", "above head"], ["overhead", "overhead"]];
const ANGLE_BUTTONS = [["low", "low angle"], ["eye", "eye level"], ["high", "high angle"]];
const ANGLES = { ground: ["low", "eye"], waist: ["eye", "low", "high"], seated: ["eye", "low", "high"], standing: ["eye", "low", "high"], above: ["high", "eye"], overhead: ["high"] };
const DISTANCES = [["ecu", "extreme close-up"], ["cu", "close-up"], ["mcu", "chest up"], ["waist", "waist up", true], ["knee", "knee up", true], ["full", "full body"], ["wide", "wide shot"]];
const LATERALS = [["center", "center"], ["left", "to the left"], ["right", "to the right"], ["shoulder", "over the shoulder"]];
const FRAMES = [["none", "not set"], ["left", "left third"], ["center", "center"], ["right", "right third"]];
const LENSES = [["none", "not set"], ["24", "24mm"], ["35", "35mm"], ["50", "50mm"], ["85", "85mm"], ["135", "135mm"]];
const FOCUSES = [["none", "not set"], ["eyes", "eyes", true], ["subject", "whole subject"], ["deep", "all sharp"]];

const VIEW_NAMES = { 0: "front view", 45: "right front 3/4", 90: "right side", 135: "right rear 3/4", 180: "back view", 225: "left rear 3/4", 270: "left side", 315: "left front 3/4" };

const rad = (d) => (d * Math.PI) / 180;
const mod = (a, n) => ((a % n) + n) % n;
const viewOf = (st, reference) => mod(st.azimuth - (reference ? 0 : st.subject_heading), 360);

function normalizeState(raw) {
    let data = raw;
    if (typeof data === "string") { try { data = JSON.parse(data || "{}"); } catch (_) { data = {}; } }
    const st = { ...DEFAULT_STATE };
    if (data && typeof data === "object") {
        for (const key of ["azimuth", "subject_heading"]) {
            const v = Number(data[key]);
            if (Number.isFinite(v)) st[key] = mod(Math.round(v / 45) * 45, 360);
        }
        const lists = { height: HEIGHTS, distance: DISTANCES, lateral: LATERALS, frame_pos: FRAMES, lens: LENSES, focus: FOCUSES };
        for (const [key, list] of Object.entries(lists)) {
            if (list.some((o) => o[0] === String(data[key]))) st[key] = String(data[key]);
        }
        st.angle = data.angle;
    }
    if (!ANGLES[st.height].includes(st.angle)) st.angle = ANGLES[st.height][0];
    if (st.distance === "wide" && st.focus === "eyes") st.focus = "subject";
    return st;
}

// ── 3D ──────────────────────────────────────────────────────────────────────
// createScene() below is the code of ONE STUDIO web/qwen2511/ui_angle_qe.js (same author).
const V_MIN = -45, V_MAX = 75, Z_MIN = 1, Z_MAX = 10;
const H_OFFSET = 320;   // display H=0 maps to world azimuth 320°

const COL_CAM = "#e91e8c";

// positions of the steps on the arc (angle, degrees), the height bar (same scale) and the rod (1..10)
const ANGLE_V = { low: -30, eye: 0, high: 45 };
const HEIGHT_V = { ground: -40, waist: -25, seated: -12, standing: 0, above: 35, overhead: 70 };
const DIST_Z = { ecu: 1, cu: 2.3, mcu: 3.6, waist: 5, knee: 6.5, full: 8, wide: 10 };
const nearestKey = (table, value) => Object.keys(table).reduce((b, k) => (Math.abs(table[k] - value) < Math.abs(table[b] - value) ? k : b));
const nearestAzimuth = (deg) => mod(Math.round(deg / 45) * 45, 360);

function createScene(st, onChange) {
  const W = 280, SH = 280;
  const cv = document.createElement("canvas");
  cv.width = W; cv.height = SH;
  cv.style.cssText = "position:absolute;left:50%;top:0;transform:translateX(-50%);height:100%;aspect-ratio:1;max-width:100%;object-fit:contain;cursor:default;border-radius:8px;touch-action:none;";
  cv.width = W * 2; cv.height = SH * 2;                 // sharp when the node is large
  const ctx = cv.getContext("2d");

  const VIEW_ELEV = 28 * Math.PI / 180;
  // Rotate viewer so world H_OFFSET direction (320°) faces front-bottom of ring
  const VIEW_AZ   = (360 - H_OFFSET) * Math.PI / 180;   // 40°
  const CX = W / 2, CY = SH * 0.54;
  const R = W * 0.37;

  // World → screen: Y-axis rotation (VIEW_AZ) then X-axis tilt (VIEW_ELEV)
  function proj(wx, wy, wz) {
    const ca = Math.cos(VIEW_AZ), sa = Math.sin(VIEW_AZ);
    const rx  = wx * ca + wz * sa;          // rotate around Y
    const rz0 = -wx * sa + wz * ca;
    const ry  = wy * Math.cos(VIEW_ELEV) - rz0 * Math.sin(VIEW_ELEV);  // rotate around X
    const rz  = wy * Math.sin(VIEW_ELEV) + rz0 * Math.cos(VIEW_ELEV);
    return [CX + R * rx, CY - R * ry, rz];
  }

  // ── Line-proximity finders ───────────────────────────────────────────────────
  // Returns { dist, value } for nearest point on each geometric line

  function nearestOnRing(mx, my) {
    // Azimuth ring: sample 360 world-angle points, return display-angle (world - H_OFFSET)
    let bestDisplay = 0, bestDist = Infinity;
    for (let i = 0; i < 360; i++) {
      const worldA = ((i + H_OFFSET) % 360) * Math.PI / 180;
      const [sx, sy] = proj(Math.sin(worldA), 0, Math.cos(worldA));
      const d = Math.hypot(mx-sx, my-sy);
      if (d < bestDist) { bestDist=d; bestDisplay=i; }
    }
    return { dist:bestDist, value:bestDisplay };
  }

  // V arc is drawn at a larger radius to avoid crossing the H ring
  const ARC_R = 1.22;

  function nearestOnArc(mx, my) {
    // Elevation arc at current H azimuth (offset radius ARC_R): sample V_MIN..V_MAX
    const h = st.angleHorizontal ?? 0;
    const worldHr = ((h + H_OFFSET) % 360) * Math.PI / 180;
    let bestV = 0, bestDist = Infinity;
    for (let vi = V_MIN*2; vi <= V_MAX*2; vi++) {
      const vd = vi * 0.5;
      const vr = vd * Math.PI / 180;
      const [sx, sy] = proj(ARC_R*Math.cos(vr)*Math.sin(worldHr), ARC_R*Math.sin(vr), ARC_R*Math.cos(vr)*Math.cos(worldHr));
      const d = Math.hypot(mx-sx, my-sy);
      if (d < bestDist) { bestDist=d; bestV=vd; }
    }
    return { dist:bestDist, value:bestV };
  }

  function nearestOnRod(mx, my) {
    // Rod from subject (0,0.05,0) to camera position
    const sub = proj(0, 0.05, 0);
    const h = st.angleHorizontal ?? 0, v = st.angleVertical ?? 0;
    const worldHr = ((h + H_OFFSET) % 360) * Math.PI / 180, vr = v*Math.PI/180;
    const cam = proj(Math.cos(vr)*Math.sin(worldHr), Math.sin(vr), Math.cos(vr)*Math.cos(worldHr));
    const dx = cam[0]-sub[0], dy = cam[1]-sub[1];
    const len2 = dx*dx + dy*dy;
    if (len2 < 4) return { dist:Infinity, value:st.angleZoom??4 };
    // Project mouse onto rod segment, clamp t to [0.05, 0.95]
    let t = ((mx-sub[0])*dx + (my-sub[1])*dy) / len2;
    t = Math.max(0.05, Math.min(0.95, t));
    const px = sub[0]+t*dx, py = sub[1]+t*dy;
    return { dist:Math.hypot(mx-px, my-py), value: Z_MIN + t*(Z_MAX-Z_MIN) };
  }

  // Height bar: a vertical line fixed at the left edge. V_MIN at the bottom, V_MAX at the top.
  const BAR_X = 14, BAR_TOP = CY - R * 1.15, BAR_BOTTOM = CY + R * 0.8;
  const barY = value => BAR_BOTTOM - (value - V_MIN) / (V_MAX - V_MIN) * (BAR_BOTTOM - BAR_TOP);
  function nearestOnBar(mx, my) {
    const y = Math.max(BAR_TOP, Math.min(BAR_BOTTOM, my));
    return { dist:Math.hypot(mx - BAR_X, my - y), value:V_MIN + (BAR_BOTTOM - y) / (BAR_BOTTOM - BAR_TOP) * (V_MAX - V_MIN) };
  }

  // ── Draw helpers ─────────────────────────────────────────────────────────────
  function shadeHex(hex, p) {
    const n=parseInt(hex.replace("#",""),16);
    return `rgb(${Math.max(0,Math.min(255,((n>>16)&255)+p))},${Math.max(0,Math.min(255,((n>>8)&255)+p))},${Math.max(0,Math.min(255,(n&255)+p))})`;
  }
  function sphere3d(sx, sy, r, color, glowA=0.3) {
    ctx.save();
    const g1=ctx.createRadialGradient(sx,sy,0,sx,sy,r*2.4);
    g1.addColorStop(0,color); g1.addColorStop(1,"transparent");
    ctx.fillStyle=g1; ctx.globalAlpha=glowA;
    ctx.beginPath(); ctx.arc(sx,sy,r*2.4,0,2*Math.PI); ctx.fill();
    ctx.globalAlpha=1;
    const g2=ctx.createRadialGradient(sx-r*.3,sy-r*.3,r*.05,sx,sy,r);
    g2.addColorStop(0,"#fff"); g2.addColorStop(0.2,color); g2.addColorStop(1,shadeHex(color,-55));
    ctx.fillStyle=g2; ctx.beginPath(); ctx.arc(sx,sy,r,0,2*Math.PI); ctx.fill();
    ctx.restore();
  }
  // Flat circle (Z control point)
  function flatDot(sx, sy, r, color) {
    ctx.save();
    ctx.fillStyle = color; ctx.globalAlpha = 0.92;
    ctx.beginPath(); ctx.arc(sx,sy,r,0,2*Math.PI); ctx.fill();
    ctx.strokeStyle="#000"; ctx.lineWidth=1; ctx.globalAlpha=0.35;
    ctx.beginPath(); ctx.arc(sx,sy,r,0,2*Math.PI); ctx.stroke();
    ctx.restore();
  }
  function glowLine(seg, color, lw, alpha=0.9) {
    if (seg.length < 2) return;
    ctx.save();
    ctx.strokeStyle=color; ctx.lineWidth=lw*2.8; ctx.globalAlpha=alpha*0.18;
    ctx.lineCap="round"; ctx.lineJoin="round";
    ctx.beginPath(); seg.forEach(([x,y],i)=>i===0?ctx.moveTo(x,y):ctx.lineTo(x,y)); ctx.stroke();
    ctx.lineWidth=lw; ctx.globalAlpha=alpha;
    ctx.beginPath(); seg.forEach(([x,y],i)=>i===0?ctx.moveTo(x,y):ctx.lineTo(x,y)); ctx.stroke();
    ctx.restore();
  }

  // Control point screen positions (updated each draw for hit-testing)
  const pts = {
    h: { sx:0, sy:0, r:14 },
    v: { sx:0, sy:0, r:14 },
    z: { sx:0, sy:0, r:12 },
  };

  // ── Draw ─────────────────────────────────────────────────────────────────────
  function draw() {
    ctx.setTransform(2, 0, 0, 2, 0, 0);
    ctx.clearRect(0, 0, W, SH);
    const h  = st.angleHorizontal ?? 0;
    const v  = st.angleVertical   ?? 0;
    const z  = st.angleZoom       ?? 5;
    // Display angle h → world angle for 3D scene (H_OFFSET shifts zero point)
    const worldHr = ((h + H_OFFSET) % 360) * Math.PI / 180;
    const vr = v * Math.PI / 180;

    const cvx = Math.cos(vr)*Math.sin(worldHr);
    const cvy = Math.sin(vr);
    const cvz = Math.cos(vr)*Math.cos(worldHr);
    const [csx,csy,csz] = proj(cvx,cvy,cvz);

    // Determine if viewer sees back of view-plane
    const planeHr = worldHr - (st.heading ?? 0) * Math.PI / 180;
    const planeFacingViewer = Math.cos(vr)*Math.cos(planeHr)*Math.cos(VIEW_ELEV) - cvy*Math.sin(VIEW_ELEV);
    const isBack = planeFacingViewer < 0;

    // Black background
    ctx.fillStyle = "#000000";
    ctx.fillRect(0, 0, W, SH);

    // Azimuth ring (back then front)
    const N=120, backR=[], frontR=[];
    for (let i=0;i<=N;i++){
      const a=(i/N)*2*Math.PI;
      const [sx,sy,sz]=proj(Math.sin(a),0,Math.cos(a));
      (sz<0?backR:frontR).push([sx,sy]);
    }
    glowLine(backR, COL_H,3.5,0.22);
    glowLine(frontR,COL_H,3.5,0.85);

    // FRONT reference indicator at H=0 (world 320° = H_OFFSET) — always drawn at fixed position
    {
      const fwr = H_OFFSET * Math.PI / 180;
      const [frx, fry] = proj(Math.sin(fwr), 0, Math.cos(fwr));
      const [fox, foy] = proj(1.28 * Math.sin(fwr), 0, 1.28 * Math.cos(fwr));
      // Dashed spoke from ring outward
      ctx.save();
      ctx.strokeStyle = "rgba(255,255,255,0.38)"; ctx.lineWidth = 1.2;
      ctx.setLineDash([2, 3]);
      ctx.beginPath(); ctx.moveTo(frx, fry); ctx.lineTo(fox, foy); ctx.stroke();
      ctx.setLineDash([]);
      // Label
      ctx.fillStyle = "rgba(255,255,255,0.52)";
      ctx.font = "bold 8px 'Segoe UI',sans-serif";
      ctx.textAlign = "center"; ctx.textBaseline = "top";
      ctx.fillText("FRONT / 0°", fox, foy + 1);
      ctx.restore();
    }

    // H control dot on ring at world H position
    const [hsx,hsy]=proj(Math.sin(worldHr),0,Math.cos(worldHr));
    pts.h.sx=hsx; pts.h.sy=hsy;

    // Elevation arc at camera azimuth — drawn at ARC_R offset (outside the H ring)
    const arcBack=[], arcFront=[];
    for (let i=0;i<=80;i++){
      const vv=(-40+i)*Math.PI/180;
      const [sx,sy,sz]=proj(ARC_R*Math.cos(vv)*Math.sin(worldHr), ARC_R*Math.sin(vv), ARC_R*Math.cos(vv)*Math.cos(worldHr));
      (sz<0?arcBack:arcFront).push([sx,sy]);
    }
    glowLine(arcBack, COL_V,3,0.22);
    glowLine(arcFront,COL_V,3,0.88);

    // V control dot on arc
    const [vsx,vsy]=proj(ARC_R*Math.cos(vr)*Math.sin(worldHr), ARC_R*Math.sin(vr), ARC_R*Math.cos(vr)*Math.cos(worldHr));
    pts.v.sx=vsx; pts.v.sy=vsy;

    // Height bar at the left edge
    glowLine([[BAR_X, BAR_BOTTOM], [BAR_X, BAR_TOP]], COL_Y, 3, 0.88);

    // View plane: V is NEGATED so dragging slider up tilts image down, down tilts image up
    const vr_plane = -vr;
    const right=[Math.cos(planeHr),0,-Math.sin(planeHr)];
    const px=Math.cos(vr_plane)*Math.sin(planeHr), py=Math.sin(vr_plane), pz=Math.cos(vr_plane)*Math.cos(planeHr);
    const camDir=[-px,-py,-pz];
    const upV=[
      right[1]*camDir[2]-right[2]*camDir[1],
      right[2]*camDir[0]-right[0]*camDir[2],
      right[0]*camDir[1]-right[1]*camDir[0],
    ];
    // the image keeps its aspect inside the board's box
    const ow = st.image?.naturalWidth || 0, oh = st.image?.naturalHeight || 0;
    const fit = ow ? Math.min(1.04 / ow, 1.36 / oh) : 0;
    const scX = ow ? ow * fit / 2 : 0.52, scY = ow ? oh * fit / 2 : 0.68;
    const corners=[[-scX,+scY],[scX,+scY],[scX,-scY],[-scX,-scY]].map(([rx,ry])=>
      proj(rx*right[0]+ry*upV[0], rx*right[1]+ry*upV[1], rx*right[2]+ry*upV[2])
    );
    const sc=corners.map(c=>[c[0],c[1]]);

    ctx.save();
    ctx.beginPath(); ctx.moveTo(sc[0][0],sc[0][1]);
    sc.slice(1).forEach(([x,y])=>ctx.lineTo(x,y)); ctx.closePath(); ctx.clip();

    const imgEl=st.image;
    if (imgEl && imgEl.naturalWidth>0) {
      const [x0,y0]=sc[0],[x1,y1]=sc[1],[x3,y3]=sc[3];
      const iw=imgEl.naturalWidth, ih=imgEl.naturalHeight;
      ctx.transform((x1-x0)/iw,(y1-y0)/iw,(x3-x0)/ih,(y3-y0)/ih,x0,y0);
      ctx.drawImage(imgEl,0,0);
    } else {
      ctx.fillStyle="rgba(40,40,80,0.55)"; ctx.fill();
      ctx.strokeStyle="rgba(90,90,160,0.35)"; ctx.lineWidth=0.7;
      for (let t=0.25;t<1;t+=0.25){
        const a=[sc[0][0]+(sc[1][0]-sc[0][0])*t,sc[0][1]+(sc[1][1]-sc[0][1])*t];
        const b=[sc[3][0]+(sc[2][0]-sc[3][0])*t,sc[3][1]+(sc[2][1]-sc[3][1])*t];
        ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();
      }
      for (let t=0.33;t<1;t+=0.33){
        const a=[sc[0][0]+(sc[3][0]-sc[0][0])*t,sc[0][1]+(sc[3][1]-sc[0][1])*t];
        const b=[sc[1][0]+(sc[2][0]-sc[1][0])*t,sc[1][1]+(sc[2][1]-sc[1][1])*t];
        ctx.beginPath();ctx.moveTo(a[0],a[1]);ctx.lineTo(b[0],b[1]);ctx.stroke();
      }
    }
    ctx.restore();

    // Backface darkening overlay (clip to plane shape)
    if (isBack) {
      ctx.save();
      ctx.beginPath(); ctx.moveTo(sc[0][0],sc[0][1]);
      sc.slice(1).forEach(([x,y])=>ctx.lineTo(x,y)); ctx.closePath(); ctx.clip();
      ctx.fillStyle="rgba(0,0,0,0.58)"; ctx.fill();
      ctx.restore();
    }

    // Plane border
    ctx.save(); ctx.strokeStyle=COL_CAM; ctx.lineWidth=1.8; ctx.globalAlpha=0.85;
    ctx.beginPath(); ctx.moveTo(sc[0][0],sc[0][1]);
    sc.slice(1).forEach(([x,y])=>ctx.lineTo(x,y)); ctx.closePath(); ctx.stroke();
    ctx.restore();

    // Rod: subject → camera
    const sub=proj(0,0.05,0);
    ctx.save(); ctx.strokeStyle=COL_Z; ctx.lineWidth=2.2; ctx.globalAlpha=0.8;
    ctx.beginPath(); ctx.moveTo(sub[0],sub[1]); ctx.lineTo(csx,csy); ctx.stroke();
    ctx.restore();

    // Z control dot position on rod
    const zfrac=(z-Z_MIN)/(Z_MAX-Z_MIN);
    const zpx=sub[0]+(csx-sub[0])*zfrac;
    const zpy=sub[1]+(csy-sub[1])*zfrac;
    pts.z.sx=zpx; pts.z.sy=zpy;

    // Camera endpoint marker (flat dot at rod tip)
    flatDot(csx, csy, 4, COL_CAM);

    // ── Control dots (all flat circles, same style) ────────────────────────────
    flatDot(zpx, zpy, 6, COL_Z);   // Z — gold
    flatDot(hsx, hsy, 6, COL_H);   // H — pink
    flatDot(vsx, vsy, 6, COL_V);   // V — teal (angle)
    flatDot(BAR_X, barY(st.cameraHeight ?? 0), 6, COL_Y);   // height — orange
  }

  // ── Click-and-hold drag interaction ─────────────────────────────────────────
  const THRESH_RING = 15;
  const THRESH_ARC  = 15;
  const THRESH_ROD  = 13;
  let dragging = null;  // 'h' | 'v' | 'y' | 'z' | null

  function getScaled(e) {
    const rect=cv.getBoundingClientRect(), s=W/Math.min(rect.width,rect.height);
    return [(e.clientX-rect.left-(rect.width-W/s)/2)*s, (e.clientY-rect.top-(rect.height-SH/s)/2)*s];
  }

  function detectLine(mx, my) {
    const ring = nearestOnRing(mx, my);
    const arc  = nearestOnArc(mx, my);
    const rod  = nearestOnRod(mx, my);
    const bar  = nearestOnBar(mx, my);
    const cands = [];
    if (bar.dist  < THRESH_ARC)  cands.push({ axis:'y', dist:bar.dist,  val:bar.value  });
    if (ring.dist < THRESH_RING) cands.push({ axis:'h', dist:ring.dist, val:ring.value });
    if (arc.dist  < THRESH_ARC)  cands.push({ axis:'v', dist:arc.dist,  val:arc.value  });
    if (rod.dist  < THRESH_ROD)  cands.push({ axis:'z', dist:rod.dist,  val:rod.value  });
    if (!cands.length) return null;
    cands.sort((a,b)=>a.dist-b.dist);
    return cands[0];
  }

  cv.addEventListener("mousedown", e => {
    const [mx, my] = getScaled(e);
    const hit = detectLine(mx, my);
    if (hit) {
      dragging = hit.axis;
      onChange(hit.axis, hit.val);
      cv.style.cursor = "grabbing";
      e.preventDefault();
    }
  });

  const onMove = e => {
    if (!dragging) return;
    const [mx, my] = getScaled(e);
    // Compute value for the currently dragged line
    let val;
    if (dragging === 'h')      val = nearestOnRing(mx, my).value;
    else if (dragging === 'v') val = nearestOnArc(mx, my).value;
    else if (dragging === 'y') val = nearestOnBar(mx, my).value;
    else                       val = nearestOnRod(mx, my).value;
    onChange(dragging, val);
  };
  document.addEventListener("mousemove", onMove);

  const onUp = () => {
    if (dragging) { dragging = null; cv.style.cursor = "default"; }
  };
  document.addEventListener("mouseup", onUp);

  cv.addEventListener("mousemove", e => {
    if (dragging) return;
    const [mx, my] = getScaled(e);
    cv.style.cursor = detectLine(mx, my) ? "grab" : "default";
  });

  cv.addEventListener("mouseleave", () => { if (!dragging) cv.style.cursor="default"; });

  draw();
  const destroy = () => {
    document.removeEventListener("mousemove", onMove);
    document.removeEventListener("mouseup", onUp);
  };
  return { el:cv, draw, destroy };
}

// ── image source ────────────────────────────────────────────────────────────
function linkOf(graph, id) {
    if (id == null) return null;
    return graph.links?.get?.(id) ?? graph.links?.[id] ?? graph._links?.get?.(id) ?? null;
}

/** The node that really feeds `image`, looking through Set / Get / Reroute. */
function sourceNode(node) {
    const graph = node.graph;
    const input = node.inputs?.find((i) => i.name === "image");
    let link = linkOf(graph, input?.link);
    for (let hop = 0; link && hop < 12; hop++) {
        let origin = graph.getNodeById(link.origin_id);
        if (!origin) return null;
        if (origin.type === "TJ_GetNode") {
            const name = origin.widgets?.find((w) => w.name === "set_name")?.value;
            const set = graph._nodes.find((n) => n.type === "TJ_SetNode"
                && n.widgets?.some((w) => (w.name === "set_name" || w.name === "setnode_name") && w.value === name));
            if (set) origin = set;
        }
        if (origin.type === "TJ_SetNode" || origin.type === "Reroute") {
            const next = linkOf(graph, origin.inputs?.[0]?.link);
            if (!next) return origin;
            link = next;
            continue;
        }
        return origin;
    }
    return null;
}

/** URL of the file a Load Image style node holds, or "" when its picture only exists after a run. */
function fileUrl(origin) {
    if (!/load.?image|image.?load/i.test(`${origin.comfyClass || origin.type}`)) return "";
    const value = origin.widgets?.find((w) => w.name === "image")?.value;
    if (typeof value !== "string" || !value) return "";
    const m = value.match(/^(.*?)(?:\s*\[(input|output|temp)\])?$/);
    const parts = m[1].split("/");
    const filename = parts.pop();
    return api.apiURL(`/view?filename=${encodeURIComponent(filename)}&subfolder=${encodeURIComponent(parts.join("/"))}&type=${m[2] || "input"}`);
}

// ── Auto Set (same recipe as video_resize_tj.js) ────────────────────────────
function collectExistingSets(node) {
    const used = new Set();
    for (const n of node.graph?._nodes || []) {
        if (n === node) continue;
        if (n.type === "TJ_SetNode") {
            const w = n.widgets?.find((x) => x.name === "set_name" || x.name === "setnode_name");
            if (w?.value) used.add(String(w.value).trim());
        }
        if (n.properties?.auto_sets) Object.values(n.properties.auto_sets).forEach((v) => { if (v) used.add(String(v).trim()); });
    }
    return used;
}

function updateAutoSets(node) {
    if (!node?.graph) return;
    node.properties ||= {};
    const enabled = !!node.widgets?.find((w) => w.name === "auto_set")?.value;
    const base = String(node.widgets?.find((w) => w.name === "setnode_name")?.value || "Camera").trim();
    node.properties.auto_sets = {};
    const used = collectExistingSets(node);
    (node.outputs || []).forEach((out, i) => {
        const raw = OUTPUT_NAMES[i] || `out_${i + 1}`;
        const label = (text) => { out.name = text; out.label = text; out.localized_name = text; };
        if (!enabled) return label(raw);
        let name = `${base}_${raw}`;
        for (let n = 1; used.has(name); n++) name = `${base}_${raw}_${n}`;
        used.add(name);
        node.properties.auto_sets[i] = name;
        label(`${name} ▶`);
    });
    node.setDirtyCanvas?.(true, true);
    setTimeout(() => {
        for (const n of node.graph?._nodes || []) {
            if (n.type === "TJ_GetNode") {
                n._syncWithSetNode?.();
                const w = n.widgets?.find((x) => x.name === "set_name");
                if (w) n._connectToSetNode?.(w.value);
            }
            if (n.type === "TJ_MultiGetNode") { n._syncWithSetNodes?.(); n._rebuild?.(); }
        }
        app.canvas?.setDirty(true, true);
    }, 50);
}

function installWireless(node) {
    window.TJ_NODE_applyTheme?.(node);
    window.TJ_NODE_attachProviderNameSync?.(node);
    const index = node.inputs?.findIndex((i) => i.name === "image") ?? -1;
    if (index >= 0) window.TJ_NODE_attachGetReceiver?.(node, { inputIndex: index, inputName: "image", defaultType: "IMAGE" });
    for (const name of ["auto_set", "setnode_name"]) {
        const w = node.widgets?.find((x) => x.name === name);
        if (w && !w._tjCamera) {
            w._tjCamera = true;
            const orig = w.callback;
            w.callback = function () { orig?.apply(this, arguments); updateAutoSets(node); };
        }
    }
}

// the subject's turn in front of the fixed camera, seen from above (same rule as turn_label in Python)
function turnText(azimuth) {
    const a = ((azimuth % 360) + 360) % 360;
    if (a === 0 || a === 180) return `${a}°`;
    return a < 180 ? `${a}° CCW` : `${360 - a}° CW`;
}

// ── panel ───────────────────────────────────────────────────────────────────
function el(tag, css, text) {
    const e = document.createElement(tag);
    if (css) e.style.cssText = css;
    if (text !== undefined) e.textContent = text;
    return e;
}
const C = { bg1: "#111111", bg2: "#181818", border: "#2a2a2a", text: "#dedede" };
function setup(node) {
    const stateWidget = node.widgets?.find((w) => w.name === "camera_state");
    if (!stateWidget || node._tjCamera) return;
    stateWidget.type = "hidden";
    stateWidget.hidden = true;
    stateWidget.computeSize = () => [0, -4];
    if (stateWidget.element) stateWidget.element.style.display = "none";

    const panel = node._tjCamera = { state: normalizeState(stateWidget.value), image: null, imageKey: "", note: "", executed: null, prompt: "" };
    const reference = () => node.inputs?.find((i) => i.name === "image")?.link != null;

    // layout and styles of mountAngleLeft() in ONE STUDIO ui_angle_qe.js
    const root = el("div", `display:flex;flex-direction:column;width:100%;height:100%;box-sizing:border-box;background:${C.bg1};border-radius:10px;padding:8px;border:1px solid ${C.border};color:${C.text};font:11px 'Segoe UI',sans-serif;overflow:hidden;`);
    const modeLine = el("div", "display:flex;justify-content:space-between;margin-bottom:4px;");
    const modeText = el("span", "font-weight:700;color:#b47cff;");
    const noteText = el("span", "color:#d9b45b;");
    modeLine.append(modeText, noteText);
    const preview = el("div", "flex:0 0 84px;height:84px;box-sizing:border-box;overflow-y:auto;scrollbar-width:thin;scrollbar-color:rgba(233,30,140,0.55) transparent;color:#e91e8c;font-size:11px;padding:7px 9px;background:rgba(233,30,140,0.07);border:1px solid rgba(233,30,140,0.25);border-radius:6px;word-break:break-word;white-space:pre-wrap;font-family:monospace;cursor:copy;");
    preview.title = "Click to copy";
    preview.addEventListener("wheel", (e) => e.stopPropagation());
    preview.onclick = async () => {
        try { await navigator.clipboard.writeText(panel.prompt); }
        catch (_) {
            const area = el("textarea"); area.value = panel.prompt; document.body.append(area); area.select();
            document.execCommand("copy"); area.remove();
        }
        noteText.textContent = "Prompt copied";
        setTimeout(() => { noteText.textContent = panel.note; }, 1200);
    };
    const canvasBox = el("div", "position:relative;flex:1 1 280px;min-height:280px;margin-top:5px;background:#000;border-radius:8px;");

    // what the 3D shows: continuous while dragging, like the original; the state keeps the nearest step
    const view = { angleHorizontal: 0, angleVertical: 0, cameraHeight: 0, angleZoom: 5, heading: 0, image: null };
    const scene = createScene(view, (axis, value) => {
        if (axis === "h") { view.angleHorizontal = Math.round(value); change({ azimuth: nearestAzimuth(value) }); }
        else if (axis === "v") { view.angleVertical = parseFloat(value.toFixed(1)); change({ angle: nearestAngle(value) }); }
        else if (axis === "y") { view.cameraHeight = parseFloat(value.toFixed(1)); change({ height: nearestKey(HEIGHT_V, value) }); }
        else { view.angleZoom = parseFloat(value.toFixed(1)); change({ distance: nearestKey(DIST_Z, value) }); }
        paint();
    });
    const canvas = scene.el;
    // the angles the current height allows; the arc handle stops at the nearest one
    function nearestAngle(value, height = panel.state.height) {
        return nearestKey(Object.fromEntries(ANGLES[height].map((a) => [a, ANGLE_V[a]])), value);
    }
    canvasBox.append(canvas);

    const ctrlBlock = el("div", "display:flex;flex-direction:column;gap:5px;padding:7px 0 2px;");
    const selects = [];
    function ctrlRow(label, color, width, key, options, disabledWhen) {
        const line = el("div", "display:flex;align-items:center;gap:6px;");
        line.append(el("span", `color:${color};font-size:${width > 20 ? 11 : 12}px;font-weight:700;width:${width}px;flex-shrink:0;`, label));
        const select = el("select", `flex:1;min-width:0;background:${C.bg2};color:${C.text};border:1px solid ${C.border};border-radius:6px;padding:4px 5px;font-size:11px;font-family:inherit;outline:none;cursor:pointer;`);
        for (const [value, text, personOnly] of options) {
            const option = el("option", "", personOnly ? `${text}*` : text);
            option.value = String(value);
            select.append(option);
        }
        const numeric = typeof options[0][0] === "number";
        select.addEventListener("change", () => change({ [key]: numeric ? Number(select.value) : select.value }));
        line.append(select);
        ctrlBlock.append(line);
        selects.push({ key, select, disabledWhen, line });
        return line;
    }
    const valueLabel = (color) => el("span", `color:${color};font-size:12px;font-weight:700;font-family:monospace;min-width:40px;text-align:right;`);
    const hVal = valueLabel(COL_H), vVal = valueLabel(COL_V), zVal = valueLabel(COL_Z), yVal = valueLabel(COL_Y);
    const azimuths = Object.keys(VIEW_NAMES).map(Number).sort((x, y) => x - y).map((v) => [v, VIEW_NAMES[v]]);
    ctrlRow("H", COL_H, 14, "azimuth", azimuths).append(hVal);
    ctrlRow("V", COL_V, 14, "angle", ANGLE_BUTTONS, (v, st) => !ANGLES[st.height].includes(v)).append(vVal);
    ctrlRow("Y", COL_Y, 14, "height", HEIGHTS).append(yVal);
    const zRow = ctrlRow("Z", COL_Z, 14, "distance", DISTANCES);
    const reset = el("button", "cursor:pointer;font-family:inherit;font-size:14px;padding:4px 8px;border-radius:50%;background:transparent;color:#e91e8c;border:1.5px solid #e91e8c;flex-shrink:0;line-height:1;", "↺");
    reset.type = "button";
    reset.title = "Reset";
    reset.onclick = () => change({ ...DEFAULT_STATE });
    zRow.append(zVal, reset);
    ctrlRow("Side", "#999", 44, "lateral", LATERALS);
    const shoulderNote = el("div", "color:#d9b45b;padding-left:50px;", "Over the shoulder: a second person may appear in front.");
    ctrlBlock.append(shoulderNote);
    ctrlRow("Frame", "#999", 44, "frame_pos", FRAMES);
    ctrlRow("Lens", "#999", 44, "lens", LENSES);
    ctrlRow("Focus", "#999", 44, "focus", FOCUSES, (v, st) => v === "eyes" && st.distance === "wide");
    // turns the subject itself (text mode only)
    ctrlRow("Subject", "#999", 44, "subject_heading",
        [[0, "facing front"], [45, "45° CW"], [90, "90° CW"], [135, "135° CW"], [180, "turned away"], [225, "135° CCW"], [270, "90° CCW"], [315, "45° CCW"]]);
    root.append(modeLine, preview, canvasBox, ctrlBlock);

    // panel clicks must not move the node or the canvas
    for (const type of ["pointerdown", "mousedown", "dblclick"]) root.addEventListener(type, (e) => e.stopPropagation());

    function draw() {
        const st = panel.state, ref = reference();
        // a button (or a loaded workflow) moves the handle to its step
        if (nearestAzimuth(view.angleHorizontal) !== st.azimuth) view.angleHorizontal = st.azimuth;
        if (nearestKey(ANGLE_V, view.angleVertical) !== st.angle) view.angleVertical = ANGLE_V[st.angle];
        if (nearestKey(HEIGHT_V, view.cameraHeight) !== st.height) view.cameraHeight = HEIGHT_V[st.height];
        if (nearestKey(DIST_Z, view.angleZoom) !== st.distance) view.angleZoom = DIST_Z[st.distance];
        view.heading = ref ? 0 : st.subject_heading;
        view.image = panel.image;
        scene.draw();
    }

    function paint() {
        const st = panel.state, ref = reference();
        modeText.textContent = ref ? "Mode: reference image" : "Mode: text";
        noteText.textContent = panel.note;
        for (const { key, select, disabledWhen } of selects) {
            for (const option of select.options) option.disabled = !!disabledWhen?.(option.value, st);
            select.value = String(st[key]);
            if (key === "subject_heading") { select.disabled = ref; select.style.opacity = ref ? "0.45" : "1"; }
        }
        shoulderNote.style.display = st.lateral === "shoulder" ? "" : "none";
        draw();
        hVal.textContent = turnText(Math.round(view.angleHorizontal));
        vVal.textContent = `${view.angleVertical}°`;
        yVal.textContent = String(Math.round(view.cameraHeight));
        zVal.textContent = String(view.angleZoom);
    }

    const valuesWidget = node.widgets?.find((w) => w.name === "show_values");
    if (valuesWidget) {
        const orig = valuesWidget.callback;
        valuesWidget.callback = function () { orig?.apply(this, arguments); refreshPrompt(); };
    }

    let timer = 0, request = 0;
    function refreshPrompt() {
        clearTimeout(timer);
        timer = setTimeout(async () => {
            const mine = ++request;
            try {
                const response = await api.fetchApi("/tj/camera/preview", {
                    method: "POST", headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ state: panel.state, reference: reference(), values: valuesWidget?.value === true }),
                });
                const data = await response.json();
                if (mine !== request) return;
                panel.prompt = data.ok ? data.camera_prompt : "";
                preview.textContent = data.ok ? data.camera_prompt : `Preview error: ${data.detail}`;
            } catch (_) {
                if (mine === request) preview.textContent = "Could not load the preview (ComfyUI may need a restart).";
            }
        }, 150);
    }

    // The height never rewrites the angle the user chose: where that angle is impossible the nearest
    // possible one stands in, and the chosen one comes back when the height allows it again.
    let anglePick = null, angleShown = null;
    function change(patch) {
        const cur = panel.state;
        if (cur.angle !== angleShown) anglePick = cur.angle;   // first change, or the state came from elsewhere
        if (patch.angle) anglePick = patch.angle;
        const next = { ...cur, ...patch };
        next.angle = ANGLES[next.height].includes(anglePick) ? anglePick : nearestAngle(ANGLE_V[anglePick], next.height);
        panel.state = normalizeState(next);
        angleShown = panel.state.angle;
        stateWidget.value = JSON.stringify(panel.state);
        app.graph?.change?.();
        node.setDirtyCanvas?.(true, true);
        paint();
        refreshPrompt();
    }

    function loadImage(url) {
        const img = new Image();
        img.onload = () => { if (panel.imageKey === url) { panel.image = img; panel.note = ""; paint(); } };
        img.onerror = () => { if (panel.imageKey === url) { panel.image = null; panel.note = "Could not read the image"; paint(); } };
        img.src = url;
    }

    let wasReference = null, sourceKey = "";
    function watch() {
        const ref = reference();
        const origin = ref ? sourceNode(node) : null;
        const file = origin ? fileUrl(origin) : "";
        const key = origin ? `${origin.id}:${file}` : "";
        if (key !== sourceKey) {
            // a different source: forget the picture of the last run
            if (sourceKey && key.split(":")[0] !== sourceKey.split(":")[0]) panel.executed = null;
            sourceKey = key;
        }
        const url = ref ? (file || panel.executed || origin?.imgs?.[0]?.src || "") : "";
        const note = ref && !url ? "Shown after a run" : (url === panel.imageKey ? panel.note : "");
        const changed = url !== panel.imageKey || note !== panel.note || ref !== wasReference;
        if (url !== panel.imageKey) {
            panel.imageKey = url;
            panel.image = null;
            if (url) loadImage(url);
        }
        panel.note = note;
        if (ref !== wasReference) { wasReference = ref; refreshPrompt(); }
        if (changed) paint();
    }

    canvas.addEventListener("wheel", (e) => {
        e.preventDefault();
        e.stopPropagation();
        const at = DISTANCES.findIndex((d) => d[0] === panel.state.distance);
        const next = Math.max(0, Math.min(DISTANCES.length - 1, at + (e.deltaY > 0 ? 1 : -1)));
        if (next !== at) change({ distance: DISTANCES[next][0] });
    }, { passive: false });

    const widget = node.addDOMWidget("tj_camera_ui", "tj_camera", root, { serialize: false });
    delete widget.computeSize;
    widget.computeLayoutSize = () => ({ minHeight: 750, minWidth: 320 });

    const observer = new ResizeObserver(() => { if (canvas.offsetWidth && canvas.offsetHeight) draw(); });
    observer.observe(canvasBox);
    const interval = setInterval(watch, 600);

    function showResult(message) {
        const item = message?.tj_camera_preview?.[0];
        if (!item) return;
        panel.executed = api.apiURL(`/view?filename=${encodeURIComponent(item.filename)}&subfolder=${encodeURIComponent(item.subfolder || "")}&type=${item.type}`);
        watch();
    }
    // newer frontends do not call node.onExecuted for this result, so listen to the event as well
    const onResult = (event) => {
        const id = String(event.detail?.display_node ?? event.detail?.node ?? "");
        if (id === String(node.id) || id.endsWith(`:${node.id}`)) showResult(event.detail.output);
    };
    api.addEventListener("executed", onResult);
    const onExecuted = node.onExecuted;
    node.onExecuted = function (message) {
        onExecuted?.apply(this, arguments);
        showResult(message);
    };
    const onRemoved = node.onRemoved;
    node.onRemoved = function () {
        clearInterval(interval);
        clearTimeout(timer);
        observer.disconnect();
        scene.destroy();
        api.removeEventListener("executed", onResult);
        onRemoved?.apply(this, arguments);
    };

    panel.reload = () => {
        panel.state = normalizeState(stateWidget.value);
        // older saved workflows have no value for this switch
        if (valuesWidget && typeof valuesWidget.value !== "boolean") valuesWidget.value = false;
        paint();
        refreshPrompt();
        watch();
    };

    if (node.size[0] < 420) node.setSize([420, Math.max(node.size[1], node.computeSize()[1])]);
    paint();
    refreshPrompt();
}

app.registerExtension({
    name: "TJ.CameraPanel",
    async nodeCreated(node) {
        if (node.comfyClass !== NODE_CLASS) return;
        setup(node);
        installWireless(node);
        requestAnimationFrame(() => updateAutoSets(node));
        const onConfigure = node.onConfigure;
        node.onConfigure = function () {
            onConfigure?.apply(this, arguments);
            // widgets_values are filled in by now (load, paste, clone, undo)
            requestAnimationFrame(() => {
                this._tjCamera?.reload?.();
                installWireless(this);
                updateAutoSets(this);
                this._tjUpdateGetReceiverOptions?.();
                const gw = this.widgets?.find((w) => w.name === "get_name");
                if (gw?.value && gw.value !== "(none)") this._tjConnectGetReceiver?.(gw.value);
            });
        };
        const onDrawForeground = node.onDrawForeground;
        node.onDrawForeground = function () {
            this._tjUpdateGetReceiverOptions?.();
            return onDrawForeground?.apply(this, arguments);
        };
    },
});
