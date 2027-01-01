// web/llm_chat_tj.js
// LLM Chat (TJ): a chat window to connect to LLM (TJ) (its text output -> text here). The conversation is JSON in the hidden "messages" widget, so it is saved with the workflow.
// A message queues only this node and with it the LLM; the answer comes back in the tj_llm_chat event, its text while it is written in tj_llm_progress.

import { app } from "../../scripts/app.js";
import { api } from "../../scripts/api.js";
import { el, findW, setHidden } from "./tj_llm_model_ui.js";
import { setupWireless } from "./custom_llm_tj.js";

const NODE = "TJ_LLMChat";
const LLM_NODE = "TJ_CustomLLM";
const PANEL = "llm_chat_panel";
const FIRST_SIZE = [400, 868];        // of a new LLM (TJ), to stand next to it
const GAP = 40;
const PANEL_HEIGHT = 440;
const BRAND = "#7612DA";              // TJ_NODE purple, as in the node titles
const DRAFT_HEIGHT = 108;             // of the message box until the user drags the line above it
const NOT_CONNECTED = "Connect text to the text output of LLM (TJ) first.";
const DRAFT_MIN = 40, LIST_MIN = 80;
const ACTION = "flex:none;border:0;border-radius:7px;padding:6px 12px;background:#262729;color:#fff;font-family:inherit;font-size:13px;font-weight:600;line-height:1.4;cursor:pointer;";
const LINK = "flex:none;background:none;border:0;padding:0;color:#c9a6ff;font:inherit;cursor:pointer;white-space:nowrap;";
const chats = new Set();              // the chat of every node on the page
const answers = new Map();            // message id -> answer, for a node that is not on the page when it arrives (another workflow tab)

const newId = () => "chat-" + Date.now().toString(36) + "-" + Math.random().toString(36).slice(2, 10);

async function getJson(path) {
    try {
        const r = await api.fetchApi(path, { cache: "no-store" });
        return r.ok ? await r.json() : null;
    } catch (_) { return null; }      // the server is restarting
}

function post(path, body) {
    return api.fetchApi(path, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) }).catch(() => null);
}

// {id, running} of the queued job that carries a message, null when there is none, undefined when the server does not answer
async function jobOf(messageId) {
    const queue = await getJson("/queue");
    if (!queue) return undefined;
    for (const [list, running] of [[queue.queue_running, true], [queue.queue_pending, false]]) {
        const job = (list || []).find((j) => JSON.stringify(j[2] || {}).includes(messageId));
        if (job) return { id: job[1], running };
    }
    return null;
}

// an answer that arrived while the page was being reloaded
async function answerInHistory(messageId) {
    for (const run of Object.values((await getJson("/history?max_items=20")) || {})) {
        for (const out of Object.values(run.outputs || {})) {
            const found = (out.tj_chat || []).find((a) => a.id === messageId);
            if (found) return found;
        }
    }
    return null;
}

// "12:5" for a node inside subgraphs, as the queue names it
function executionId(node) {
    const find = (graph, path) => {
        for (const n of graph?._nodes || graph?.nodes || []) {
            if (n === node) return [...path, n.id].join(":");
            const inside = n.subgraph && find(n.subgraph, [...path, n.id]);
            if (inside) return inside;
        }
        return "";
    };
    return find(app.rootGraph || app.graph?.rootGraph || app.graph, []) || String(node.id);
}

// the node behind the text input; not followed through reroutes, Get nodes and subgraphs (the queue does that)
function sourceOf(node) {
    const link = node.inputs?.find((i) => i.name === "text")?.link;
    if (link == null) return null;
    const l = node.graph?.getLink ? node.graph.getLink(link) : node.graph?.links?.[link];
    return (l && node.graph.getNodeById(l.origin_id)) || {};
}

// A chat the user has just added stands to the right of an LLM (TJ) without one (the nearest, or the one it was pulled from).
function placeBesideLlm(node) {
    const nodes = (node.graph?._nodes || []).filter((n) => n !== node);
    const chatOf = (llm) => nodes.some((n) => n.type === NODE && sourceOf(n) === llm);
    const far = (n) => Math.hypot(n.pos[0] + n.size[0] - node.pos[0], n.pos[1] - node.pos[1]);
    const source = sourceOf(node);
    const llm = source?.type === LLM_NODE ? source : nodes.filter((n) => n.type === LLM_NODE && !chatOf(n)).sort((a, b) => far(a) - far(b))[0];
    if (!llm) return;
    const title = globalThis.LiteGraph?.NODE_TITLE_HEIGHT || 30, y = llm.pos[1];
    let x = llm.pos[0] + llm.size[0] + GAP;
    for (let i = 0; i < 50; i++) {                            // past what already stands there
        const other = nodes.find((n) => n.pos[0] < x + node.size[0] && n.pos[0] + n.size[0] > x && n.pos[1] - title < y + node.size[1] && n.pos[1] + n.size[1] > y - title);
        if (!other) break;
        x = other.pos[0] + other.size[0] + GAP;
    }
    node.pos = [x, y];
    app.canvas?.setDirty(true, true);
}

async function copyText(text) {
    try { await navigator.clipboard.writeText(text); return true; } catch (_) { /* no permission, or not https */ }
    const box = el("textarea", "position:fixed;opacity:0;", { value: text });
    document.body.append(box);
    box.select();
    const ok = document.execCommand("copy");
    box.remove();
    return ok;
}

// asks for a second click instead of a dialog
function twoClicks(button, question, action) {
    const label = button.textContent;
    let timer = null;
    const calm = () => { clearTimeout(timer); timer = null; button.textContent = label; };
    button.addEventListener("click", () => {
        if (timer) { calm(); action(); return; }
        button.textContent = question;
        timer = setTimeout(calm, 4000);
    });
}

class Chat {
    constructor(node) {
        this.node = node;
        this.waiting = null;          // {id, since, started, live, tokens, thinking}: the message that is being answered
        this.error = "";
        this.build();
        this.render();
    }

    get messages() {
        try {
            const list = JSON.parse(findW(this.node, "messages")?.value || "[]");
            return Array.isArray(list) ? list.filter((m) => m && typeof m.content === "string") : [];
        } catch (_) { return []; }
    }

    set messages(list) {
        const w = findW(this.node, "messages");
        if (w) w.value = JSON.stringify(list);
        app.canvas?.setDirty(true, true);
    }

    build() {
        const root = el("div", "display:flex;flex-direction:column;width:100%;height:100%;box-sizing:border-box;background:#353535;border-radius:6px;" +
            "color:#fff;font:14px/1.5 Inter,'Noto Sans KR','Malgun Gothic',sans-serif;");
        this.list = el("div", `flex:1 1 ${LIST_MIN}px;min-height:${LIST_MIN}px;` + "overflow-y:auto;scrollbar-color:#000 #2b2b2b;padding:12px;display:flex;flex-direction:column;gap:14px;" +
            "user-select:text;cursor:auto;");
        // what is going on, else the model that answers
        this.status = el("div", "flex:none;padding:4px 12px 2px;font-size:12px;white-space:pre-wrap;overflow-wrap:anywhere;max-height:70px;overflow-y:auto;");

        const grip = el("div", "flex:none;height:11px;cursor:ns-resize;display:flex;align-items:center;touch-action:none;",
            { title: "Drag to change the height of the message box (double-click = default)" });
        grip.append(el("div", "width:100%;height:1px;background:#ccc;"));
        this.row = el("div", `display:flex;min-height:${DRAFT_MIN}px;margin:4px 12px 0;`);
        this.fitDraft();
        grip.addEventListener("pointerdown", (e) => {
            e.preventDefault();
            grip.setPointerCapture(e.pointerId);
            const startY = e.clientY, start = this.row.offsetHeight, most = start + this.list.offsetHeight - LIST_MIN;
            const scale = this.row.getBoundingClientRect().height / start || 1;       // the canvas zoom
            const move = (ev) => {
                this.node.properties.tj_chat_draft_height = Math.round(Math.min(most, Math.max(DRAFT_MIN, start - (ev.clientY - startY) / scale)));
                this.fitDraft();
            };
            const up = () => {
                grip.removeEventListener("pointermove", move);
                app.canvas?.setDirty(true, true);
            };
            grip.addEventListener("pointermove", move);
            grip.addEventListener("lostpointercapture", up, { once: true });
        });
        grip.addEventListener("dblclick", () => { delete this.node.properties.tj_chat_draft_height; this.fitDraft(); });
        this.draft = el("textarea", "flex:1;min-width:0;height:100%;box-sizing:border-box;resize:none;padding:8px 11px;border:0;border-radius:7px;outline:none;" +
            "scrollbar-color:#000 #262729;background:#262729;color:#fff;font:inherit;", { placeholder: "Message..." });
        this.row.append(this.draft);
        this.draft.addEventListener("input", () => this.paintSend());

        const bottom = el("div", "flex:none;display:flex;gap:7px;align-items:center;padding:8px 12px 10px;");
        this.resetButton = el("button", ACTION, { textContent: "Reset", title: "Delete the whole conversation" });
        twoClicks(this.resetButton, "Delete all?", () => this.clear());
        this.sendButton = el("button", ACTION);
        this.sendButton.addEventListener("click", () => (this.waiting ? this.stop() : this.send()));
        bottom.append(el("div", "flex:1;min-width:0;font-size:11px;color:#9a9a9a;", { textContent: "Enter to send · Shift+Enter for a new line" }),
            this.resetButton, this.sendButton);
        root.append(this.list, this.status, grip, this.row, bottom);

        this.draft.addEventListener("keydown", (e) => {
            if (e.key === "Enter" && !e.shiftKey && !e.isComposing && e.keyCode !== 229) { e.preventDefault(); if (!this.waiting) this.send(); }
        });
        // typing, selecting and scrolling belong to the chat, not to the canvas
        for (const name of ["keydown", "keyup", "paste", "copy", "cut", "pointerdown", "contextmenu"]) root.addEventListener(name, (e) => e.stopPropagation());
        this.list.addEventListener("wheel", (e) => { if (!e.ctrlKey && this.list.scrollHeight > this.list.clientHeight) e.stopPropagation(); });
        this.draft.addEventListener("wheel", (e) => { if (!e.ctrlKey && this.draft.scrollHeight > this.draft.clientHeight) e.stopPropagation(); });

        const panel = this.node.addDOMWidget(PANEL, "tj_llm_chat", root, { serialize: false });
        delete panel.computeSize;
        panel.computeLayoutSize = () => ({ minHeight: PANEL_HEIGHT, minWidth: 320 });
    }

    fitDraft() { this.row.style.flex = `0 1 ${Number(this.node.properties?.tj_chat_draft_height) || DRAFT_HEIGHT}px`; }

    // ── what is on the screen ──

    entry(message, mine, isLast) {
        const box = el("div", "flex:none;border-left:2px solid #fff;padding-left:11px;");
        const text = el("div", "white-space:pre-wrap;overflow-wrap:anywhere;", { textContent: message.content });
        box.append(el("div", "font-size:12px;color:#9a9a9a;", { textContent: mine ? "You" : "Assistant" }), text);
        if (mine || !message.id) return box;
        const foot = el("div", "display:flex;flex-wrap:wrap;gap:2px 10px;margin-top:3px;font-size:11px;color:#9a9a9a;");
        const copy = el("button", LINK, { textContent: "Copy" });
        copy.addEventListener("click", async () => {
            copy.textContent = (await copyText(message.content)) ? "Copied" : "Copy failed";
            setTimeout(() => { copy.textContent = "Copy"; }, 1500);
        });
        foot.append(copy);
        if (isLast) {
            const again = el("button", LINK, { textContent: "Regenerate", title: "Replace this answer with a new one" });
            again.addEventListener("click", () => this.regenerate());
            foot.append(again);
        }
        const seen = message.images ? ` · ${message.images} image${message.images > 1 ? "s" : ""}` : "";
        foot.append(el("span", "", { textContent: (message.info || "") + seen + (message.cut ? " · cut off at max_tokens" : "") }));
        box.append(foot);
        return box;
    }

    paintSend() {
        const ready = !this.waiting && !!this.draft.value.trim();
        this.sendButton.textContent = this.waiting ? "Stop" : "Send";
        this.sendButton.style.background = this.waiting ? "#8a2f2f" : ready ? BRAND : "#2c2d2f";
        this.sendButton.style.color = this.waiting || ready ? "#fff" : "#777";
    }

    render() {
        const messages = this.messages, last = messages[messages.length - 1];
        const items = messages.map((m, i) => this.entry(m, m.role === "user", !this.waiting && i === messages.length - 1));
        this.liveEntry = null;
        if (this.waiting) {
            this.liveEntry = this.entry({ content: this.waiting.live }, false);
            this.liveEntry.style.display = this.waiting.live ? "" : "none";
            items.push(this.liveEntry);
        } else if (last?.role === "user") {
            const retry = el("button", ACTION + "align-self:flex-start;", { textContent: "Ask again", title: "Send the last message again" });
            retry.addEventListener("click", () => this.ask());
            items.push(retry);
        }
        if (!items.length) items.push(el("div", "color:#9a9a9a;margin:auto;text-align:center;", { textContent: "Connect text to the text output of LLM (TJ), then write a message." }));
        this.list.replaceChildren(...items);
        this.list.scrollTop = this.list.scrollHeight;
        this.resetButton.disabled = !!this.waiting || !messages.length;
        this.resetButton.style.color = this.resetButton.disabled ? "#777" : "#fff";
        this.paintSend();
        this.tick();
    }

    tick() {
        const w = this.waiting;
        if (!w) {
            const llm = sourceOf(this.node), v = (name) => llm && findW(llm, name)?.value, backend = v("backend");
            const model = backend === "GGUF / llama.cpp" ? v("gguf_model") : backend === "ComfyUI TextGenerate" ? v("text_encoder_name") : v("model");
            if (llm && this.error === NOT_CONNECTED) this.error = "";
            this.status.textContent = this.error || (!llm ? "Not connected to LLM (TJ)" : llm.type === LLM_NODE ? `${backend} · ${model || "no model"}` : "Connected");
            this.status.style.color = this.error ? "#ff9a9a" : llm ? "#fff" : BRAND;
            this.status.style.fontWeight = this.error || llm ? "" : "700";
            return;
        }
        this.status.style.color = "#fff";
        this.status.style.fontWeight = "";
        const seconds = Math.round((Date.now() - w.since) / 1000);
        this.status.textContent = !w.started ? `Waiting in the queue · ${seconds} s`
            : `${w.live ? "Writing" : w.thinking ? "Thinking" : "Waiting for the model"} · ${seconds} s` + (w.tokens ? ` · ${w.tokens} tokens` : "");
    }

    // ── what is said ──

    send() {
        const text = this.draft.value.trim();
        if (!text || this.waiting || !this.connected()) return;
        this.draft.value = "";
        this.messages = [...this.messages, { id: newId(), role: "user", content: text }];
        this.ask();
    }

    connected() {
        if (sourceOf(this.node)) return true;
        this.error = NOT_CONNECTED;
        this.tick();
        return false;
    }

    regenerate() {
        const messages = this.messages;
        if (this.waiting || messages[messages.length - 1]?.role !== "assistant" || !this.connected()) return;
        this.messages = messages.slice(0, -1);
        this.ask();
    }

    clear() {
        if (this.waiting) return;
        this.messages = [];
        this.error = "";
        this.render();
    }

    wait(id, started = false) {
        this.error = "";
        this.waiting = { id, since: Date.now(), started, live: "", raw: "", tokens: 0, thinking: false };
        this.render();
    }

    async ask() {
        const messages = this.messages, last = messages[messages.length - 1];
        if (this.waiting || last?.role !== "user" || !this.connected()) return;
        last.id = newId();                        // a new question for the cache too, when it is asked again
        this.messages = messages;
        this.wait(last.id);
        try { await app.queuePrompt(0, 1, [executionId(this.node)]); } catch (e) { console.error("[TJ LLM Chat]", e); }
        setTimeout(() => this.check(), 1500);
    }

    async stop() {
        const id = this.waiting?.id;
        const job = id && (await jobOf(id));
        if (!job) return this.check();
        if (job.running) return void post("/interrupt", { prompt_id: job.id });      // the node reports that it has stopped
        await post("/queue", { delete: [job.id] });
        this.stopped(id);
    }

    // What was written so far stays as the answer; a question without any goes back into the box. Otherwise the next message would ask it again.
    stopped(id) {
        const w = this.waiting, messages = this.messages;
        if (w?.id !== id) return;
        if (w.live) return void this.take({ id, text: w.live, info: "stopped" });
        if (!this.draft.value.trim()) {
            this.draft.value = messages[messages.length - 1].content;
            this.messages = messages.slice(0, -1);
        }
        this.fail(id, "Stopped.");
    }

    fail(id, text) {
        if (this.waiting?.id !== id) return;
        this.waiting = null;
        this.error = text;
        this.render();
    }

    take(answer) {
        const messages = this.messages, last = messages[messages.length - 1];
        if (last?.role !== "user" || last.id !== answer.id) return false;
        const { id, text, info, images, cut } = answer;
        this.messages = [...messages, { id, role: "assistant", content: text, info, ...(images && { images }), ...(cut && { cut }) }];
        this.waiting = null;
        this.error = "";
        this.render();
        return true;
    }

    // Is the last message still on its way? Called when the queue has run empty, and for a workflow that was just opened.
    async check() {
        const messages = this.messages, last = messages[messages.length - 1];
        if (last?.role !== "user") return;
        const { id } = last, known = answers.get(id);
        if (known) return void this.take(known);
        const job = await jobOf(id);
        if (job === undefined) return void setTimeout(() => this.node.graph && this.check(), 3000);
        if (job) { if (this.waiting?.id !== id) this.wait(id, job.running); return; }
        const found = answers.get(id) || (await answerInHistory(id));
        if (found) this.take(found);
        else this.fail(id, "No answer: the message was not run. See the error above, or press Ask again.");
    }

    onState(d) {
        if (d.state === "start") {
            if (this.waiting?.id !== d.id) this.wait(d.id, true);
            this.waiting.started = true;
            this.tick();
        } else if (d.state === "done") this.take(d);
        else if (d.state === "stopped") this.stopped(d.id);
        else this.fail(d.id, d.error || "The model gave no answer.");
    }

    onProgress(d) {
        const w = this.waiting;
        if (!w || d.phase === "done" || d.phase === "error") return;
        w.raw += d.delta || "";
        w.tokens = d.output_tokens || 0;
        w.thinking = d.phase === "thinking";
        const end = Math.max(w.raw.lastIndexOf("</think>") + 8, 0);
        w.live = w.thinking ? "" : (end > 7 ? w.raw.slice(end) : w.raw).trimStart();
        if (this.liveEntry) {
            const atEnd = this.list.scrollHeight - this.list.scrollTop - this.list.clientHeight < 40;
            this.liveEntry.children[1].textContent = w.live;
            this.liveEntry.style.display = w.live ? "" : "none";
            if (atEnd) this.list.scrollTop = this.list.scrollHeight;
        }
        this.tick();
    }
}

const lastId = (chat) => { const m = chat.messages; return m[m.length - 1]?.role === "user" ? m[m.length - 1].id : null; };

app.registerExtension({
    name: "TJ.LLMChat",
    setup() {
        api.addEventListener("tj_llm_chat", ({ detail }) => {
            if (!detail?.id) return;
            if (detail.state === "done") {
                answers.set(detail.id, detail);
                if (answers.size > 50) answers.delete(answers.keys().next().value);
            }
            for (const chat of chats) if (lastId(chat) === detail.id) chat.onState(detail);
        });
        api.addEventListener("tj_llm_progress", ({ detail }) => {
            for (const chat of chats) if (chat.waiting && chat.waiting.id === detail?.call_id) chat.onProgress(detail);
        });
        const checkWaiting = () => setTimeout(() => { for (const chat of chats) if (chat.waiting) chat.check(); }, 1000);
        api.addEventListener("status", ({ detail }) => { if (detail?.exec_info?.queue_remaining === 0) checkWaiting(); });
        api.addEventListener("reconnected", checkWaiting);
        setInterval(() => { for (const chat of chats) chat.tick(); }, 1000);
    },
    async nodeCreated(node) {
        if ((node.comfyClass || node.type) !== NODE) return;
        if (!node.properties) node.properties = {};
        setupWireless(node, ["text"], { inputName: "text", defaultType: "STRING" });
        setHidden(findW(node, "messages"), true);
        const chat = new Chat(node);
        chats.add(chat);
        node.setSize([...FIRST_SIZE]);

        const onConfigure = node.onConfigure;
        let placed = false;           // also true for a loaded or pasted node, which keeps its own place
        const onAdded = node.onAdded;
        node.onAdded = function () {
            const r = onAdded?.apply(this, arguments);
            const place = () => {
                if (placed || !this.graph) return;
                if (this.flags?.ghost) return void setTimeout(place, 50);      // still hanging at the mouse
                placed = true;
                placeBesideLlm(this);
            };
            setTimeout(place, 0);
            return r;
        };
        node.onConfigure = function () {
            placed = true;
            onConfigure?.apply(this, arguments);
            chat.fitDraft();
            chat.render();
            requestAnimationFrame(() => {
                chat.check();
                const gw = findW(this, "get_name");
                this._tjUpdateGetReceiverOptions?.();
                if (gw?.value && gw.value !== "(none)") this._tjConnectGetReceiver?.(gw.value);
            });
        };
        const onRemoved = node.onRemoved;
        node.onRemoved = function () { chats.delete(chat); return onRemoved?.apply(this, arguments); };
        const onDraw = node.onDrawForeground;
        node.onDrawForeground = function () { this._tjUpdateGetReceiverOptions?.(); return onDraw?.apply(this, arguments); };
    },
});
