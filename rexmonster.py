#!/usr/bin/env python3
"""
RexMonster — your own Skydive-style computer agent.
Talk or type, RexMonster sees your screen and operates mouse + keyboard.
Works on Windows, Linux, macOS. Control it from your phone on the same Wi-Fi.

AI brain: bring your own OpenAI / Claude / Gemini API key (vision model).
No key? Manual remote mode still works (touchpad, click, type from phone).

Safety: risky actions (delete, send, pay, shutdown...) always ask first.
Press the big STOP button or Ctrl+C to stop instantly.
"""
import base64, io, json, os, platform, re, secrets, socket, subprocess, sys, threading, time, urllib.request
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

PORT = 8765
TOKEN = secrets.token_hex(4)
STATE = {"running": False, "stop": False, "log": [], "provider": "", "key": "", "model": "", "speed": 0.3, "teach": False, "instructions": "", "pointer": None}
RISKY = re.compile(r"\b(delete|remove|send|pay|buy|purchase|shutdown|restart|format|uninstall|transfer|password)\b", re.I)

try:
    import pyautogui
    pyautogui.FAILSAFE = True  # slam mouse to top-left corner to abort
    HAS_GUI = True
except Exception:
    pyautogui = None
    HAS_GUI = False

def log(msg):
    STATE["log"].append({"t": time.strftime("%H:%M:%S"), "msg": str(msg)[:300]})
    STATE["log"] = STATE["log"][-80:]
    print("[RexMonster]", msg)

def screenshot_b64():
    """Return (base64 jpeg, width, height) or (None,0,0)."""
    try:
        if HAS_GUI:
            img = pyautogui.screenshot()
        else:
            from PIL import ImageGrab
            img = ImageGrab.grab()
        w, h = img.size
        img.thumbnail((1280, 1280))
        buf = io.BytesIO()
        img.convert("RGB").save(buf, "JPEG", quality=70)
        return base64.b64encode(buf.getvalue()).decode(), w, h
    except Exception as e:
        log(f"Screenshot failed: {e}")
        return None, 0, 0

def do_action(a, sw, sh):
    """Execute one action dict. Coordinates are 0-1000 relative."""
    if not HAS_GUI:
        raise RuntimeError("pyautogui not installed — run the installer first")
    t = a.get("type")
    if t in ("click","double_click","right_click","move"):
        STATE["pointer"] = {"x": a.get("x",500), "y": a.get("y",500), "label": a.get("label",""), "t": time.time()}
    if STATE["teach"] and t in ("click","double_click","right_click","type","press","hotkey"):
        log(f"🎓 Teach mode: would {t} here — {a.get('label','')}")
        return
    x = int(a.get("x", 500) / 1000 * sw); y = int(a.get("y", 500) / 1000 * sh)
    if t == "click": pyautogui.click(x, y)
    elif t == "double_click": pyautogui.doubleClick(x, y)
    elif t == "right_click": pyautogui.rightClick(x, y)
    elif t == "move": pyautogui.moveTo(x, y, duration=STATE["speed"])
    elif t == "type": pyautogui.typewrite(str(a.get("text", "")), interval=0.02)
    elif t == "press": pyautogui.press(str(a.get("key", "enter")).lower())
    elif t == "hotkey": pyautogui.hotkey(*[k.lower() for k in a.get("keys", [])])
    elif t == "scroll": pyautogui.scroll(int(a.get("amount", -5)), x=x, y=y)
    elif t == "wait": time.sleep(min(float(a.get("seconds", 1)), 10))
    elif t == "open":
        target = str(a.get("target", ""))
        if platform.system() == "Windows": os.startfile(target)  # noqa
        elif platform.system() == "Darwin": subprocess.Popen(["open", target])
        else: subprocess.Popen(["xdg-open", target])
    else:
        raise ValueError(f"Unknown action {t}")
    log(f"▶ {t} {a.get('text','') or a.get('key','') or a.get('target','')}".strip())

SYSTEM = """You are RexMonster, a computer-control agent. You see a screenshot and a user command.
Reply ONLY with JSON: {"thought":"short","actions":[...],"done":false}
Actions (x,y are 0-1000 relative to screen):
{"type":"click","x":500,"y":500} {"type":"double_click",...} {"type":"right_click",...}
{"type":"type","text":"hello"} {"type":"press","key":"enter"} {"type":"hotkey","keys":["ctrl","s"]}
{"type":"scroll","x":500,"y":500,"amount":-5} {"type":"wait","seconds":1}
{"type":"open","target":"notepad"} {"type":"move","x":..,"y":..,"label":"why"} Add "label" to click/move actions explaining the target.
Give at most 3 actions per reply. Set done=true when the command is complete.
If you must delete/send/pay anything, set done=false and thought starting with CONFIRM:."""

def ai_plan(command, img_b64):
    command = (STATE["instructions"] + "\n" + command) if STATE["instructions"] else command
    """Ask the vision model for next actions. Returns dict."""
    provider, key, model = STATE["provider"], STATE["key"], STATE["model"]
    if provider == "openai":
        url = "https://api.openai.com/v1/chat/completions"
        body = {"model": model or "gpt-4o-mini", "messages": [
            {"role": "system", "content": SYSTEM},
            {"role": "user", "content": [
                {"type": "text", "text": command},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{img_b64}"}}]}]}
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json"}
    elif provider == "claude":
        url = "https://api.anthropic.com/v1/messages"
        body = {"model": model or "claude-sonnet-4-5", "max_tokens": 800, "system": SYSTEM,
                "messages": [{"role": "user", "content": [
                    {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg", "data": img_b64}},
                    {"type": "text", "text": command}]}]}
        headers = {"x-api-key": key, "anthropic-version": "2023-06-01", "Content-Type": "application/json"}
    elif provider == "gemini":
        m = model or "gemini-2.0-flash"
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{m}:generateContent"
        body = {"systemInstruction": {"parts": [{"text": SYSTEM}]},
                "contents": [{"parts": [{"text": command},
                    {"inlineData": {"mimeType": "image/jpeg", "data": img_b64}}]}]}
        headers = {"x-goog-api-key": key, "Content-Type": "application/json"}
    else:
        raise RuntimeError("No AI key set — add OpenAI/Claude/Gemini key in Settings, or use Manual remote")
    req = urllib.request.Request(url, data=json.dumps(body).encode(), headers=headers)
    with urllib.request.urlopen(req, timeout=90) as r:
        data = json.load(r)
    if provider == "openai": text = data["choices"][0]["message"]["content"]
    elif provider == "claude": text = data["content"][0]["text"]
    else: text = data["candidates"][0]["content"]["parts"][0]["text"]
    m = re.search(r"\{.*\}", text, re.S)
    return json.loads(m.group(0)) if m else {"thought": text[:200], "actions": [], "done": True}

def run_command(command, confirmed=False):
    STATE["running"] = True; STATE["stop"] = False
    try:
        if RISKY.search(command) and not confirmed:
            log("⚠ Risky command — waiting for your confirmation")
            return {"need_confirm": True}
        for step in range(10):
            if STATE["stop"]:
                log("⛔ Stopped by user"); break
            img, sw, sh = screenshot_b64()
            if not img:
                return {"error": "Could not capture screen"}
            plan = ai_plan(command, img)
            log("🧠 " + str(plan.get("thought", ""))[:160])
            if str(plan.get("thought", "")).startswith("CONFIRM:") and not confirmed:
                return {"need_confirm": True, "thought": plan["thought"]}
            for a in plan.get("actions", [])[:3]:
                if STATE["stop"]: break
                do_action(a, sw, sh)
                time.sleep(0.6)
            if plan.get("done"):
                log("✅ Done"); break
        return {"ok": True}
    except Exception as e:
        log(f"❌ {e}")
        return {"error": str(e)}
    finally:
        STATE["running"] = False

UI = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui.html"), encoding="utf-8").read() \
    if os.path.exists(os.path.join(os.path.dirname(os.path.abspath(__file__)), "ui.html")) else "<h1>RexMonster</h1>"

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def _json(self, obj, code=200):
        b = json.dumps(obj).encode()
        self.send_response(code); self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)
    def _auth(self):
        return self.headers.get("X-Token") == TOKEN or f"token={TOKEN}" in self.path
    def do_GET(self):
        if self.path.startswith("/api/screen"):
            if not self._auth(): return self._json({"error": "bad token"}, 403)
            img, w, h = screenshot_b64()
            return self._json({"img": img, "w": w, "h": h})
        if self.path.startswith("/api/status"):
            return self._json({"os": platform.system(), "gui": HAS_GUI, "running": STATE["running"],
                               "provider": STATE["provider"], "teach": STATE["teach"], "pointer": STATE["pointer"], "log": STATE["log"][-25:]})
        body = UI.encode()
        self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body))); self.end_headers(); self.wfile.write(body)
    def do_POST(self):
        if not self._auth(): return self._json({"error": "bad token"}, 403)
        data = json.loads(self.rfile.read(int(self.headers.get("Content-Length", 0))) or b"{}")
        if self.path.startswith("/api/settings"):
            STATE["provider"] = data.get("provider", ""); STATE["key"] = data.get("key", "")
            STATE["model"] = data.get("model", ""); STATE["speed"] = float(data.get("speed", STATE["speed"])); STATE["teach"] = bool(data.get("teach", STATE["teach"])); STATE["instructions"] = data.get("instructions", STATE["instructions"])
            log(f"AI brain set: {STATE['provider'] or 'manual'}")
            return self._json({"ok": True})
        if self.path.startswith("/api/command"):
            if STATE["running"]: return self._json({"error": "Already running — press STOP first"})
            result = {}
            def job(): result.update(run_command(data.get("command", ""), data.get("confirmed", False)))
            t = threading.Thread(target=job, daemon=True); t.start(); t.join(timeout=180)
            return self._json(result or {"error": "timeout"})
        if self.path.startswith("/api/action"):
            img, sw, sh = screenshot_b64()
            try:
                do_action(data, sw or 1920, sh or 1080); return self._json({"ok": True})
            except Exception as e:
                return self._json({"error": str(e)})
        if self.path.startswith("/api/stop"):
            STATE["stop"] = True; log("⛔ STOP pressed"); return self._json({"ok": True})
        return self._json({"error": "unknown"}, 404)

def lan_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM); s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]; s.close(); return ip
    except Exception:
        return "127.0.0.1"

if __name__ == "__main__":
    print(f"""
  🦖 RexMonster is awake on {platform.system()}!
  On this computer : http://127.0.0.1:{PORT}/?token={TOKEN}
  On your phone    : http://{lan_ip()}:{PORT}/?token={TOKEN}   (same Wi-Fi)
  Keep this window open. Ctrl+C to stop.
  {'⚠ pyautogui missing — run installer for mouse/keyboard control' if not HAS_GUI else 'Mouse/keyboard control ready ✓'}
""")
    ThreadingHTTPServer(("0.0.0.0", PORT), H).serve_forever()
