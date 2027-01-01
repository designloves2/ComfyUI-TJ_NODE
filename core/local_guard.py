# core/local_guard.py
"""The one check in front of TJ_NODE's routes that touch this PC (files, saved keys, shortcuts).

Three things are refused:
  - a caller on another computer (the connection does not come from this PC),
  - another web site open in the user's browser (its Origin is not the address of this page),
  - a web site whose own name was pointed at 127.0.0.1 (DNS rebinding). Its Origin and Host agree, so only the name gives
    it away: the Host must be an IP address, a name without a dot (localhost, this PC's name) or a name the user allowed.

A tunnel (cloudflared etc.) connects from this PC under its public name. That name is allowed by adding it to
"allowed_origins" in <ComfyUI user folder>/tj_reflib.json: {"allowed_origins": ["https://comfy.example.com"]}"""
import ipaddress
import json
import os
from urllib.parse import urlsplit

import folder_paths


def config_path():
    return os.path.join(folder_paths.get_user_directory(), "tj_reflib.json")


def allowed_origins():
    """The user's extra web addresses, lower case and without a slash at the end; none by default."""
    try:
        with open(config_path(), "r", encoding="utf-8") as f:
            listed = json.load(f).get("allowed_origins") or []
        return [str(o).strip().rstrip("/").lower() for o in listed] if isinstance(listed, list) else []
    except (OSError, ValueError, AttributeError):
        return []


def is_loopback(address):
    try:
        ip = ipaddress.ip_address(address or "")
    except ValueError:
        return False
    return (getattr(ip, "ipv4_mapped", None) or ip).is_loopback


def _name(netloc):
    """The name or address of "host:port", "" when it is not one."""
    try:
        return (urlsplit("//" + netloc).hostname or "").rstrip(".").lower()
    except ValueError:
        return ""


def _host_ok(host, this_pc_only):
    name = _name(host)
    if name == "localhost" or is_loopback(name):
        return True
    if this_pc_only or not name:
        return False
    try:
        ipaddress.ip_address(name)
        return True                     # an address cannot be pointed somewhere else
    except ValueError:
        pass
    return "." not in name or name in {_name(urlsplit(o).netloc) for o in allowed_origins()}


def refusal(request, this_pc_only=False, listed_origins=False):
    """None when the request may go on, else the reason.
    this_pc_only: only a page opened as localhost / 127.0.0.1, whatever the user allowed.
    listed_origins: pages of the allowed addresses may call from their own address (cross-origin)."""
    if not is_loopback(request.remote):
        return "Local (loopback) requests only."
    host = request.headers.get("Host", "")
    if not _host_ok(host, this_pc_only):
        if this_pc_only:
            return "This only works in a page opened as http://127.0.0.1 or http://localhost on the PC that runs ComfyUI."
        return (f"The address {_name(host) or '(none)'} is not allowed. To allow it, add it to \"allowed_origins\" in {config_path()}, "
                f"for example {{\"allowed_origins\": [\"https://{_name(host) or 'comfy.example.com'}\"]}}")
    origin = (request.headers.get("Origin") or request.headers.get("Referer") or "").lower()
    if origin and origin.split("://", 1)[-1].split("/", 1)[0] != host.lower():
        if not (listed_origins and "/".join(origin.split("/", 3)[:3]) in allowed_origins()):
            return "Cross-origin requests are not allowed."
    return None
