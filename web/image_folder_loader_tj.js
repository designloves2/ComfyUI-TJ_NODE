// web/image_folder_loader_tj.js
// Image Folder Loader (TJ)
//
// Shows how many images the folder holds, has Start / Stop buttons, and runs the workflow once per
// image (start_at .. end_at, name order). Like Queue Loop (TJ): after each finished run the hidden
// `current` widget moves to the next image and the workflow is queued again; the run stops by itself
// at the last image.

import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const NODE_TYPE = "TJ_ImageFolderLoader";
const POLL_MS = 500;
const REFETCH_MS = 4000;

function applyTheme(node) {
    if (window.TJ_NODE_applyTheme) window.TJ_NODE_applyTheme(node);
    else { node.bgcolor = "#000000"; node.color = "#7612DA"; node.title_text_color = "#FFFFFF"; }
}
const findWidget = (node, name) => node?.widgets?.find(w => w?.name === name) || null;
const intValue = (node, name, fallback) => { const v = Number(findWidget(node, name)?.value); return Number.isFinite(v) ? Math.trunc(v) : fallback; };
const graphNodes = () => (app.graph?._nodes || []).filter(n => n?.type === NODE_TYPE);

function setValue(node, name, value) {
    const w = findWidget(node, name);
    if (!w || w.value === value) return;
    w.value = value;
    w.callback?.(value);
    node.setDirtyCanvas?.(true, true);
}

function hideWidget(widget) {
    if (!widget || widget._tj_hidden) return;
    widget._tj_hidden = true;
    widget.computeSize = () => [0, -4];
    widget.type = "hidden";
    widget.hidden = true;
}

function queuePromptSafe() {
    try {
        if (typeof app.queuePrompt === "function") return void app.queuePrompt(0, 1);
        document.querySelector("#queue-button")?.click?.();
    } catch (err) {
        console.warn("[TJ_NODE] Image Folder Loader queue failed", err);
    }
}

// folder -> { at, busy, result }
const cache = new Map();
function lookup(folder, subfolders, depth) {
    const key = `${subfolders ? 1 : 0}|${depth}|${folder}`;
    let entry = cache.get(key);
    if (!entry) { entry = { at: 0, busy: false, result: null }; cache.set(key, entry); }
    if (!entry.busy && Date.now() - entry.at > REFETCH_MS && String(folder || "").trim()) {
        entry.busy = true;
        api.fetchApi("/tj_node/image_folder/count", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ folder, subfolders: !!subfolders, depth }),
        }).then(r => r.json()).then(j => { entry.result = j; })
          .catch(e => { entry.result = { success: false, error: String(e) }; })
          .finally(() => { entry.at = Date.now(); entry.busy = false; });
    }
    return entry.result;
}

const PURPLE = "#7612DA", PANEL = "#0b0b0b", TEXT = "#cfcfcf", OK = "#6ee7a0", WARN = "#f5b041";
const PANEL_H = 104, MIN_W = 260;

function setStatus(node, text, color) {
    node._tj_ifl_status = text;
    node._tj_ifl_color = color || TEXT;
    node.setDirtyCanvas?.(true, true);
}

class FolderControlsWidget {
    constructor(node) {
        this.name = "tj_image_folder_controls";
        this.type = "custom";
        this.node = node;
        this.options = { serialize: false };
        this._y = 0; this._w = MIN_W; this.pressed = "";
    }
    serializeValue() { return undefined; }
    computeSize(width) { return [width || MIN_W, PANEL_H + 14]; }
    _bounds(panelW) {
        const gap = 8, bw = Math.floor((panelW - 20 - gap) / 2), by = this._y + 6 + 70;
        return { start: [22, by, bw, 26], stop: [22 + bw + gap, by, bw, 26] };
    }
    _button(ctx, b, key, label, active) {
        const [bx, by, bw, bh] = b[key];
        ctx.save();
        ctx.fillStyle = this.pressed === key ? PURPLE : active ? "#1a0630" : "#151515";
        ctx.strokeStyle = active ? PURPLE : "#444"; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.roundRect(bx, by, bw, bh, 6); ctx.fill(); ctx.stroke();
        ctx.fillStyle = active ? OK : TEXT; ctx.font = "12px sans-serif";
        ctx.textAlign = "center"; ctx.textBaseline = "middle";
        ctx.fillText(label, bx + bw / 2, by + bh / 2);
        ctx.restore();
    }
    draw(ctx, node, width, y) {
        this._y = y; this._w = Math.max(MIN_W, Number(width || node.size?.[0] || MIN_W));
        const x = 12, panelW = this._w - 24, top = y + 6;
        const running = !!node.properties?.tj_ifl_running;
        const c = node._tj_ifl_count;                 // {total, first, last} or null
        ctx.save();
        ctx.fillStyle = PANEL; ctx.strokeStyle = PURPLE; ctx.lineWidth = 1;
        ctx.beginPath(); ctx.roundRect(x, top, panelW, PANEL_H, 7); ctx.fill(); ctx.stroke();
        // big counter: images in the folder, or progress while running
        ctx.textBaseline = "alphabetic"; ctx.textAlign = "left";
        ctx.font = "bold 22px monospace"; ctx.fillStyle = running ? OK : "#ffffff";
        let big = "- images";
        if (running && node._tj_ifl_run) big = `${node._tj_ifl_run.n} / ${node._tj_ifl_run.of}`;
        else if (c) big = `${c.total} image${c.total === 1 ? "" : "s"}`;
        ctx.fillText(big, x + 10, top + 28);
        if (c) {
            ctx.font = "12px monospace"; ctx.fillStyle = TEXT; ctx.textAlign = "right";
            ctx.fillText(`range ${c.first} - ${c.last}`, x + panelW - 10, top + 26);
        }
        // progress bar
        const run = node._tj_ifl_run;
        const frac = running && run ? run.n / run.of : (node._tj_ifl_done ? 1 : 0);
        ctx.fillStyle = "#222"; ctx.beginPath(); ctx.roundRect(x + 10, top + 38, panelW - 20, 6, 3); ctx.fill();
        if (frac > 0) { ctx.fillStyle = PURPLE; ctx.beginPath(); ctx.roundRect(x + 10, top + 38, Math.max(6, (panelW - 20) * frac), 6, 3); ctx.fill(); }
        // status line
        ctx.font = "12px monospace"; ctx.textAlign = "left"; ctx.fillStyle = node._tj_ifl_color || TEXT;
        let text = node._tj_ifl_status || "";
        const maxW = panelW - 20;
        while (text.length > 4 && ctx.measureText(text).width > maxW) text = text.slice(0, -2);
        ctx.fillText(text === (node._tj_ifl_status || "") ? text : text + "...", x + 10, top + 62);
        const b = this._bounds(panelW);
        this._button(ctx, b, "start", running ? "Restart" : "Start", running);
        this._button(ctx, b, "stop", "Stop", false);
        ctx.restore();
    }
    mouse(event, pos, node) {
        const type = String(event?.type || "");
        const b = this._bounds(this._w - 24);
        const hit = k => { const [bx, by, bw, bh] = b[k]; return pos[0] >= bx && pos[0] <= bx + bw && pos[1] >= by && pos[1] <= by + bh; };
        const key = ["start", "stop"].find(hit) || "";
        if ((type === "pointerdown" || type === "mousedown") && key) { this.pressed = key; node.setDirtyCanvas?.(true, true); return true; }
        if ((type === "pointerup" || type === "mouseup") && this.pressed) {
            const p = this.pressed; this.pressed = "";
            if (key === p) { if (p === "start") startLoop(node); else stopLoop(node, "stopped", WARN); }
            node.setDirtyCanvas?.(true, true); return true;
        }
        return Boolean(this.pressed);
    }
}

// idle text: image count of the folder and the range that Start would run
function idleText(node) {
    const folder = findWidget(node, "folder")?.value ?? "";
    node._tj_ifl_count = null;
    if (!String(folder).trim()) return ["type a folder path above", WARN];
    const result = lookup(folder, !!findWidget(node, "include_subfolders")?.value, intValue(node, "subfolder_depth", 1));
    if (!result) return ["reading the folder...", TEXT];
    if (!result.success) return [result.error, WARN];
    const total = result.count;
    const first = Math.max(1, intValue(node, "start_at", 1));
    const endAt = intValue(node, "end_at", 0);
    const last = endAt <= 0 ? total : Math.min(endAt, total);
    if (total === 0) { node._tj_ifl_count = { total, first: 0, last: 0 }; return ["no images in the folder", WARN]; }
    node._tj_ifl_count = { total, first, last };
    if (first > last) return ["start_at is past the last image", WARN];
    return [`Start runs ${last - first + 1} image${last === first ? "" : "s"} in name order`, TEXT];
}

function refresh(node) {
    if (node.properties?.tj_ifl_running) return;      // the run keeps its own status line
    const key = [findWidget(node, "folder")?.value, intValue(node, "start_at", 1), intValue(node, "end_at", 0), !!findWidget(node, "include_subfolders")?.value, intValue(node, "subfolder_depth", 1)].join("|");
    if (node._tj_ifl_done) {                          // keep the "done" line until the settings change
        if (node._tj_ifl_doneKey === undefined) node._tj_ifl_doneKey = key;
        if (node._tj_ifl_doneKey === key) { idleText(node); node.setDirtyCanvas?.(true, true); return; }
        node._tj_ifl_done = false; node._tj_ifl_doneKey = undefined;
    }
    const [text, color] = idleText(node);
    if (node._tj_ifl_status !== text || node._tj_ifl_color !== color) setStatus(node, text, color);
    else node.setDirtyCanvas?.(true, true);
}

function stopLoop(node, text, color) {
    node.properties = node.properties || {};
    node.properties.tj_ifl_running = false;
    node._tj_ifl_pending = null;
    node._tj_ifl_run = null;
    setValue(node, "current", 0);
    if (text) setStatus(node, text, color);
}

function startLoop(node) {
    const folder = String(findWidget(node, "folder")?.value ?? "").trim();
    if (!folder) { setStatus(node, "set a folder first", WARN); return; }
    node.properties = node.properties || {};
    node.properties.tj_ifl_running = true;
    node._tj_ifl_pending = null;
    setValue(node, "current", Math.max(1, intValue(node, "start_at", 1)));
    node._tj_ifl_done = false; node._tj_ifl_run = null;
    setStatus(node, "starting...", OK);
    setTimeout(queuePromptSafe, 40);
}

function continueAfterRun(node) {
    if (!node.properties?.tj_ifl_running || !node._tj_ifl_pending) return;
    const info = node._tj_ifl_pending;
    node._tj_ifl_pending = null;
    if (info.position >= info.last) {
        stopLoop(node, `done - ${info.last - info.first + 1} image${info.last === info.first ? "" : "s"} (${info.first} to ${info.last})`, OK);
        node._tj_ifl_done = true; node._tj_ifl_doneKey = undefined;
        return;
    }
    setValue(node, "current", info.position + 1);
    setTimeout(queuePromptSafe, 80);
}

app.registerExtension({
    name: "TJ.ImageFolderLoader",
    async beforeRegisterNodeDef(nodeType, nodeData) {
        if (nodeData.name !== NODE_TYPE) return;

        const onNodeCreated = nodeType.prototype.onNodeCreated;
        nodeType.prototype.onNodeCreated = function () {
            const r = onNodeCreated?.apply(this, arguments);
            applyTheme(this);
            if (!this.title || this.title === this.type) this.title = "Image Folder Loader (TJ)";
            hideWidget(findWidget(this, "current"));
            this.properties = this.properties || {};
            this.properties.tj_ifl_running = false;
            if (!findWidget(this, "tj_image_folder_controls")) this.addCustomWidget(new FolderControlsWidget(this));
            this.onResize = function (size) { if (size[0] < MIN_W) size[0] = MIN_W; const h = this.computeSize()[1]; if (size[1] < h) size[1] = h; };
            setStatus(this, "type a folder path above", WARN);
            queueMicrotask(() => { const h = this.computeSize(); if (this.size[0] < MIN_W) this.size[0] = MIN_W; if (this.size[1] < h[1]) this.size[1] = h[1]; });
            if (!this._tj_ifl_timer) this._tj_ifl_timer = setInterval(() => refresh(this), POLL_MS);
            return r;
        };

        const onRemoved = nodeType.prototype.onRemoved;
        nodeType.prototype.onRemoved = function () {
            if (this._tj_ifl_timer) { clearInterval(this._tj_ifl_timer); this._tj_ifl_timer = null; }
            return onRemoved?.apply(this, arguments);
        };

        const onConfigure = nodeType.prototype.onConfigure;
        nodeType.prototype.onConfigure = function () {
            const r = onConfigure?.apply(this, arguments);
            hideWidget(findWidget(this, "current"));
            // a loaded workflow never starts in the middle of a run
            this.properties = this.properties || {};
            this.properties.tj_ifl_running = false;
            setValue(this, "current", 0);
            return r;
        };

        const onExecuted = nodeType.prototype.onExecuted;
        nodeType.prototype.onExecuted = function (message) {
            const r = onExecuted?.apply(this, arguments);
            const info = message?.tj_image_folder?.[0];
            if (info) {
                this._tj_ifl_pending = info;
                const n = info.position - info.first + 1, of = info.last - info.first + 1;
                if (this.properties?.tj_ifl_running) { this._tj_ifl_run = { n, of }; setStatus(this, `running - ${info.name}`, OK); }
                else setStatus(this, `loaded ${info.position}: ${info.name}`, TEXT);
            }
            return r;
        };
    },
    setup() {
        // a run finished (the frontend reports executing with node = null)
        api.addEventListener("executing", (event) => {
            const detail = event?.detail;
            const nodeId = detail?.node ?? detail;
            if (nodeId !== null && nodeId !== undefined) return;
            graphNodes().forEach(continueAfterRun);
        });
        api.addEventListener("status", (event) => {
            if (Number(event?.detail?.exec_info?.queue_remaining) !== 0) return;
            setTimeout(() => graphNodes().forEach(n => { if (n._tj_ifl_pending) continueAfterRun(n); }), 120);
        });
        // an error or a cancel ends the loop instead of leaving it half way
        api.addEventListener("execution_error", () => graphNodes().forEach(n => { if (n.properties?.tj_ifl_running) stopLoop(n, "stopped - the run failed", WARN); }));
        api.addEventListener("execution_interrupted", () => graphNodes().forEach(n => { if (n.properties?.tj_ifl_running) stopLoop(n, "stopped - cancelled", WARN); }));
    },
});
