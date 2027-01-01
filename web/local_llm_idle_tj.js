// ComfyUI Settings > TJ_NODE > Local LLM idle mode (core/local_llm_idle.py does the work, and reads these from the settings file)
import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";

const ID = "TJ_NODE.LocalLLMIdle.";
const TITLE = "Local LLM idle mode";
let ready = false;      // the page has loaded: a change from now on is the user's

function toast(severity, detail, life) {
    const message = { severity, summary: TITLE, detail, life };
    app.extensionManager?.toast?.add?.(message);
    return message;
}

async function report() {
    try {
        const r = await api.fetchApi("/tj_node/local_llm_idle");
        if (!r.ok) throw new Error("HTTP " + r.status);
        const { servers } = await r.json();
        const rows = Object.values(servers);
        const bad = rows.filter((s) => s.error);
        bad.forEach((s) => toast("warn", s.error, 12000));
        const found = rows.filter((s) => s.running && !s.error)
            .map((s) => s.label + ": " + (s.models.join(", ") || (s.held ? "idle while ComfyUI works" : "no model loaded")));
        if (found.length || !bad.length) toast("info", "On. " + (found.join(" / ") || "No local LLM server is running now."), 6000);
    } catch (e) {
        toast("warn", "Restart ComfyUI once to use this setting.", 8000);
    }
}

// ── the line at the bottom center: the same look and place as the LLM speed line of the ONE STUDIO nodes (shared/llm_live.js) ──

const EVENT = "tj_local_llm_idle";
const LINE = {
    unloading: (s) => `unloading · ${s} s`,
    waiting: (s) => `finishing its answer, the queue waits · ${s} s`,
    held: () => "unloaded while ComfyUI works",
    countdown: (s, d) => `queue finished, loading again in ${Math.max(0, d.seconds - s)} s`,
    loading: (s, d) => `loading${d.queue ? ", the queue waits" : ""} · ${s} s`,
    in_use: (s) => `answering an LLM node · ${s} s`,
    loaded: () => "loaded",
    retry: () => "could not be loaded, trying again",
};
let line = null;             // { detail, start }
let box = null;
const speedLines = new Map();       // LLM call -> until when ONE STUDIO shows its speed line at the same place

function show(detail) {
    line = LINE[detail.state] ? { detail, start: Date.now() - (detail.elapsed || 0) * 1000 } : null;
    render();
}

function render() {
    const now = Date.now();
    if (line?.detail.state === "loaded" && now - line.start > 5000) line = null;
    if (!line) {
        if (box) box.style.display = "none";
        return;
    }
    if (!box) {
        box = document.createElement("div");
        Object.assign(box.style, {
            position: "fixed", left: "50%", transform: "translateX(-50%)", zIndex: "10001", maxWidth: "min(720px, 90vw)",
            pointerEvents: "none", fontFamily: "ui-monospace, Menlo, Consolas, monospace", fontSize: "11px",
            background: "rgba(20,20,28,0.92)", borderRadius: "6px", padding: "4px 9px", whiteSpace: "nowrap",
            overflow: "hidden", textOverflow: "ellipsis",
        });
        document.body.appendChild(box);
    }
    const { state, label } = line.detail;
    box.textContent = `💤 ${label} · ${LINE[state](Math.round((now - line.start) / 1000), line.detail)}`;
    Object.assign(box.style, {
        display: "block", bottom: 12 + 31 * [...speedLines.values()].filter((until) => now < until).length + "px",
        color: state === "retry" ? "#ff9a9a" : state === "loaded" ? "#9be8a6" : "#e6e6f0",
        border: "1px solid " + (state === "retry" ? "#8a3a3a" : "#3a3a55"),
    });
}

async function current() {
    try {
        const r = await api.fetchApi("/tj_node/local_llm_idle/line");
        if (r.ok) show(await r.json());
    } catch (e) { /* the server is restarting */ }
}

function text(key, name, defaultValue, tooltip, order) {
    return { id: ID + key, name, category: ["TJ_NODE", TITLE, key], tooltip, type: "text", defaultValue, sortOrder: order };
}

app.registerExtension({
    name: "TJ.LocalLLMIdle",
    settings: [
        {
            id: ID + "Enabled",
            name: TITLE,
            category: ["TJ_NODE", TITLE, "Enabled"],
            tooltip: "Before every queue run, a model loaded in Basalt, LM Studio or Ollama on this PC is unloaded to free the VRAM. "
                + "It is loaded again 1 minute after the queue has finished.",
            type: "boolean",
            defaultValue: false,
            sortOrder: 100,
            onChange: (on, before) => {
                if (ready && on && before !== true) setTimeout(report, 500);   // the setting is being saved
            },
        },
        text("BasaltUrl", "Basalt address", "http://127.0.0.1:8080", "Only an address on this PC. Empty = leave Basalt alone.", 90),
        text("BasaltKeyFile", "Basalt API key file", "", "Full path of the text file that holds Basalt's API key. Only the path is stored. "
            + "Empty = the file set in the ONE STUDIO nodes, or the key saved by LLM (TJ).", 80),
        text("LMStudioUrl", "LM Studio address", "http://127.0.0.1:1234", "Only an address on this PC. Needs LM Studio 0.4 or newer with its server on. Empty = leave LM Studio alone.", 70),
        text("OllamaUrl", "Ollama address", "http://127.0.0.1:11434", "Only an address on this PC. Empty = leave Ollama alone.", 60),
    ],
    setup() {
        ready = true;
        api.addEventListener(EVENT, ({ detail }) => {
            if (detail?.state === "trouble") toast("warn", detail.text, 12000);
            else if (detail?.state) show(detail);
        });
        api.addEventListener("tj_llm_progress", ({ detail }) => {
            speedLines.set(detail?.call_id, Date.now() + (["done", "error"].includes(detail?.phase) ? 8000 : 60000));
            if (speedLines.size > 20) speedLines.delete(speedLines.keys().next().value);
        });
        api.addEventListener("reconnected", current);
        current();
        setInterval(render, 1000);
    },
});
