"""Karen's smart home through the user's Tuya app, as an MCP server (stdio).

Uses Tuya's official cloud API (his developer project on iot.tuya.com, India data centre, his app account linked)
through tinytuya. Keys in .env: TUYA_ACCESS_ID, TUYA_ACCESS_SECRET, TUYA_REGION.

What's there (2026-12-02): the "Smart IR" blaster with five IR remotes (AC, TV, Fan, Set-top Box, Speaker) and an
ILIFE T20s Ultra robot vacuum. IR remotes are one-way: Tuya can send a button but never knows whether the TV/fan is
on. New Wi-Fi devices added in the app show up by themselves (switch_device).

Safety ("with care"): the AC can only be turned on or changed through ac_on / ac_set, and Karen asks for a spoken
yes first (an IR AC command carries the whole state, so a temperature change can switch it on). Turning it off is
direct. Other high-power devices (by name, config.yaml -> tuya.high_power) only switch through power_device, which
is also confirmed. Locks and cameras are never touched. Every action goes to logs/home_actions.log.
"""
import datetime
import difflib
import os
import re
import sys
import time

import yaml
from dotenv import load_dotenv
from mcp.server import MCPServer

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
load_dotenv(os.path.join(ROOT, ".env"))
CFG = (yaml.safe_load(open(os.path.join(ROOT, "config.yaml"), encoding="utf-8")) or {}).get("tuya", {}) or {}
LOG = os.path.join(ROOT, "logs", "home_actions.log")
HIGH_POWER = [w.lower() for w in CFG.get("high_power", ["ac", "air conditioner", "heater", "geyser", "water heater",
                                                        "oven", "microwave", "iron", "washing machine", "induction",
                                                        "kettle", "motor", "pump"])]
NEVER = {"ms", "jtmspro", "sp", "jtmsbh", "mk", "wf_ms"}       # locks and cameras: never touched
IR_CATS = {"infrared_ac": "AC", "infrared_tv": "TV", "infrared_fan": "fan", "infrared_stb": "set-top box",
           "infrared_amplifier": "speaker", "infrared_box": "TV box", "infrared_light": "light",
           "infrared_projector": "projector", "infrared_camera": "camera", "infrared_water_heater": "water heater",
           "infrared_air_purifier": "air purifier", "infrared_diy": "custom remote"}
AC_MODES = {"cool": 0, "cooling": 0, "heat": 1, "heating": 1, "auto": 2, "automatic": 2, "fan": 3, "fan only": 3,
            "dry": 4, "dehumidify": 4}
AC_FANS = {"auto": 0, "low": 1, "medium": 2, "mid": 2, "high": 3}
BUTTONS = {  # spoken words -> Tuya's standard IR key names
    "power": "Power", "on off": "Power", "volume up": "Volume+", "louder": "Volume+", "vol up": "Volume+",
    "volume down": "Volume-", "quieter": "Volume-", "softer": "Volume-", "vol down": "Volume-",
    "channel up": "Channel+", "next channel": "Channel+", "channel down": "Channel-", "previous channel": "Channel-",
    "ok": "OK", "select": "OK", "enter": "OK", "up": "Up", "down": "Down", "left": "Left", "right": "Right",
    "back": "Back", "return": "Back", "home": "Home", "menu": "Menu", "play": "Play", "pause": "Pause",
    "next": "Next", "next song": "Next", "previous": "Previous", "previous song": "Previous", "turn on": "PowerOn",
    "on": "PowerOn", "switch on": "PowerOn", "turn off": "PowerOff", "off": "PowerOff", "switch off": "PowerOff",
    "speed": "Speed", "fan speed": "Speed", "swing": "Swing", "oscillate": "Swing", "rotate": "Swing",
    "timer": "Timing", "timing": "Timing", "ion": "NegativeIon", "ionizer": "NegativeIon", "negative ion": "NegativeIon",
}
VAC = {"start": ("power_go", True), "clean": ("power_go", True), "pause": ("pause", True), "stop": ("pause", True),
       "resume": ("power_go", True), "dock": ("switch_charge", True), "charge": ("switch_charge", True),
       "home": ("switch_charge", True), "find": ("seek", True), "locate": ("seek", True)}
VAC_STATUS = {"base_sleeping": "asleep on its dock", "charging": "charging on its dock", "charge_done": "fully charged",
              "smart_clean": "cleaning", "standby": "standing by", "goto_charge": "going back to its dock",
              "paused": "paused", "cleaning": "cleaning", "sleep": "asleep", "fault": "stuck with a fault"}

mcp = MCPServer("tuya")
state = {"cloud": None, "devices": [], "at": 0.0, "functions": {}}


def log(action, detail=""):
    os.makedirs(os.path.dirname(LOG), exist_ok=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] tuya {action:<14} {detail}\n")


class TuyaError(Exception):
    pass


def cloud(fresh=False):
    import tinytuya
    if state["cloud"] is None or fresh:
        key, secret = os.environ.get("TUYA_ACCESS_ID"), os.environ.get("TUYA_ACCESS_SECRET")
        if not key or not secret:
            raise TuyaError("Tuya isn't set up: TUYA_ACCESS_ID / TUYA_ACCESS_SECRET are missing in .env.")
        c = tinytuya.Cloud(apiRegion=os.environ.get("TUYA_REGION", "in"), apiKey=key, apiSecret=secret)
        if getattr(c, "error", None):
            raise TuyaError(f"Tuya sign-in failed: {friendly(c.error)}")
        state["cloud"] = c
    return state["cloud"]


def friendly(r):
    """Tuya's error -> a sentence Karen can say."""
    code = str((r or {}).get("code", "")) if isinstance(r, dict) else ""
    msg = (r or {}).get("msg", "") if isinstance(r, dict) else str(r)
    if code == "28841002" or "expire" in msg.lower():
        return ("Tuya's free developer plan has expired. The user needs to extend the IoT Core trial on iot.tuya.com "
                "(Cloud > his project > Service API).")
    if code in ("28841101", "1106"):
        return f"Tuya says this isn't allowed for the project ({msg}). A Service API subscription may be missing."
    if code == "2001" or "offline" in msg.lower():
        return "That device is offline in the Tuya app."
    return msg or "Tuya didn't answer."


def call(fn, *args, **kw):
    """One cloud call; on an expired token, sign in again once."""
    r = fn(cloud(), *args, **kw)
    if isinstance(r, dict) and not r.get("success", True) and str(r.get("code")) in ("1010", "1011", "1004"):
        r = fn(cloud(fresh=True), *args, **kw)
    if isinstance(r, dict) and not r.get("success", True):
        raise TuyaError(friendly(r))
    return r


def devices(refresh=False):
    if refresh or not state["devices"] or time.time() - state["at"] > 600:   # the free plan counts API calls
        r = call(lambda c: c.getdevices(verbose=True))
        state["devices"] = [d for d in r.get("result", []) if d.get("category") not in NEVER]
        state["at"] = time.time()
    return state["devices"]


def functions(dev):
    if dev["id"] not in state["functions"]:
        r = call(lambda c: c.getfunctions(dev["id"]))
        state["functions"][dev["id"]] = {f["code"]: f for f in (r.get("result") or {}).get("functions", [])}
    return state["functions"][dev["id"]]


def norm(s):
    return re.sub(r"[^a-z0-9+\- ]", "", str(s).lower()).replace("settop", "set-top").strip()


ALIASES = {"tv": ["television", "telly"], "set-top box": ["set top box", "settop box", "stb", "tata sky", "dish",
           "cable box", "airtel box", "box"], "speaker": ["music system", "sound system", "home theatre",
           "home theater", "amplifier", "soundbar"], "fan": ["ceiling fan", "table fan"],
           "vacuum cleaner": ["vacuum", "robot", "ilife", "robot vacuum", "hoover", "mop"],
           "ac": ["air conditioner", "a/c", "aircon", "air con"], "smart ir": ["ir blaster", "blaster"]}


def find(name, kinds=None):
    """The device whose name (or a usual word for it) matches. Raises with the choices if none does."""
    items = [d for d in devices() if not kinds or d.get("category") in kinds]
    want = norm(name)
    for d in items:
        if norm(d["name"]) == want:
            return d
    for d in items:
        n = norm(d["name"])
        words = [n, *ALIASES.get(n, []), IR_CATS.get(d.get("category"), "").lower()]
        if any(w and (w == want or re.search(rf"(^| ){re.escape(w)}( |$)", want)) for w in words):
            return d
    close = difflib.get_close_matches(want, [norm(d["name"]) for d in items], n=1, cutoff=0.6)
    if close:
        return next(d for d in items if norm(d["name"]) == close[0])
    raise TuyaError(f"No device called '{name}' in the Tuya app. There is: {', '.join(d['name'] for d in items)}.")


def send(dev, commands, what):
    r = call(lambda c: c.sendcommand(dev["id"], {"commands": commands}))
    log(what, f"{dev['name']}: {commands}")
    return r


def is_high_power(dev):
    n = norm(dev["name"])
    return dev.get("category") in ("infrared_ac", "kt", "infrared_water_heater", "rs", "qn") or any(
        re.search(rf"(^| ){re.escape(w)}( |$)", n) for w in HIGH_POWER)


def guarded(fn):
    import functools

    @functools.wraps(fn)
    def run(*a, **kw):
        try:
            return fn(*a, **kw)
        except TuyaError as e:
            return str(e)
        except Exception as e:   # network etc.
            return f"Couldn't reach Tuya: {type(e).__name__}: {e}"
    return run


@mcp.tool()
@guarded
def home_devices() -> str:
    """List the devices in the user's Tuya app: IR remotes (AC, TV, fan, set-top box, speaker) with their buttons,
    the robot vacuum with its status, and any Wi-Fi devices."""
    out = []
    for d in devices(refresh=True):
        cat = d.get("category", "")
        online = "" if d.get("online") else " (offline)"
        if cat == "wnykq":
            out.append(f"{d['name']}: the IR blaster{online}")
        elif cat.startswith("infrared_"):
            keys = ", ".join(functions(d)) if cat != "infrared_ac" else "on, off, temperature 16-30, mode, fan speed"
            out.append(f"{d['name']}: IR remote ({IR_CATS.get(cat, cat)}){online}; buttons: {keys}")
        elif cat == "sd":
            out.append(f"{d['name']}: robot vacuum{online}; {vacuum_line(d)}")
        else:
            out.append(f"{d['name']}: {d.get('category_name') or d.get('product_name') or cat}{online}; "
                       f"{status_line(d)}")
    return "\n".join(out) + "\nIR remotes are one-way: Tuya can't tell whether those are on or off."


def status_map(dev):
    r = call(lambda c: c.getstatus(dev["id"]))
    return {x["code"]: x["value"] for x in r.get("result") or []}


def vacuum_line(dev):
    s = status_map(dev)
    st = VAC_STATUS.get(s.get("status"), str(s.get("status", "unknown")).replace("_", " "))
    return (f"{st}, battery {s.get('electricity_left', '?')}%, suction {s.get('suction', '?')}, water "
            f"{s.get('cistern', '?')}; last clean {s.get('clean_time', '?')} min, {s.get('clean_area', '?')} m²")


def status_line(dev):
    s = status_map(dev)
    keys = [k for k in s if k.startswith("switch") or k in ("bright_value", "bright_value_v2", "temp_value",
                                                             "colour_data", "work_mode", "cur_power")]
    return ", ".join(f"{k}={s[k]}" for k in keys[:6]) or "no readable status"


@mcp.tool()
@guarded
def press_remote(device: str, button: str, times: int = 1) -> str:
    """Press a button on an IR remote in the Tuya app: the TV, Fan, Set-top Box or Speaker (not the AC: use ac_on /
    ac_set / ac_off). button: power, volume up/down, channel up/down, a channel number like "105", ok, up/down/left/
    right, back, home, menu, play, pause, next, previous, on, off, speed, swing, timer, ion. times = presses (≤10).
    There is one of each device: call it straight away with the word he used ("fan", "tv"), don't ask which one."""
    if re.search(r"(^| )(ac|a/c|air ?con\w*|aircon)( |$)", norm(device)):
        return "The AC isn't pressed button by button: use ac_on, ac_set or ac_off."
    ir = [k for k in IR_CATS if k != "infrared_ac"]
    dev = find(device, ir)
    if is_high_power(dev):  # an IR water heater etc.: only through power_device, which Karen confirms first
        return f"{dev['name']} is high-power: use power_device, so the user confirms first."
    return press(dev, button, times)


def press(dev, button, times=1):
    keys = functions(dev)
    b = norm(button)
    times = max(1, min(int(times or 1), 10))
    if b.isdigit():
        seq = list(b)
        missing = [x for x in seq if x not in keys]
        if missing:
            return f"The {dev['name']} remote has no number buttons."
    else:
        key = BUTTONS.get(b) or next((k for k in keys if norm(k) == b), None)
        if key in ("PowerOn", "PowerOff") and key not in keys and "Power" in keys:
            key = "Power"
        if key == "Power" and "Power" not in keys and "PowerOn" in keys:
            key = "PowerOn"
        if not key or key not in keys:
            return f"The {dev['name']} remote has no '{button}' button. Its buttons: {', '.join(keys)}."
        seq = [key] * times
    for i, k in enumerate(seq):
        send(dev, [{"code": k, "value": k}], "remote")
        if i < len(seq) - 1:
            time.sleep(0.45)
    pressed = " ".join(seq) if b.isdigit() else f"{seq[0]}" + (f" x{len(seq)}" if len(seq) > 1 else "")
    note = " (Power toggles: it can't tell if it was on.)" if seq[0] == "Power" else ""
    return f"Pressed {pressed} on the {dev['name']} remote.{note}"


def ac_commands(temperature, mode, fan):
    cmds = []
    if temperature:
        t = int(temperature)
        if not 16 <= t <= 30:
            raise TuyaError("The AC takes 16 to 30 degrees.")
        cmds.append({"code": "T", "value": t})
    if mode:
        if norm(mode) not in AC_MODES:
            raise TuyaError(f"AC modes: {', '.join(sorted(set(AC_MODES) - {'cooling', 'heating'}))}.")
        cmds.append({"code": "M", "value": AC_MODES[norm(mode)]})
    if fan:
        if norm(fan) not in AC_FANS:
            raise TuyaError("AC fan speeds: auto, low, medium, high.")
        cmds.append({"code": "F", "value": AC_FANS[norm(fan)]})
    return cmds


@mcp.tool()
@guarded
def ac_on(temperature: int = 0, mode: str = "", fan: str = "") -> str:
    """Turn the AC on through the IR blaster, optionally with temperature (16-30), mode (cool, heat, auto, fan, dry)
    and fan speed (auto, low, medium, high). Every setting is optional: call it straight away with only what he
    said, never ask him for the others. Karen asks the user yes/no herself."""
    dev = find("ac", ["infrared_ac"])
    extra = ac_commands(temperature, mode, fan)
    send(dev, [{"code": "PowerOn", "value": "PowerOn"}], "ac on")
    if extra:
        time.sleep(0.8)
        send(dev, extra, "ac set")
    return "The AC is on" + (f" ({ac_words(temperature, mode, fan)})" if extra else "") + "."


@mcp.tool()
@guarded
def ac_set(temperature: int = 0, mode: str = "", fan: str = "") -> str:
    """Change the AC's temperature (16-30), mode (cool, heat, auto, fan, dry) or fan speed (auto, low, medium, high).
    Give only what he said; never ask for the rest. Karen asks yes/no herself (an IR command can switch it on)."""
    dev = find("ac", ["infrared_ac"])
    cmds = ac_commands(temperature, mode, fan)
    if not cmds:
        return "Say what to change: temperature, mode or fan speed."
    send(dev, cmds, "ac set")
    return "AC set: " + ac_words(temperature, mode, fan) + "."


def ac_words(temperature, mode, fan):
    return ", ".join(filter(None, [f"{int(temperature)} degrees" if temperature else "",
                                   f"{norm(mode)} mode" if mode else "", f"fan {norm(fan)}" if fan else ""]))


@mcp.tool()
@guarded
def ac_off() -> str:
    """Turn the AC off through the IR blaster."""
    dev = find("ac", ["infrared_ac"])
    send(dev, [{"code": "PowerOff", "value": "PowerOff"}], "ac off")
    return "The AC is off."


@mcp.tool()
@guarded
def vacuum(action: str = "status") -> str:
    """Control the robot vacuum (ILIFE T20s Ultra): start (clean the house), pause, resume, dock (go back to charge),
    find (it beeps), or status (battery, what it's doing, last clean)."""
    dev = find("vacuum", ["sd"])
    a = norm(action)
    if a in ("status", "battery", "where", ""):
        return f"The vacuum is {vacuum_line(dev)}."
    if a not in VAC:
        return "Vacuum actions: start, pause, resume, dock, find, status."
    code, value = VAC[a]
    if a in ("start", "clean"):
        send(dev, [{"code": "mode", "value": "smart"}, {"code": code, "value": value}], "vacuum")
        return "The vacuum is starting a full clean."
    send(dev, [{"code": code, "value": value}], "vacuum")
    return {"pause": "Paused the vacuum.", "stop": "Paused the vacuum.", "resume": "The vacuum is cleaning again.",
            "dock": "The vacuum is going back to its dock.", "charge": "The vacuum is going back to its dock.",
            "home": "The vacuum is going back to its dock.", "find": "The vacuum is beeping so you can find it.",
            "locate": "The vacuum is beeping so you can find it."}[a]


@mcp.tool()
@guarded
def vacuum_settings(suction: str = "", water: str = "") -> str:
    """Set the robot vacuum's suction (gentle, normal, strong) and mop water level (low, middle, high)."""
    dev = find("vacuum", ["sd"])
    cmds = []
    if suction:
        s = {"low": "gentle", "quiet": "gentle", "medium": "normal", "max": "strong", "high": "strong"}.get(
            norm(suction), norm(suction))
        if s not in ("gentle", "normal", "strong"):
            return "Suction: gentle, normal or strong."
        cmds.append({"code": "suction", "value": s})
    if water:
        w = {"medium": "middle", "mid": "middle"}.get(norm(water), norm(water))
        if w not in ("low", "middle", "high"):
            return "Water: low, middle or high."
        cmds.append({"code": "cistern", "value": w})
    if not cmds:
        return "Say the suction or the water level."
    send(dev, cmds, "vacuum set")
    return "Vacuum set: " + ", ".join(f"{c['code'].replace('cistern', 'water')} {c['value']}" for c in cmds) + "."


def wifi_device(name):
    kinds = [d.get("category") for d in devices() if not d.get("category", "").startswith("infrared_")
             and d.get("category") not in ("wnykq", "sd")]
    if not kinds:
        raise TuyaError("There are no Wi-Fi switches, plugs or lights in the Tuya app yet; only the IR remotes "
                        "(AC, TV, fan, set-top box, speaker) and the vacuum.")
    return find(name, kinds)


def switch_code(dev):
    keys = functions(dev)
    for k in ("switch_led", "switch", "switch_1", "switch_on"):
        if k in keys:
            return k
    raise TuyaError(f"{dev['name']} has no on/off switch I can use.")


def ir_power_key(ir, on):
    keys = functions(ir)
    return ("PowerOn" if on else "PowerOff") if ("PowerOn" in keys and "PowerOff" in keys) else "Power"


@mcp.tool()
@guarded
def switch_device(name: str, on: bool) -> str:
    """Turn a device in the Tuya app on or off by name: lights, plugs, switches, and also the fan, TV, speaker and
    set-top box (their remote's on/off button is pressed). Not the AC (ac_on / ac_off) and not high-power devices
    (power_device). Call it straight away with the word he used; don't ask which one."""
    n = norm(name)
    if re.search(r"(^| )(ac|a/c|air ?con\w*|aircon)( |$)", n):
        return "The AC goes through ac_on (The user confirms first) or ac_off."
    try:
        dev = wifi_device(name)
    except TuyaError:
        try:   # the fan, TV, speaker... are IR remotes: press their on/off button instead
            ir = find(name, [k for k in IR_CATS if k != "infrared_ac"])
        except TuyaError:
            raise
        if is_high_power(ir):
            return f"{ir['name']} is high-power: use power_device, so the user confirms first."
        return press(ir, ir_power_key(ir, on))
    if is_high_power(dev):
        return f"{dev['name']} is high-power: use power_device, so the user confirms first."
    send(dev, [{"code": switch_code(dev), "value": bool(on)}], "switch")
    return f"{dev['name']} is {'on' if on else 'off'}."


@mcp.tool()
@guarded
def power_device(name: str, on: bool) -> str:
    """Turn a high-power Wi-Fi device in the Tuya app (geyser, heater, iron, pump, ...) on or off. Karen asks first."""
    try:
        dev = wifi_device(name)
    except TuyaError:  # an IR remote (water heater...): its on/off button
        ir = find(name, [k for k in IR_CATS if k != "infrared_ac"])
        return press(ir, ir_power_key(ir, on))
    send(dev, [{"code": switch_code(dev), "value": bool(on)}], "power")
    return f"{dev['name']} is {'on' if on else 'off'}."


if __name__ == "__main__":
    if "--check" in sys.argv:   # read-only: python servers/tuya/server.py --check
        print(home_devices())
    else:
        mcp.run()
