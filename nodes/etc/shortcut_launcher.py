# nodes/etc/shortcut_launcher.py
import os
import sys
import webbrowser
from aiohttp import web
from server import PromptServer

from ...core.local_guard import refusal


def _local_only(request):
    """This route starts files and apps on the PC that runs ComfyUI, so it only answers ComfyUI's own page opened on that
    PC as localhost / 127.0.0.1: no other computer, no other web site, no tunnel address (core/local_guard.py). The header
    is set by web/shortcut_launcher.js; a page of another site cannot send it. None = allowed, else the response."""
    reason = refusal(request, this_pc_only=True)
    if reason is None and request.headers.get("X-TJ-Shortcut") != "1":
        reason = "Reload the page (F5) and try again."
    if reason is None:
        return None
    return web.json_response({"ok": False, "error": "blocked", "message": reason}, status=403)


class TJShortcutLauncher:
    CATEGORY = " ✨ TJ_Node/Utility"
    RETURN_TYPES = ()
    FUNCTION = "run"
    OUTPUT_NODE = True

    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {}}

    def run(self):
        return {}


def _is_url(target: str) -> bool:
    t = (target or "").strip().lower()
    return t.startswith("http://") or t.startswith("https://")


@PromptServer.instance.routes.post("/tj/shortcut/open")
async def tj_shortcut_open(request):
    blocked = _local_only(request)
    if blocked is not None:
        return blocked
    try:
        data = await request.json()
        target = (data.get("target") or "").strip()

        if not target:
            return web.json_response({"ok": False, "error": "Empty target"}, status=400)

        if _is_url(target):
            webbrowser.open(target, new=2)
            return web.json_response({"ok": True, "type": "url", "message": f"Opening {target} in your browser (local)."})

        path = os.path.expandvars(os.path.expanduser(target))
        path = os.path.normpath(path)

        if not os.path.exists(path):
            return web.json_response({"ok": False, "error": "not_found", "message": f"Path not found: {path}", "path": path}, status=404)

        if os.name == "nt":
            os.startfile(path)  # type: ignore[attr-defined]
        else:
            import subprocess
            opener = "open" if sys.platform == "darwin" else "xdg-open"
            subprocess.Popen([opener, path])

        return web.json_response({"ok": True, "type": "path", "message": f"Opening locally: {path}"})
    except Exception as e:
        return web.json_response({"ok": False, "error": str(e)}, status=500)
