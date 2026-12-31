import os
import base64
import datetime
from collections import deque
import json
import time
import asyncio
import threading
import urllib.request
import webbrowser
import shutil
import sys
import zipfile
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, colorchooser, simpledialog

try:
    from PIL import Image, ImageDraw, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    from TikTokLive import TikTokLiveClient
    from TikTokLive.events import ConnectEvent, DisconnectEvent, GiftEvent, LikeEvent, FollowEvent, JoinEvent
    HAS_TIKTOK = True
except ImportError:
    HAS_TIKTOK = False

# ==============================================================================
# KENYSELSKI APP v3 - CLEAN UI + LIVE TIKTOK GIFT UPDATER
# ==============================================================================

COLORS = {
    "bg_dark": "#0A0F2A",
    "bg_panel": "#121838",
    "bg_card": "#1B2148",
    "bg_card_hover": "#2A3263",
    "bg_input": "#0D1230",
    "border": "#343D70",
    "accent": "#2B87E3",
    "accent_hover": "#1F6FC0",
    "green": "#3DD68C",
    "green_dark": "#1F7A4D",
    "amber": "#FFB224",
    "red": "#D93D42",
    "text_main": "#EEF0F6",
    "text_muted": "#A3A9BD",
    "text_dim": "#747B91",
}

L4D2_EFFECTS = {
    "Spawn 1 Boomer": {"code": "BOOM", "color": "#16A34A", "cmd": "sm_fspawn boomer 1 {user}"},
    "Spawn 5 Boomers": {"code": "5xBM", "color": "#15803D", "cmd": "sm_fspawn boomer 5 {user}"},
    "Boomer Rain": {"code": "RAIN", "color": "#166534", "cmd": "sm_boomerrain {user} {count} {max} {ms}"},
    "Stop Boomer Rain": {"code": "STOP", "color": "#6B7280", "cmd": "sm_stoprain"},
    "Spawn 1 Hunter": {"code": "HUNT", "color": "#2563EB", "cmd": "sm_fspawn hunter 1 {user}"},
    "Spawn 3 Hunters": {"code": "3xHN", "color": "#1D4ED8", "cmd": "sm_fspawn hunter 3 {user}"},
    "Spawn 1 Charger": {"code": "CHRG", "color": "#7C3AED", "cmd": "sm_fspawn charger 1 {user}"},
    "Spawn 2 Chargers": {"code": "2xCH", "color": "#6D28D9", "cmd": "sm_fspawn charger 2 {user}"},
    "Spawn 1 Jockey": {"code": "JOCK", "color": "#DB2777", "cmd": "sm_fspawn jockey 1 {user}"},
    "Spawn 3 Jockeys": {"code": "3xJK", "color": "#BE185D", "cmd": "sm_fspawn jockey 3 {user}"},
    "Spawn 1 Spitter": {"code": "SPIT", "color": "#0D9488", "cmd": "sm_fspawn spitter 1 {user}"},
    "Spawn 2 Spitters": {"code": "2xSP", "color": "#0F766E", "cmd": "sm_fspawn spitter 2 {user}"},
    "Spawn 1 Smoker": {"code": "SMOK", "color": "#4F46E5", "cmd": "sm_fspawn smoker 1 {user}"},
    "Spawn 2 Smokers": {"code": "2xSM", "color": "#4338CA", "cmd": "sm_fspawn smoker 2 {user}"},
    "Spawn 1 Tank": {"code": "TANK", "color": "#DC2626", "cmd": "sm_fspawn tank 1 {user}"},
    "Everice Super Tank": {"code": "STNK", "color": "#EA580C", "cmd": "sm_supertank {user}"},
    "Everice Overlord": {"code": "OVLD", "color": "#9333EA", "cmd": "sm_overlord {user}"},
    "Expert Mode": {"code": "XPRT", "color": "#B91C1C", "cmd": "mode:expert"},
    "Rocket Jockey": {"code": "RKJK", "color": "#DB2777", "cmd": "mode:rocket"},
    "Spin The Wheel": {"code": "SPIN", "color": "#CA8A04", "cmd": "spin:"},
    "Spawn 5 Tanks": {"code": "5xTK", "color": "#B91C1C", "cmd": "sm_fspawn tank 5 {user}"},
    "Spawn 1 Witch": {"code": "WTCH", "color": "#C026D3", "cmd": "sm_fspawn witch 1 {user}"},
    "Spawn 10 Witches": {"code": "10WT", "color": "#A21CAF", "cmd": "sm_fspawn witch 10 {user}"},
    "Spawn Zombie Horde (Mob)": {"code": "MOB", "color": "#D97706", "cmd": "sm_fspawn mob 1 {user}"},
    "Turret Reserve": {"code": "TURR", "color": "#0284C7", "cmd": "sm_turretadd"},
    "Heal + Supplies": {"code": "HEAL", "color": "#10B981", "cmd": "sm_givehealth"},
    "30x Gas Barrels": {"code": "BARL", "color": "#EA580C", "cmd": "sm_spawnbarrels 30"},
}

# Forgotten Maze (Roblox): pangalan ng action na binabasa ng MazeGame script
for _a in ("noise alarm mic super silent duck mobfront budots chicken baby bighead tsinelas slippery "
           "jumpscare toilet magnet reverse panic dancing pilay marites spawnextra clearextra fart twice tap aljur").split():
    L4D2_EFFECTS[f"Maze: {_a.title()}"] = {"code": _a[:4].upper(), "color": "#4F46E5", "cmd": f"maze:{_a}"}

DEFAULT_GIFTS = [
    {"id": 5655, "name": "Rose", "coins": 1, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/eba3a9bb85c33e017636482290235189~tplv-obj.webp", "color": "#F43F5E"},
    {"id": 6064, "name": "GG", "coins": 1, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/3f02fa9594bd1495ff4e8aa5ae265eef~tplv-obj.webp", "color": "#3B82F6"},
    {"id": 5269, "name": "TikTok", "coins": 1, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/802a21ae29f97e7667b31a539c11432d~tplv-obj.webp", "color": "#06B6D4"},
    {"id": 5827, "name": "Ice Cream Cone", "coins": 1, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/968820bc85e274713c795a6aef3f7c67~tplv-obj.webp", "color": "#EC4899"},
    {"id": 7934, "name": "Heart Me", "coins": 1, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/d56945782445b0b8c8658ed44f894c7b~tplv-obj.webp", "color": "#EF4444"},
    {"id": 5487, "name": "Finger Heart", "coins": 5, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/a4c4dc437fd3a6632aba149769491f49~tplv-obj.webp", "color": "#EC4899"},
    {"id": 5658, "name": "Panda", "coins": 5, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/3d199b408c11258e91c63c46022f7841~tplv-obj.webp", "color": "#64748B"},
    {"id": 5879, "name": "Doughnut", "coins": 30, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/4e7ad6bdf0a1d860c538f38026d4e812~tplv-obj.webp", "color": "#EAB308"},
    {"id": 5660, "name": "Paper Crane", "coins": 99, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/0f158a08f7886189cdabf496e8a07c21~tplv-obj.webp", "color": "#0EA5E9"},
    {"id": 6093, "name": "Cap", "coins": 99, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/96d9226624675021f42c444586a2f158~tplv-obj.webp", "color": "#6366F1"},
    {"id": 5585, "name": "Confetti", "coins": 100, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/cb4e11b3834e149f08e1cdcc93870b26~tplv-obj.webp", "color": "#A855F7"},
    {"id": 6267, "name": "Hand Hearts", "coins": 100, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/6cd022271dc4661b182fd9567d3d4f0b~tplv-obj.webp", "color": "#EC4899"},
    {"id": 5760, "name": "Corgi", "coins": 299, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/148eef0884fdb12058d1c6897d1e02b9~tplv-obj.webp", "color": "#F59E0B"},
    {"id": 6104, "name": "Money Gun", "coins": 500, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/e0589e95a2b41970f0f30f6202f5fce6~tplv-obj.webp", "color": "#10B981"},
    {"id": 5765, "name": "Galaxy", "coins": 1000, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/26f3fbcda383e6093a19b8e7351a164c~tplv-obj.webp", "color": "#8B5CF6"},
    {"id": 6369, "name": "Lion", "coins": 29999, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/4fb89af2082a290b37d704e20f4fe729~tplv-obj.webp", "color": "#D97706"},
    {"id": 5994, "name": "TikTok Universe", "coins": 44999, "url": "https://p16-webcast.tiktokcdn.com/img/maliva/webcast-va/8f471afbcebfda3841a6cc515e381f58~tplv-obj.webp", "color": "#7C3AED"},
]

EVENT_TYPES = ["Gift", "Follow", "Like", "Viewer Joined"]
EVENT_COLORS = {"Follow": "#22C55E", "Like": "#EF4444", "Viewer Joined": "#3B82F6"}
DEFAULT_TANK_HP = 4000

# Virtual-key codes for keybind triggers
KEY_CODES = {"CTRL": 0x11, "SHIFT": 0x10, "ALT": 0x12, "SPACE": 0x20, "ENTER": 0x0D, "TAB": 0x09,
             "ESC": 0x1B, "BACKSPACE": 0x08, "UP": 0x26, "DOWN": 0x28, "LEFT": 0x25, "RIGHT": 0x27,
             "INSERT": 0x2D, "DELETE": 0x2E, "HOME": 0x24, "END": 0x23, "PAGEUP": 0x21, "PAGEDOWN": 0x22}
KEY_CODES.update({c: ord(c) for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789"})
KEY_CODES.update({f"F{i}": 0x6F + i for i in range(1, 13)})
KEY_CODES.update({f"NUM{i}": 0x60 + i for i in range(10)})
KEY_CODES.update({"GRAVE": 0xC0, "MINUS": 0xBD, "EQUALS": 0xBB, "LBRACKET": 0xDB, "RBRACKET": 0xDD,
                  "BACKSLASH": 0xDC, "SEMICOLON": 0xBA, "QUOTE": 0xDE, "COMMA": 0xBC, "PERIOD": 0xBE, "SLASH": 0xBF,
                  "CAPSLOCK": 0x14, "PRINTSCR": 0x2C, "NUMLOCK": 0x90, "NUMDIV": 0x6F, "NUMMUL": 0x6A,
                  "NUMSUB": 0x6D, "NUMADD": 0x6B, "NUMDOT": 0x6E, "NUMENTER": 0x10D, "WIN": 0x5B, "MENU": 0x5D})
EXTENDED_KEYS = {0x21, 0x22, 0x23, 0x24, 0x25, 0x26, 0x27, 0x28, 0x2D, 0x2E, 0x2C, 0x5B, 0x5D, 0x6F, 0x90}
KEY_LABELS = {"GRAVE": "`", "MINUS": "-", "EQUALS": "=", "LBRACKET": "[", "RBRACKET": "]", "BACKSLASH": "\\",
              "SEMICOLON": ";", "QUOTE": "'", "COMMA": ",", "PERIOD": ".", "SLASH": "/"}
MAX_KEYS = 10


def key_steps(trig):
    """The key list of a trigger; also reads the older 'F12, CTRL+H' text."""
    if trig.get("keys"):
        return [dict(k) for k in trig["keys"]]
    steps = []
    for one in split_keys(trig.get("key", "")):
        plus, _, key = one.rpartition("+")
        steps.append({"key": key, "plus": plus or "None", "type": "Tap", "delay": 0})
    return steps


def step_text(step):
    name = KEY_LABELS.get(step["key"], step["key"])
    return name if step.get("plus", "None") == "None" else f"{step['plus']}+{name}"


def parse_keybind(text):
    """'ctrl+f5' -> [0x11, 0x74]; empty list if any part is unknown."""
    parts = [p.strip().upper() for p in str(text).split("+")]
    return [KEY_CODES[p] for p in parts] if all(p in KEY_CODES for p in parts) else []


def split_keys(text):
    """'F12, F12, ctrl+h' -> ['F12', 'F12', 'CTRL+H']"""
    return [k.strip().upper() for k in str(text).split(",") if k.strip()]


def send_key(vk, up=False):
    import ctypes
    from ctypes import wintypes

    class KEYBDINPUT(ctypes.Structure):
        _fields_ = [("wVk", wintypes.WORD), ("wScan", wintypes.WORD), ("dwFlags", wintypes.DWORD),
                    ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class MOUSEINPUT(ctypes.Structure):  # only here so INPUT has the size Windows expects
        _fields_ = [("dx", wintypes.LONG), ("dy", wintypes.LONG), ("mouseData", wintypes.DWORD),
                    ("dwFlags", wintypes.DWORD), ("time", wintypes.DWORD), ("dwExtraInfo", ctypes.c_size_t)]

    class UNION(ctypes.Union):
        _fields_ = [("ki", KEYBDINPUT), ("mi", MOUSEINPUT)]

    class INPUT(ctypes.Structure):
        _fields_ = [("type", wintypes.DWORD), ("u", UNION)]

    numpad_enter = vk == 0x10D
    if numpad_enter:
        vk = 0x0D
    # Games read scan codes, so send those (0x0008) instead of virtual keys
    flags = 0x0008 | (0x0002 if up else 0) | (0x0001 if vk in EXTENDED_KEYS or numpad_enter else 0)
    item = INPUT(type=1)
    item.u.ki = KEYBDINPUT(0, ctypes.windll.user32.MapVirtualKeyW(vk, 0), flags, 0, 0)
    ctypes.windll.user32.SendInput(1, ctypes.byref(item), ctypes.sizeof(item))

CONFIG_FILE = "kenyselski_presets.json"
STATS_FILE = "kenyselski_stats.json"
USD_PER_DIAMOND = 0.005  # tantiya lang; iba-iba ang totoong kita


def sum_stats(stats, days, today):
    first = (today - datetime.timedelta(days=days - 1)).isoformat() if days else ""
    total = {"followers": 0, "likes": 0, "diamonds": 0}
    for day, row in stats.items():
        if day >= first:
            for key in total:
                total[key] += row.get(key, 0)
    return total

COMMUNITY_URL = "http://127.0.0.1:8090"  # palitan ng address ng community server bago i-release
GIFTS_DB_FILE = "tiktok_gifts_cache.json"
GIFTS_CACHE_DIR = os.path.join("assets", "gifts")


def read_overlord_state(l4d2_dir):
    """Read the plugin's state line: active|hp|max_hp|nickname|userid"""
    path = os.path.join(l4d2_dir, "left4dead2", "addons", "sourcemod", "data", "overlord_target_state.txt")
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            parts = f.readline().strip().split("|")
        hp, max_hp = int(parts[1]), int(parts[2])
        if parts[0] == "1" and hp > 0 and max_hp > 0:
            d = {"active": True, "hp": min(hp, max_hp), "max_hp": max_hp, "name": parts[3] or "OVERLORD",
                 "userid": int(parts[4]) if len(parts) > 4 else 0, "tank_type": "", "variant_source": "unassigned"}
            meta = _read_lines(os.path.join(os.path.dirname(path), "overlord_overlay_metadata.txt"))
            m = meta[0].split("|") if meta else []
            if len(m) >= 4 and m[0] == "1" and m[1] == str(d["userid"]):
                d.update(tank_type=m[2], variant_source="sourcemod_metadata", spawned_by=m[3])
            return d
    except (OSError, ValueError, IndexError):
        pass
    return {"active": False}


OVERLORD_PAGE = """<!doctype html><meta charset="utf-8">
<style>
body{margin:0;background:transparent;font:bold 24px 'Segoe UI',sans-serif;color:#fff;text-shadow:0 2px 3px #000}
#box{display:none;width:600px;padding:10px}
#top{display:flex;justify-content:space-between}
#bar{height:22px;background:#0009;border:2px solid #fff;margin-top:4px}
#fill{height:100%;background:#dc2626;transition:width .2s}
</style>
<div id="box"><div id="top"><span id="name"></span><span id="hp"></span></div><div id="bar"><div id="fill"></div></div></div>
<script>
const $=id=>document.getElementById(id);
async function tick(){
  try{
    const d=await (await fetch('/overlord_state')).json();
    $('box').style.display=d.active?'block':'none';
    if(d.active){$('name').textContent='Lord | '+d.name;$('hp').textContent=d.hp+' / '+d.max_hp;$('fill').style.width=100*d.hp/d.max_hp+'%';}
  }catch(e){$('box').style.display='none';}
  setTimeout(tick,250);
}
tick();
</script>"""


def _short_label(t):
    custom = str(t.get("label", "")).strip()
    if custom:
        n = int(t.get("repeat", 1))
        return custom if n == 1 else f"{n}x {custom}"
    if not t.get("effect"):
        return "Special event"
    effect, n = t.get("effect", ""), int(t.get("repeat", 1))
    if effect in ("Expert Mode", "Rocket Jockey"):
        return f"{MODE_SECONDS['expert' if effect == 'Expert Mode' else 'rocket'] * n // 60} min {effect}"
    words = effect.replace("Spawn ", "").split(" ", 1)
    if len(words) == 2 and words[0].isdigit():
        total = int(words[0]) * n
        return words[1] if total == 1 else f"{total} {words[1]}"
    return effect if n == 1 else f"{n}x {effect}"


def gift_menu(triggers):
    """One tile per gift / follow / like trigger, with every effect it fires."""
    rows = {}
    for t in list(triggers):
        kind = t.get("event_type", "Gift")
        key = t.get("gift_id") if kind == "Gift" else (kind, t.get("every") if kind == "Like" else 0)
        if key is None:
            continue
        row = rows.setdefault(key, {"img": f"/gift_img/{key}" if kind == "Gift" else "",
                                    "icon": {"Follow": "\u2795", "Like": "\u2764\ufe0f", "Viewer Joined": "\U0001F44B"}.get(kind, "\U0001F381"),
                                    "note": f"{t.get('every', 100)} likes" if kind == "Like" else "", "labels": []})
        label = _short_label(t)
        if label not in row["labels"]:
            row["labels"].append(label)
    return list(rows.values())


_PAGE_HEAD = """<!doctype html><meta charset="utf-8">
<style>
body{margin:0;background:transparent;font:bold 22px 'Segoe UI',sans-serif;color:#fff;text-shadow:0 2px 3px #000}
#box{width:420px;padding:10px}
.row{display:flex;align-items:center;gap:12px;background:#0009;padding:6px 12px;margin-top:6px;border-radius:8px}
.row span:last-child{margin-left:auto}
.row img{width:48px;height:48px}
</style>
<div id="box"></div>
<script>
const box=document.getElementById('box');
function row(left,right,img){
  const r=document.createElement('div');r.className='row';
  if(img){const i=document.createElement('img');i.src=img;r.append(i);}
  for(const t of [left,right]){const s=document.createElement('span');s.textContent=t;r.append(s);}
  box.append(r);
}
function poll(url,draw){
  let last='';
  (async function tick(){
    try{const t=await (await fetch(url)).text();if(t!==last){last=t;box.replaceChildren();draw(JSON.parse(t));}}catch(e){}
    setTimeout(tick,1000);
  })();
}
"""

LIKES_PAGE = _PAGE_HEAD + """poll('/likes_state',d=>{
  row('\u2764 Likes',d.total.toLocaleString());
  d.top.forEach(([n,c],i)=>row((i+1)+'. '+n,c.toLocaleString()));
});
</script>"""

GIFT_STYLES = ["grid", "carousel", "banner", "column", "spotlight"]

GIFTS_PAGE = """<!doctype html><meta charset="utf-8">
<style>
body{margin:0;background:transparent;overflow:hidden;font:bold 15px 'Segoe UI',sans-serif;color:#fff;text-shadow:0 2px 3px #000;text-align:center}
.tile{box-sizing:border-box;width:112px;min-height:104px;flex:none;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:6px;background:#17181ccc;border:3px solid #6b6e76;border-radius:8px;line-height:1.15}
.pic{width:52px;height:52px;font-size:40px;line-height:52px}
.note{font-size:11px;color:#fcd34d}
.grid #box{display:flex;flex-wrap:wrap;gap:6px;padding:6px}
.column #box{display:flex;flex-direction:column;gap:6px;padding:6px;width:300px}
.column .tile,.banner .tile{width:auto;min-height:0;flex-direction:row;gap:10px;text-align:left}
.carousel #box,.banner #box{display:flex;width:max-content;animation:slide var(--t) linear infinite}
.carousel .tile{margin-right:6px}
.banner #box{padding:6px 0;background:linear-gradient(90deg,#7f1d1d,#4c1d95,#7f1d1d)}
.banner .tile{background:none;border:0;margin-right:28px;font-size:20px;white-space:nowrap}
.spotlight #box{display:flex;justify-content:center;padding:10px}
.spotlight .tile{width:240px;min-height:230px;font-size:26px;border-color:#fcd34d;animation:pop .4s ease-out}
.spotlight .pic{width:120px;height:120px;font-size:96px;line-height:120px}
@keyframes slide{to{transform:translateX(-50%)}}
@keyframes pop{from{transform:scale(.6);opacity:0}}
</style>
<div id="box"></div>
<script>
const style=new URLSearchParams(location.search).get('style')||'grid';
document.body.className=style;
const box=document.getElementById('box');
let timer,last='';
function el(tag,cls,text){const e=document.createElement(tag);e.className=cls;if(text)e.textContent=text;return e;}
function tile(g){
  const t=el('div','tile');
  if(g.img){const i=el('img','pic');i.src=g.img;t.append(i);}else t.append(el('div','pic',g.icon));
  const words=el('div','');words.append(el('div','',g.labels.join(' + ')));
  if(g.note)words.append(el('div','note',g.note));
  t.append(words);return t;
}
function draw(list){
  clearInterval(timer);box.replaceChildren();
  if(!list.length)return;
  if(style==='spotlight'){
    let n=0;const next=()=>box.replaceChildren(tile(list[n++%list.length]));
    next();timer=setInterval(next,3000);
  }else if(style==='carousel'||style==='banner'){
    // fill the screen, then duplicate once so the loop has no gap
    let half=[];while(half.length<16)half=half.concat(list);
    for(const g of half.concat(half))box.append(tile(g));
    box.style.setProperty('--t',half.length*(style==='banner'?4:2.5)+'s');
  }else for(const g of list)box.append(tile(g));
}
(async function poll(){
  try{const t=await (await fetch('/gifts_state')).text();if(t!==last){last=t;draw(JSON.parse(t));}}catch(e){}
  setTimeout(poll,2000);
})();
</script>"""


MODE_SECONDS = {"expert": 1800, "rocket": 1800}  # time added per gift


def _data_dir(l4d2_dir):
    return os.path.join(l4d2_dir, "left4dead2", "addons", "sourcemod", "data")


def _read_lines(path):
    try:
        with open(path, "r", encoding="utf-8-sig", errors="replace") as f:
            return f.read().splitlines()
    except OSError:
        return []


def queue_mode(data_dir, mode, name):
    """Same line format as the old bridge: id|mode|seconds|nickname"""
    queue = os.path.join(data_dir, "master_modes_web_gifts.txt")
    used = _read_lines(queue) + _read_lines(os.path.join(data_dir, "master_modes_web_gifts_ack.txt"))
    ids = [int(x.split("|")[0]) for x in used if x.split("|")[0].strip().isdigit()]
    with open(queue, "a", encoding="utf-8") as f:
        f.write(f"{max(ids, default=0) + 1}|{mode}|{MODE_SECONDS[mode]}|{name}\n")


def read_modes(l4d2_dir):
    """Time left per mode, plus the gifters the SourceMod plugin logged."""
    d, now = _data_dir(l4d2_dir), int(time.time())
    timers = _read_lines(os.path.join(d, "master_modes_timers.txt"))
    log = _read_lines(os.path.join(d, "master_modes_manual_gifters.txt"))
    result = {}
    for i, mode in enumerate(("expert", "rocket")):
        try:
            until = int(timers[i])
        except (IndexError, ValueError):
            until = 0
        names = {}
        for line in log:
            part = line.split("|")
            if len(part) == 4 and part[0] == mode and part[3].isdigit() and now < int(part[3]) <= until:
                names[part[1]] = names.get(part[1], 0) + 1
        result[mode] = {"left": max(0, until - now), "gifters": list(names.items())[-5:]}
    return result


def mode_page(mode):
    title = "Expert Mode" if mode == "expert" else "Rocket Jockey"
    # title and timer side by side, names underneath
    return _PAGE_HEAD + """poll('/modes_state',all=>{
  const d=all['MODE'];
  if(!d.left)return;
  const card=document.createElement('div');card.className='row';card.style.display='inline-block';
  const top=document.createElement('div');
  top.textContent='TITLE  '+Math.floor(d.left/60)+':'+String(d.left%60).padStart(2,'0');
  top.style.whiteSpace='pre';
  card.append(top);
  if(d.gifters.length){
    const by=document.createElement('div');by.style.fontSize='18px';
    by.textContent='Timed by: '+d.gifters.map(g=>g[0]).join(', ');
    card.append(by);
  }
  box.append(card);
});
</script>""".replace("MODE", mode).replace("TITLE", title)


OVERLAY_SETTINGS_FILE = "overlay_settings.json"
_BASE = {"style": "card", "layout": "stacked", "title": "", "names_label": "Timed by:", "accent": "#ff7070", "background": "#090f1b",
         "text": "#ffffff", "font": "Arial", "opacity": "100", "size": "100", "width": "340", "corner": "11", "align": "left",
         "show_title": True, "show_names": True, "always_show": True}
OVERLAY_DEFAULTS = {
    "expert": dict(_BASE, title="\U0001F480 EXPERT MODE"),
    "rocket": dict(_BASE, title="\U0001F680 ROCKET JOCKEY", accent="#65d0ff"),
    "likes": dict(_BASE, title="\u2764\ufe0f LIKES", accent="#ff5c9d", names_label="TOP LIKERS"),
    "overlord": dict(_BASE, design="HUD", title="\U0001F451 OVERLORD", accent="#c084fc", width="600", always_show=False, names_label="Sent by:"),
 "goal": dict(_BASE, title="LIKES GOAL", accent="#4fb4ff", names_label="", target="10000"),
}
OVERLAY_CHOICES = {"style": ["card", "neon", "glass", "solid", "outline", "minimal"], "layout": ["stacked", "inline"],
                   "font": ["Arial", "Segoe UI", "Impact", "Verdana", "Trebuchet MS", "Courier New", "Comic Sans MS"],
                   "align": ["left", "center", "right"], "design": ["HUD", "custom"]}


def load_overlay_settings():
    try:
        with open(OVERLAY_SETTINGS_FILE, "r", encoding="utf-8") as f:
            saved = json.load(f)
    except (OSError, ValueError):
        saved = {}
    return {k: dict(v, **saved.get(k, {})) for k, v in OVERLAY_DEFAULTS.items()}


def overlay_data(app, name, demo):
    d = {"s": app.overlay_cfg[name], "value": "", "pct": None, "rows": [], "active": False}
    if name == "likes":
        likes = {"total": 12500, "top": [("Juan", 900), ("Maria", 450)]} if demo else app.likes_state
        d.update(value=f"{likes['total']:,}", rows=[f"{n}  {c:,}" for n, c in likes["top"]], active=likes["total"] > 0)
    elif name == "goal":
        have = 6500 if demo else app.likes_state["total"]
        try:
            target = max(1, int(app.overlay_cfg[name]["target"]))
        except ValueError:
            target = 10000
        d.update(value=f"{have:,} / {target:,}", pct=min(100, 100 * have / target), active=have > 0)
    elif name == "overlord":
        o = {"active": True, "hp": 18000, "max_hp": 30000, "name": "Juan"} if demo else read_overlord_state(app.l4d2_path)
        d["value"] = "0 HP"
        d["pct"] = 0
        if o["active"]:
            d.update(value=f"{o['hp']:,} / {o['max_hp']:,}", pct=100 * o["hp"] / o["max_hp"], rows=[o["name"]], active=True)
    else:
        m = {"left": 1800, "gifters": [("Juan", 1), ("Maria", 2)]} if demo else read_modes(app.l4d2_path)[name]
        left = m["left"]
        d.update(value=f"{left // 3600:02}:{left % 3600 // 60:02}:{left % 60:02}", rows=[n for n, _ in m["gifters"]], active=left > 0)
    return d


EDIT_PAGE = """<!doctype html><meta charset="utf-8">
<style>
body{margin:0;padding:8px;background:transparent;overflow:hidden;display:flex;color:var(--tx)}
#card{box-sizing:border-box;width:var(--w);padding:12px 16px 14px;border-radius:var(--r);text-align:center;font-weight:900;text-shadow:1px 1px 2px #000;border:1px solid #ffffffa6;background:var(--bg);box-shadow:0 3px 12px #0006}
.neon{border:2px solid var(--ac)!important;box-shadow:0 0 14px var(--ac),inset 0 0 10px var(--ac)!important}
.glass{backdrop-filter:blur(8px);border-color:#ffffff55!important}
.solid{background:var(--ac)!important}.solid #title{color:var(--tx)!important}
.outline{background:transparent!important;border:3px solid var(--ac)!important}
.minimal{background:transparent!important;border:0!important;box-shadow:none!important}
#title{color:var(--ac);font-size:20px;letter-spacing:.8px}
#value{font-size:44px;line-height:50px;font-variant-numeric:tabular-nums}
.inline #head{display:flex;justify-content:center;align-items:center;gap:14px}.inline #value{font-size:28px}
#bar{height:18px;margin-top:6px;border:2px solid var(--tx);border-radius:9px;overflow:hidden;background:#0008}
#fill{height:100%;background:var(--ac);transition:width .3s}
#label{font-size:12px;letter-spacing:1.5px;margin-top:9px;opacity:.75}
#rows{display:flex;flex-wrap:wrap;justify-content:center;gap:6px;margin-top:4px}
#rows span{font-size:15px;padding:4px 8px;border-radius:6px;background:#ffffff1f}
</style>
<div id="card"><div id="head"><div id="title"></div><div id="value"></div></div><div id="bar"><div id="fill"></div></div><div id="label"></div><div id="rows"></div></div>
<script>
const name=location.pathname.slice(1).replace('_overlay.html',''),$=id=>document.getElementById(id);
const rgba=(h,a)=>h+Math.round(Math.max(0,Math.min(100,a))*2.55).toString(16).padStart(2,'0');
async function tick(){
  try{
    const d=await (await fetch('/overlay_data/'+name+location.search,{cache:'no-store'})).json(),s=d.s,c=$('card');
    for(const [k,v] of [['--ac',s.accent],['--tx',s.text],['--bg',rgba(s.background,+s.opacity)],['--w',(+s.width||340)+'px'],['--r',(+s.corner||0)+'px']])document.body.style.setProperty(k,v);
    document.body.style.justifyContent={left:'flex-start',center:'center',right:'flex-end'}[s.align];
    c.className=s.style+' '+s.layout;c.style.zoom=(+s.size||100)/100;c.style.fontFamily=s.font;
    c.style.display=s.always_show||d.active?'':'none';
    $('title').textContent=s.title;$('title').style.display=s.show_title?'':'none';
    $('value').textContent=d.value;
    $('bar').style.display=d.pct===null?'none':'';$('fill').style.width=(d.pct||0)+'%';
    const show=s.show_names&&d.rows.length;
    $('label').textContent=show?s.names_label:'';
    $('rows').replaceChildren(...(show?d.rows:[]).map(t=>{const e=document.createElement('span');e.textContent=t;return e;}));
  }catch(e){}
  setTimeout(tick,500);
}
tick();
</script>"""


# Pictures ng Games tab (PNG, base64)
GAME_IMAGES = {
    "Minecraft": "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",
    "Left 4 Dead 2": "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",
    "R.E.P.O.": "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",
    "Roblox": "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",
}

L4D2 = "Left 4 Dead 2"


# ---------------- R.E.P.O. mod ----------------
REPO_GAME = "R.E.P.O."
REPO_DEFAULT_DIR = r"C:\Program Files (x86)\Steam\steamapps\common\REPO"
L4D2_EFFECTS["REPO: Random Monster"] = {"code": "RND", "color": "#B45309", "cmd": "repo:*"}

REPO_MOD_SOURCE = r'''using System;
using System.Collections;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx;
using UnityEngine;

[BepInPlugin("keny.repo.tiktok", "Keny REPO TikTok", "1.0.0")]
public class KenyRepoMod : BaseUnityPlugin
{
    class Job { public string Enemy; public string Sender; }
    class Tag { public Transform Target; public string Text; public float Until; }

    readonly Queue<Job> jobs = new Queue<Job>();
    readonly List<Tag> tags = new List<Tag>();
    string folder;
    float nextRead, nextSpawn, nextDump, bannerUntil;
    string banner = "";
    bool dumped;
    const BindingFlags Any = BindingFlags.Public | BindingFlags.NonPublic | BindingFlags.Static | BindingFlags.Instance;

    void Awake()
    {
        folder = Path.GetDirectoryName(Info.Location);
        // Keeps the mod alive when the game cleans up objects
        transform.parent = null;
        gameObject.hideFlags = HideFlags.HideAndDontSave;
        Logger.LogInfo("Keny REPO TikTok loaded");
    }

    static Type Find(string name)
    {
        foreach (Assembly a in AppDomain.CurrentDomain.GetAssemblies())
        {
            Type t = a.GetType(name);
            if (t != null) return t;
        }
        return null;
    }

    static bool Flag(string method)
    {
        Type t = Find("SemiFunc");
        if (t == null) return false;
        MethodInfo m = t.GetMethod(method, Any, null, Type.EmptyTypes, null);
        return m != null && (bool)m.Invoke(null, null);
    }

    static List<object> Enemies()
    {
        List<object> list = new List<object>();
        Type t = Find("REPOLib.Modules.Enemies");
        if (t == null) return list;
        object all = null;
        PropertyInfo p = t.GetProperty("AllEnemies", Any);
        if (p != null) all = p.GetValue(null, null);
        else
        {
            MethodInfo m = t.GetMethod("GetEnemies", Any, null, Type.EmptyTypes, null);
            if (m != null) all = m.Invoke(null, null);
        }
        IEnumerable items = all as IEnumerable;
        if (items != null)
            foreach (object o in items)
                if (o as UnityEngine.Object != null) list.Add(o);
        return list;
    }

    static string NameOf(object setup)
    {
        return ((UnityEngine.Object)setup).name.Replace("Enemy - ", "").Trim();
    }

    void Update()
    {
        try
        {
            if (Time.unscaledTime >= nextRead) { nextRead = Time.unscaledTime + 0.3f; ReadQueue(); }
            if (!dumped && Time.unscaledTime >= nextDump) { nextDump = Time.unscaledTime + 3f; Dump(); }
            if (jobs.Count > 0 && Time.unscaledTime >= nextSpawn)
            {
                nextSpawn = Time.unscaledTime + 1f;
                // Only the host can spawn, and only inside a level
                if (Flag("RunIsLevel") && Flag("IsMasterClientOrSingleplayer")) Spawn(jobs.Dequeue());
            }
        }
        catch (Exception e) { Logger.LogError(e); }
    }

    void Dump()
    {
        List<object> all = Enemies();
        if (all.Count == 0) return;
        List<string> names = new List<string>();
        foreach (object o in all)
            if (!names.Contains(NameOf(o))) names.Add(NameOf(o));
        names.Sort();
        File.WriteAllLines(Path.Combine(folder, "enemies.txt"), names.ToArray());
        dumped = true;
    }

    void ReadQueue()
    {
        string path = Path.Combine(folder, "queue.txt");
        if (!File.Exists(path)) return;
        string[] lines = File.ReadAllLines(path);
        File.Delete(path);
        foreach (string line in lines)
        {
            string[] part = line.Split('|');
            if (part.Length < 2 || jobs.Count >= 100) continue;
            Job job = new Job();
            job.Enemy = part[0];
            job.Sender = part[1];
            jobs.Enqueue(job);
        }
    }

    void Spawn(Job job)
    {
        List<object> all = Enemies();
        object setup = null;
        if (job.Enemy == "*" && all.Count > 0) setup = all[UnityEngine.Random.Range(0, all.Count)];
        else
            foreach (object o in all)
                if (string.Equals(NameOf(o), job.Enemy, StringComparison.OrdinalIgnoreCase)) { setup = o; break; }
        if (setup == null) { Logger.LogWarning("Enemy not found: " + job.Enemy); return; }

        Type avatar = Find("PlayerAvatar");
        FieldInfo instance = avatar == null ? null : avatar.GetField("instance", Any);
        Component player = instance == null ? null : instance.GetValue(null) as Component;
        if (player == null) { Logger.LogWarning("Player not found"); return; }

        foreach (MethodInfo m in Find("REPOLib.Modules.Enemies").GetMethods(Any))
        {
            ParameterInfo[] ps = m.GetParameters();
            if (m.Name != "SpawnEnemy" || ps.Length == 0 || !ps[0].ParameterType.IsInstanceOfType(setup)) continue;
            object[] args = new object[ps.Length];
            args[0] = setup;
            for (int i = 1; i < ps.Length; i++)
            {
                if (ps[i].ParameterType == typeof(Vector3)) args[i] = player.transform.position;
                else if (ps[i].ParameterType == typeof(Quaternion)) args[i] = Quaternion.identity;
                else if (ps[i].ParameterType == typeof(bool)) args[i] = false;
            }
            object result = m.Invoke(null, args);
            banner = job.Sender + " sent " + NameOf(setup) + "!";
            bannerUntil = Time.unscaledTime + 5f;
            AddTag(result, job.Sender);
            return;
        }
        Logger.LogWarning("SpawnEnemy not found in REPOLib");
    }

    void AddTag(object result, string sender)
    {
        Component c = result as Component;
        IEnumerable many = result as IEnumerable;
        if (c == null && many != null)
            foreach (object o in many) { c = o as Component; if (c != null) break; }
        if (c == null) return;
        Transform target = c.transform;
        Type body = Find("Enemy");
        if (body != null)
        {
            Component[] found = c.GetComponentsInChildren(body, true);
            if (found.Length > 0) target = found[0].transform;
        }
        Tag tag = new Tag();
        tag.Target = target;
        tag.Text = sender;
        tag.Until = Time.unscaledTime + 30f;
        tags.Add(tag);
    }

    void OnGUI()
    {
        GUIStyle style = new GUIStyle(GUI.skin.label);
        style.alignment = TextAnchor.MiddleCenter;
        style.fontStyle = FontStyle.Bold;
        style.fontSize = 28;
        style.normal.textColor = Color.yellow;
        if (Time.unscaledTime < bannerUntil) GUI.Label(new Rect(0, 80, Screen.width, 40), banner, style);

        Camera cam = Camera.main;
        if (cam == null) return;
        style.fontSize = 20;
        tags.RemoveAll(delegate(Tag t) { return t.Target == null || Time.unscaledTime > t.Until; });
        foreach (Tag t in tags)
        {
            if (!t.Target.gameObject.activeInHierarchy) continue;
            Vector3 v = cam.WorldToViewportPoint(t.Target.position + Vector3.up * 2f);
            if (v.z <= 0) continue;
            GUI.Label(new Rect(v.x * Screen.width - 150, (1 - v.y) * Screen.height - 15, 300, 30), t.Text, style);
        }
    }
}
'''


def repo_mod_dir(root):
    return os.path.join(root, "BepInEx", "plugins", "KenyREPO")


def repo_effect(name):
    L4D2_EFFECTS.setdefault(f"REPO: {name}", {"code": name[:4].upper(), "color": "#92400E", "cmd": f"repo:{name}"})


# Vanilla monsters (internal names). The mod adds any others it finds in the game.
for _e in ("Animal", "Bang", "Beamer", "Bowtie", "Ceiling Eye", "Duck", "Floater", "Gnome", "Head", "Hidden",
           "Hunter", "Robe", "Runner", "Slow Mouth", "Slow Walker", "Thin Man", "Tumbler", "Upscream",
           "Valuable Thrower"):
    repo_effect(_e)


def _thunderstore_zip(namespace, package, work):
    """Downloads the latest version of a Thunderstore package."""
    api = f"https://thunderstore.io/api/experimental/package/{namespace}/{package}/"
    agent = {"User-Agent": "Kenyselski"}
    with urllib.request.urlopen(urllib.request.Request(api, headers=agent), timeout=30) as r:
        url = json.load(r)["latest"]["download_url"]
    path = os.path.join(work, package + ".zip")
    with urllib.request.urlopen(urllib.request.Request(url, headers=agent), timeout=120) as r, open(path, "wb") as f:
        shutil.copyfileobj(r, f)
    return path


def install_repo_mod(root, log):
    import subprocess, tempfile, zipfile
    managed = os.path.join(root, "REPO_Data", "Managed")
    if not os.path.isdir(managed):
        raise RuntimeError("Hindi ito ang folder ng R.E.P.O. (walang REPO_Data).")
    windir = os.environ.get("WINDIR", r"C:\Windows")
    csc = os.path.join(windir, "Microsoft.NET", "Framework64", "v4.0.30319", "csc.exe")
    if not os.path.isfile(csc):
        raise RuntimeError("Walang C# compiler (.NET Framework 4) sa PC na ito.")
    bepinex = os.path.join(root, "BepInEx", "core", "BepInEx.dll")
    plugins = os.path.join(root, "BepInEx", "plugins")
    with tempfile.TemporaryDirectory() as work:
        if not os.path.isfile(bepinex):
            log("Downloading BepInEx...")
            with zipfile.ZipFile(_thunderstore_zip("BepInEx", "BepInExPack", work)) as z:
                for info in z.infolist():
                    part = info.filename.split("/", 1)
                    if part[0] != "BepInExPack" or len(part) < 2 or info.is_dir() or ".." in part[1]:
                        continue
                    target = os.path.join(root, *part[1].split("/"))
                    os.makedirs(os.path.dirname(target), exist_ok=True)
                    with z.open(info) as src, open(target, "wb") as dst:
                        shutil.copyfileobj(src, dst)
        os.makedirs(plugins, exist_ok=True)
        has_lib = any("REPOLib.dll" in files for _, _, files in os.walk(plugins))
        if not has_lib:
            log("Downloading REPOLib...")
            lib_dir = os.path.join(plugins, "KenyREPOLib")
            os.makedirs(lib_dir, exist_ok=True)
            with zipfile.ZipFile(_thunderstore_zip("Zehs", "REPOLib", work)) as z:
                for info in z.infolist():
                    if info.filename.lower().endswith(".dll"):
                        with z.open(info) as src, open(os.path.join(lib_dir, os.path.basename(info.filename)), "wb") as dst:
                            shutil.copyfileobj(src, dst)
        log("Building the mod...")
        source = os.path.join(work, "KenyREPO.cs")
        with open(source, "w", encoding="utf-8") as f:
            f.write(REPO_MOD_SOURCE)
        out = repo_mod_dir(root)
        os.makedirs(out, exist_ok=True)
        names = ["mscorlib", "netstandard", "System", "System.Core", "UnityEngine", "UnityEngine.CoreModule",
                 "UnityEngine.IMGUIModule", "UnityEngine.TextRenderingModule"]
        refs = [os.path.join(managed, n + ".dll") for n in names] + [bepinex]
        cmd = [csc, "/nologo", "/noconfig", "/nostdlib+", "/target:library", "/out:" + os.path.join(out, "KenyREPO.dll")]
        cmd += ["/reference:" + r for r in refs if os.path.isfile(r)] + [source]
        done = subprocess.run(cmd, capture_output=True, text=True, errors="replace", creationflags=0x08000000)
        if done.returncode != 0:
            raise RuntimeError((done.stdout + done.stderr)[-1200:])


def uninstall_repo_mod(root):
    """Removes only what this app added. BepInEx and other mods stay."""
    for folder in (repo_mod_dir(root), os.path.join(root, "BepInEx", "plugins", "KenyREPOLib")):
        if os.path.isdir(folder):
            shutil.rmtree(folder)


# ------------- The Mortuary Assistant mod -------------
MA_GAME = "Mortuary Assistant"
MA_DEFAULT_DIR = r"D:\SteamLibrary\steamapps\common\The Mortuary Assistant"
for _label, _code, _action in (
        ("Small Scare", "SML", "TellEventRunner.FireTellEvent:0"),
        ("Medium Scare", "MED", "TellEventRunner.FireTellEvent:1"),
        ("Idle Scare", "IDLE", "SubEventSlinger.IdleEvent"),
        ("Freezer Slam", "SLAM", "ColdStorageDoor.StartSlamming"),
        ("Shadow Man", "SHDW", "Haunt.CallSpirit:SHADOWMAN"),
        ("White Lady", "LADY", "Haunt.CallSpirit:WHITELADY"),
        ("White Man", "WMAN", "Haunt.CallSpirit:WHITEMAN"),
        ("Demon", "DEMN", "Haunt.CallSpirit:DEMON"),
        ("Grandma", "GRMA", "Haunt.CallSpirit:GRANDMA"),
        ("Father", "DAD", "Haunt.CallSpirit:FATHER"),
        ("Young Rebecca", "REBC", "Haunt.CallSpirit:YOUNGREBECCA"),
        ("Lightning", "BOLT", "Haunt.FireLightning"),
        ("Light Flicker", "FLKR", "Haunt.LightFlicker"),
        ("Lock Next Door", "LOCK", "Haunt.LockNextDoor"),
        ("Distraction", "DSTR", "Haunt.DoDistraction")):
    L4D2_EFFECTS[f"MA: {_label}"] = {"code": _code, "color": "#7F1D1D", "cmd": f"ma:{_action}"}

MA_MOD_SOURCE = r'''using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.InteropTypes;
using UnityEngine;

[BepInPlugin("keny.mortuary.tiktok", "Keny Mortuary TikTok", "1.0.0")]
public class KenyMortuaryPlugin : BasePlugin
{
    public override void Load()
    {
        Logic.Logger = Log;
        Logic.Folder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
        AddComponent<KenyRunner>();
        Log.LogInfo("Keny Mortuary TikTok loaded");
    }
}

public class KenyRunner : MonoBehaviour
{
    public KenyRunner(IntPtr ptr) : base(ptr) { }
    void Update() { Logic.Tick(); }
    void OnGUI() { Logic.Draw(); }
}

public static class Logic
{
    public static ManualLogSource Logger;
    public static string Folder;
    static readonly Queue<string[]> jobs = new Queue<string[]>();
    static float nextRead, nextScare, bannerUntil, stopSlamAt;
    static object slamDoor;
    static string banner = "";

    public static void Tick()
    {
        try
        {
            if (Time.unscaledTime >= nextRead)
            {
                nextRead = Time.unscaledTime + 0.3f;
                string path = Path.Combine(Folder, "queue.txt");
                if (File.Exists(path))
                {
                    string[] lines = File.ReadAllLines(path);
                    File.Delete(path);
                    foreach (string line in lines)
                    {
                        string[] part = line.Split('|');
                        if (part.Length >= 2 && jobs.Count < 50) jobs.Enqueue(part);
                    }
                }
            }
            if (slamDoor != null && Time.unscaledTime >= stopSlamAt)
            {
                object door = slamDoor;
                slamDoor = null;
                door.GetType().GetMethod("StopSlamming", Type.EmptyTypes).Invoke(door, null);
            }
            if (jobs.Count > 0 && Time.unscaledTime >= nextScare)
            {
                nextScare = Time.unscaledTime + 4f;
                string[] job = jobs.Dequeue();
                if (Run(job[0]))
                {
                    banner = job[1] + " sent " + job[0].Substring(job[0].IndexOf('.') + 1) + "!";
                    bannerUntil = Time.unscaledTime + 5f;
                }
            }
        }
        catch (Exception e) { Logger.LogError(e.ToString()); }
    }

    // The game strips some Unity search functions, so try each one until one works
    static Il2CppObjectBase Find(Type type)
    {
        object il2 = Il2CppType.From(type);
        Type[] owners = { typeof(Resources), typeof(UnityEngine.Object), typeof(UnityEngine.Object) };
        string[] names = { "FindObjectsOfTypeAll", "FindObjectsOfType", "FindObjectsOfType" };
        object[][] args = { new object[] { il2 }, new object[] { il2 }, new object[] { il2, false } };
        for (int i = 0; i < names.Length; i++)
        {
            try
            {
                Type[] kinds = args[i].Length == 1 ? new Type[] { il2.GetType() } : new Type[] { il2.GetType(), typeof(bool) };
                MethodInfo m = owners[i].GetMethod(names[i], kinds);
                if (m == null) continue;
                System.Collections.IEnumerable list = m.Invoke(null, args[i]) as System.Collections.IEnumerable;
                if (list == null) continue;
                foreach (object o in list)
                {
                    Il2CppObjectBase item = o as Il2CppObjectBase;
                    if (item == null) continue;
                    // Skip inactive copies and templates
                    if (new Component(item.Pointer).gameObject.activeInHierarchy) return item;
                }
            }
            catch (Exception e) { Logger.LogWarning(names[i] + " failed: " + (e.InnerException ?? e).Message); }
        }
        return null;
    }

    // action looks like "Haunt.FireLightning"
    static bool Run(string action)
    {
        // "Class.Method" or "Class.Method:number" for a size setting
        string[] call = action.Split(':');
        string[] part = call[0].Split('.');
        Type type = Assembly.Load("Assembly-CSharp").GetType(part[0]);
        if (type == null) { Logger.LogWarning("Class not found: " + part[0]); return false; }
        Il2CppObjectBase found = Find(type);
        if (found == null) { Logger.LogWarning(part[0] + " is not active. Start a shift first."); return false; }
        object target = Activator.CreateInstance(type, new object[] { found.Pointer });
        MethodInfo method = null;
        foreach (MethodInfo candidate in type.GetMethods())
            if (candidate.Name == part[1] && candidate.GetParameters().Length == (part[1] == "CallSpirit" ? 3 : call.Length - 1)) { method = candidate; break; }
        if (method == null) { Logger.LogWarning("Method not found: " + action); return false; }
        object[] args = null;
        if (call.Length > 1)
        {
            object choice = Enum.Parse(method.GetParameters()[0].ParameterType, call[1]);
            args = part[1] == "CallSpirit" ? new object[] { choice, SpotInFront(), true } : new object[] { choice };
        }
        method.Invoke(target, args);
        if (part[1] == "StartSlamming") { slamDoor = target; stopSlamAt = Time.unscaledTime + 6f; }
        Logger.LogInfo("Triggered " + action);
        return true;
    }

    // A floor spot a few steps ahead of the player, turned to face them
    static Transform SpotInFront()
    {
        Transform eye = Camera.main.transform;
        Vector3 ahead = eye.forward;
        ahead.y = 0;
        ahead = ahead.normalized;
        GameObject spot = new GameObject("KenySpot");
        spot.transform.position = eye.position + ahead * 2.5f - new Vector3(0, 1.6f, 0);
        spot.transform.forward = -ahead;
        UnityEngine.Object.Destroy(spot, 60f);
        return spot.transform;
    }

    public static void Draw()
    {
        if (Time.unscaledTime >= bannerUntil) return;
        GUI.color = Color.yellow;
        GUI.Label(new Rect(Screen.width / 2 - 150, 60, 600, 40), banner);
        GUI.color = Color.white;
    }
}
'''


def ma_mod_dir(root):
    return os.path.join(root, "BepInEx", "plugins", "KenyMortuary")


def _roslyn_csc(work):
    """Modern C# compiler. The old Windows csc.exe fails with CS0008 on Il2Cpp interop DLLs."""
    import zipfile
    home = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "Kenyselski", "roslyn-4.8.0")
    csc = os.path.join(home, "csc.exe")
    if os.path.isfile(csc):
        return csc
    path = os.path.join(work, "roslyn.zip")
    url = "https://www.nuget.org/api/v2/package/Microsoft.Net.Compilers.Toolset/4.8.0"
    request = urllib.request.Request(url, headers={"User-Agent": "Kenyselski"})
    with urllib.request.urlopen(request, timeout=120) as r, open(path, "wb") as f:
        shutil.copyfileobj(r, f)
    # Extract to a temporary folder first so a broken download is never reused
    partial = home + ".partial"
    shutil.rmtree(partial, ignore_errors=True)
    with zipfile.ZipFile(path) as z:
        for info in z.infolist():
            name = info.filename
            if name.startswith("tasks/net472/") and not info.is_dir() and ".." not in name:
                target = os.path.join(partial, *name.split("/")[2:])
                os.makedirs(os.path.dirname(target), exist_ok=True)
                with z.open(info) as src, open(target, "wb") as dst:
                    shutil.copyfileobj(src, dst)
    shutil.rmtree(home, ignore_errors=True)
    os.rename(partial, home)
    return csc


def install_ma_mod(root, mod_source=None, out=None, name="KenyMortuary", extra=()):
    import subprocess, tempfile
    core = os.path.join(root, "BepInEx", "core")
    interop = os.path.join(root, "BepInEx", "interop")
    dotnet = os.path.join(root, "dotnet")
    if not os.path.isfile(os.path.join(core, "BepInEx.Unity.IL2CPP.dll")):
        raise RuntimeError("Walang BepInEx 6 IL2CPP sa folder na ito.")
    if not os.path.isfile(os.path.join(interop, "Assembly-CSharp.dll")) or not os.path.isdir(dotnet):
        raise RuntimeError("Buksan muna ang game hanggang main menu, tapos isara.")
    refs = [os.path.join(dotnet, n) for n in os.listdir(dotnet)
            if n.startswith(("System.", "mscorlib", "netstandard")) and n.endswith(".dll") and "Native" not in n]
    refs += [os.path.join(core, n + ".dll") for n in ("BepInEx.Core", "BepInEx.Unity.IL2CPP", "Il2CppInterop.Runtime")]
    refs += [os.path.join(interop, n + ".dll") for n in ("Il2Cppmscorlib", "UnityEngine.CoreModule",
                                                       "UnityEngine.IMGUIModule", "UnityEngine.TextRenderingModule") + tuple(extra)]
    out = out or ma_mod_dir(root)
    os.makedirs(out, exist_ok=True)
    with tempfile.TemporaryDirectory() as work:
        csc = _roslyn_csc(work)
        source = os.path.join(work, name + ".cs")
        with open(source, "w", encoding="utf-8") as f:
            f.write(mod_source or MA_MOD_SOURCE)
        # A response file keeps the long reference list off the command line
        options = os.path.join(work, "build.rsp")
        with open(options, "w", encoding="utf-8") as f:
            f.write("/nostdlib+\n/target:library\n")
            f.write(f'/out:"{os.path.join(out, name + ".dll")}"\n')
            for ref in refs:
                if os.path.isfile(ref):
                    f.write(f'/reference:"{ref}"\n')
            f.write(f'"{source}"\n')
        done = subprocess.run([csc, "/nologo", "/noconfig", "@" + options], capture_output=True, text=True,
                              errors="replace", creationflags=0x08000000)
        if done.returncode != 0:
            raise RuntimeError((done.stdout + done.stderr)[-1200:])


# ------------- Shred a Billion mod -------------
SAB_GAME = "Shred a Billion"
SAB_DEFAULT_DIR = r"C:\Program Files (x86)\Steam\steamapps\common\SHRED A BILLION"
for _label, _code, _action in (
        ("Give $10K", "GIVE", "GiveMoney"), ("Take $5K", "TAKE", "TakeMoney"), ("Launch Player", "UP", "Launch"),
        ("Money Delivery", "DLVR", "MoneyDelivery"), ("Golden Pallet", "PLLT", "GoldenPallet"),
        ("Shredder Overdrive", "OVER", "ShredderOverdrive"), ("Gold Fever", "FEVR", "GoldFever"),
        ("Golden Minute", "GMIN", "GoldenMinute"), ("Jackpot Crate", "CRAT", "JackpotCrate"),
        ("Flash Sale", "SALE", "FlashSale")):
    L4D2_EFFECTS[f"SAB: {_label}"] = {"code": _code, "color": "#166534", "cmd": f"sab:{_action}"}

SAB_MOD_SOURCE = r'''using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.InteropTypes;
using UnityEngine;

[BepInPlugin("keny.shredbillion.tiktok", "Keny Shred A Billion TikTok", "1.0.0")]
public class KenySabPlugin : BasePlugin
{
    public override void Load()
    {
        Logic.Logger = Log;
        Logic.Folder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
        AddComponent<KenyRunner>();
        Log.LogInfo("Keny Shred A Billion TikTok loaded");
    }
}

public class KenyRunner : MonoBehaviour
{
    public KenyRunner(IntPtr ptr) : base(ptr) { }
    void Update() { Logic.Tick(); }
    void OnGUI() { Logic.Draw(); }
}

public static class Logic
{
    public static ManualLogSource Logger;
    public static string Folder;
    static readonly Queue<string[]> jobs = new Queue<string[]>();
    static float nextRead, nextRun, bannerUntil;
    static int tries;
    static string banner = "";

    public static void Tick()
    {
        try
        {
            if (Time.unscaledTime >= nextRead)
            {
                nextRead = Time.unscaledTime + 0.3f;
                string path = Path.Combine(Folder, "queue.txt");
                if (File.Exists(path))
                {
                    string[] lines = File.ReadAllLines(path);
                    File.Delete(path);
                    foreach (string line in lines)
                    {
                        string[] part = line.Split('|');
                        if (part.Length >= 2 && jobs.Count < 100) jobs.Enqueue(part);
                    }
                }
            }
            if (jobs.Count > 0 && Time.unscaledTime >= nextRun)
            {
                nextRun = Time.unscaledTime + 1f;
                string[] job = jobs.Peek();
                bool done = false;
                try { done = Run(job[0]); }
                catch (Exception e) { Logger.LogError(e.ToString()); }
                if (done)
                {
                    banner = job[1] + " sent " + job[0] + "!";
                    bannerUntil = Time.unscaledTime + 5f;
                }
                // Retry for up to a minute, for example while another vault event is running
                if (done || ++tries >= 60) { jobs.Dequeue(); tries = 0; }
            }
        }
        catch (Exception e) { Logger.LogError(e.ToString()); }
    }

    static object Get(string assembly, string name)
    {
        Type type = Assembly.Load(assembly).GetType(name);
        if (type == null) { Logger.LogWarning("Class not found: " + name); return null; }
        UnityEngine.Object found = UnityEngine.Object.FindObjectOfType(Il2CppType.From(type));
        if (found == null) return null;
        return Activator.CreateInstance(type, new object[] { ((Il2CppObjectBase)found).Pointer });
    }

    static MethodInfo Method(object target, string name, int count)
    {
        foreach (MethodInfo m in target.GetType().GetMethods())
            if (m.Name == name && m.GetParameters().Length == count) return m;
        throw new MissingMethodException(name);
    }

    static bool Run(string action)
    {
        if (action == "GiveMoney" || action == "TakeMoney")
        {
            object money = Get("Game.Progression", "Game.Progression.EconomyService");
            if (money == null) return false;
            if (action == "GiveMoney")
            {
                MethodInfo add = Method(money, "Add", 2);
                object source = Enum.Parse(add.GetParameters()[1].ParameterType, "Reward");
                add.Invoke(money, new object[] { 10000.0, source });
                return true;
            }
            double have = (double)money.GetType().GetProperty("Dollars").GetValue(money);
            if (have <= 0) return true;
            return (bool)Method(money, "TrySpend", 1).Invoke(money, new object[] { Math.Min(have, 5000.0) });
        }
        if (action == "Launch")
        {
            object player = Get("Game.Player", "Game.Player.PlayerController");
            if (player == null) return false;
            Method(player, "AddExternalVelocity", 1).Invoke(player, new object[] { new Vector3(0f, 12f, 0f) });
            return true;
        }
        // Everything else is one of the game's own vault events
        object events = Get("Game.Events", "Game.Events.VaultEventService");
        if (events == null) return false;
        MethodInfo trigger = Method(events, "Trigger", 1);
        object kind = Enum.Parse(trigger.GetParameters()[0].ParameterType, action);
        return (bool)trigger.Invoke(events, new object[] { kind });
    }

    public static void Draw()
    {
        if (Time.unscaledTime >= bannerUntil) return;
        GUI.color = Color.yellow;
        GUI.Label(new Rect(Screen.width / 2 - 150, 60, 600, 40), banner);
        GUI.color = Color.white;
    }
}
'''

def sab_mod_dir(root):
    return os.path.join(root, "BepInEx", "plugins", "KenyShred")


def install_sab_mod(root):
    install_ma_mod(root, SAB_MOD_SOURCE, sab_mod_dir(root), "KenyShred")


# ------------- Granny mod -------------
GRANNY_GAME = "Granny"
GRANNY_DEFAULT_DIR = r"C:\Program Files (x86)\Steam\steamapps\common\Granny"
for _label, _code, _action in (
        ("Bear Trap", "TRAP", "BearTrap"), ("Call Granny", "CALL", "CallGranny"),
        ("Fast Granny", "FAST", "FastGranny"), ("Slow Granny", "SLOW", "SlowGranny"),
        ("Make Noise", "NOIS", "MakeNoise"), ("Pepper Spray Granny", "PEPR", "Pepper"),
        ("Giant Granny", "BIG", "GiantGranny"), ("Tiny Granny", "TINY", "TinyGranny"),
        ("Slow Motion", "SLMO", "SlowMotion"), ("Turbo Mode", "TRBO", "Turbo"),
        ("Dancing Granny", "DNCE", "Dance")):
    L4D2_EFFECTS[f"Granny: {_label}"] = {"code": _code, "color": "#57534E", "cmd": f"granny:{_action}"}

GRANNY_MOD_SOURCE = r'''using System;
using System.Collections.Generic;
using System.IO;
using System.Reflection;
using BepInEx;
using BepInEx.Logging;
using BepInEx.Unity.IL2CPP;
using Il2CppInterop.Runtime;
using Il2CppInterop.Runtime.InteropTypes;
using Il2CppInterop.Runtime.InteropTypes.Arrays;
using UnityEngine;

[BepInPlugin("keny.granny.tiktok", "Keny Granny TikTok", "1.0.0")]
public class KenyGrannyPlugin : BasePlugin
{
    public override void Load()
    {
        Logic.Logger = Log;
        Logic.Folder = Path.GetDirectoryName(Assembly.GetExecutingAssembly().Location);
        AddComponent<KenyRunner>();
        Log.LogInfo("Keny Granny TikTok loaded");
    }
}

public class KenyRunner : MonoBehaviour
{
    public KenyRunner(IntPtr ptr) : base(ptr) { }
    void Update() { Logic.Tick(); }
    void OnGUI() { Logic.Draw(); }
}

public static class Logic
{
    public static ManualLogSource Logger;
    public static string Folder;
    static readonly Queue<string[]> jobs = new Queue<string[]>();
    static float nextRead, nextRun, bannerUntil, boostUntil, boostSpeed, oldFollow, oldNav;
    static object boosted;
    static int tries;
    static string banner = "";

    public static void Tick()
    {
        try
        {
            KeepSpeed();
            EndExpired();
            Dance();
            if (Time.unscaledTime >= nextRead)
            {
                nextRead = Time.unscaledTime + 0.3f;
                string path = Path.Combine(Folder, "queue.txt");
                if (File.Exists(path))
                {
                    string[] lines = File.ReadAllLines(path);
                    File.Delete(path);
                    foreach (string line in lines)
                    {
                        string[] part = line.Split('|');
                        if (part.Length < 2) continue;
                        if (part[0].StartsWith("Sound:"))
                        {
                            // Sounds play right away, even in the menu
                            try { PlaySound(part[0].Substring(6)); }
                            catch (Exception e) { Logger.LogError(e.ToString()); }
                        }
                        else if (jobs.Count < 100)
                        {
                            if (part[0].StartsWith("Noise:"))
                            {
                                try { PlaySound(part[0].Substring(6)); }
                                catch (Exception e) { Logger.LogError(e.ToString()); }
                                part[0] = "MakeNoise";
                            }
                            jobs.Enqueue(part);
                        }
                    }
                }
            }
            if (jobs.Count > 0 && Time.unscaledTime >= nextRun)
            {
                nextRun = Time.unscaledTime + 1f;
                string[] job = jobs.Peek();
                bool done = false;
                try { done = Run(job[0]); }
                catch (Exception e) { Logger.LogError(e.ToString()); }
                if (done)
                {
                    banner = job[1] + " sent " + job[0] + "!";
                    bannerUntil = Time.unscaledTime + 5f;
                }
                // Retry for up to a minute, for example while still in the menu
                if (done || ++tries >= 60) { jobs.Dequeue(); tries = 0; }
            }
        }
        catch (Exception e) { Logger.LogError(e.ToString()); }
    }

    static object Granny()
    {
        Type type = Assembly.Load("Assembly-CSharp").GetType("EnemyAIGranny");
        if (type == null) { Logger.LogWarning("Class not found: EnemyAIGranny"); return null; }
        var found = UnityEngine.Object.FindObjectsOfType(Il2CppType.From(type), false);
        if (found == null || found.Length == 0) return null;
        return Activator.CreateInstance(type, new object[] { ((Il2CppObjectBase)found[0]).Pointer });
    }

    static object Get(object target, string name)
    {
        PropertyInfo p = target.GetType().GetProperty(name);
        if (p == null) throw new MissingMemberException(name);
        return p.GetValue(target);
    }

    static void Set(object target, string name, object value)
    {
        target.GetType().GetProperty(name).SetValue(target, value);
    }

    static bool Run(string action)
    {
        object granny = Granny();
        if (granny == null) return false;
        // These would fight with the dance, so they wait until it ends
        if (dancer != null && (action == "FastGranny" || action == "SlowGranny" || action == "GiantGranny" || action == "TinyGranny" || action == "CallGranny")) return false;
        if (action == "Dance")
        {
            End("dance");
            End("size");
            StopSpeed();
            Transform body = ((MonoBehaviour)granny).transform;
            object nav = Get(granny, "navComponent");
            float walk = (float)Get(nav, "speed");
            Vector3 size = body.localScale;
            dancer = body;
            dancerNav = nav;
            dancerSize = size;
            Timed("dance", 10f, () =>
            {
                dancer = null;
                body.localScale = size;
                Set(nav, "speed", walk);
            });
            // Optional music: add a sound named dance.wav
            if (File.Exists(Path.Combine(Path.Combine(Folder, "sounds"), "dance.wav"))) PlaySound("dance.wav");
            return true;
        }
        if (action == "BearTrap")
        {
            // The game's own routine: she drops the trap about 10 seconds later
            object routine = granny.GetType().GetMethod("dropBearTrap", Type.EmptyTypes).Invoke(granny, null);
            ((MonoBehaviour)granny).StartCoroutine((Il2CppSystem.Collections.IEnumerator)routine);
            return true;
        }
        if (action == "CallGranny")
        {
            Transform player = (Transform)Get(granny, "player");
            if (player == null) return false;
            object nav = Get(granny, "navComponent");
            Vector3 spot = player.position - player.forward * 4f;
            bool moved = (bool)nav.GetType().GetMethod("Warp").Invoke(nav, new object[] { spot });
            if (moved) granny.GetType().GetMethod("newNav", Type.EmptyTypes).Invoke(granny, null);
            return moved;
        }
        if (action == "FastGranny" || action == "SlowGranny")
        {
            StopSpeed();
            object nav = Get(granny, "navComponent");
            oldFollow = (float)Get(granny, "grannysFollowSpeed");
            oldNav = (float)Get(nav, "speed");
            boostSpeed = oldFollow * (action == "FastGranny" ? 1.7f : 0.4f);
            Set(granny, "grannysFollowSpeed", boostSpeed);
            boosted = granny;
            boostUntil = Time.unscaledTime + 15f;
            return true;
        }
        if (action == "MakeNoise")
        {
            Transform player = (Transform)Get(granny, "player");
            if (player == null) return false;
            // The game's own noise marker, the one a falling item leaves for her
            foreach (var o in Resources.FindObjectsOfTypeAll(Il2CppType.Of<GameObject>()))
            {
                if (o.name != "NoiceObject") continue;
                UnityEngine.Object.Instantiate(o, player.position, Quaternion.identity);
                Set(granny, "grannyHearObject", true);
                return true;
            }
            Logger.LogWarning("NoiceObject not found");
            return false;
        }
        if (action == "Pepper")
        {
            Set(granny, "hitByPepper", true);
            Set(granny, "hitByPepperStart", true);
            return true;
        }
        if (action == "GiantGranny" || action == "TinyGranny")
        {
            Transform body = ((MonoBehaviour)granny).transform;
            End("size");
            Vector3 old = body.localScale;
            body.localScale = old * (action == "GiantGranny" ? 1.5f : 0.6f);
            Timed("size", 20f, () => body.localScale = old);
            return true;
        }
        if (action == "SlowMotion" || action == "Turbo")
        {
            if (Time.timeScale <= 0f) return false;  // the game is paused
            End("time");
            float speed = action == "Turbo" ? 1.6f : 0.5f;
            Time.timeScale = speed;
            Timed("time", 10f, () => { if (Mathf.Abs(Time.timeScale - speed) < 0.01f) Time.timeScale = 1f; });
            return true;
        }
        Logger.LogWarning("Unknown action: " + action);
        return true;
    }

    static Transform dancer;
    static object dancerNav;
    static Vector3 dancerSize;

    // Spins and bounces her while she stands still
    static void Dance()
    {
        if (dancer == null || Time.timeScale <= 0f) return;
        try
        {
            Set(dancerNav, "speed", 0f);
            dancer.Rotate(0f, 360f * Time.deltaTime, 0f);
            float beat = Mathf.Sin(Time.time * 12f) * 0.12f;
            dancer.localScale = Vector3.Scale(dancerSize, new Vector3(1f - beat, 1f + beat, 1f - beat));
        }
        catch (Exception) { dancer = null; }  // the level was reloaded
    }

    static readonly Dictionary<string, float> endsAt = new Dictionary<string, float>();
    static readonly Dictionary<string, Action> undo = new Dictionary<string, Action>();

    static void Timed(string key, float seconds, Action restore)
    {
        endsAt[key] = Time.unscaledTime + seconds;
        undo[key] = restore;
    }

    static void End(string key)
    {
        Action restore;
        if (!undo.TryGetValue(key, out restore)) return;
        undo.Remove(key);
        endsAt.Remove(key);
        try { restore(); }
        catch (Exception) { }  // the level was reloaded
    }

    static void EndExpired()
    {
        foreach (string key in new List<string>(endsAt.Keys))
            if (Time.unscaledTime >= endsAt[key]) End(key);
    }

    static AudioSource speaker;
    static readonly Dictionary<string, AudioClip> clips = new Dictionary<string, AudioClip>();

    // Plays a 16-bit WAV from the sounds folder
    static void PlaySound(string file)
    {
        string path = Path.Combine(Path.Combine(Folder, "sounds"), Path.GetFileName(file));
        if (!File.Exists(path)) { Logger.LogWarning("Sound not found: " + file); return; }
        AudioClip clip;
        if (!clips.TryGetValue(path, out clip))
        {
            byte[] data = File.ReadAllBytes(path);
            int channels = 0, rate = 0, bits = 0, pos = 12;
            while (pos + 8 <= data.Length)
            {
                string id = System.Text.Encoding.ASCII.GetString(data, pos, 4);
                int size = BitConverter.ToInt32(data, pos + 4);
                pos += 8;
                if (size < 0) break;
                if (id == "fmt ")
                {
                    channels = BitConverter.ToInt16(data, pos + 2);
                    rate = BitConverter.ToInt32(data, pos + 4);
                    bits = BitConverter.ToInt16(data, pos + 14);
                }
                else if (id == "data" && bits == 16 && channels > 0)
                {
                    int count = Math.Min(size, data.Length - pos) / 2;
                    var samples = new Il2CppStructArray<float>((long)count);
                    for (int i = 0; i < count; i++) samples[i] = BitConverter.ToInt16(data, pos + i * 2) / 32768f;
                    clip = AudioClip.Create(file, count / channels, channels, rate, false);
                    clip.SetData(samples, 0);
                    clip.hideFlags = HideFlags.HideAndDontSave;
                    clips[path] = clip;
                    break;
                }
                pos += size + (size & 1);
            }
        }
        if (clip == null) { Logger.LogWarning("Not a 16-bit WAV: " + file); return; }
        if (speaker == null)
        {
            var holder = new GameObject("KenySpeaker");
            UnityEngine.Object.DontDestroyOnLoad(holder);
            holder.hideFlags = HideFlags.HideAndDontSave;
            speaker = holder.AddComponent<AudioSource>();
        }
        speaker.PlayOneShot(clip);
    }

    static void KeepSpeed()
    {
        if (boosted == null) return;
        if (Time.unscaledTime >= boostUntil) { StopSpeed(); return; }
        try
        {
            object nav = Get(boosted, "navComponent");
            // Leave her alone while she is stopped (knocked out, attacking)
            if ((float)Get(nav, "speed") > 0.1f) Set(nav, "speed", boostSpeed);
        }
        catch (Exception) { boosted = null; }
    }

    static void StopSpeed()
    {
        if (boosted == null) return;
        try
        {
            Set(boosted, "grannysFollowSpeed", oldFollow);
            Set(Get(boosted, "navComponent"), "speed", oldNav);
        }
        catch (Exception) { }  // the level was reloaded
        boosted = null;
    }

    public static void Draw()
    {
        if (Time.unscaledTime >= bannerUntil) return;
        GUI.color = Color.yellow;
        GUI.Label(new Rect(Screen.width / 2 - 150, 60, 600, 40), banner);
        GUI.color = Color.white;
    }
}
'''


def granny_mod_dir(root):
    return os.path.join(root, "BepInEx", "plugins", "KenyGranny")


def install_granny_mod(root):
    install_ma_mod(root, GRANNY_MOD_SOURCE, granny_mod_dir(root), "KenyGranny", ("UnityEngine.AudioModule",))


def granny_sounds_dir(root):
    return os.path.join(granny_mod_dir(root), "sounds")


def granny_sound_effect(file):
    name = os.path.splitext(file)[0]
    L4D2_EFFECTS.setdefault(f"Granny: Sound {name}", {"code": "SND", "color": "#0F766E", "cmd": f"granny:Sound:{file}"})
    # Same sound, but Granny also comes to where the player is
    L4D2_EFFECTS.setdefault(f"Granny: Noise {name}", {"code": "LURE", "color": "#B45309", "cmd": f"granny:Noise:{file}"})


def add_granny_sound(root, path):
    """Copies a 16-bit WAV into the mod folder and makes it a trigger effect."""
    with wave.open(path, "rb") as w:
        if w.getsampwidth() != 2:
            raise ValueError("16-bit WAV lang ang puwede.")
    file = os.path.basename(path).replace("|", "_")
    file = os.path.splitext(file)[0] + ".wav"
    os.makedirs(granny_sounds_dir(root), exist_ok=True)
    shutil.copyfile(path, os.path.join(granny_sounds_dir(root), file))
    granny_sound_effect(file)


# ------------- Owner lock -------------
# Only a PC with the matching owner.key gets every game. Everyone else gets R.E.P.O. only.
OWNER_HASH = "41f0e5643d49ddae6b619279351fda6696e197001d177acef34f60c9e047ca04"


def _is_owner():
    import hashlib
    path = os.path.join(os.environ.get("LOCALAPPDATA", os.path.expanduser("~")), "Kenyselski", "owner.key")
    try:
        with open(path, encoding="utf-8-sig") as f:
            return hashlib.sha256(f.read().strip().encode()).hexdigest() == OWNER_HASH
    except (OSError, UnicodeError):
        return False


IS_OWNER = _is_owner()


# ------------- Auto update -------------
APP_VERSION = "4.1"   # raise this number every time you publish an update


def _version_number(text):
    return tuple(int(x) for x in str(text).split("."))


def _download(url):
    if not url.startswith("https://"):
        raise ValueError("Update links must start with https://")
    request = urllib.request.Request(url, headers={"User-Agent": "Kenyselski", "Cache-Control": "no-cache"})
    with urllib.request.urlopen(request, timeout=30) as r:
        return r.read()


def start_update_checks(app):
    """update_url.txt holds the https link to version.json."""
    try:
        with open("update_url.txt", encoding="utf-8-sig") as f:
            address = f.read().strip()
    except OSError:
        return
    target = os.path.abspath(__file__)
    skipped = set()

    def offer(version, data):
        if not messagebox.askyesno("Update", f"May bagong version ({version}). I-update na ngayon?"):
            skipped.add(version)
            return
        try:
            shutil.copy2(target, target + ".bak")
            with open(target + ".new", "wb") as f:
                f.write(data)
            os.replace(target + ".new", target)
        except OSError as e:
            messagebox.showerror("Update", f"Hindi na-update: {e}")
            return
        messagebox.showinfo("Update", "Na-update na. Isara at buksan ulit ang app.")
        app.destroy()

    def check():
        try:
            info = json.loads(_download(address).decode("utf-8-sig"))
            version = str(info["version"])
            if version in skipped or _version_number(version) <= _version_number(APP_VERSION):
                return
            data = _download(info["url"])
            import hashlib
            if hashlib.sha256(data).hexdigest() != info["sha256"]:
                return   # incomplete or changed file, try again later
            compile(data, "update", "exec")   # never install a file that cannot run
            app.after(0, offer, version, data)
        except Exception as e:
            app.after(0, app.log, f"[UPDATE] Check failed: {e}")

    def repeat():
        # Never interrupt a running live
        if not getattr(app, "live_connected", False) and not getattr(app, "want_live", False):
            threading.Thread(target=check, daemon=True).start()
        app.after(5 * 60 * 1000, repeat)

    app.after(3000, repeat)


def game_of(trig):
    # Lumang triggers na walang "game": ang Maze: ay sa Roblox, ang iba sa L4D2
    return trig.get("game") or ("Roblox" if str(trig.get("effect", "")).startswith("Maze:") else L4D2)


def game_effects(game):
    if game == L4D2:
        return [n for n in L4D2_EFFECTS if not n.startswith(("Maze:", "REPO:", "MA:", "SAB:", "Granny:"))]
    if game == GRANNY_GAME:
        return [n for n in L4D2_EFFECTS if n.startswith("Granny:")]
    if game == SAB_GAME:
        return [n for n in L4D2_EFFECTS if n.startswith("SAB:")]
    if game == MA_GAME:
        return [n for n in L4D2_EFFECTS if n.startswith("MA:")]
    if game == REPO_GAME:
        return [n for n in L4D2_EFFECTS if n.startswith("REPO:")]
    return [n for n in L4D2_EFFECTS if n.startswith("Maze:")] if game == "Roblox" else []


# Maze effects na may oras, at ang pinakamahabang segundo na tinatanggap ng game
MAZE_DURATION_MAX = {"mic": 600, "super": 600, "silent": 600, "duck": 60, "jumpscare": 5}
for _a in "budots chicken baby bighead tsinelas slippery toilet magnet reverse panic dancing pilay marites".split():
    MAZE_DURATION_MAX[_a] = 120


class GiftImageCache:
    """Downloads real TikTok Gift icons (PNG/WebP) with browser headers and caches locally."""
    def __init__(self, on_ready_callback=None):
        os.makedirs(GIFTS_CACHE_DIR, exist_ok=True)
        self.tk_cache = {}
        self.downloading = set()
        self.failed_until = {}
        self.slots = threading.Semaphore(4)
        self.on_ready = on_ready_callback

    def get(self, gift, size=(48, 48)):
        if not HAS_PIL:
            return None
        key = f"{gift['id']}_{size[0]}"
        if key in self.tk_cache:
            return self.tk_cache[key]

        local_png = os.path.join(GIFTS_CACHE_DIR, f"{gift['id']}.png")
        if os.path.exists(local_png):
            try:
                pil_img = Image.open(local_png).convert("RGBA").resize(size, Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(pil_img)
                self.tk_cache[key] = photo
                return photo
            except Exception:
                try:
                    os.remove(local_png)
                except Exception:
                    pass

        now = time.time()
        if gift["id"] not in self.downloading and now > self.failed_until.get(gift["id"], 0) and gift.get("url"):
            self.downloading.add(gift["id"])
            threading.Thread(
                target=self._limited_download,
                args=(gift, local_png),
                daemon=True,
            ).start()

        return self._make_placeholder(gift, size)

    def _limited_download(self, gift, local_png):
        with self.slots:
            self._download_worker(gift, local_png)

    def _download_worker(self, gift, local_png):
        url = gift.get("url", "")
        candidates = [url]
        if "~tplv-obj.webp" in url:
            candidates.append(url.replace("~tplv-obj.webp", "~tplv-obj.png"))
        elif "~tplv-obj.png" in url:
            candidates.append(url.replace("~tplv-obj.png", "~tplv-obj.webp"))

        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36",
            "Referer": "https://www.tiktok.com/",
            "Accept": "image/avif,image/webp,image/apng,image/*,*/*;q=0.8",
        }
        success = False
        for target_url in candidates:
            try:
                req = urllib.request.Request(target_url, headers=headers)
                with urllib.request.urlopen(req, timeout=8) as resp:
                    raw = resp.read()
                img = Image.open(BytesIO(raw)).convert("RGBA")
                img.save(local_png, "PNG")
                success = True
                break
            except Exception:
                continue

        self.downloading.discard(gift["id"])
        if success:
            for k in list(self.tk_cache.keys()):
                if k.startswith(f"{gift['id']}_"):
                    del self.tk_cache[k]
            if self.on_ready:
                self.on_ready()
        else:
            self.failed_until[gift["id"]] = time.time() + 30

    def _make_placeholder(self, gift, size):
        w, h = size
        img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        draw = ImageDraw.Draw(img)
        draw.rounded_rectangle([2, 2, w - 2, h - 2], radius=12, fill=gift.get("color", "#3B82F6"))
        initials = "".join(word[0] for word in gift["name"].split()[:2]).upper()
        draw.text((w // 2 - 7, h // 2 - 6), initials, fill="white")
        return ImageTk.PhotoImage(img)


def _make_horn_wav(seconds=0.9, rate=22050):
    """Builds a low two-note horn as WAV bytes, so no sound file is needed."""
    frames = bytearray()
    total = int(seconds * rate)
    for i in range(total):
        t = i / rate
        value = sum(1 if (t * f) % 1 < 0.5 else -1 for f in (185, 233))
        fade = min(1.0, i / 600, (total - i) / 600)
        frames += int(value * 6000 * fade).to_bytes(2, "little", signed=True)
    out = BytesIO()
    with wave.open(out, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(rate)
        w.writeframes(bytes(frames))
    return out.getvalue()


def play_status_sound(connected):
    """Beep on connect, horn on disconnect. Runs in the background."""
    if os.name != "nt":
        return

    def work():
        try:
            import winsound
            if connected:
                winsound.Beep(1200, 250)
            else:
                winsound.PlaySound(_make_horn_wav(), winsound.SND_MEMORY)
        except Exception:
            pass

    threading.Thread(target=work, daemon=True).start()


# Mortuary Assistant cover (PNG, 144x200)
GAME_IMAGES[MA_GAME] = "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"
SOON_GAMES = ("GTA V",)
GAME_IMAGES["Granny"] = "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"
GAME_IMAGES["Shred a Billion"] = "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"
GAME_IMAGES["GTA V"] = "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RifOO/u817z6tXEYW4Zh23ZPX+8Tjz++cmil5dhdXW179+5Jp9PtxXYhBLRUCwjGCZaqIdwSSfq/m47/Py3baQ3oCXHzFLpKCHlxifm0carPRQrAGLtN92+vuy4O+b9+91vnn3sRlviuP/3poQce/MTHPn7H7+845+xzH7jvwQfuus9tNL/0uS++4uUvf37/waefePrtb3vbO9/xjl//+tfdXT27du38xMc/+eADDxbzHR9834cGl6944rEneCR+/8c7g97MQpvuKuG5DSkEQqizq1NHoBTTCGFCGYZlWWalWgUuU7Y9tHKlo9lxHO9/fv+9995NNQJLEvIYU4wpBsBKKc44IcR2bMEZj0IpOGc8jiMvaFbri5qBJiYn52Zr7cXud73zHTOT07VqlVANIzzYP7Bnz7NOOl0sdti2k88XZ+dm165b69gOZwwALMMCACVBCIkQufnmm9/97ncnk6uWquwvOacvXs4XRB7R6T+1lOb/lUU9TVLgVIk5AUl1qgkhVq9Z/b73vv/aN7xxZnr6a//4tW9/81u7d+7etGnztde9aWBwxbatZ3R0dGKMuzs6NE174xveeOZZZ2KCDx0+NDo2um7duo9d/7FtW7eNj47fd9d9vht86ctfeXbP3t/99o7vf//7oxPjX/35T8e67DCfcQNfKUk02tPbncmkECKAkAKlKM60FXjMQKmeru5iW9Fn/tj42O23325Zlq7rp9qUMUaO4+DFxXKz2VxcLEVRrGlaFAXVanlhbr5SLntuWK16nEN7Z+e73/POf/u3r1968YXP7X2uv7+/vLiIAc/Nzm3cuMm07N//7o6hoVU33PCpm266iTN+8sTJ7u7uKIigpR8MoFDS+H348JHHHnvsRb1vfzkYY1EUveg9p6/WqRHHccIR+4sFT5ar9bekBxkAlEySMDQ5OXXttdc9+vCj73vP+1asHHrH370jn28jlOim8Y2v/9MVl13xj1/6B8/1khOVEgoA3V091113nZTye9/792/967fe/va3c86jKMIY5/LZ0dGTPd3dIyMjmVT6ve/7wFPPPH3eBRd//d//+/maWyXEDX3J4nwu293dpRu2kErXtZla/YrXvVo3DBazjmLRIPrc/NyvfvmrbCZz0UUXa9Q4JQhIMDIMkxbyuTiVwgj5vm/bdi6XY4wRTALGAUEmn5+YmKzXa1GVHR2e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"

class KenyselskiApp(tk.Tk):
    def __init__(self):
        super().__init__()
        if os.path.exists("KI_icon.ico"):
            try:
                self.iconbitmap(default="KI_icon.ico")
            except tk.TclError:
                pass
        self.title("Kenyselski App - L4D2 Interactive Bridge")
        self.geometry("1200x770")
        self.minsize(1020, 640)
        self.configure(bg=COLORS["bg_dark"])

        self.l4d2_dir = tk.StringVar(value=r"D:\SteamLibrary\steamapps\common\Left 4 Dead 2")
        self.repo_dir = tk.StringVar(value=REPO_DEFAULT_DIR)
        self.ma_dir = tk.StringVar(value=MA_DEFAULT_DIR)
        self.sab_dir = tk.StringVar(value=SAB_DEFAULT_DIR)
        self.granny_dir = tk.StringVar(value=GRANNY_DEFAULT_DIR)
        self.preset_name = tk.StringVar(value="l4d2 few choices")
        self.tiktok_user = tk.StringVar(value="kenyselski")

        self.want_live = False
        self.tiktok_client = None
        self.tiktok_loop = None
        self.live_generation = 0
        self.chat_msg = tk.BooleanVar(value=True)
        self.pending = set()          # scheduled spawns (delay / interval)
        self.like_counts = {}
        self.seen_users = set()       # (event, user) so follow/join fire once
        self.overlay_state = {"status": "offline", "last": None}

        self.gifts_catalog = self._load_gifts_catalog()
        self.triggers = []
        self.game = L4D2
        self.effect_icons = {}
        self.event_icons = {}
        self.custom_icons = {}
        self.img_cache = GiftImageCache(on_ready_callback=lambda: self.after(0, self._icons_ready))
        self.icon_job = None
        self.grid_redraw = None

        self._setup_styles()
        self._load_config()
        self._build_effect_icons()
        self._build_ui()
        self._refresh_triggers()
        self._start_overlay_server()

        # Automatically sync latest TikTok gift catalog & real icons on startup
        self.after(600, lambda: self.sync_tiktok_gifts(silent=True))

    def _hover_on(self, e):
        w = e.widget
        if str(w.cget("state")) == "disabled":
            return
        base = w.cget("bg")
        r, g, b = (c // 257 for c in w.winfo_rgb(base))
        lit = "#%02x%02x%02x" % tuple(c + (255 - c) * 14 // 100 for c in (r, g, b))
        w._hover = (base, lit)
        w.config(bg=lit)

    def _hover_off(self, e):
        w = e.widget
        base, lit = getattr(w, "_hover", (None, None))
        # restore only if nothing else recolored the button while hovered
        if base and w.cget("bg") == lit:
            w.config(bg=base)
        w._hover = (None, None)

    def _card_hover(self, card):
        def leave(e):
            under = card.winfo_containing(e.x_root, e.y_root)
            if under is None or not (str(under) + ".").startswith(str(card) + "."):
                card.config(highlightbackground=COLORS["border"])
        card.bind("<Enter>", lambda e: card.config(highlightbackground=COLORS["accent"]), add="+")
        card.bind("<Leave>", leave, add="+")

    def _build_sidebar(self):
        w, h = 200, 1600
        side = self.side = tk.Canvas(self, width=w, bg=COLORS["bg_panel"], highlightthickness=0)
        side.pack(side="left", fill="y")
        if HAS_PIL:
            self.side_art = ImageTk.PhotoImage(self._streak_art(w, h))
            side.create_image(0, 0, image=self.side_art, anchor="nw")
        side.create_text(32, 40, text="KENY", anchor="w", fill="#35B8FF", font=("Bahnschrift", 22, "bold"))
        side.create_text(108, 40, text="APP", anchor="w", fill="#B45CFF", font=("Bahnschrift", 22, "bold"))
        self.tabs = {}
        icons = {"Dashboard": "\u2302", "Presets": "\u25a6", "Overlays": "\u25a3", "Games": "\u25b6", "Community": "\u263a", "Analytics": "\u2197"}
        for i, (tab, icon) in enumerate(icons.items()):
            y = 110 + i * 52
            tag = "nav_" + tab
            # rounded pill behind the selected item (smoothed polygon)
            x1, y1, x2, y2, r = 18, y - 21, 182, y + 21, 14
            pts = (x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2,
                   x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1)
            pill = side.create_polygon(pts, smooth=True, fill="", outline="", tags=tag)
            ic = side.create_text(42, y, text=icon, font=("Segoe UI Symbol", 13), tags=tag)
            tx = side.create_text(64, y, text=tab, anchor="w", font=("Segoe UI", 11, "bold"), tags=tag)
            # invisible hit area so the whole row is clickable
            side.create_rectangle(x1, y1, x2, y2, fill="", outline="", tags=tag)
            side.tag_bind(tag, "<Button-1>", lambda e, t=tab: self._show_tab("MyPresets" if t == "Presets" else t))
            side.tag_bind(tag, "<Enter>", lambda e: side.config(cursor="hand2"))
            side.tag_bind(tag, "<Leave>", lambda e: side.config(cursor=""))
            self.tabs[tab] = (pill, ic, tx)
        self._mark_tab("Dashboard")

    def _streak_art(self, w, h):
        from PIL import ImageFilter
        img = Image.new("RGB", (w, h), COLORS["bg_panel"])
        for blur, width in ((18, 22), (2, 3)):
            layer = Image.new("RGBA", (w, h), (0, 0, 0, 0))
            d = ImageDraw.Draw(layer)
            for i, color in enumerate(((139, 61, 255), (224, 78, 220), (45, 92, 255), (70, 170, 255))):
                y = 440 + i * 42
                d.line([(x, y + int(190 * (x / w) ** 2)) for x in range(-20, w + 21, 10)],
                       fill=color + (150,), width=width)
            layer = layer.filter(ImageFilter.GaussianBlur(blur))
            img.paste(layer, (0, 0), layer)
        return img

    def _mark_tab(self, name):
        for tab, (pill, ic, tx) in self.tabs.items():
            on = tab == name
            self.side.itemconfig(pill, fill=COLORS["bg_card"] if on else "", outline="#8A93C8" if on else "")
            for item in (ic, tx):
                self.side.itemconfig(item, fill="#FFFFFF" if on else COLORS["text_muted"])

    def _setup_styles(self):
        style = ttk.Style(self)
        style.theme_use("clam")
        style.configure("Vertical.TScrollbar", background=COLORS["bg_card_hover"], troughcolor=COLORS["bg_dark"],
                        bordercolor=COLORS["bg_dark"], darkcolor=COLORS["bg_card_hover"],
                        lightcolor=COLORS["bg_card_hover"], arrowcolor=COLORS["text_muted"], width=10)
        style.map("Vertical.TScrollbar", background=[("active", COLORS["accent"])])
        self.option_add("*Button.borderWidth", 0)
        self.option_add("*Button.cursor", "hand2")
        self.bind_class("Button", "<Enter>", self._hover_on, add="+")
        self.bind_class("Button", "<Leave>", self._hover_off, add="+")
        style.configure(
            "Dark.TCombobox",
            fieldbackground=COLORS["bg_input"],
            background=COLORS["bg_card"],
            foreground=COLORS["text_main"],
            bordercolor=COLORS["border"],
            darkcolor=COLORS["bg_input"],
            lightcolor=COLORS["bg_input"],
            arrowcolor=COLORS["text_main"],
            padding=5,
        )
        style.map(
            "Dark.TCombobox",
            fieldbackground=[("readonly", COLORS["bg_input"])],
            selectbackground=[("readonly", COLORS["bg_input"])],
            selectforeground=[("readonly", COLORS["text_main"])],
        )

    def _load_gifts_catalog(self):
        if os.path.exists(GIFTS_DB_FILE):
            try:
                with open(GIFTS_DB_FILE, "r", encoding="utf-8") as f:
                    items = json.load(f)
                    if items:
                        return items
            except Exception:
                pass
        return [dict(g) for g in DEFAULT_GIFTS]

    def _save_gifts_catalog(self):
        try:
            with open(GIFTS_DB_FILE, "w", encoding="utf-8") as f:
                json.dump(self.gifts_catalog, f, indent=2)
        except Exception:
            pass

    def sync_tiktok_gifts(self, silent=False, on_done=None):
        """Fetches live TikTok gift list & official CDN URLs directly via TikTokLive."""
        if not HAS_TIKTOK:
            if not silent:
                self.log("[GIFTS] TikTokLive library not installed.")
            return

        if not silent:
            self.log("[GIFTS] Updating TikTok gift catalog & icons from TikTok...")

        def _worker():
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            try:
                username = self.tiktok_user.get().strip().lstrip("@") or "tiktok"
                client = TikTokLiveClient(unique_id=username)

                async def _fetch():
                    data = await client.web.fetch_gift_list()
                    return data.get("gifts", [])

                raw_gifts = loop.run_until_complete(_fetch())
                if raw_gifts:
                    updated = []
                    seen_ids = set()
                    for g in raw_gifts:
                        gid = g.get("id")
                        name = g.get("name", "")
                        coins = g.get("diamond_count", 1)
                        urls = (g.get("image") or {}).get("url_list", [])
                        icon_url = urls[0] if urls else ""
                        if gid and name and gid not in seen_ids:
                            seen_ids.add(gid)
                            updated.append({
                                "id": gid,
                                "name": name,
                                "coins": coins,
                                "url": icon_url,
                                "color": "#3B82F6",
                            })
                    if updated:
                        updated.sort(key=lambda x: (x["coins"], x["name"]))
                        self.gifts_catalog = updated
                        self._save_gifts_catalog()
                        self.log(f"[GIFTS] Updated {len(updated)} live TikTok gifts!")
                        self.after(100, self._refresh_triggers)
                        if on_done:
                            self.after(120, on_done)
                        return
            except Exception as err:
                if not silent:
                    self.log(f"[GIFTS] Live fetch fallback ({str(err)[:45]}). Using cached catalog.")
            finally:
                loop.close()

            if on_done:
                self.after(100, on_done)

        threading.Thread(target=_worker, daemon=True).start()

    def _build_effect_icons(self):
        self._scan_repo_effects()
        folder = granny_sounds_dir(self.granny_dir.get())
        if os.path.isdir(folder):
            for file in sorted(os.listdir(folder)):
                if file.lower().endswith(".wav"):
                    granny_sound_effect(file)
        if not HAS_PIL:
            return
        from PIL import ImageFont
        font = None
        for face in ("bahnschrift.ttf", "segoeuib.ttf", "DejaVuSans-Bold.ttf"):
            try:
                font = ImageFont.truetype(face, 16)
                break
            except OSError:
                pass
        for eff_name, meta in L4D2_EFFECTS.items():
            img = Image.new("RGBA", (54, 54), (0, 0, 0, 0))
            draw = ImageDraw.Draw(img)
            draw.rounded_rectangle([2, 2, 52, 52], radius=12, fill=meta["color"])
            draw.rounded_rectangle([4, 4, 50, 26], radius=10, fill=(255, 255, 255, 35))
            code = meta["code"]
            if font:
                draw.text((27, 28), code, fill="white", font=font, anchor="mm")
            else:
                draw.text((27 - len(code) * 3, 21), code, fill="white")
            self.effect_icons[eff_name] = ImageTk.PhotoImage(img)

    def _load_config(self):
        self.presets, self.active_preset = [], ""
        old_active = {}
        if os.path.exists(CONFIG_FILE):
            try:
                with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.l4d2_dir.set(data.get("l4d2_dir", self.l4d2_dir.get()))
                    self.ma_dir.set(data.get("ma_dir", self.ma_dir.get()))
                    self.sab_dir.set(data.get("sab_dir", self.sab_dir.get()))
                    self.granny_dir.set(data.get("granny_dir", self.granny_dir.get()))
                    self.repo_dir.set(data.get("repo_dir", self.repo_dir.get()))
                    self.preset_name.set(data.get("preset_name", self.preset_name.get()))
                    self.tiktok_user.set(data.get("tiktok_user", self.tiktok_user.get()))
                    self.triggers = data.get("triggers", [])
                    self.chat_msg.set(data.get("chat_msg", True))
                    self.game = data.get("game", L4D2)
                    self.presets = data.get("presets", [])
                    self.active_preset = data.get("active_preset", "")
                    old_active = data.get("active_presets", {})
            except Exception:
                self.triggers = []

        # Older Boomer Rain effect names -> the single editable one
        old_rain = {"Boomer Rain (15x)": 15, "Boomer Rain (100x)": 100, "Boomer Rain (Nonstop)": 0}
        for t in self.triggers:
            if t.get("effect") in old_rain:
                t["rain_count"] = old_rain[t["effect"]]
                t["effect"] = "Boomer Rain"

        if not self.triggers and not self.presets:
            self.triggers = [
                {"platform": "TikTok", "event_type": "Gift", "available_for": "Anyone", "gift_id": 5655, "gift_name": "Rose", "coins": 1, "effect": "Spawn 1 Boomer", "repeat": 1, "interval": 100, "delay": 0, "audio": ""},
                {"platform": "TikTok", "event_type": "Gift", "available_for": "Anyone", "gift_id": 5879, "gift_name": "Doughnut", "coins": 30, "effect": "Spawn 1 Tank", "repeat": 1, "interval": 100, "delay": 0, "audio": ""},
                {"platform": "TikTok", "event_type": "Gift", "available_for": "Anyone", "gift_id": 6064, "gift_name": "GG", "coins": 1, "effect": "Spawn 1 Jockey", "repeat": 1, "interval": 100, "delay": 0, "audio": ""},
                {"platform": "TikTok", "event_type": "Gift", "available_for": "Anyone", "gift_id": 5487, "gift_name": "Finger Heart", "coins": 5, "effect": "Turret Reserve", "repeat": 1, "interval": 50, "delay": 0, "audio": ""},
                {"platform": "TikTok", "event_type": "Gift", "available_for": "Anyone", "gift_id": 7934, "gift_name": "Heart Me", "coins": 1, "effect": "Heal + Supplies", "repeat": 1, "interval": 50, "delay": 0, "audio": ""},
            ]

        # Convert the earlier per-game layout into one flat list
        if isinstance(self.presets, dict):
            grouped, self.presets = self.presets, []
            for game, names in grouped.items():
                for name in names:
                    new = self._free_name(name)
                    self.presets.append({"name": new, "game": game})
                    for t in self.triggers:
                        if game_of(t) == game and t.get("preset") == name:
                            t["preset"] = new
                    if game == self.game and old_active.get(game) == name:
                        self.active_preset = new
        # Linis Lahat was removed: drop its saved presets and triggers
        self.triggers = [t for t in self.triggers if t.get("game") != "Linis Lahat" and not str(t.get("effect", "")).startswith("LINIS:")]
        self.presets = [p for p in self.presets if p["game"] != "Linis Lahat"]
        if self.game == "Linis Lahat":
            self.game = L4D2
        if not self.presets:
            self.presets = [{"name": self.preset_name.get(), "game": self.game}]
            self.active_preset = self.presets[0]["name"]
        for t in self.triggers:
            if "preset" not in t:
                match = next((p for p in self.presets if p["game"] == game_of(t)), None)
                if not match:
                    match = {"name": self._free_name(game_of(t)), "game": game_of(t)}
                    self.presets.append(match)
                t["preset"] = match["name"]
        self.preset_name.set(self._active_preset())

    def _free_name(self, base):
        taken = {p["name"] for p in self.presets}
        name, n = base, 2
        while name in taken:
            name, n = f"{base} {n}", n + 1
        return name

    def _active_preset(self):
        # The open preset must belong to the current game (the Games tab can change it)
        mine = [p["name"] for p in self.presets if p["game"] == self.game]
        if self.active_preset not in mine:
            if not mine:
                mine = [self._free_name(self.game)]
                self.presets.append({"name": mine[0], "game": self.game})
            self.active_preset = mine[0]
        return self.active_preset

    def _in_preset(self, trig):
        return game_of(trig) == self.game and trig.get("preset") == self._active_preset()

    def _build_preset_list(self):
        bg = COLORS["bg_dark"]
        page = self.pages["MyPresets"] = tk.Frame(self, bg=bg, padx=20, pady=14)
        head = tk.Frame(page, bg=bg)
        head.pack(fill="x", pady=(0, 10))
        self.list_title = tk.Label(head, font=("Bahnschrift", 16, "bold"), bg=bg, fg="white")
        self.list_title.pack(side="left")
        tk.Button(head, text="+ New preset", command=self._new_preset, relief="flat", bd=0, cursor="hand2", bg=COLORS["accent"], fg="white",
                  font=("Segoe UI", 10, "bold"), padx=16, pady=6).pack(side="right")
        view = self.list_view = tk.Canvas(page, bg=bg, highlightthickness=0, width=10, height=10)
        bar = ttk.Scrollbar(page, orient="vertical", command=view.yview)
        bar.pack(side="right", fill="y")
        view.pack(side="left", fill="both", expand=True)
        view.configure(yscrollcommand=bar.set)
        self.preset_chips = tk.Frame(view, bg=bg)
        win = view.create_window(0, 0, window=self.preset_chips, anchor="nw")
        view.bind("<Configure>", lambda e: view.itemconfig(win, width=e.width))
        self.preset_chips.bind("<Configure>", lambda e: view.configure(scrollregion=view.bbox("all")))
        view.bind("<MouseWheel>", self._scroll_list)

    def _scroll_list(self, event):
        if self.preset_chips.winfo_height() > self.list_view.winfo_height():
            self.list_view.yview_scroll(-1 if event.delta > 0 else 1, "units")
        return "break"

    def _game_cover(self, game, factor):
        data = GAME_IMAGES.get(game)
        return tk.PhotoImage(data=data).subsample(factor) if data else None

    def _refresh_preset_bar(self):
        self.preset_name.set(self._active_preset())
        for child in self.preset_chips.winfo_children():
            child.destroy()
        self.list_title.config(text=f"My presets ({len(self.presets)})")
        for preset in self.presets:
            self._preset_row(preset)

    def _art_key(self, name, game):
        """Which cover to show: a game named in the preset wins, then the preset's game."""
        low = name.lower().replace(".", "")
        for word, key in (("roblox", "Roblox"), ("minecraft", "Minecraft"), ("gta", "GTA V"), ("repo", REPO_GAME),
                          ("mortuary", MA_GAME), ("shred", SAB_GAME), ("granny", GRANNY_GAME), ("l4d", L4D2), ("left 4", L4D2)):
            if word in low:
                return key
        return game

    def _cover_pil(self, key):
        data = GAME_IMAGES.get(key)
        return Image.open(BytesIO(base64.b64decode(data))).convert("RGB") if data and HAS_PIL else None

    def _fill(self, image, w, h, center=0.5):
        """Scale and crop to exactly w x h; center picks which height of the art stays."""
        scale = max(w / image.width, h / image.height)
        big = image.resize((round(image.width * scale), round(image.height * scale)), Image.Resampling.LANCZOS)
        x, y = (big.width - w) // 2, int(max(0, min(big.height - h, big.height * center - h / 2)))
        return big.crop((x, y, x + w, y + h))

    def _row_art(self, key, w, h=96):
        cache = self.__dict__.setdefault("art_cache", {})
        if (key, w) not in cache:
            from PIL import ImageFilter
            base = Image.new("RGB", (w, h), COLORS["bg_panel"])
            cover = self._cover_pil(key)
            if cover:
                wash = self._fill(cover, w, h).filter(ImageFilter.GaussianBlur(14))
                base = Image.blend(base, wash, 0.45)
                # sharp logo on the left, fading into the wash
                center = {L4D2: 0.2, REPO_GAME: 0.85, "Roblox": 0.2}.get(key, 0.5)
                logo = self._fill(cover, 260, h, center)
                mask = Image.linear_gradient("L").rotate(90).resize((260, h)).point(lambda v: min(255, int(v * 2.2)))
                if mask.getpixel((0, 0)) < mask.getpixel((259, 0)):
                    mask = mask.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
                base.paste(logo, (0, 0), mask)
            cache[key, w] = ImageTk.PhotoImage(base)
        return cache[key, w]

    def _preset_row(self, preset):
        name, game = preset["name"], preset["game"]
        mine = [t for t in self.triggers if t.get("preset") == name]
        on = name == self.active_preset
        c = tk.Canvas(self.preset_chips, width=10, height=96, bg=COLORS["bg_panel"], cursor="hand2", highlightthickness=2,
                      highlightbackground="#35B8FF" if on else COLORS["border"])
        c.pack(fill="x", pady=(0, 10))
        c.bind("<MouseWheel>", self._scroll_list)

        def draw(event):
            w = event.width
            c.delete("all")
            c.icons = []
            if HAS_PIL:
                c.create_image(2, 2, image=self._row_art(self._art_key(name, game), w), anchor="nw", tags="open")
            short = name if len(name) <= 24 else name[:22] + "..."
            for y, text, font, color in ((30, short, ("Bahnschrift", 15, "bold"), "white"), (56, game, ("Segoe UI", 9, "bold"), "white"),
                                         (76, f"{len(mine)} events", ("Segoe UI", 8), "#C7D0F0")):
                c.create_text(273, y + 1, text=text, font=font, fill="black", anchor="w", tags="open")
                c.create_text(272, y, text=text, font=font, fill=color, anchor="w", tags="open")
            x = 500
            room = max(0, (w - 160 - x) // 40)
            for trig in mine[:room]:
                gift = self._find_gift_obj(trig) if trig.get("event_type", "Gift") == "Gift" else None
                icon = self.img_cache.get(gift, size=(34, 34)) if gift else None
                if icon:
                    c.icons.append(icon)
                    c.create_image(x + 18, 50, image=icon, tags="open")
                else:
                    c.create_text(x + 18, 50, text=trig.get("event_type", "Gift"), fill="white", font=("Segoe UI", 8, "bold"), tags="open")
                x += 40
            if len(mine) > room and room:
                c.create_text(x + 4, 50, text=f"+{len(mine) - room}", anchor="w", fill="white", font=("Segoe UI", 10, "bold"), tags="open")
            c.tag_bind("open", "<Button-1>", lambda e: self.after(10, self._open_preset, name))
            for i, (icon, color, cmd) in enumerate((("\u270e", COLORS["accent"], self._edit_preset_name), ("\u29c9", "#0284C7", self._copy_preset), ("\u2715", "#DC2626", self._delete_preset))):
                left, tag = w - 138 + i * 44, f"act{i}"
                self._round_rect(c, left, 32, left + 36, 68, 10, fill=color, tags=tag)
                c.create_text(left + 18, 50, text=icon, fill="white", font=("Segoe UI Symbol", 12), tags=tag)
                c.tag_bind(tag, "<Button-1>", lambda e, f=cmd: self.after(10, f, name))
        c.bind("<Configure>", draw)

    def _round_rect(self, c, x1, y1, x2, y2, r, **kw):
        pts = (x1+r, y1, x2-r, y1, x2, y1, x2, y1+r, x2, y2-r, x2, y2, x2-r, y2,
               x1+r, y2, x1, y2, x1, y2-r, x1, y1+r, x1, y1)
        return c.create_polygon(pts, smooth=True, **kw)

    def _open_preset(self, name):
        self._select_preset(name)
        self._show_tab("Presets")

    def _copy_preset(self, name):
        source = next(p for p in self.presets if p["name"] == name)
        copy = self._free_name(f"{name} copy")
        self.presets.append({"name": copy, "game": source["game"]})
        self.triggers.extend([dict(t, preset=copy) for t in self.triggers if t.get("preset") == name])
        self._refresh_preset_bar()
        self._save_config()

    def _pick_game(self):
        """Game picker with cover art. Returns the chosen game or None."""
        bg = COLORS["bg_panel"]
        win = tk.Toplevel(self)
        win.title("Choose a game")
        win.configure(bg=bg, padx=16, pady=16)
        win.resizable(False, False)
        chosen = [None]

        def pick(game):
            chosen[0] = game
            win.destroy()

        for col, game in enumerate((L4D2, REPO_GAME, MA_GAME, SAB_GAME, GRANNY_GAME)):
            cover = self._cover_pil(game)
            if not cover and HAS_PIL:
                cover = self._streak_art(150, 600).crop((0, 340, 150, 550))  # no art for this game
            image = ImageTk.PhotoImage(self._fill(cover, 150, 210)) if cover else None
            button = tk.Button(win, text=game, command=lambda g=game: pick(g), bg=COLORS["bg_card"], fg="white", activebackground=COLORS["accent"],
                               relief="flat", bd=0, cursor="hand2", font=("Segoe UI", 10, "bold"), compound="top", wraplength=150, padx=6, pady=8)
            if image:
                button.config(image=image)
                button.image = image
            button.bind("<Enter>", lambda e: e.widget.config(bg=COLORS["accent"]))
            button.bind("<Leave>", lambda e: e.widget.config(bg=COLORS["bg_card"]))
            button.grid(row=0, column=col, padx=5, sticky="ns")
        win.bind("<Escape>", lambda e: win.destroy())
        win.transient(self)
        win.wait_visibility()
        win.grab_set()
        win.focus_force()
        self.wait_window(win)
        return chosen[0]

    def _dialog(self, title, message, ok_text, initial=None, danger=False, art=None):
        """Rounded popup. Returns the typed text (or True) on OK, None on cancel."""
        bg, key = COLORS["bg_panel"], "#010203"
        accent = "#EF4444" if danger else "#35B8FF"
        cover = self._cover_pil(art) if art else None
        w, top = 400, 112 if cover else 24
        h = top + (206 if initial is not None else 146)
        win = tk.Toplevel(self)
        win.overrideredirect(True)
        try:
            win.attributes("-transparentcolor", key)  # Windows: see-through corners
        except tk.TclError:
            key = bg
        c = tk.Canvas(win, width=w, height=h, bg=key, highlightthickness=0)
        c.pack()
        self._round_rect(c, 1, 1, w - 2, h - 2, 36, fill=bg, outline=accent, width=2)
        if cover:
            banner = ImageTk.PhotoImage(self._fill(cover, w - 40, 88, {L4D2: 0.2, REPO_GAME: 0.85, "Roblox": 0.2}.get(art, 0.5)))
            c.create_image(20, 16, image=banner, anchor="nw")
            c.banner = banner
        c.create_text(28, top + 18, text=title, anchor="w", fill="white", font=("Bahnschrift", 18, "bold"))
        c.create_text(28, top + 40, text=message, anchor="nw", width=w - 56, fill=COLORS["text_muted"], font=("Segoe UI", 9))
        var = tk.StringVar(value=initial or "")
        result = [None]

        def ok(*_):
            value = var.get().strip() if initial is not None else True
            if value:
                result[0] = value
                win.destroy()

        entry = None
        if initial is not None:
            self._round_rect(c, 26, top + 82, w - 26, top + 126, 28, fill=COLORS["bg_input"], outline=accent, width=1)
            entry = tk.Entry(win, textvariable=var, font=("Segoe UI", 12), bg=COLORS["bg_input"], fg="white", insertbackground="white",
                             relief="flat", bd=0, highlightthickness=0)
            c.create_window(42, top + 104, window=entry, anchor="w", width=w - 84, height=28)

        def pill(x1, x2, text, color, hover, command):
            tag = "btn_" + text.replace(" ", "_")
            shape = self._round_rect(c, x1, h - 62, x2, h - 22, 38, fill=color, outline="", tags=tag)
            c.create_text((x1 + x2) // 2, h - 42, text=text, fill="white", font=("Segoe UI", 10, "bold"), tags=tag)
            c.tag_bind(tag, "<Enter>", lambda e: (c.itemconfig(shape, fill=hover), c.config(cursor="hand2")))
            c.tag_bind(tag, "<Leave>", lambda e: (c.itemconfig(shape, fill=color), c.config(cursor="")))
            c.tag_bind(tag, "<Button-1>", lambda e: win.after(10, command))

        pill(w - 176, w - 26, ok_text, "#DC2626" if danger else COLORS["accent"], "#EF4444" if danger else "#35B8FF", ok)
        pill(w - 292, w - 188, "Cancel", COLORS["bg_card"], COLORS["bg_card_hover"], win.destroy)
        win.bind("<Return>", ok)
        win.bind("<Escape>", lambda e: win.destroy())
        win.update_idletasks()
        x = self.winfo_rootx() + (self.winfo_width() - w) // 2
        y = self.winfo_rooty() + (self.winfo_height() - h) // 2
        win.geometry(f"+{x}+{y}")
        win.transient(self)
        win.wait_visibility()
        win.grab_set()
        win.focus_force()
        if entry:
            entry.focus_force()
            entry.select_range(0, "end")
        self.wait_window(win)
        return result[0]

    def _select_preset(self, name):
        self._stop_repetitions()
        self.like_counts.clear()
        self.active_preset = name
        game = next(p["game"] for p in self.presets if p["name"] == name)
        self._open_game(game, show=False)
        self._save_config()

    def _ask_preset_name(self, title, initial="", art=None):
        message = "Give it a name so you know which game it's for."
        ok_text = "Save name" if initial else "Create preset"
        typed = initial
        while True:
            name = self._dialog(title, message, ok_text, initial=typed, art=art)
            if not name or name == initial or not any(p["name"] == name for p in self.presets):
                return name or ""
            message, typed = f"You already have a preset called '{name}'. Try another name.", name

    def _new_preset(self):
        game = self._pick_game()
        if not game:
            return
        name = self._ask_preset_name("New preset", art=game)
        if name:
            self.presets.append({"name": name, "game": game})
            self._open_preset(name)

    def _delete_preset(self, name):
        if len(self.presets) == 1:
            self._dialog("Can't delete yet", "You need at least one preset. Add another one first.", "OK")
            return
        if self._dialog("Delete preset?", f"'{name}' and all its triggers will be removed. You can't undo this.", "Delete preset", danger=True):
            self.triggers[:] = [t for t in self.triggers if t.get("preset") != name]
            self.presets[:] = [p for p in self.presets if p["name"] != name]
            if self.active_preset == name:
                self._select_preset(self.presets[0]["name"])
            else:
                self._refresh_preset_bar()
                self._save_config()

    def _save_config(self):
        data = {
            "presets": self.presets,
            "active_preset": self.active_preset,
            "l4d2_dir": self.l4d2_dir.get(),
            "preset_name": self.preset_name.get(),
            "repo_dir": self.repo_dir.get(),
            "ma_dir": self.ma_dir.get(),
            "sab_dir": self.sab_dir.get(),
            "granny_dir": self.granny_dir.get(),
            "tiktok_user": self.tiktok_user.get().strip().lstrip("@"),
            "triggers": self.triggers,
            "chat_msg": self.chat_msg.get(),
            "game": self.game,
        }
        with open(CONFIG_FILE, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)
        self.log("[SYSTEM] Preset saved successfully!")

    def _find_gift_obj(self, trig):
        gid = trig.get("gift_id")
        gname = trig.get("gift_name", "").lower()
        for g in self.gifts_catalog:
            if g["id"] == gid or g["name"].lower() == gname:
                return g
        for g in DEFAULT_GIFTS:
            if g["id"] == gid or g["name"].lower() == gname:
                return g
        return {"id": gid or 0, "name": trig.get("gift_name", "Gift"), "coins": trig.get("coins", 1), "url": "", "color": "#3B82F6"}

    # ==========================================================================
    # MAIN UI (CLEAN FULL-WIDTH ROWS WITHOUT CONSOLE COMMAND PILL)
    # ==========================================================================
    def _build_overlay_grid(self, parent):
        bg, fg = COLORS["bg_panel"], COLORS["text_main"]
        self.previews = {}
        cards = (("likes", "Likes"), ("goal", "Likes goal bar"), ("overlord", "Tank HP"),
                 ("expert", "Expert Mode"), ("rocket", "Rocket Jockey"), ("gifts", "Gift menu"), ("spinner", "Spinner"))
        style = tk.StringVar(value=GIFT_STYLES[0])
        for col in range(3):
            parent.columnconfigure(col, weight=1, uniform="ov")
        for i, (name, title) in enumerate(cards):
            card = tk.Frame(parent, bg=bg, padx=10, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
            card.grid(row=i // 3, column=i % 3, sticky="nsew", padx=5, pady=5)
            self._card_hover(card)
            tk.Label(card, text=title, font=("Segoe UI", 10, "bold"), bg=bg, fg=fg).pack(anchor="w")
            view = tk.Canvas(card, width=10, height=112, bg=COLORS["bg_input"], highlightthickness=0)
            view.pack(fill="x", pady=6)
            row = tk.Frame(card, bg=bg)
            row.pack(fill="x")
            page = (lambda n=name: f"gifts_overlay.html?style={style.get()}" if n == "gifts" else f"{n}_overlay.html")
            buttons = [("Copy link", lambda p=page: self._copy_overlay_link(p())),
                       ("Preview", lambda p=page: webbrowser.open(f"http://127.0.0.1:8085/{p()}"))]
            if name in OVERLAY_DEFAULTS:
                buttons.insert(0, ("\u2699 Edit", lambda n=name: self._edit_overlay(n)))
                self.previews[name] = view
            if name in ("likes", "goal"):
                buttons.append(("Reset", self._reset_likes))
            if name == "overlord":
                buttons.append(("Float", self._toggle_hp_window))
            for text, cmd in buttons:
                tk.Button(row, text=text, command=cmd, font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white",
                          relief="flat", padx=7, pady=3).pack(side="left", padx=(0, 5))
            if name == "gifts":
                ttk.Combobox(row, textvariable=style, values=GIFT_STYLES, state="readonly", width=8,
                             style="Dark.TCombobox").pack(side="left")
                view.create_text(14, 56, anchor="w", text="Your gifts and what they do.\nPick a layout below.", fill=COLORS["text_muted"])
            if name == "spinner":
                view.create_text(14, 56, anchor="w", text="Shows while the wheel spins.", fill=COLORS["text_muted"])
        self.hp_lbl = tk.Label(parent, bg=COLORS["bg_dark"])  # updated by _poll_hp, not shown
        self.hp_win = None
        self.after(500, self._poll_hp)
        self.after(700, self._draw_previews)

    def _draw_previews(self):
        targets = []
        if self.pages["Overlays"].winfo_ismapped():
            targets = list(self.previews.items())
        elif "Editor" in self.pages and self.pages["Editor"].winfo_ismapped():
            targets = [self.editor_view]
        if targets:
            for name, c in targets:
                try:
                    d = overlay_data(self, name, False)
                    if not d["active"]:
                        d = overlay_data(self, name, True)  # sample data while idle
                    s, w = d["s"], max(c.winfo_width(), 200)
                    c.delete("all")
                    c.create_rectangle(8, 6, w - 8, 106, fill=s["background"], outline=s["accent"], width=2)
                    if s["show_title"]:
                        c.create_text(w // 2, 22, text=s["title"], fill=s["accent"], font=(s["font"], 10, "bold"))
                    c.create_text(w // 2, 46, text=d["value"], fill=s["text"], font=(s["font"], 16, "bold"))
                    if d["pct"] is not None:
                        c.create_rectangle(20, 64, w - 20, 76, outline=s["text"])
                        c.create_rectangle(21, 65, 21 + (w - 42) * d["pct"] / 100, 76, fill=s["accent"], outline="")
                    if s["show_names"] and d["rows"]:
                        c.create_text(w // 2, 92, text="   ".join(d["rows"][:2]), fill=s["text"], font=(s["font"], 9))
                except (tk.TclError, OSError, KeyError, ValueError):
                    pass  # half-typed setting; redraw on the next tick
        self.after(600, self._draw_previews)

    def _show_tab(self, name):
        self._mark_tab({"Editor": "Overlays", "MyPresets": "Presets"}.get(name, name))
        if name == "MyPresets":
            self._refresh_preset_bar()
        for tab, page in self.pages.items():
            page.pack_forget()
        self.pages[name].pack(fill="both", expand=True)

    def _build_analytics(self):
        bg, panel = COLORS["bg_dark"], COLORS["bg_panel"]
        page = self.pages["Analytics"] = tk.Frame(self, bg=bg, padx=20, pady=14)
        try:
            with open(STATS_FILE, encoding="utf-8") as f:
                self.stats = json.load(f)
        except FileNotFoundError:
            self.stats = {}
        except (OSError, ValueError):
            self.stats = {}
            try:
                os.replace(STATS_FILE, STATS_FILE + ".bak")  # huwag patungan ang sirang file
            except OSError:
                pass
        self.stats_dirty = False
        grid = tk.Frame(page, bg=bg)
        grid.pack(fill="x")
        self.stat_labels = {}
        for col, head in enumerate(("", "7 days", "30 days", "Lifetime")):
            grid.columnconfigure(col, weight=1)
            tk.Label(grid, text=head, font=("Segoe UI", 10, "bold"), bg=bg, fg=COLORS["text_muted"]).grid(row=0, column=col, pady=6)
        for row, (key, title) in enumerate((("followers", "New followers"), ("likes", "Likes"), ("diamonds", "Diamonds"), ("usd", "Est. earnings (USD)")), 1):
            tk.Label(grid, text=title, font=("Segoe UI", 10, "bold"), bg=panel, fg=COLORS["text_main"], anchor="w", padx=12, pady=10).grid(row=row, column=0, sticky="nsew", pady=2)
            for col, days in enumerate((7, 30, 0), 1):
                lbl = tk.Label(grid, font=("Bahnschrift", 14, "bold"), bg=panel, fg=COLORS["text_main"])
                lbl.grid(row=row, column=col, sticky="nsew", pady=2)
                self.stat_labels[key, days] = lbl
        tk.Label(page, text="Binibilang lang habang naka-connect ang app sa LIVE mo. Tantiya lang ang earnings.", font=("Segoe UI", 9), bg=bg, fg=COLORS["text_dim"]).pack(anchor="w", pady=10)
        self._stats_tick()

    def _build_dashboard(self):
        bg, panel = COLORS["bg_dark"], COLORS["bg_panel"]
        fg, muted = COLORS["text_main"], COLORS["text_muted"]
        page = self.pages["Dashboard"] = tk.Frame(self, bg=bg, padx=20, pady=14)

        def box(parent):
            return tk.Frame(parent, bg=panel, padx=14, pady=10, highlightbackground=COLORS["border"], highlightthickness=1)

        def title(parent, text):
            tk.Label(parent, text=text, font=("Segoe UI", 10, "bold"), bg=panel, fg=muted).pack(anchor="w")

        self.dash_status = tk.Label(page, font=("Bahnschrift", 16, "bold"), bg=bg, fg=muted, anchor="w")
        self.dash_status.pack(fill="x", pady=(0, 8))

        cards = tk.Frame(page, bg=bg)
        cards.pack(fill="x")
        self.dash_values = {}
        for col, (key, text, color) in enumerate((("diamonds", "Diamonds today", "#35B8FF"), ("usd", "Est. earnings today", "#4ADE80"),
                                                  ("likes", "Likes today", "#E04EDC"), ("followers", "New followers today", "#B45CFF"))):
            cards.columnconfigure(col, weight=1, uniform="card")
            card = box(cards)
            card.grid(row=0, column=col, sticky="nsew", padx=(0 if col == 0 else 8, 0))
            title(card, text)
            self.dash_values[key] = tk.Label(card, text="0", font=("Bahnschrift", 22, "bold"), bg=panel, fg=color)
            self.dash_values[key].pack(anchor="w")

        actions = tk.Frame(page, bg=bg)
        actions.pack(side="bottom", fill="x")
        for text, tab in (("Open presets", "MyPresets"), ("Set up overlays", "Overlays"), ("Choose a game", "Games")):
            tk.Button(actions, text=text, command=lambda t=tab: self._show_tab(t), relief="flat", bg=COLORS["accent"], fg="white",
                      font=("Segoe UI", 10, "bold"), padx=14, pady=6, cursor="hand2").pack(side="left", padx=(0, 8))

        middle = tk.Frame(page, bg=bg)
        middle.pack(fill="both", expand=True, pady=10)
        middle.columnconfigure(0, weight=2)
        middle.columnconfigure(1, weight=1)
        middle.rowconfigure(0, weight=1)
        chart_box = box(middle)
        chart_box.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        title(chart_box, "Diamonds, last 7 days")
        self.dash_chart = tk.Canvas(chart_box, width=10, height=10, bg=panel, highlightthickness=0)
        self.dash_chart.pack(fill="both", expand=True)
        top_box = box(middle)
        top_box.grid(row=0, column=1, sticky="nsew")
        title(top_box, "Top likers")
        self.dash_top = tk.Label(top_box, font=("Segoe UI", 11), bg=panel, fg=fg, justify="left", anchor="nw")
        self.dash_top.pack(fill="both", expand=True, pady=6)

        self.after(0, lambda: self._show_tab("Dashboard"))
        self.after(200, self._dash_tick)

    def _dash_tick(self):
        today = datetime.date.today()
        total = sum_stats(self.stats, 1, today)
        for key in ("diamonds", "likes", "followers"):
            self.dash_values[key].config(text=f"{total.get(key, 0):,}")
        self.dash_values["usd"].config(text=f"${total.get('diamonds', 0) * USD_PER_DIAMOND:,.2f}")
        status = self.status_lbl.cget("text")
        self.dash_status.config(text=f"TikTok LIVE: {status}", fg=self.status_lbl.cget("fg"))
        top = getattr(self, "likes_state", {}).get("top", [])
        self.dash_top.config(text="\n".join(f"{i}. {n[:18]}  ({c:,})" for i, (n, c) in enumerate(top, 1)) or "Connect to your LIVE to see who likes the most.")

        c = self.dash_chart
        c.delete("all")
        w, h = c.winfo_width(), c.winfo_height()
        days = [today - datetime.timedelta(days=i) for i in range(6, -1, -1)]
        values = [self.stats.get(d.isoformat(), {}).get("diamonds", 0) for d in days]
        peak = max(values) or 1
        step = w / 7
        for i, (day, value) in enumerate(zip(days, values)):
            x = step * i + step / 2
            y = h - 22 - (h - 44) * value / peak
            c.create_rectangle(x - step * 0.3, y - 2, x + step * 0.3, h - 22, fill="#35B8FF" if day == today else "#8B3DFF", outline="")
            c.create_text(x, y - 11, text=f"{value:,}", fill=COLORS["text_main"], font=("Segoe UI", 8))
            c.create_text(x, h - 9, text=day.strftime("%a"), fill=COLORS["text_muted"], font=("Segoe UI", 9))
        self.after(1000, self._dash_tick)

    def _record(self, key, amount):
        row = self.stats.setdefault(datetime.date.today().isoformat(), {})
        row[key] = row.get(key, 0) + amount
        self.stats_dirty = True

    def _save_stats(self):
        if not self.stats_dirty:
            return
        try:
            with open(STATS_FILE + ".tmp", "w", encoding="utf-8") as f:
                json.dump(self.stats, f)
            os.replace(STATS_FILE + ".tmp", STATS_FILE)
            self.stats_dirty = False
        except OSError as e:
            self.log(f"[ERROR] Hindi ma-save ang analytics: {e}")

    def _stats_tick(self):
        today = datetime.date.today()
        for days in (7, 30, 0):
            total = sum_stats(self.stats, days, today)
            for key, value in total.items():
                self.stat_labels[key, days].config(text=f"{value:,}")
            self.stat_labels["usd", days].config(text=f"${total['diamonds'] * USD_PER_DIAMOND:,.2f}")
        self._save_stats()
        self.after(3000, self._stats_tick)

    def destroy(self):
        if hasattr(self, "preset_chips"):
            try:
                self._save_config()
            except Exception:
                pass
        if hasattr(self, "stats"):
            self._save_stats()
        super().destroy()

    def _build_community(self):
        bg = COLORS["bg_dark"]
        page = self.pages["Community"] = tk.Frame(self, bg=bg, padx=20, pady=14)
        self.share_live = tk.BooleanVar(value=False)
        self.shared_name = ""
        tk.Checkbutton(page, text="Ipakita ako sa Community kapag LIVE ako", variable=self.share_live, font=("Segoe UI", 9, "bold"), bg=bg, fg=COLORS["text_main"], selectcolor=COLORS["bg_input"], activebackground=bg, activeforeground=COLORS["text_main"]).pack(anchor="w")
        self.community_status = tk.Label(page, text="Naglo-load...", font=("Segoe UI", 9), bg=bg, fg=COLORS["text_muted"])
        self.community_status.pack(anchor="w", pady=8)
        self.community_list = tk.Listbox(page, font=("Segoe UI", 11), bg=COLORS["bg_panel"], fg=COLORS["text_main"], relief="flat", highlightthickness=0)
        self.community_list.pack(fill="both", expand=True)
        self.community_list.bind("<Double-Button-1>", self._open_live)
        self.after(1000, self._community_tick)

    def _community_tick(self):
        name = self.tiktok_user.get().strip().lstrip("@").lower()
        on = self.share_live.get() and self.want_live and self.overlay_state.get("status") == "LIVE Connected"
        updates = []
        if self.shared_name and (not on or name != self.shared_name):
            updates.append({"username": self.shared_name, "live": False})
        if on:
            updates.append({"username": name, "live": True})
        self.shared_name = name if on else ""

        def work():
            try:
                for data in updates:
                    req = urllib.request.Request(COMMUNITY_URL, json.dumps(data).encode(), {"Content-Type": "application/json"})
                    urllib.request.urlopen(req, timeout=5).close()
                with urllib.request.urlopen(COMMUNITY_URL, timeout=5) as r:
                    names = [str(n) for n in json.load(r)]
            except Exception:
                names = None
            self.after(0, self._show_community, names)

        threading.Thread(target=work, daemon=True).start()
        self.after(30000, self._community_tick)

    def _show_community(self, names):
        self.community_list.delete(0, "end")
        if names is None:
            self.community_status.config(text="Hindi maabot ang community server.")
            return
        self.community_status.config(text=f"{len(names)} naka-LIVE (double-click para buksan)")
        for n in names:
            self.community_list.insert("end", f"@{n}")

    def _open_live(self, _event):
        pick = self.community_list.curselection()
        if pick:
            webbrowser.open(f"https://www.tiktok.com/{self.community_list.get(pick[0])}/live")

    def _game_triggers(self):
        return [t for t in self.triggers if self._in_preset(t)]

    def _open_game(self, game, show=True):
        if not IS_OWNER:
            game = REPO_GAME
        if game != self.game:
            self._stop_repetitions()
            self.like_counts.clear()
        self.game = game
        self.badge_lbl.config(text=f"{game.upper()} PRESETS")
        if game == L4D2:
            self.l4d2_box.pack(side="right")
        else:
            self.l4d2_box.pack_forget()
        if game == REPO_GAME:
            self.repo_box.pack(side="right")
            self._repo_status()
        else:
            self.repo_box.pack_forget()
        if game == MA_GAME:
            self.ma_box.pack(side="right")
            self._ma_status()
        else:
            self.ma_box.pack_forget()
        if game == SAB_GAME:
            self.sab_box.pack(side="right")
            self._sab_status()
        else:
            self.sab_box.pack_forget()
        if game == GRANNY_GAME:
            self.granny_box.pack(side="right")
            self._granny_status()
        else:
            self.granny_box.pack_forget()
        self._refresh_triggers()
        self.canvas.yview_moveto(0)
        if show:
            self._save_config()
            self._show_tab("Presets")

    def _build_games_page(self, page):
        bg = COLORS["bg_dark"]
        # (name, category). Non-mod games use the category "In-app games".
        self.games = [(n, "Mods") for n in ("Minecraft", "Left 4 Dead 2", "R.E.P.O.", "Roblox", MA_GAME, SAB_GAME, GRANNY_GAME)]
        self.games[-1:-1] = [(n, "Mods") for n in SOON_GAMES]  # wala pang mod
        if not IS_OWNER:
            self.games = [g for g in self.games if g[0] == REPO_GAME]
        bar = tk.Frame(page, bg=bg)
        bar.pack(fill="x", pady=(0, 14))
        self.game_filters = {}
        for name in ("All games", "Mods"):
            count = sum(1 for _, cat in self.games if name in ("All games", cat))
            btn = tk.Button(bar, text=f"{name}  {count}", font=("Segoe UI", 10, "bold"), bg=bg, activebackground=bg, relief="flat", bd=0, padx=12, cursor="hand2", command=lambda n=name: self._filter_games(n))
            btn.pack(side="left")
            self.game_filters[name] = btn
        self.game_grid = tk.Frame(page, bg=bg)
        self.game_grid.pack(fill="both", expand=True)
        self.game_cards = [(cat, self._game_card(self.game_grid, name)) for name, cat in self.games]
        self.game_empty = tk.Label(self.game_grid, text="Wala pang game dito.", font=("Segoe UI", 10), bg=bg, fg=COLORS["text_muted"])
        self.game_filter, self.game_columns = "All games", 6
        self.game_grid.bind("<Configure>", self._resize_games)
        self._filter_games("All games")

    def _filter_games(self, name):
        self.game_filter = name
        for key, btn in self.game_filters.items():
            btn.config(fg=COLORS["accent"] if key == name else COLORS["text_muted"])
        for widget in self.game_grid.winfo_children():
            widget.grid_forget()
        shown = [card for cat, card in self.game_cards if name in ("All games", cat)]
        for i, card in enumerate(shown):
            card.grid(row=i // self.game_columns, column=i % self.game_columns, padx=(0, 14), pady=(0, 14), sticky="n")
        if not shown:
            self.game_empty.grid(row=0, column=0, sticky="w")

    def _resize_games(self, event):
        columns = max(1, event.width // 162)  # card width plus gap
        if columns != self.game_columns:
            self.game_columns = columns
            self._filter_games(self.game_filter)

    def _game_card(self, parent, title):
        bg = COLORS["bg_panel"]
        card = tk.Frame(parent, bg=bg, highlightbackground=COLORS["border"], highlightthickness=1, cursor="hand2")
        pic = tk.Canvas(card, width=144, height=200, highlightthickness=0, bg="black")
        pic.pack()
        if title in GAME_IMAGES:
            pic.image = tk.PhotoImage(data=GAME_IMAGES[title])
            if HAS_PIL:  # fit the cover inside the card, same shape
                img = Image.open(BytesIO(base64.b64decode(GAME_IMAGES[title]))).convert("RGBA")
                scale = min(144 / img.width, 200 / img.height)
                if abs(scale - 1) > 0.01:
                    img = img.resize((round(img.width * scale), round(img.height * scale)), Image.Resampling.LANCZOS)
                    pic.image = ImageTk.PhotoImage(img)
            pic.create_image(72, 100, image=pic.image)
        else:
            self._draw_game_icon(pic, title)
            pic.move("all", 24, 68)
        text = f"{title}\nComing soon" if title in SOON_GAMES else title
        label = tk.Label(card, text=text, font=("Segoe UI", 9, "bold"), bg=bg, fg=COLORS["text_main"], pady=6, wraplength=140)
        label.pack(fill="x")
        for widget in (card, pic, label):
            widget.bind("<Button-1>", lambda e: messagebox.showinfo(title, "Coming soon pa ang mod nito.") if title in SOON_GAMES else self._open_game(title))
        return card

    def _draw_game_icon(self, c, title):
        # Sariling drawing, hindi official logo
        if title == "Minecraft":  # piko
            c.config(bg="#166534")
            c.create_line(32, 54, 62, 20, width=7, fill="#B45309", capstyle="round")
            c.create_line(34, 13, 52, 11, 65, 21, 74, 39, width=8, fill="#CBD5E1", smooth=True, capstyle="round")
        elif title == "Left 4 Dead 2":  # kamay ng zombie
            c.config(bg="#7F1D1D")
            skin = "#A3B18A"
            for x1, y1, x2, y2 in ((42, 42, 32, 19), (46, 40, 43, 10), (52, 40, 54, 9), (57, 42, 65, 17), (42, 50, 26, 39)):
                c.create_line(x1, y1, x2, y2, width=6, fill=skin, capstyle="round")
            c.create_oval(37, 34, 61, 56, fill=skin, outline="")
            c.create_rectangle(41, 50, 57, 64, fill=skin, outline="")
        elif title == "R.E.P.O.":  # kahon ng loot
            c.config(bg="#92400E")
            c.create_rectangle(27, 24, 69, 54, fill="#FBBF24", outline="#451A03", width=3)
            c.create_rectangle(23, 14, 73, 26, fill="#F59E0B", outline="#451A03", width=3)
            c.create_rectangle(43, 22, 53, 36, fill="#451A03", outline="")
        else:  # game controller
            c.config(bg="#1E3A8A")
            c.create_oval(14, 18, 50, 54, fill="#E5E7EB", outline="")
            c.create_oval(46, 18, 82, 54, fill="#E5E7EB", outline="")
            c.create_rectangle(32, 18, 64, 44, fill="#E5E7EB", outline="")
            c.create_rectangle(23, 33, 41, 39, fill="#1F2937", outline="")
            c.create_rectangle(29, 27, 35, 45, fill="#1F2937", outline="")
            c.create_oval(58, 35, 66, 43, fill="#EF4444", outline="")
            c.create_oval(66, 27, 74, 35, fill="#22C55E", outline="")

    def _edit_overlay(self, name):
        bg, fg = COLORS["bg_panel"], COLORS["text_main"]
        dark = COLORS["bg_dark"]
        page = self.pages["Editor"]
        for child in page.winfo_children():
            child.destroy()

        bar = tk.Frame(page, bg=dark)
        bar.pack(fill="x")
        tabs = (("all", "\u25a6 All"), ("likes", "\u2665 Likes"), ("goal", "\u25ce Goals"), ("overlord", "\u2620 Tank HP"),
                ("expert", "\u2605 Expert"), ("rocket", "\u27a4 Rocket"))
        for key, text in tabs:
            item = tk.Frame(bar, bg=dark, cursor="hand2")
            item.pack(side="left", padx=(0, 22))
            label = tk.Label(item, text=text, font=("Segoe UI", 11, "bold"), bg=dark,
                             fg=fg if key == name else COLORS["text_muted"], pady=6)
            label.pack()
            tk.Frame(item, height=3, bg=COLORS["accent"] if key == name else dark).pack(fill="x")
            go = (lambda e: self._show_tab("Overlays")) if key == "all" else (lambda e, k=key: self._edit_overlay(k))
            label.bind("<Button-1>", go)
        tk.Frame(page, height=1, bg=COLORS["border"]).pack(fill="x", pady=(0, 12))

        body = tk.Frame(page, bg=dark)
        body.pack(fill="both", expand=True)
        win = tk.Frame(body, bg=bg, padx=16, pady=12, highlightbackground=COLORS["border"], highlightthickness=1)
        win.pack(side="left", anchor="n")
        view = tk.Canvas(body, width=10, height=112, bg=COLORS["bg_input"], highlightthickness=0)
        view.pack(side="left", fill="x", expand=True, anchor="n", padx=(12, 0))
        self.editor_view = (name, view)
        self._show_tab("Editor")
        cfg, fields = self.overlay_cfg[name], {}

        def apply(*_):
            for key, var in fields.items():
                value = var.get()
                if key in ("accent", "background", "text") and not (len(value) == 7 and value.startswith("#")):
                    continue
                cfg[key] = value
            with open(OVERLAY_SETTINGS_FILE, "w", encoding="utf-8") as f:
                json.dump(self.overlay_cfg, f, indent=2)

        for row, (key, value) in enumerate(cfg.items()):
            tk.Label(win, text=key.replace("_", " ").capitalize(), bg=bg, fg=fg).grid(row=row, column=0, sticky="w", pady=2)
            var = fields[key] = (tk.BooleanVar if isinstance(value, bool) else tk.StringVar)(value=value)
            if isinstance(value, bool):
                w = tk.Checkbutton(win, variable=var, bg=bg, activebackground=bg, selectcolor=COLORS["bg_input"])
            elif key in OVERLAY_CHOICES:
                w = ttk.Combobox(win, textvariable=var, values=OVERLAY_CHOICES[key], state="readonly", width=22, style="Dark.TCombobox")
            else:
                w = tk.Entry(win, textvariable=var, width=25, bg=COLORS["bg_input"], fg=fg, insertbackground="white", relief="flat")
            w.grid(row=row, column=1, sticky="w", padx=8)
            if key in ("accent", "background", "text"):
                def pick(v=var):
                    color = colorchooser.askcolor(v.get(), parent=win)[1]
                    if color:
                        v.set(color)
                tk.Button(win, text="Pick color", command=pick, relief="flat", bg=COLORS["accent"], fg="white").grid(row=row, column=2)
            var.trace_add("write", apply)

        def reset():
            for key, var in fields.items():
                var.set(OVERLAY_DEFAULTS[name][key])

        end = len(fields)
        for col, (text, cmd) in enumerate((("Reset to default", reset), ("Preview (sample)", lambda: webbrowser.open(f"http://127.0.0.1:8085/{name}_overlay.html?demo=1")))):
            tk.Button(win, text=text, command=cmd, relief="flat", bg=COLORS["accent"], fg="white", padx=10).grid(row=end, column=col, pady=(10, 0))

    def _reset_likes(self):
        self.likers = {}
        self.likes_state = {"total": 0, "top": []}
        self.log("[OVERLAY] Likes reset.")

    def _add_likes(self, name, count):
        self.likers[name] = self.likers.get(name, 0) + count
        top = sorted(self.likers.items(), key=lambda x: -x[1])[:5]
        self.likes_state = {"total": self.likes_state["total"] + count, "top": top}

    def _copy_overlay_link(self, page="overlord_overlay.html"):
        self.clipboard_clear()
        self.clipboard_append(f"http://127.0.0.1:8085/{page}")
        self.log("[OVERLAY] Link copied. Paste it into an OBS Browser Source.")

    def _toggle_hp_window(self):
        if self.hp_win and self.hp_win.winfo_exists():
            self.hp_win.destroy()
            self.hp_win = None
            return
        win = self.hp_win = tk.Toplevel(self)
        win.overrideredirect(True)
        win.attributes("-topmost", True)
        win.geometry("520x64+200+80")
        key = "#010101"  # this color is see-through on Windows
        try:
            win.attributes("-transparentcolor", key)
        except tk.TclError:
            pass
        self.hp_canvas = tk.Canvas(win, width=520, height=64, bg=key, highlightthickness=0)
        self.hp_canvas.pack()

        def press(e):
            win.grab_x, win.grab_y = e.x_root - win.winfo_x(), e.y_root - win.winfo_y()

        def drag(e):
            win.geometry(f"+{e.x_root - win.grab_x}+{e.y_root - win.grab_y}")

        self.hp_canvas.bind("<ButtonPress-1>", press)
        self.hp_canvas.bind("<B1-Motion>", drag)
        self.log("[OVERLAY] Floating HP bar shown. Drag it to move it.")

    def _poll_hp(self):
        d = read_overlord_state(self.l4d2_dir.get())
        text = f"{d['name']}: {d['hp']} / {d['max_hp']} HP" if d["active"] else "No Overlord"
        self.hp_lbl.config(text=text)
        if self.hp_win and self.hp_win.winfo_exists():
            c = self.hp_canvas
            c.delete("all")
            # solid backing so it can be dragged and read over the game
            c.create_rectangle(0, 0, 520, 64, fill="#111827", outline="#374151")
            c.create_text(10, 18, anchor="w", text=text, fill="white", font=("Bahnschrift", 13, "bold"))
            c.create_rectangle(10, 36, 510, 54, fill="#374151", outline="white")
            if d["active"]:
                c.create_rectangle(11, 37, 11 + 498 * d["hp"] / d["max_hp"], 53, fill="#DC2626", outline="")
        self.after(250, self._poll_hp)

    def _build_ui(self):
        self._build_sidebar()

        navbar = tk.Frame(self, bg=COLORS["bg_dark"], height=70, padx=20)
        navbar.pack(fill="x", side="top")
        navbar.pack_propagate(False)

        hello = tk.Frame(navbar, bg=COLORS["bg_dark"])
        hello.pack(side="left", pady=10)
        tk.Label(hello, text="Hello, Kenyselski!", font=("Bahnschrift", 15, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_main"]).pack(anchor="w")
        tk.Label(hello, text="Ready for your next stream", font=("Segoe UI", 8), bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(anchor="w")

        right_nav = tk.Frame(navbar, bg=COLORS["bg_dark"])
        right_nav.pack(side="right")

        self.live_btn = tk.Button(
            right_nav,
            text="● Connect LIVE",
            font=("Segoe UI", 9, "bold"),
            bg=COLORS["green_dark"],
            fg="white",
            activebackground=COLORS["green"],
            activeforeground="white",
            relief="flat",
            padx=14,
            pady=6,
            cursor="hand2",
            command=self._toggle_live,
        )
        self.live_btn.pack(side="left", padx=12)

        user_box = tk.Frame(right_nav, bg=COLORS["bg_dark"])
        user_box.pack(side="left")
        tk.Label(user_box, text="K", font=("Segoe UI", 11, "bold"), bg=COLORS["red"], fg="white", width=3, height=1).pack(side="left", padx=(0, 8))
        u_info = tk.Frame(user_box, bg=COLORS["bg_dark"])
        u_info.pack(side="left")

        user_entry = tk.Entry(u_info, textvariable=self.tiktok_user, font=("Segoe UI", 9, "bold"), bg=COLORS["bg_input"], fg=COLORS["text_main"], relief="flat", width=15, insertbackground="white")
        user_entry.pack(anchor="w")
        self.status_lbl = tk.Label(u_info, text="Offline", font=("Segoe UI", 8, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        self.status_lbl.pack(anchor="w")

        content = tk.Frame(self, bg=COLORS["bg_dark"], padx=20, pady=14)
        content.pack(fill="both", expand=True)
        self.pages = {"Presets": content, "Overlays": tk.Frame(self, bg=COLORS["bg_dark"], padx=20, pady=14)}
        self._build_overlay_grid(self.pages["Overlays"])
        self.pages["Editor"] = tk.Frame(self, bg=COLORS["bg_dark"], padx=20, pady=6)

        self.pages["Games"] = tk.Frame(self, bg=COLORS["bg_dark"], padx=20, pady=14)
        self._build_games_page(self.pages["Games"])

        self._build_community()
        self._build_analytics()
        self._build_dashboard()
        self._build_preset_list()
        self._start_maze_bridge()

        # Header Card
        header_card = tk.Frame(content, bg=COLORS["bg_panel"], padx=16, pady=12, highlightbackground=COLORS["border"], highlightthickness=1)
        header_card.pack(fill="x", pady=(0, 12))

        tk.Button(content, text="\u2190 My presets", command=lambda: self._show_tab("MyPresets"), relief="flat", bd=0, cursor="hand2",
                  bg=COLORS["bg_card_hover"], fg="white", font=("Segoe UI", 9, "bold"), padx=12, pady=4).pack(anchor="w", pady=(8, 0))

        h_left = tk.Frame(header_card, bg=COLORS["bg_panel"])
        h_left.pack(side="left", fill="y")

        badge_row = tk.Frame(h_left, bg=COLORS["bg_panel"])
        badge_row.pack(anchor="w")
        tk.Label(badge_row, text="4", font=("Segoe UI", 8, "bold"), bg=COLORS["red"], fg="white", padx=6, pady=1).pack(side="left")
        self.badge_lbl = tk.Label(badge_row, text="LEFT 4 DEAD 2", font=("Segoe UI", 8, "bold"), bg=COLORS["bg_panel"], fg=COLORS["text_muted"])
        self.badge_lbl.pack(side="left", padx=6)

        title_row = tk.Frame(h_left, bg=COLORS["bg_panel"])
        title_row.pack(anchor="w", pady=(6, 2))
        tk.Label(title_row, textvariable=self.preset_name, font=("Bahnschrift", 15, "bold"), bg=COLORS["bg_panel"], fg=COLORS["text_main"]).pack(side="left")
        tk.Button(title_row, text="EDIT", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=2, cursor="hand2", command=self._edit_preset_name).pack(side="left", padx=10)

        tk.Label(h_left, text="Overlay State: http://localhost:8085/state", font=("Segoe UI", 8), bg=COLORS["bg_panel"], fg=COLORS["text_dim"]).pack(anchor="w")

        h_right = self.l4d2_box = tk.Frame(header_card, bg=COLORS["bg_card"], padx=12, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
        h_right.pack(side="right")

        tk.Label(h_right, text="L4D2", font=("Segoe UI", 11, "bold"), bg="#991B1B", fg="white", width=5, height=3).pack(side="left", padx=(0, 10))
        dir_col = tk.Frame(h_right, bg=COLORS["bg_card"])
        dir_col.pack(side="left")
        tk.Label(dir_col, text="left4dead2 Mod: Custom Nameplate Spawner v3.0", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(anchor="w")

        path_row = tk.Frame(dir_col, bg=COLORS["bg_card"])
        path_row.pack(fill="x", pady=4)
        tk.Entry(path_row, textvariable=self.l4d2_dir, font=("Segoe UI", 8), bg=COLORS["bg_input"], fg=COLORS["text_muted"], relief="flat", width=36).pack(side="left", ipady=4, padx=(0, 6))
        tk.Button(path_row, text="Select Directory", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=3, cursor="hand2", command=self._browse_dir).pack(side="left")

        stat_row = tk.Frame(dir_col, bg=COLORS["bg_card"])
        stat_row.pack(fill="x")
        tk.Label(stat_row, text="Data Ready", font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"], fg=COLORS["amber"]).pack(side="left")
        tk.Button(stat_row, text="Open Folder", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=2, cursor="hand2", command=self._open_folder).pack(side="right")
        tk.Button(stat_row, text="Install Mod", font=("Segoe UI", 8, "bold"), bg="#15803D", fg="white", relief="flat", padx=8, pady=2, cursor="hand2", command=self._install_l4d2_mod).pack(side="right", padx=(0, 6))
        tk.Button(stat_row, text="Uninstall Mod", font=("Segoe UI", 8, "bold"), bg="#B91C1C", fg="white", relief="flat", padx=8, pady=2, cursor="hand2", command=self._uninstall_l4d2_mod).pack(side="right", padx=(0, 6))

        box = self.repo_box = tk.Frame(header_card, bg=COLORS["bg_card"], padx=12, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Label(box, text="R.E.P.O. TikTok Mod", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(anchor="w")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x", pady=4)
        tk.Entry(row, textvariable=self.repo_dir, font=("Segoe UI", 8), bg=COLORS["bg_input"], fg=COLORS["text_muted"], relief="flat", width=36).pack(side="left", ipady=4, padx=(0, 6))
        tk.Button(row, text="Select Directory", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=3, command=self._repo_browse).pack(side="left")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x")
        self.repo_status = tk.Label(row, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"])
        self.repo_status.pack(side="left")
        tk.Button(row, text="Uninstall Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["red"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._repo_action(False)).pack(side="right")
        tk.Button(row, text="Install Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["green_dark"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._repo_action(True)).pack(side="right", padx=6)

        box = self.ma_box = tk.Frame(header_card, bg=COLORS["bg_card"], padx=12, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Label(box, text="Mortuary Assistant TikTok Mod", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(anchor="w")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x", pady=4)
        tk.Entry(row, textvariable=self.ma_dir, font=("Segoe UI", 8), bg=COLORS["bg_input"], fg=COLORS["text_muted"], relief="flat", width=36).pack(side="left", ipady=4, padx=(0, 6))
        tk.Button(row, text="Select Directory", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=3, command=self._ma_browse).pack(side="left")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x")
        self.ma_status = tk.Label(row, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"])
        self.ma_status.pack(side="left")
        tk.Button(row, text="Uninstall Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["red"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._ma_action(False)).pack(side="right")
        tk.Button(row, text="Install Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["green_dark"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._ma_action(True)).pack(side="right", padx=6)

        box = self.sab_box = tk.Frame(header_card, bg=COLORS["bg_card"], padx=12, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Label(box, text="Shred a Billion TikTok Mod", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(anchor="w")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x", pady=4)
        tk.Entry(row, textvariable=self.sab_dir, font=("Segoe UI", 8), bg=COLORS["bg_input"], fg=COLORS["text_muted"], relief="flat", width=36).pack(side="left", ipady=4, padx=(0, 6))
        tk.Button(row, text="Select Directory", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=3, command=self._sab_browse).pack(side="left")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x")
        self.sab_status = tk.Label(row, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"])
        self.sab_status.pack(side="left")
        tk.Button(row, text="Uninstall Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["red"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._sab_action(False)).pack(side="right")
        tk.Button(row, text="Install Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["green_dark"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._sab_action(True)).pack(side="right", padx=6)

        box = self.granny_box = tk.Frame(header_card, bg=COLORS["bg_card"], padx=12, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
        tk.Label(box, text="Granny TikTok Mod", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(anchor="w")
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x", pady=4)
        tk.Entry(row, textvariable=self.granny_dir, font=("Segoe UI", 8), bg=COLORS["bg_input"], fg=COLORS["text_muted"], relief="flat", width=36).pack(side="left", ipady=4, padx=(0, 6))
        tk.Button(row, text="Select Directory", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=3, command=self._granny_browse).pack(side="left")
        tk.Button(row, text="Add Sound", font=("Segoe UI", 8, "bold"), bg=COLORS["accent"], fg="white", relief="flat", padx=10, pady=3, command=self._granny_add_sound).pack(side="left", padx=(6, 0))
        row = tk.Frame(box, bg=COLORS["bg_card"])
        row.pack(fill="x")
        self.granny_status = tk.Label(row, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"])
        self.granny_status.pack(side="left")
        tk.Button(row, text="Uninstall Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["red"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._granny_action(False)).pack(side="right")
        tk.Button(row, text="Install Mod", font=("Segoe UI", 8, "bold"), bg=COLORS["green_dark"], fg="white", relief="flat", padx=10, pady=2, command=lambda: self._granny_action(True)).pack(side="right", padx=6)

        # Action Toolbar
        toolbar = tk.Frame(content, bg=COLORS["bg_dark"])
        toolbar.pack(fill="x", pady=(0, 10))

        tk.Button(toolbar, text="+ New Trigger", font=("Segoe UI", 9, "bold"), bg=COLORS["accent"], fg="white", activebackground=COLORS["accent_hover"], relief="flat", padx=14, pady=6, cursor="hand2", command=self._open_trigger_modal).pack(side="left")
        self.limit_lbl = tk.Label(toolbar, text="Events Limit: 0/50", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_muted"])
        self.limit_lbl.pack(side="left", padx=14)
        tk.Checkbutton(toolbar, text="Spawn message sa chat", variable=self.chat_msg, command=self._save_config, font=("Segoe UI", 9, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_main"], selectcolor=COLORS["bg_input"], activebackground=COLORS["bg_dark"], activeforeground=COLORS["text_main"]).pack(side="left")

        tk.Button(toolbar, text="Save Preset", font=("Segoe UI", 9, "bold"), bg=COLORS["green_dark"], fg="white", activebackground=COLORS["green"], relief="flat", padx=14, pady=6, cursor="hand2", command=self._save_config).pack(side="right")
        tk.Button(toolbar, text="Stop Events Repetition", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"], relief="flat", padx=14, pady=6, cursor="hand2", command=self._stop_repetitions).pack(side="right", padx=10)

        self.after_idle(lambda: self._open_game(self.game, show=False))

        # Scrollable Trigger List
        list_outer = tk.Frame(content, bg=COLORS["bg_dark"])
        list_outer.pack(fill="both", expand=True)

        self.canvas = tk.Canvas(list_outer, bg=COLORS["bg_dark"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(list_outer, orient="vertical", command=self.canvas.yview)
        self.triggers_frame = tk.Frame(self.canvas, bg=COLORS["bg_dark"])

        self.triggers_frame.bind("<Configure>", lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all")))
        self.canvas_win = self.canvas.create_window((0, 0), window=self.triggers_frame, anchor="nw")
        self.canvas.bind("<Configure>", lambda e: self.canvas.itemconfig(self.canvas_win, width=e.width))
        self.canvas.configure(yscrollcommand=scrollbar.set, yscrollincrement=24)
        self.bind_all("<MouseWheel>", self._on_wheel)

        self.canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Live Logs Footer
        log_box = tk.Frame(content, bg=COLORS["bg_panel"], height=95, highlightbackground=COLORS["border"], highlightthickness=1)
        log_box.pack(fill="x", pady=(10, 0))
        log_box.pack_propagate(False)

        self.log_text = tk.Text(log_box, bg=COLORS["bg_panel"], fg=COLORS["text_muted"], font=("Consolas", 9), relief="flat", padx=10, pady=6, state="disabled")
        self.log_text.pack(fill="both", expand=True)
        self.log("[SYSTEM] Ready. Click 'Connect LIVE' when your TikTok stream is active.")

    def _refresh_triggers(self):
        if hasattr(self, "preset_chips"):
            self._refresh_preset_bar()  # keeps the trigger counts current
        self.limit_lbl.config(text=f"Events Limit: {len(self._game_triggers())}/50")
        if not hasattr(self, "cards"):
            self.cards, self.row_waiting, self.sync_job = {}, [], None
        keep = {id(t) for t in self._game_triggers()}
        for key in [k for k in self.cards if k not in keep]:
            self.cards.pop(key)[1].destroy()
        self._sync_cards()

    def _sync_cards(self):
        # Only new or changed cards are built, a few at a time so the window stays responsive
        if self.sync_job:
            self.after_cancel(self.sync_job)
            self.sync_job = None
        built, old = 0, []
        for trig in self._game_triggers():
            sig = self._card_sig(trig)
            have = self.cards.get(id(trig))
            if have and have[0] == sig:
                continue
            if built == 4:
                self.sync_job = self.after(15, self._sync_cards)
                break
            if have:
                old.append(have[1])
            self.cards[id(trig)] = (sig, self._build_card(trig), trig)
            built += 1
        self._arrange_cards()
        for card in old:
            card.destroy()

    def _card_sig(self, trig):
        gift = self._find_gift_obj(trig) if trig.get("event_type", "Gift") == "Gift" else None
        return json.dumps([trig, gift and gift.get("id")], sort_keys=True, default=str)

    def _arrange_cards(self):
        wanted = [self.cards[id(t)][1] for t in self._game_triggers() if id(t) in self.cards]
        for n, card in enumerate(wanted):
            shown = self.triggers_frame.pack_slaves()
            if n < len(shown) and shown[n] is card:
                continue
            if n < len(shown):
                card.pack(fill="x", pady=4, before=shown[n])
            else:
                card.pack(fill="x", pady=4)

    def _idx(self, trig):
        return next(n for n, t in enumerate(self.triggers) if t is trig)

    def _make_draggable(self, widget, trig):
        for part in [widget] + widget.winfo_children():
            part.bind("<ButtonPress-1>", lambda e, t=trig: self._drag_start(t))
            part.bind("<B1-Motion>", self._drag_move)
            part.bind("<ButtonRelease-1>", self._drag_end)

    def _drag_start(self, trig):
        self.dragging, self.drag_moved = trig, False
        self.cards[id(trig)][1].config(highlightbackground=COLORS["accent"], highlightthickness=2)

    def _drag_move(self, event):
        trig = getattr(self, "dragging", None)
        if trig is None:
            return
        top = self.canvas.winfo_rooty()
        if event.y_root < top + 30:
            self.canvas.yview_scroll(-1, "units")
        elif event.y_root > top + self.canvas.winfo_height() - 30:
            self.canvas.yview_scroll(1, "units")
        others = [t for t in self._game_triggers() if t is not trig]
        pos = 0
        for t in others:
            card = self.cards.get(id(t))
            if card and event.y_root > card[1].winfo_rooty() + card[1].winfo_height() / 2:
                pos += 1
        order = others[:pos] + [trig] + others[pos:]
        if any(x is not y for x, y in zip(order, self._game_triggers())):
            moved = iter(order)  # hindi ginagalaw ang triggers ng ibang game
            self.triggers[:] = [next(moved) if self._in_preset(t) else t for t in self.triggers]
            self.drag_moved = True
            self._arrange_cards()
            self.update_idletasks()

    def _drag_end(self, _event):
        trig = getattr(self, "dragging", None)
        if trig is None:
            return
        self.dragging = None
        self.cards[id(trig)][1].config(highlightbackground=COLORS["border"], highlightthickness=1)
        if self.drag_moved:
            self.like_counts.clear()
            self._save_config()

    def _build_card(self, trig):
        card = tk.Frame(self.triggers_frame, bg=COLORS["bg_card"], padx=10, pady=8, highlightbackground=COLORS["border"], highlightthickness=1)
        self._card_hover(card)

        # Col 1: Up / Down Order
        order_col = tk.Frame(card, bg=COLORS["bg_panel"], padx=4, pady=4)
        order_col.pack(side="left", padx=(0, 12))
        tk.Button(order_col, text="▲", font=("Segoe UI", 7), bg=COLORS["bg_panel"], fg=COLORS["text_muted"], relief="flat", bd=0, cursor="hand2", command=lambda t=trig: self._move_trigger(self._idx(t), -1)).pack()
        grip = tk.Label(order_col, text="≡", font=("Bahnschrift", 13, "bold"), bg=COLORS["bg_panel"], fg=COLORS["text_muted"], cursor="fleur", padx=4)
        grip.pack()
        self._make_draggable(grip, trig)
        tk.Button(order_col, text="▼", font=("Segoe UI", 7), bg=COLORS["bg_panel"], fg=COLORS["text_muted"], relief="flat", bd=0, cursor="hand2", command=lambda t=trig: self._move_trigger(self._idx(t), 1)).pack()

        # Col 2: TikTok Gift Icon + Metadata
        ev = trig.get("event_type", "Gift")
        if ev == "Gift":
            gift_obj = self._find_gift_obj(trig)
            title = f"♪ {trig.get('gift_name', 'Gift')}"
            sub = f"🪙 {trig.get('coins', 1)}"
        else:
            gift_obj = None
            title = ev
            sub = f"Every {trig.get('every', 100)} likes" if ev == "Like" else "Once per viewer"
        gift_col = tk.Frame(card, bg=COLORS["bg_card"], width=185, height=62)
        gift_col.pack(side="left")
        gift_col.pack_propagate(False)

        g_icon = self.img_cache.get(gift_obj, size=(48, 48)) if gift_obj else None
        if not gift_obj:
            ev_icon = self._event_icon(ev)
            if ev_icon:
                tk.Label(gift_col, image=ev_icon, bg=COLORS["bg_card"]).pack(side="left", padx=(0, 10))
        if g_icon:
            lbl_g = tk.Label(gift_col, image=g_icon, bg=COLORS["bg_card"])
            lbl_g.image = g_icon
            lbl_g.pack(side="left", padx=(0, 10))
            if f"{gift_obj['id']}_48" not in self.img_cache.tk_cache:
                self.row_waiting.append((lbl_g, gift_obj))

        self._make_draggable(gift_col, trig)
        g_meta = tk.Frame(gift_col, bg=COLORS["bg_card"])
        g_meta.pack(side="left", fill="y", pady=2)
        tk.Label(g_meta, text=trig.get("available_for", "Anyone"), font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"]).pack(anchor="w")
        tk.Label(g_meta, text=title, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"], fg="#38BDF8").pack(anchor="w")
        tk.Label(g_meta, text=sub, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_card"], fg=COLORS["amber"]).pack(anchor="w")

        tk.Frame(card, bg=COLORS["border"], width=1).pack(side="left", fill="y", padx=10)

        # Col 3: L4D2 Effect Icon + Effect Dropdown + Clean Timing Info (No Console Command Pill!)
        eff_name = trig.get("effect", "")
        if eff_name.startswith("Keybind"):
            eff_name = ""
        eff_col = tk.Frame(card, bg=COLORS["bg_card"])
        eff_col.pack(side="left", fill="x", expand=True)

        eff_icon = self._custom_icon(trig.get("effect_image", "")) or self.effect_icons.get(eff_name)
        if eff_icon:
            pic = tk.Label(eff_col, image=eff_icon, bg=COLORS["bg_card"], cursor="hand2")
            pic.image = eff_icon
            pic.pack(side="left", padx=(0, 12))
            pic.bind("<Button-1>", lambda e, t=trig: self._pick_effect_image(self._idx(t)))
            pic.bind("<Button-3>", lambda e, t=trig: self._reset_effect_image(self._idx(t)))

        stats_wrap = tk.Frame(eff_col, bg=COLORS["bg_card"])
        stats_wrap.pack(side="left", fill="x", expand=True)

        slots = tk.Frame(stats_wrap, bg=COLORS["bg_card"])
        slots.pack(anchor="w", pady=(0, 4))
        flat = {"font": ("Segoe UI", 9, "bold"), "bg": COLORS["bg_input"], "fg": COLORS["text_main"], "relief": "flat", "padx": 10, "pady": 4, "cursor": "hand2"}

        if eff_name:
            eff_var = tk.StringVar(value=trig.get("label") or eff_name)
            cb = ttk.Combobox(slots, textvariable=eff_var, values=game_effects(self.game) + ["(Alisin)"], state="readonly", width=19, style="Dark.TCombobox", font=("Segoe UI", 9, "bold"))
            cb.pack(side="left", padx=(0, 8))
            cb.bind("<<ComboboxSelected>>", lambda e, t=trig, v=eff_var: self._update_effect(self._idx(t), "" if v.get() == "(Alisin)" else v.get()))
        else:
            add = tk.Button(slots, text="Add Game event", **flat)
            add.config(command=lambda t=trig, w=add: self._effect_menu(self._idx(t), w))
            add.pack(side="left", padx=(0, 8))

        chips = [step_text(st) for st in key_steps(trig)]
        key_text = "  ".join(chips[:3] + ([f"+{len(chips) - 3}"] if len(chips) > 3 else []))
        tk.Button(slots, text=f"\u2328 {key_text}" if chips else "Keyboard event", command=lambda t=trig: self._edit_keys(self._idx(t)), **flat).pack(side="left", padx=(0, 8))
        url = trig.get("url", "")
        tk.Button(slots, text="HTTP \u2713" if url else "HTTP Request", command=lambda t=trig: self._edit_url(self._idx(t)), **flat).pack(side="left")

        tk.Label(
            stats_wrap,
            text=f"Repetition: {trig.get('repeat', 1)}   •   Interval: {trig.get('interval', 100)}ms   •   Delay: {trig.get('delay', 0)}ms" + (f"   •   Tank HP: {trig.get('tank_hp', DEFAULT_TANK_HP)}" if "Tank" in eff_name else "") + (f"   •   Boomers: {trig.get('rain_count', 100) or 'Nonstop'}   •   Max alive: {trig.get('rain_max', 8)}   •   Drop: {trig.get('rain_ms', 700)}ms" if eff_name == "Boomer Rain" else ""),
            font=("Segoe UI", 8),
            bg=COLORS["bg_card"],
            fg=COLORS["text_muted"],
        ).pack(anchor="w")

        # Col 4: Audio + Action Buttons
        right_col = tk.Frame(card, bg=COLORS["bg_card"])
        right_col.pack(side="right")

        audio_file = os.path.basename(trig.get("audio", ""))
        audio_label = f"🔊 {audio_file[:12]}" if audio_file else "+ Add Audio"
        tk.Button(right_col, text=audio_label, font=("Segoe UI", 8, "bold"), bg=COLORS["bg_panel"], fg=COLORS["text_main"], relief="flat", padx=10, pady=6, cursor="hand2", command=lambda t=trig: self._pick_audio(self._idx(t))).pack(side="left", padx=(0, 8))

        tk.Button(right_col, text="▶", font=("Segoe UI", 9, "bold"), bg=COLORS["amber"], fg="#111827", relief="flat", width=3, pady=4, cursor="hand2", command=lambda t=trig: self._test_trigger(self._idx(t))).pack(side="left", padx=2)
        tk.Button(right_col, text="✎", font=("Segoe UI", 9, "bold"), bg=COLORS["accent"], fg="white", relief="flat", width=3, pady=4, cursor="hand2", command=lambda t=trig: self._open_trigger_modal(edit_index=self._idx(t))).pack(side="left", padx=2)
        tk.Button(right_col, text="❐", font=("Segoe UI", 9, "bold"), bg="#0284C7", fg="white", relief="flat", width=3, pady=4, cursor="hand2", command=lambda t=trig: self._duplicate_trigger(self._idx(t))).pack(side="left", padx=2)
        tk.Button(right_col, text="🗑", font=("Segoe UI", 9, "bold"), bg=COLORS["red"], fg="white", relief="flat", width=3, pady=4, cursor="hand2", command=lambda t=trig: self._delete_trigger(self._idx(t))).pack(side="left", padx=(2, 0))

# ==========================================================================
# TIKTOK GIFT LIBRARY MODAL (WITH LIVE REFRESH BUTTON)
# ==========================================================================
        return card

    def _scan_repo_effects(self):
        # Monster names come from the game itself (written by the mod)
        try:
            with open(os.path.join(repo_mod_dir(self.repo_dir.get()), "enemies.txt"), encoding="utf-8-sig") as f:
                for name in f.read().splitlines():
                    if name.strip():
                        repo_effect(name.strip())
        except (OSError, AttributeError):
            pass
        for t in getattr(self, "triggers", []):
            if str(t.get("effect", "")).startswith("REPO: ") and t["effect"] not in L4D2_EFFECTS:
                repo_effect(t["effect"][6:])

    def _repo_status(self):
        ok = os.path.isfile(os.path.join(repo_mod_dir(self.repo_dir.get()), "KenyREPO.dll"))
        self.repo_status.config(text="Mod installed" if ok else "Mod not installed", fg=COLORS["green"] if ok else COLORS["amber"])

    def _repo_browse(self):
        folder = filedialog.askdirectory(title="Select R.E.P.O. game folder")
        if folder:
            self.repo_dir.set(os.path.normpath(folder))
            self._save_config()
            self._repo_status()

    def _repo_action(self, install):
        root = self.repo_dir.get()
        if getattr(self, "repo_busy", False):
            return
        if not messagebox.askokcancel("R.E.P.O. Mod", "Isara muna ang R.E.P.O. Ituloy?"):
            return
        self.repo_busy = True
        self.repo_status.config(text="Please wait...", fg=COLORS["amber"])

        def done(message, failed):
            self.repo_busy = False
            self._repo_status()
            self.log(f"[REPO] {message}")
            (messagebox.showerror if failed else messagebox.showinfo)("R.E.P.O. Mod", message)

        def work():
            try:
                if install:
                    install_repo_mod(root, lambda m: self.after(0, self.log, f"[REPO] {m}"))
                    message, failed = "Na-install na. Buksan ang R.E.P.O. at mag-host ng game.", False
                else:
                    uninstall_repo_mod(root)
                    message, failed = "Na-uninstall na ang mod.", False
            except Exception as e:
                message, failed = f"Hindi natuloy: {e}", True
            self.after(0, done, message, failed)

        threading.Thread(target=work, daemon=True).start()

    def _ma_status(self):
        ok = os.path.isfile(os.path.join(ma_mod_dir(self.ma_dir.get()), "KenyMortuary.dll"))
        self.ma_status.config(text="Mod installed" if ok else "Mod not installed", fg=COLORS["green"] if ok else COLORS["amber"])

    def _ma_browse(self):
        folder = filedialog.askdirectory(title="Select The Mortuary Assistant folder")
        if folder:
            self.ma_dir.set(os.path.normpath(folder))
            self._save_config()
            self._ma_status()

    def _ma_action(self, install):
        if not messagebox.askokcancel("Mortuary Mod", "Isara muna ang game. Ituloy?"):
            return
        try:
            if install:
                install_ma_mod(self.ma_dir.get())
                message = "Na-install na. Buksan ang game at magsimula ng shift."
            else:
                folder = ma_mod_dir(self.ma_dir.get())
                if os.path.isdir(folder):
                    shutil.rmtree(folder)
                message = "Na-uninstall na ang mod."
            messagebox.showinfo("Mortuary Mod", message)
        except Exception as e:
            message = f"Hindi natuloy: {e}"
            messagebox.showerror("Mortuary Mod", message)
        self.log(f"[MA] {message}")
        self._ma_status()

    def _sab_status(self):
        ok = os.path.isfile(os.path.join(sab_mod_dir(self.sab_dir.get()), "KenyShred.dll"))
        self.sab_status.config(text="Mod installed" if ok else "Mod not installed", fg=COLORS["green"] if ok else COLORS["amber"])

    def _sab_browse(self):
        folder = filedialog.askdirectory(title="Select SHRED A BILLION folder")
        if folder:
            self.sab_dir.set(os.path.normpath(folder))
            self._save_config()
            self._sab_status()

    def _sab_action(self, install):
        if not messagebox.askokcancel("Shred Mod", "Isara muna ang game. Ituloy?"):
            return
        try:
            if install:
                install_sab_mod(self.sab_dir.get())
                message = "Na-install na. Buksan ang game at magsimula ng laro."
            else:
                folder = sab_mod_dir(self.sab_dir.get())
                if os.path.isdir(folder):
                    shutil.rmtree(folder)
                message = "Na-uninstall na ang mod."
            messagebox.showinfo("Shred Mod", message)
        except Exception as e:
            message = f"Hindi natuloy: {e}"
            messagebox.showerror("Shred Mod", message)
        self.log(f"[SAB] {message}")
        self._sab_status()

    def _granny_status(self):
        ok = os.path.isfile(os.path.join(granny_mod_dir(self.granny_dir.get()), "KenyGranny.dll"))
        self.granny_status.config(text="Mod installed" if ok else "Mod not installed", fg=COLORS["green"] if ok else COLORS["amber"])

    def _granny_browse(self):
        folder = filedialog.askdirectory(title="Select Granny folder")
        if folder:
            self.granny_dir.set(os.path.normpath(folder))
            self._save_config()
            self._granny_status()

    def _granny_add_sound(self):
        if not os.path.isfile(os.path.join(granny_mod_dir(self.granny_dir.get()), "KenyGranny.dll")):
            messagebox.showinfo("Granny Mod", "I-install muna ang mod.")
            return
        paths = filedialog.askopenfilenames(title="Select WAV sounds", filetypes=[("WAV", "*.wav")])
        for path in paths:
            try:
                add_granny_sound(self.granny_dir.get(), path)
                self.log(f"[GRANNY] Added sound: {os.path.basename(path)}")
            except (OSError, EOFError, ValueError, wave.Error) as e:
                messagebox.showerror("Granny Mod", f"Hindi na-add ang {os.path.basename(path)}: {e}")
        if paths:
            self._build_effect_icons()

    def _granny_action(self, install):
        if not messagebox.askokcancel("Granny Mod", "Isara muna ang game. Ituloy?"):
            return
        try:
            if install:
                install_granny_mod(self.granny_dir.get())
                message = "Na-install na. Buksan ang game at magsimula ng laro."
            else:
                folder = granny_mod_dir(self.granny_dir.get())
                if os.path.isdir(folder):
                    shutil.rmtree(folder)
                message = "Na-uninstall na ang mod."
            messagebox.showinfo("Granny Mod", message)
        except Exception as e:
            message = f"Hindi natuloy: {e}"
            messagebox.showerror("Granny Mod", message)
        self.log(f"[GRANNY] {message}")
        self._granny_status()

    def _open_trigger_modal(self, edit_index=None):
        self._build_effect_icons()
        modal = tk.Toplevel(self)
        modal.title("Select Trigger")
        modal.geometry("800x760")
        modal.configure(bg=COLORS["bg_dark"])
        modal.transient(self)
        modal.grab_set()

        existing = self.triggers[edit_index] if edit_index is not None else {}

        selected_gift_id = tk.IntVar(value=existing.get("gift_id", 5655))
        search_var = tk.StringVar()
        event_var = tk.StringVar(value=existing.get("event_type", "Gift"))
        every_var = tk.StringVar(value=str(existing.get("every", 100)))
        hp_var = tk.StringVar(value=str(existing.get("tank_hp", DEFAULT_TANK_HP)))
        rain_count_var = tk.StringVar(value=str(existing.get("rain_count", 100)))
        rain_max_var = tk.StringVar(value=str(existing.get("rain_max", 8)))
        rain_ms_var = tk.StringVar(value=str(existing.get("rain_ms", 700)))
        hide_used_var = tk.BooleanVar(value=False)
        avail_var = tk.StringVar(value=existing.get("available_for", "Anyone"))

        effect_var = tk.StringVar(value="" if existing.get("effect", "").startswith("Keybind") else existing.get("effect", ""))
        repeat_var = tk.StringVar(value=str(existing.get("repeat", 1)))
        interval_var = tk.StringVar(value=str(existing.get("interval", 100)))
        delay_var = tk.StringVar(value=str(existing.get("delay", 0)))
        audio_path_var = tk.StringVar(value=existing.get("audio", ""))

        m_top = tk.Frame(modal, bg=COLORS["bg_dark"], padx=20, pady=12)
        m_top.pack(fill="x")
        tk.Label(m_top, text="Select Trigger", font=("Bahnschrift", 15, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_main"]).pack(side="left")

        tk.Button(
            m_top,
            text="↻ Update Gifts from TikTok",
            font=("Segoe UI", 8, "bold"),
            bg=COLORS["accent"],
            fg="white",
            relief="flat",
            padx=12,
            pady=5,
            cursor="hand2",
            command=lambda: self.sync_tiktok_gifts(silent=False, on_done=render_gift_grid),
        ).pack(side="left", padx=16)

        tk.Button(m_top, text="✕", font=("Segoe UI", 12, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_muted"], relief="flat", cursor="hand2", command=modal.destroy).pack(side="right")

        ev_row = tk.Frame(modal, bg=COLORS["bg_dark"], padx=20)
        ev_row.pack(fill="x")
        for name in EVENT_TYPES:
            tk.Radiobutton(ev_row, text=name, value=name, variable=event_var, indicatoron=False, font=("Segoe UI", 9, "bold"), bg=COLORS["bg_card"], fg=COLORS["text_main"], selectcolor=COLORS["accent"], relief="flat", padx=14, pady=5).pack(side="left", padx=(0, 6))
        tk.Label(ev_row, text="Likes needed:", bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=(12, 4))
        tk.Entry(ev_row, textvariable=every_var, width=7, bg=COLORS["bg_input"], fg=COLORS["text_main"], relief="flat").pack(side="left")

        filter_row = tk.Frame(modal, bg=COLORS["bg_dark"], padx=20, pady=6)
        filter_row.pack(fill="x")

        tk.Label(filter_row, text="Search Gift:", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 6))
        tk.Entry(filter_row, textvariable=search_var, font=("Segoe UI", 10), bg=COLORS["bg_input"], fg=COLORS["text_main"], insertbackground="white", relief="flat", width=26).pack(side="left", ipady=5)

        tk.Label(filter_row, text="Available for:", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).pack(side="left", padx=(16, 6))
        ttk.Combobox(filter_row, textvariable=avail_var, values=["Anyone", "Subscribers", "Moderators"], state="readonly", width=14, style="Dark.TCombobox").pack(side="left")

        tk.Checkbutton(
            filter_row,
            text="Hide Used Gifts",
            variable=hide_used_var,
            font=("Segoe UI", 9, "bold"),
            bg=COLORS["bg_dark"],
            fg=COLORS["green"],
            selectcolor=COLORS["bg_input"],
            activebackground=COLORS["bg_dark"],
            activeforeground=COLORS["green"],
            command=lambda: render_gift_grid(),
        ).pack(side="right")

        init_g = next((g for g in self.gifts_catalog if g["id"] == selected_gift_id.get()), self.gifts_catalog[0])
        selected_lbl = tk.Label(modal, text=f"Selected Gift: {init_g['name']} ({init_g['coins']} coin)", font=("Segoe UI", 10, "bold"), bg=COLORS["bg_dark"], fg=COLORS["green"], padx=20)
        selected_lbl.pack(anchor="w", pady=(4, 6))

        grid_container = tk.Frame(modal, bg=COLORS["bg_dark"], padx=20)
        grid_container.pack(fill="both", expand=True)

        g_canvas = tk.Canvas(grid_container, bg=COLORS["bg_dark"], highlightthickness=0)
        g_scroll = ttk.Scrollbar(grid_container, orient="vertical", command=g_canvas.yview)
        g_inner = tk.Frame(g_canvas, bg=COLORS["bg_dark"])

        g_inner.bind("<Configure>", lambda e: g_canvas.configure(scrollregion=g_canvas.bbox("all")))
        g_win = g_canvas.create_window((0, 0), window=g_inner, anchor="nw")
        g_canvas.bind("<Configure>", lambda e: g_canvas.itemconfig(g_win, width=e.width))
        g_canvas.configure(yscrollcommand=g_scroll.set, yscrollincrement=24)
        modal.wheel_canvas = g_canvas

        g_canvas.pack(side="left", fill="both", expand=True)
        g_scroll.pack(side="right", fill="y")

        used_ids = {t.get("gift_id") for i, t in enumerate(self.triggers) if i != edit_index and self._in_preset(t) and t.get("event_type", "Gift") == "Gift"}

        def select_gift(g_obj):
            old_id = selected_gift_id.get()
            selected_gift_id.set(g_obj["id"])
            selected_lbl.config(text=f"Selected Gift: {g_obj['name']} ({g_obj['coins']} coins)")
            for gid in (old_id, g_obj["id"]):
                if gid in cards:
                    style_card(gid)

        cards = {}       # gift id -> (card, labels)
        waiting = []     # (label, gift) still showing a placeholder

        def style_card(gid):
            card, labels = cards[gid]
            active = gid == selected_gift_id.get()
            used = gid in used_ids
            bg = COLORS["bg_card_hover"] if active else COLORS["bg_panel"]
            card.config(bg=bg, highlightthickness=2 if (active or used) else 1,
                        highlightbackground=COLORS["green"] if active else ("#3B82F6" if used else COLORS["border"]))
            for w in labels:
                w.config(bg=bg)

        def update_icons():
            if not modal.winfo_exists():
                return
            for item in list(waiting):
                label, gift = item
                icon = self.img_cache.get(gift, size=(52, 52))
                if f"{gift['id']}_52" in self.img_cache.tk_cache:
                    label.config(image=icon)
                    label.image = icon
                    waiting.remove(item)

        def render_gift_grid(*_):
            if not modal.winfo_exists():
                return
            for w in g_inner.winfo_children():
                w.destroy()
            cards.clear()
            waiting.clear()

            query = search_var.get().strip().lower()
            filtered = []
            for g in self.gifts_catalog:
                if hide_used_var.get() and g["id"] in used_ids:
                    continue
                if query and query not in g["name"].lower() and query not in str(g["coins"]):
                    continue
                filtered.append(g)

            cols = 5
            hidden = max(0, len(filtered) - 30)
            filtered = filtered[:30]
            if hidden:
                tk.Label(g_inner, text=f"+{hidden} pa. Gamitin ang Search para makita.", bg=COLORS["bg_dark"], fg=COLORS["text_muted"]).grid(row=12, column=0, columnspan=cols, pady=8)
            for idx_g, g in enumerate(filtered):
                r, c = divmod(idx_g, cols)
                is_active = g["id"] == selected_gift_id.get()
                is_used = g["id"] in used_ids

                border_col = COLORS["green"] if is_active else ("#3B82F6" if is_used else COLORS["border"])
                card = tk.Frame(
                    g_inner,
                    bg=COLORS["bg_card_hover"] if is_active else COLORS["bg_panel"],
                    padx=8,
                    pady=10,
                    highlightbackground=border_col,
                    highlightthickness=2 if (is_active or is_used) else 1,
                    cursor="hand2",
                )
                card.grid(row=r, column=c, padx=5, pady=5, sticky="nsew")
                g_inner.columnconfigure(c, weight=1)

                icon = self.img_cache.get(g, size=(52, 52))
                if icon:
                    icon_lbl = tk.Label(card, image=icon, bg=card["bg"])
                    icon_lbl.image = icon
                    icon_lbl.pack()
                    if f"{g['id']}_52" not in self.img_cache.tk_cache:
                        waiting.append((icon_lbl, g))
                    icon_lbl.bind("<Button-1>", lambda e, obj=g: select_gift(obj))

                name_lbl = tk.Label(card, text=g["name"], font=("Segoe UI", 9, "bold"), bg=card["bg"], fg=COLORS["text_main"])
                name_lbl.pack(pady=(6, 0))
                coin_lbl = tk.Label(card, text=f"{g['coins']} 🪙", font=("Segoe UI", 8, "bold"), bg=card["bg"], fg=COLORS["amber"])
                coin_lbl.pack()

                labels = [name_lbl, coin_lbl] + ([icon_lbl] if icon else [])
                cards[g["id"]] = (card, labels)

                for w in (card, name_lbl, coin_lbl):
                    w.bind("<Button-1>", lambda e, obj=g: select_gift(obj))

        self.grid_redraw = update_icons

        search_job = [None]

        def on_search(*_):
            if search_job[0]:
                self.after_cancel(search_job[0])
            search_job[0] = self.after(300, render_gift_grid)

        search_var.trace_add("write", on_search)
        render_gift_grid()

        bottom_box = tk.LabelFrame(modal, text=f" {self.game}: Effect ", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_panel"], fg=COLORS["text_muted"], padx=14, pady=10)
        bottom_box.pack(fill="x", padx=20, pady=12)

        eff_row = tk.Frame(bottom_box, bg=COLORS["bg_panel"])
        eff_row.pack(fill="x", pady=(0, 8))
        tk.Label(eff_row, text="Choose Effect:", font=("Segoe UI", 9, "bold"), bg=COLORS["bg_panel"], fg=COLORS["text_main"]).pack(side="left", padx=(0, 10))
        ttk.Combobox(eff_row, textvariable=effect_var, values=game_effects(self.game), state="readonly", style="Dark.TCombobox").pack(side="left", fill="x", expand=True)

        param_row = tk.Frame(bottom_box, bg=COLORS["bg_panel"])
        param_row.pack(fill="x")

        for lbl_txt, var_obj in [("Repetition:", repeat_var), ("Interval (ms):", interval_var), ("Delay (ms):", delay_var)]:
            tk.Label(param_row, text=lbl_txt, font=("Segoe UI", 8), bg=COLORS["bg_panel"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 4))
            tk.Entry(param_row, textvariable=var_obj, font=("Segoe UI", 9), bg=COLORS["bg_input"], fg=COLORS["text_main"], relief="flat", width=6).pack(side="left", padx=(0, 12), ipady=3)

        # Tank HP is shown only when a tank effect is chosen
        hp_box = tk.Frame(param_row, bg=COLORS["bg_panel"])
        tk.Label(hp_box, text="Tank HP:", font=("Segoe UI", 8), bg=COLORS["bg_panel"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 4))
        tk.Entry(hp_box, textvariable=hp_var, font=("Segoe UI", 9), bg=COLORS["bg_input"], fg=COLORS["text_main"], relief="flat", width=6).pack(side="left", padx=(0, 12), ipady=3)

        def toggle_hp(*_):
            cmd = L4D2_EFFECTS.get(effect_var.get(), {}).get("cmd", "")
            if " tank " in cmd or cmd.startswith(("sm_supertank ", "sm_overlord ")):
                hp_box.pack(side="left")
            else:
                hp_box.pack_forget()

        effect_var.trace_add("write", toggle_hp)
        toggle_hp()

        # Boomer Rain settings are shown only for that effect
        rain_row = tk.Frame(bottom_box, bg=COLORS["bg_panel"])
        for lbl_txt, var_obj in [("Boomers (0 = nonstop):", rain_count_var), ("Max alive (1-24):", rain_max_var), ("Drop every (ms, 0 = instant):", rain_ms_var)]:
            tk.Label(rain_row, text=lbl_txt, font=("Segoe UI", 8), bg=COLORS["bg_panel"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 4))
            tk.Entry(rain_row, textvariable=var_obj, font=("Segoe UI", 9), bg=COLORS["bg_input"], fg=COLORS["text_main"], insertbackground="white", relief="flat", width=6).pack(side="left", padx=(0, 12), ipady=3)

        def toggle_rain(*_):
            if effect_var.get() == "Boomer Rain":
                rain_row.pack(fill="x", pady=(8, 0), after=param_row)
            else:
                rain_row.pack_forget()

        effect_var.trace_add("write", toggle_rain)
        toggle_rain()

        duration_var = tk.StringVar(value=str(existing.get("duration", "") or ""))
        dur_row = tk.Frame(bottom_box, bg=COLORS["bg_panel"])
        dur_lbl = tk.Label(dur_row, font=("Segoe UI", 8), bg=COLORS["bg_panel"], fg=COLORS["text_muted"])
        dur_lbl.pack(side="left", padx=(0, 6))
        tk.Entry(dur_row, textvariable=duration_var, font=("Segoe UI", 9), bg=COLORS["bg_input"], fg=COLORS["text_main"], insertbackground="white", relief="flat", width=6).pack(side="left", ipady=3)

        def toggle_duration(*_):
            cmd = L4D2_EFFECTS.get(effect_var.get(), {}).get("cmd", "")
            limit = MAZE_DURATION_MAX.get(cmd[5:]) if cmd.startswith("maze:") else None
            if limit:
                dur_lbl.config(text=f"Duration sa segundo (1-{limit}, blangko = setting ng game):")
                dur_row.pack(fill="x", pady=(8, 0), after=param_row)
            else:
                dur_row.pack_forget()

        effect_var.trace_add("write", toggle_duration)
        toggle_duration()

        name_var = tk.StringVar(value=existing.get("label", ""))
        name_row = tk.Frame(bottom_box, bg=COLORS["bg_panel"])
        name_row.pack(fill="x", pady=(8, 0))
        tk.Label(name_row, text="Custom Name (optional):", font=("Segoe UI", 8), bg=COLORS["bg_panel"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 6))
        tk.Entry(name_row, textvariable=name_var, font=("Segoe UI", 9), bg=COLORS["bg_input"], fg=COLORS["text_main"], insertbackground="white", relief="flat", width=40).pack(side="left", ipady=3)

        def save_trigger():
            chosen_gift = next((g for g in self.gifts_catalog if g["id"] == selected_gift_id.get()), self.gifts_catalog[0])
            try:
                repeat = max(1, int(repeat_var.get() or 1))
                interval = max(0, int(interval_var.get() or 0))
                delay = max(0, int(delay_var.get() or 0))
                every = max(1, int(every_var.get() or 100))
                cmd = L4D2_EFFECTS.get(effect_var.get(), {}).get("cmd", "")
                limit = MAZE_DURATION_MAX.get(cmd[5:]) if cmd.startswith("maze:") else None
                duration = max(0, min(int(duration_var.get() or 0), limit)) if limit else 0
                tank_hp = max(1, int(hp_var.get() or DEFAULT_TANK_HP))
                rain_count = max(0, min(int(rain_count_var.get() or 100), 1000))
                rain_max = max(1, min(int(rain_max_var.get() or 8), 24))
                rain_ms = int(rain_ms_var.get() or 700)
                rain_ms = 0 if rain_ms <= 0 else max(100, rain_ms)
            except ValueError:
                messagebox.showerror("Invalid", "Numbers lang ang pwede sa Repetition, Interval, Delay, Likes, Tank HP at Boomer Rain.", parent=modal)
                return
            ev = event_var.get()
            is_gift = ev == "Gift"
            new_item = {
                "platform": "TikTok",
                "game": self.game,
                "preset": self._active_preset(),
                "event_type": ev,
                "available_for": avail_var.get() if is_gift else "Anyone",
                "gift_id": chosen_gift["id"] if is_gift else None,
                "gift_name": chosen_gift["name"] if is_gift else ev,
                "coins": chosen_gift["coins"] if is_gift else 0,
                "every": every,
                "tank_hp": tank_hp,
                "rain_count": rain_count,
                "rain_max": rain_max,
                "rain_ms": rain_ms,
                "key": existing.get("key", ""),
                "keys": existing.get("keys", []),
                "url": existing.get("url", ""),
                "label": name_var.get().strip(),
                "duration": duration,
                "effect": effect_var.get(),
                "repeat": repeat,
                "interval": interval,
                "delay": delay,
                "audio": audio_path_var.get(),
                "effect_image": existing.get("effect_image", ""),
            }
            if edit_index is not None:
                self.triggers[edit_index] = new_item
            else:
                if len(self._game_triggers()) >= 50:
                    messagebox.showwarning("Limit", "50 triggers na ang maximum.", parent=modal)
                    return
                self.triggers.append(new_item)
            self.like_counts.clear()
            self._refresh_triggers()
            self._save_config()
            modal.destroy()

        tk.Button(param_row, text="Save Trigger", font=("Segoe UI", 9, "bold"), bg=COLORS["green_dark"], fg="white", activebackground=COLORS["green"], relief="flat", padx=16, pady=5, cursor="hand2", command=save_trigger).pack(side="right")

    # ==========================================================================
    # TIKTOK LIVE CONNECTION
    # ==========================================================================
    def _set_connected(self, connected):
        # Sound only when the state actually changes (no repeats while retrying)
        if connected != getattr(self, "live_connected", False):
            self.live_connected = connected
            play_status_sound(connected)

    def _toggle_live(self):
        if self.want_live:
            self.want_live = False
            self._set_connected(False)
            self.live_btn.config(text="● Connect LIVE", bg=COLORS["green_dark"])
            self.status_lbl.config(text="Offline", fg=COLORS["text_muted"])
            if self.tiktok_loop and self.tiktok_client:
                try:
                    asyncio.run_coroutine_threadsafe(self.tiktok_client.disconnect(), self.tiktok_loop)
                except Exception:
                    pass
            self.log("[LIVE] Disconnected from TikTok LIVE.")
            return

        username = self.tiktok_user.get().strip().lstrip("@")
        if not username:
            messagebox.showwarning("Username Required", "Ilagay muna ang TikTok username mo.")
            return

        if not HAS_TIKTOK:
            messagebox.showerror("Missing Library", "Hindi naka-install ang 'TikTokLive'. I-run muna: python -m pip install TikTokLive")
            return

        self.want_live = True
        self.live_generation += 1
        self.like_counts.clear()
        self.seen_users.clear()
        self.live_btn.config(text="■ Stop / Disconnect", bg=COLORS["red"])
        self._set_status("Checking LIVE...", "amber")
        self.log(f"[LIVE] Checking if @{username} is currently LIVE on TikTok...")
        threading.Thread(target=self._run_tiktok_worker, args=(username, self.live_generation), daemon=True).start()

    def _set_status(self, text, color):
        self.overlay_state["status"] = text
        self.after(0, lambda: self.status_lbl.config(text=text, fg=COLORS[color]))

    def _run_tiktok_worker(self, username, gen):
        loop = asyncio.new_event_loop()
        asyncio.set_event_loop(loop)
        self.tiktok_loop = loop
        loop.run_until_complete(self._tiktok_async_loop(username, gen))

    async def _tiktok_async_loop(self, username, gen):
        def active():
            return self.want_live and gen == self.live_generation

        def handle(kind, event, **extra):
            if active():
                self.after(0, lambda: self._dispatch(kind, event, **extra))

        while active():
            client = TikTokLiveClient(unique_id=username)
            self.tiktok_client = client

            @client.on(ConnectEvent)
            async def on_connect(event):
                if not active():
                    return
                self._set_connected(True)
                self._set_status("LIVE Connected", "green")
                self.log(f"[LIVE] Connected to @{username}'s LIVE!")

            @client.on(DisconnectEvent)
            async def on_disconnect(event):
                if active():
                    self._set_connected(False)
                    self._set_status("Disconnected / Waiting...", "amber")

            @client.on(GiftEvent)
            async def on_gift(event):
                if event.streaking:
                    return
                count = event.repeat_count if event.gift.streakable else 1
                handle("Gift", event, count=count, gift_name=event.gift.name)

            @client.on(FollowEvent)
            async def on_follow(event):
                handle("Follow", event)

            @client.on(LikeEvent)
            async def on_like(event):
                handle("Like", event, count=event.count)

            @client.on(JoinEvent)
            async def on_join(event):
                handle("Viewer Joined", event)

            try:
                if await client.is_live():
                    await client.connect()   # blocks until the stream disconnects
                else:
                    self._set_status("User Not Live (Waiting...)", "amber")
                    self.log(f"[INFO] @{username} is not live. Retrying in 10s...")
            except Exception as err:
                self._set_status("Connection error", "amber")
                self.log(f"[WAIT] {type(err).__name__}: {str(err)[:80]}. Retrying in 10s...")
            if active():
                self._set_connected(False)   # in case no disconnect event arrived
                await asyncio.sleep(10)

    def _allowed(self, trig, event):
        need = trig.get("available_for", "Anyone")
        if need == "Anyone":
            return True
        ident = getattr(event, "user_identity", None)
        if need == "Subscribers":
            return bool(ident and ident.is_subscriber_of_anchor)
        return bool(ident and ident.is_moderator_of_anchor)

    def _dispatch(self, kind, event, count=1, gift_name=""):
        sender = event.user.nickname or "Viewer"
        if kind in ("Follow", "Viewer Joined"):
            key = (kind, event.user.unique_id or sender)
            if key in self.seen_users:
                return
            self.seen_users.add(key)
        if kind == "Like":
            self._add_likes(sender, count)
            self._record("likes", count)
        if kind == "Follow":
            self._record("followers", 1)
        if kind == "Gift":
            diamonds = getattr(getattr(event, "gift", None), "diamond_count", 0) or 0
            self._record("diamonds", diamonds * count)
        if kind == "Gift":
            self.log(f"[GIFT] {sender} sent {gift_name} x{count}!")

        for idx, trig in enumerate(self.triggers):
            if not self._in_preset(trig) or trig.get("event_type", "Gift") != kind:
                continue
            times = 1
            if kind == "Gift":
                if trig.get("gift_name", "").lower() != gift_name.lower() or not self._allowed(trig, event):
                    continue
                times = count
            elif kind == "Like":
                every = max(1, trig.get("every", 100))
                total = self.like_counts.get(idx, 0) + count
                times, self.like_counts[idx] = divmod(total, every)
                if not times:
                    continue
            self._fire(trig, sender, times)

    def _fire(self, trig, sender, times=1):
        if not IS_OWNER and game_of(trig) != REPO_GAME:
            return
        total = trig.get("repeat", 1) * times
        self.log(f"[{ {REPO_GAME: 'REPO', MA_GAME: 'MA', SAB_GAME: 'SAB', GRANNY_GAME: 'GRANNY'}.get(game_of(trig), 'L4D2')}] {trig.get('event_type', 'Gift')}: '{trig['effect']}' x{total} for {sender}")
        self.overlay_state["last"] = {"event": trig.get("event_type", "Gift"), "user": sender, "effect": trig.get("label") or trig["effect"], "count": total, "time": time.time()}
        self._play_audio(trig.get("audio", ""))
        delay = trig.get("delay", 0)
        interval = trig.get("interval", 0)
        for n in range(total):
            self._schedule(delay + n * interval, dict(trig), sender)

    def _schedule(self, ms, trig, sender):
        def run():
            self.pending.discard(job)
            self._write_l4d2_command(trig, sender)
            if key_steps(trig):
                self._press_keys(key_steps(trig))
            if trig.get("url"):
                self._send_http(trig["url"])
        job = self.after(ms, run)
        self.pending.add(job)

    def _stop_repetitions(self):
        for job in list(self.pending):
            self.after_cancel(job)
        self.log(f"[SYSTEM] Cancelled {len(self.pending)} pending spawns.")
        self.pending.clear()
        self.key_free_at = 0
        self._release_keys()

    def _write_l4d2_command(self, trig, sender):
        meta = L4D2_EFFECTS.get(trig["effect"])
        if not meta:
            return
        if meta["cmd"].startswith("maze:"):
            event = {"action": meta["cmd"][5:], "nickname": sender[:40]}
            if trig.get("duration") and event["action"] in MAZE_DURATION_MAX:
                event["duration"] = trig["duration"]
            self.maze_events.append((time.time(), event))
            return
        if meta["cmd"].startswith("ma:"):
            folder = ma_mod_dir(self.ma_dir.get())
            if not os.path.isdir(folder):
                self.log("[ERROR] Mortuary mod is not installed, nothing sent.")
                return
            clean = sender.replace("|", " ").replace("\r", " ").replace("\n", " ").strip()[:24] or "Viewer"
            try:
                with open(os.path.join(folder, "queue.txt"), "a", encoding="utf-8") as f:
                    f.write(f"{meta['cmd'][3:]}|{clean}\n")
            except OSError as e:
                self.log(f"[ERROR] Failed writing Mortuary queue: {e}")
            return
        if meta["cmd"].startswith("sab:"):
            folder = sab_mod_dir(self.sab_dir.get())
            if not os.path.isfile(os.path.join(folder, "KenyShred.dll")):
                self.log("[ERROR] Shred mod is not installed, nothing sent.")
                return
            clean = sender.replace("|", " ").replace("\r", " ").replace("\n", " ").strip()[:24] or "Viewer"
            try:
                with open(os.path.join(folder, "queue.txt"), "a", encoding="utf-8") as f:
                    f.write(f"{meta['cmd'][4:]}|{clean}\n")
            except OSError as e:
                self.log(f"[ERROR] Failed writing Shred queue: {e}")
            return
        if meta["cmd"].startswith("granny:"):
            folder = granny_mod_dir(self.granny_dir.get())
            if not os.path.isfile(os.path.join(folder, "KenyGranny.dll")):
                self.log("[ERROR] Granny mod is not installed, nothing sent.")
                return
            clean = sender.replace("|", " ").replace("\r", " ").replace("\n", " ").strip()[:24] or "Viewer"
            try:
                with open(os.path.join(folder, "queue.txt"), "a", encoding="utf-8") as f:
                    f.write(f"{meta['cmd'][7:]}|{clean}\n")
            except OSError as e:
                self.log(f"[ERROR] Failed writing Granny queue: {e}")
            return
        if meta["cmd"].startswith("repo:"):
            folder = repo_mod_dir(self.repo_dir.get())
            if not os.path.isdir(folder):
                self.log("[ERROR] R.E.P.O. mod is not installed, nothing sent.")
                return
            clean = sender.replace("|", " ").replace("\r", " ").replace("\n", " ").strip()[:24] or "Viewer"
            try:
                with open(os.path.join(folder, "queue.txt"), "a", encoding="utf-8") as f:
                    f.write(f"{meta['cmd'][5:]}|{clean}\n")
            except OSError as e:
                self.log(f"[ERROR] Failed writing R.E.P.O. queue: {e}")
            return
        name = sender.replace(" ", "_")
        safe_user = "".join(c for c in name if c.isalnum() or c in ("_", "-")).strip("_")[:24] or "Viewer"
        if meta["cmd"].startswith("sm_supertank "):
            # SuperTank plugin shows the name as-is, so keep real spaces
            safe_user = safe_user.replace("_", " ")
        data_dir = os.path.join(self.l4d2_dir.get(), "left4dead2", "addons", "sourcemod", "data")
        if not os.path.isdir(data_dir):
            self.log(f"[ERROR] Folder not found, nothing sent: {data_dir}")
            return
        line = meta["cmd"].replace("{user}", f'"{safe_user}"')
        if meta["cmd"].startswith("sm_boomerrain "):
            # Each rain carries its own settings
            line = (line.replace("{count}", str(int(trig.get("rain_count", 100))))
                    .replace("{max}", str(int(trig.get("rain_max", 8))))
                    .replace("{ms}", str(int(trig.get("rain_ms", 700)))))
        if " tank " in meta["cmd"]:
            line += f" {int(trig.get('tank_hp', DEFAULT_TANK_HP))}"
        if meta["cmd"].startswith("sm_supertank "):
            hp = int(trig.get('tank_hp', DEFAULT_TANK_HP))
            # Default value = keep the health from the super tank settings
            line += f" {0 if hp == DEFAULT_TANK_HP else max(1000, min(hp, 1000000))}"
        if meta["cmd"] == "spin:":
            try:
                with open(os.path.join(data_dir, "l4d2_spinner_gifts.txt"), "a", encoding="utf-8") as f:
                    f.write(f"{time.time_ns() // 1000}|{safe_user.replace('_', ' ')}\n")
            except OSError as e:
                self.log(f"[ERROR] Failed writing spinner queue: {e}")
            return
        if meta["cmd"].startswith("mode:"):
            try:
                queue_mode(data_dir, meta["cmd"][5:], safe_user.replace("_", " "))
            except OSError as e:
                self.log(f"[ERROR] Failed writing mode queue: {e}")
            return
        if meta["cmd"].startswith("sm_overlord "):
            # Plugin format: sm_overlord "<nickname> <health>". Tank HP left at default = 30000.
            hp = int(trig.get("tank_hp", DEFAULT_TANK_HP))
            hp = 30000 if hp == DEFAULT_TANK_HP else max(1000, min(hp, 1000000))
            line = f'sm_overlord "{safe_user.replace("_", " ")} {hp}"'
        try:
            with open(os.path.join(data_dir, "tiktok_queue.txt"), "a", encoding="utf-8") as f:
                f.write(f"sm_tt_chat {int(self.chat_msg.get())}\n{line}\n")
        except Exception as e:
            self.log(f"[ERROR] Failed writing to L4D2 queue: {e}")

    def _send_http(self, url):
        def work():
            try:
                urllib.request.urlopen(url, timeout=5).close()
                self.after(0, self.log, f"[HTTP] OK: {url}")
            except Exception as e:
                self.after(0, self.log, f"[HTTP] Failed: {url} ({e})")

        threading.Thread(target=work, daemon=True).start()

    def _edit_url(self, idx):
        url = simpledialog.askstring("HTTP Request", "URL na tatawagin (GET). Iwanang blangko para alisin.",
                                     initialvalue=self.triggers[idx].get("url", ""), parent=self)
        if url is None:
            return
        url = url.strip()
        if url and not url.lower().startswith(("http://", "https://")):
            messagebox.showerror("HTTP Request", "Dapat nagsisimula sa http:// o https://", parent=self)
            return
        self.triggers[idx]["url"] = url
        self._refresh_triggers()
        self._save_config()

    def _effect_menu(self, idx, widget):
        menu = tk.Menu(self, tearoff=0)
        if not game_effects(self.game):
            menu.add_command(label="Keybinds lang muna sa game na ito", state="disabled")
        for name in game_effects(self.game):
            menu.add_command(label=name, command=lambda n=name: self._update_effect(idx, n))
        menu.tk_popup(widget.winfo_rootx(), widget.winfo_rooty() + widget.winfo_height())

    def _press_keys(self, steps):
        if os.name != "nt":
            self.log("[KEY] Key presses work on Windows only")
            return
        # A new sequence waits for the one before it, so they never mix
        now = time.time() * 1000
        start = max(now, getattr(self, "key_free_at", 0))
        at = start - now
        for step in steps:
            at += max(0, int(step.get("delay", 0)))
            self._key_later(int(at), lambda st=step: self._do_step(st))
            at += 100
        self.key_free_at = now + at

    def _key_later(self, ms, action):
        def run():
            self.pending.discard(job)
            action()
        job = self.after(ms, run)
        self.pending.add(job)

    def _do_step(self, step):
        keys = parse_keybind(step["key"] if step.get("plus", "None") == "None" else f"{step['plus']}+{step['key']}")
        if not keys:
            return
        self.held_keys = getattr(self, "held_keys", [])
        kind = step.get("type", "Tap")
        if kind == "Release":
            self._release_keys(keys)
            return
        for vk in keys:
            send_key(vk)
        if kind == "Hold":
            self.held_keys.extend(keys)
            self.after(10000, lambda: self._release_keys(keys))  # safety: nothing stays stuck
        else:
            self.after(60, lambda: self._release_keys(keys))

    def _release_keys(self, keys=None):
        held = getattr(self, "held_keys", [])
        for vk in reversed(list(held if keys is None else keys)):
            send_key(vk, up=True)
            if vk in held:
                held.remove(vk)

    def _play_audio(self, path):
        if not path or os.name != "nt":
            return
        if not os.path.exists(path):
            self.log(f"[AUDIO] File not found: {path}")
            return
        try:
            import ctypes
            mci = ctypes.windll.winmm.mciSendStringW
            mci("close alert", None, 0, None)
            if mci(f'open "{path}" type mpegvideo alias alert', None, 0, None) == 0:
                mci("play alert", None, 0, None)
            else:
                self.log("[AUDIO] Could not open the audio file.")
        except Exception as e:
            self.log(f"[AUDIO] {e}")

    def _start_maze_bridge(self):
        events = self.maze_events = deque(maxlen=100)

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                if self.path != "/state":
                    return self.send_error(404)
                out = []
                while events:
                    made, event = events.popleft()
                    if time.time() - made < 30:  # huwag nang ipadala ang luma
                        out.append(event)
                body = json.dumps({"events": out, "loud": False}).encode()
                self.send_response(200)
                self.send_header("Content-Type", "application/json")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        try:
            server = ThreadingHTTPServer(("127.0.0.1", 8772), Handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
        except OSError as e:
            self.log(f"[ROBLOX] Port 8772 unavailable: {e}")

    def _start_overlay_server(self):
        app = self
        app.overlay_cfg = load_overlay_settings()
        app.likers, app.likes_state = {}, {"total": 0, "top": []}
        app.l4d2_path = self.l4d2_dir.get()
        self.l4d2_dir.trace_add("write", lambda *_: setattr(app, "l4d2_path", self.l4d2_dir.get()))

        class Handler(BaseHTTPRequestHandler):
            def do_GET(self):
                path = self.path.split("?")[0]
                ctype = "application/json"
                own = None
                if path == "/spinner_overlay.html" or (path == "/overlord_overlay.html" and app.overlay_cfg["overlord"]["design"] == "HUD"):
                    own = path[1:]
                if own:
                    try:
                        with open(own, "rb") as f:
                            body, ctype = f.read(), "text/html; charset=utf-8"
                    except OSError:
                        self.send_error(404, f"Put {own} beside the app")
                        return
                elif path == "/spinner_state":
                    lines = _read_lines(os.path.join(_data_dir(app.l4d2_path), "l4d2_spinner_state.txt"))
                    try:
                        spin = {"serial": int(lines[0]), "status": lines[1], "winner": int(lines[2]), "nickname": lines[3]}
                    except (IndexError, ValueError):
                        spin = {"serial": -1, "status": "idle", "winner": -1, "nickname": ""}
                    body = json.dumps(spin).encode()
                elif path.endswith("_overlay.html") and path[1:-13] in OVERLAY_DEFAULTS:
                    body, ctype = EDIT_PAGE.encode(), "text/html; charset=utf-8"
                elif path.startswith("/overlay_data/") and path[14:] in OVERLAY_DEFAULTS:
                    body = json.dumps(overlay_data(app, path[14:], "demo=1" in self.path)).encode()
                elif path == "/state":
                    body = json.dumps(app.overlay_state).encode()
                elif path == "/overlord_state":
                    body = json.dumps(read_overlord_state(app.l4d2_path)).encode()
                elif path == "/likes_state":
                    body = json.dumps(app.likes_state).encode()
                elif path == "/gifts_state":
                    body = json.dumps(gift_menu(app._game_triggers())).encode()
                elif path == "/modes_state":
                    body = json.dumps(read_modes(app.l4d2_path)).encode()
                elif path in ("/expert_overlay.html", "/rocket_overlay.html"):
                    body, ctype = mode_page(path[1:7]).encode(), "text/html; charset=utf-8"
                elif path == "/likes_overlay.html":
                    body, ctype = LIKES_PAGE.encode(), "text/html; charset=utf-8"
                elif path == "/gifts_overlay.html":
                    body, ctype = GIFTS_PAGE.encode(), "text/html; charset=utf-8"
                elif path.startswith("/gift_img/") and path[10:].isdigit():
                    try:
                        with open(os.path.join(GIFTS_CACHE_DIR, path[10:] + ".png"), "rb") as f:
                            body, ctype = f.read(), "image/png"
                    except OSError:
                        self.send_error(404)
                        return
                elif path == "/overlord_overlay.html":
                    body, ctype = OVERLORD_PAGE.encode(), "text/html; charset=utf-8"
                else:
                    self.send_error(404)
                    return
                self.send_response(200)
                self.send_header("Content-Type", ctype)
                self.send_header("Cache-Control", "no-store")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)

            def log_message(self, *args):
                pass

        try:
            server = ThreadingHTTPServer(("127.0.0.1", 8085), Handler)
            threading.Thread(target=server.serve_forever, daemon=True).start()
        except OSError as e:
            self.log(f"[OVERLAY] Port 8085 unavailable: {e}")

    def _event_icon(self, kind):
        if not HAS_PIL:
            return None
        if kind not in self.event_icons:
            img = Image.new("RGBA", (192, 192), (0, 0, 0, 0))
            d = ImageDraw.Draw(img)
            d.rounded_rectangle([4, 4, 188, 188], radius=44, fill=EVENT_COLORS[kind])
            if kind == "Like":  # heart
                d.ellipse([36, 46, 104, 114], fill="white")
                d.ellipse([88, 46, 156, 114], fill="white")
                d.polygon([(43, 100), (149, 100), (96, 160)], fill="white")
            else:  # head and shoulders
                x = 80 if kind == "Follow" else 96
                d.ellipse([x - 28, 36, x + 28, 92], fill="white")
                d.pieslice([x - 52, 100, x + 52, 204], 180, 360, fill="white")
                if kind == "Follow":  # plus sign
                    d.rectangle([140, 62, 156, 122], fill="white")
                    d.rectangle([118, 84, 178, 100], fill="white")
            self.event_icons[kind] = ImageTk.PhotoImage(img.resize((48, 48), Image.Resampling.LANCZOS))
        return self.event_icons[kind]

    def _custom_icon(self, path):
        if not HAS_PIL or not path or not os.path.exists(path):
            return None
        if path not in self.custom_icons:
            try:
                img = Image.open(path).convert("RGBA")
                img.thumbnail((54, 54), Image.Resampling.LANCZOS)
                box = Image.new("RGBA", (54, 54), (0, 0, 0, 0))
                box.paste(img, ((54 - img.width) // 2, (54 - img.height) // 2))
                self.custom_icons[path] = ImageTk.PhotoImage(box)
            except Exception as e:
                self.log(f"[IMAGE] Could not open: {e}")
                return None
        return self.custom_icons[path]

    def _pick_effect_image(self, idx):
        src = filedialog.askopenfilename(title="Pumili ng image para sa effect", filetypes=[("Images", "*.png *.jpg *.jpeg *.webp *.gif")])
        if not src:
            return
        folder = os.path.join("assets", "effects")
        os.makedirs(folder, exist_ok=True)
        dest = os.path.join(folder, f"{int(time.time() * 1000)}{os.path.splitext(src)[1].lower()}")
        try:
            shutil.copyfile(src, dest)
        except OSError as e:
            self.log(f"[IMAGE] Copy failed: {e}")
            return
        self.triggers[idx]["effect_image"] = dest
        self._refresh_triggers()
        self._save_config()

    def _reset_effect_image(self, idx):
        if self.triggers[idx].pop("effect_image", None):
            self._refresh_triggers()
            self._save_config()

    def _on_wheel(self, event):
        if not isinstance(event.widget, tk.Misc) or isinstance(event.widget, (tk.Text, ttk.Combobox)):
            return
        canvas = getattr(event.widget.winfo_toplevel(), "wheel_canvas", self.canvas)
        top, bottom = canvas.yview()
        if top > 0 or bottom < 1:
            canvas.yview_scroll(-2 if event.delta > 0 else 2, "units")

    def _icons_ready(self):
        if hasattr(self, "preset_chips") and self.pages["MyPresets"].winfo_ismapped():
            self._refresh_preset_bar()
        if not self.icon_job:
            self.icon_job = self.after(1000, self._redraw_icons)

    def _redraw_icons(self):
        self.icon_job = None
        for label, gift in list(self.row_waiting):
            if not label.winfo_exists():
                self.row_waiting.remove((label, gift))
                continue
            icon = self.img_cache.get(gift, size=(48, 48))
            if f"{gift['id']}_48" in self.img_cache.tk_cache:
                label.config(image=icon)
                label.image = icon
                self.row_waiting.remove((label, gift))
        if self.grid_redraw:
            self.grid_redraw()

    def _update_effect(self, idx, new_effect):
        self.triggers[idx]["effect"] = new_effect
        self.triggers[idx]["label"] = ""  # the old custom name belonged to the old effect
        self._refresh_triggers()
        self._save_config()
        self.log(f"[EDIT] '{self.triggers[idx]['gift_name']}' -> {new_effect}")

    def _edit_keys(self, idx):
        trig = self.triggers[idx]
        steps = key_steps(trig)[:MAX_KEYS]
        selected = [None]  # row whose key the next keyboard click replaces
        bg, box, fg = COLORS["bg_panel"], COLORS["bg_input"], COLORS["text_main"]
        flat = {"bg": box, "fg": fg, "relief": "flat", "cursor": "hand2", "font": ("Segoe UI", 9)}

        win = tk.Toplevel(self)
        win.title("Select Function - Keyboard event")
        win.configure(bg=bg, padx=14, pady=12)
        win.transient(self)
        win.withdraw()  # show it only once it is fully drawn

        head = tk.Frame(win, bg=bg)
        head.pack(fill="x")
        fields = {}
        for title, field, value, width in (("Function Name", "label", trig.get("label", ""), 22), ("Repetition", "repeat", trig.get("repeat", 1), 8),
                                           ("Delay (ms)", "delay", trig.get("delay", 0), 8), ("Interval (ms)", "interval", trig.get("interval", 100), 8)):
            cell = tk.Frame(head, bg=bg)
            cell.pack(side="left", padx=(0, 12))
            tk.Label(cell, text=title, bg=bg, fg=fg, font=("Segoe UI", 8)).pack(anchor="w")
            fields[field] = tk.StringVar(value=str(value))
            tk.Entry(cell, textvariable=fields[field], width=width, bg=box, fg=fg, insertbackground="white", relief="flat").pack(ipady=4)

        board = tk.Frame(win, bg=bg, pady=12)
        board.pack()

        def pick(name):
            if selected[0] is not None and selected[0] < len(steps):
                steps[selected[0]]["key"] = name
                selected[0] = None
            elif len(steps) < MAX_KEYS:
                steps.append({"key": name, "plus": "None", "type": "Tap", "delay": 0})
            show()

        def block(rows, column):
            part = tk.Frame(board, bg=bg)
            part.grid(row=0, column=column, sticky="n", padx=6)
            for line in rows:
                row = tk.Frame(part, bg=bg)
                row.pack(anchor="w")
                for item in line.split():
                    label, name, width = (item.split(":") + ["2"])[:3] if item.count(":") else (item, item.upper(), "2")
                    if label == "_":
                        tk.Label(row, width=int(width) + 1, bg=bg).pack(side="left", padx=1)
                        continue
                    tk.Button(row, text=label, width=int(width), command=lambda n=name: pick(n), **flat).pack(side="left", padx=1, pady=1)

        block(["Esc F1 F2 F3 F4 F5 F6 F7 F8 F9 F10 F11 F12",
               "`:GRAVE 1 2 3 4 5 6 7 8 9 0 -:MINUS =:EQUALS Backspace:BACKSPACE:8",
               "Tab:TAB:5 Q W E R T Y U I O P [:LBRACKET ]:RBRACKET \\:BACKSLASH",
               "Caps:CAPSLOCK:6 A S D F G H J K L ;:SEMICOLON ':QUOTE Enter:ENTER:7",
               "Shift:SHIFT:8 Z X C V B N M ,:COMMA .:PERIOD /:SLASH Shift:SHIFT:8",
               "Ctrl:CTRL:4 Win:WIN Alt:ALT Space:SPACE:22 Menu:MENU:4 Ctrl:CTRL:4"], 0)
        block(["PrtSc:PRINTSCR:4", "Ins:INSERT:4 Home:HOME:4 PgUp:PAGEUP:4", "Del:DELETE:4 End:END:4 PgDn:PAGEDOWN:4",
               "_:_:4", "_:_:4 \u2191:UP:4", "\u2190:LEFT:4 \u2193:DOWN:4 \u2192:RIGHT:4"], 1)
        block(["Num:NUMLOCK /:NUMDIV *:NUMMUL -:NUMSUB", "7:NUM7 8:NUM8 9:NUM9 +:NUMADD", "4:NUM4 5:NUM5 6:NUM6",
               "1:NUM1 2:NUM2 3:NUM3 Ent:NUMENTER", "0:NUM0:8 .:NUMDOT"], 2)

        count = tk.Label(win, bg=bg, fg=fg, font=("Segoe UI", 9, "bold"))
        count.pack(anchor="w")
        holder = tk.Frame(win, bg=bg)
        holder.pack(fill="both", expand=True)
        canvas = tk.Canvas(holder, bg=bg, highlightthickness=0, height=200)
        bar = ttk.Scrollbar(holder, orient="vertical", command=canvas.yview)
        rows = tk.Frame(canvas, bg=bg)
        inner = canvas.create_window(0, 0, window=rows, anchor="nw")
        canvas.configure(yscrollcommand=bar.set)
        canvas.pack(side="left", fill="both", expand=True)
        bar.pack(side="right", fill="y")
        canvas.bind("<Configure>", lambda e: canvas.itemconfigure(inner, width=e.width))
        rows.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
        win.bind("<MouseWheel>", lambda e: canvas.yview_scroll(-1 if e.delta > 0 else 1, "units"))

        def move(n, by):
            if 0 <= n + by < len(steps):
                steps[n], steps[n + by] = steps[n + by], steps[n]
                selected[0] = None
                show()

        def copy(n):
            if len(steps) < MAX_KEYS:
                steps.insert(n + 1, dict(steps[n]))
                selected[0] = None
                show()

        def remove(n):
            del steps[n]
            selected[0] = None
            show()

        def choose(n):
            selected[0] = n
            show()

        def test(n):
            # Waits 3 seconds so you can switch to the game first
            self.log("[KEY] Test in 3 seconds...")
            self.after(3000, lambda st=dict(steps[n]): self._press_keys([dict(st, delay=0)]) if st["key"] else None)

        def bind_value(var, n, field):
            var.trace_add("write", lambda *_: steps[n].__setitem__(field, var.get()))

        def show():
            count.config(text=f"Keys {len(steps)}/{MAX_KEYS}")
            for child in rows.winfo_children():
                child.destroy()
            for n, step in enumerate(steps):
                row = tk.Frame(rows, bg=COLORS["bg_card"], padx=8, pady=5)
                row.pack(fill="x", pady=2)
                tk.Button(row, text="\u2191", command=lambda n=n: move(n, -1), **flat).pack(side="left")
                tk.Label(row, text=str(n + 1), width=3, bg=COLORS["bg_card"], fg=fg).pack(side="left")
                tk.Button(row, text="\u2193", command=lambda n=n: move(n, 1), **flat).pack(side="left", padx=(0, 14))
                key = tk.Button(row, text=KEY_LABELS.get(step["key"], step["key"]) or "?", width=9, command=lambda n=n: choose(n), **flat)
                if selected[0] == n:
                    key.config(bg=COLORS["accent"])
                key.pack(side="left", padx=(0, 14))
                for title, field, values in (("Plus", "plus", ["None", "CTRL", "SHIFT", "ALT", "WIN"]), ("Type", "type", ["Tap", "Hold", "Release"])):
                    tk.Label(row, text=title, bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 4))
                    var = tk.StringVar(value=step[field])
                    ttk.Combobox(row, textvariable=var, values=values, state="readonly", width=8, style="Dark.TCombobox").pack(side="left", padx=(0, 14))
                    bind_value(var, n, field)
                tk.Label(row, text="Delay (ms)", bg=COLORS["bg_card"], fg=COLORS["text_muted"]).pack(side="left", padx=(0, 4))
                wait = tk.StringVar(value=str(step["delay"]))
                tk.Entry(row, textvariable=wait, width=8, bg=box, fg=fg, insertbackground="white", relief="flat").pack(side="left", ipady=3)
                bind_value(wait, n, "delay")
                for text, color, action in (("\U0001F5D1", "#EF4444", remove), ("\u2750", COLORS["accent"], copy), ("\u25b6", COLORS["amber"], test)):
                    tk.Button(row, text=text, bg=color, fg="white", relief="flat", width=3, command=lambda n=n, f=action: f(n)).pack(side="right", padx=2)

        def add_key():
            if len(steps) < MAX_KEYS:
                steps.append({"key": "", "plus": "None", "type": "Tap", "delay": 0})
                selected[0] = len(steps) - 1
                show()

        def save():
            try:
                for step in steps:
                    step["delay"] = max(0, int(step["delay"] or 0))
                repeat = max(1, int(fields["repeat"].get() or 1))
                delay = max(0, int(fields["delay"].get() or 0))
                interval = max(0, int(fields["interval"].get() or 0))
            except ValueError:
                messagebox.showerror("Invalid", "Numbers lang ang pwede sa Repetition, Delay at Interval.", parent=win)
                return
            done = [st for st in steps if st["key"]]
            trig.update(keys=done, key=", ".join(step_text(st) for st in done), repeat=repeat, delay=delay,
                        interval=interval, label=fields["label"].get().strip())
            win.destroy()
            self._refresh_triggers()
            self._save_config()

        foot = tk.Frame(win, bg=bg, pady=8)
        foot.pack(fill="x", side="bottom", before=holder)
        tk.Button(foot, text="Add Key Button", bg=COLORS["accent"], fg="white", relief="flat", padx=14, pady=5, command=add_key).pack(side="left")
        tk.Button(foot, text="Save", bg="#22C55E", fg="white", relief="flat", padx=18, pady=5, command=save).pack(side="right")
        tk.Button(foot, text="Cancel", command=win.destroy, padx=12, pady=3, **flat).pack(side="right", padx=8)
        show()
        win.update_idletasks()
        w, h = win.winfo_reqwidth(), win.winfo_reqheight()
        h = min(h, win.winfo_screenheight() - 80)
        x = self.winfo_rootx() + (self.winfo_width() - w) // 2
        y = self.winfo_rooty() + (self.winfo_height() - h) // 2
        x = max(0, min(x, win.winfo_screenwidth() - w))
        y = max(0, min(y, win.winfo_screenheight() - h - 60))
        win.geometry(f"{w}x{h}+{x}+{y}")
        win.deiconify()
        win.grab_set()

    def _move_trigger(self, idx, direction):
        same = [n for n, t in enumerate(self.triggers) if self._in_preset(t)]
        pos = same.index(idx) + direction
        target = same[pos] if 0 <= pos < len(same) else -1
        if 0 <= target:
            self.triggers[idx], self.triggers[target] = self.triggers[target], self.triggers[idx]
            self.like_counts.clear()
            self._refresh_triggers()
            self._save_config()

    def _duplicate_trigger(self, idx):
        if len(self._game_triggers()) >= 50:
            return
        copy_item = dict(self.triggers[idx])
        self.triggers.insert(idx + 1, copy_item)
        self.like_counts.clear()
        self._refresh_triggers()
        self._save_config()
        self.log(f"[COPY] Duplicated trigger '{copy_item['gift_name']}'.")

    def _delete_trigger(self, idx):
        removed = self.triggers.pop(idx)
        self.like_counts.clear()
        self._refresh_triggers()
        self._save_config()
        self.log(f"[DEL] Deleted trigger '{removed['gift_name']}'.")

    def _test_trigger(self, idx):
        trig = self.triggers[idx]
        user = self.tiktok_user.get().strip() or "Kenyselski"
        self.log(f"[TEST] {user} testing '{trig['effect']}'")
        self._fire(trig, user)

    def _pick_audio(self, idx):
        path = filedialog.askopenfilename(title="Select Audio Alert", filetypes=[("Audio Files", "*.wav *.mp3")])
        if path:
            self.triggers[idx]["audio"] = path
            self._refresh_triggers()
            self._save_config()
            self.log(f"[AUDIO] Attached '{os.path.basename(path)}' to {self.triggers[idx]['gift_name']}")

    def _browse_dir(self):
        folder = filedialog.askdirectory(title="Select Left 4 Dead 2 Root Directory")
        if folder:
            self.l4d2_dir.set(folder)

    def _uninstall_l4d2_mod(self):
        game = self.l4d2_dir.get()
        if not os.path.isfile(os.path.join(game, "left4dead2", "gameinfo.txt")):
            messagebox.showerror("Uninstall Mod", "Piliin muna ang 'Left 4 Dead 2' folder (Select Directory).")
            return
        here = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
        places = [here, getattr(sys, "_MEIPASS", here)]
        src = next((p for p in (os.path.join(d, "l4d2_mod.zip") for d in places) if os.path.isfile(p)), None)
        if not src:
            messagebox.showerror("Uninstall Mod", "Walang l4d2_mod.zip na kasama ang app.")
            return
        if not messagebox.askyesno("Uninstall Mod", "Buburahin ang lahat ng MetaMod/SourceMod files na kasama sa mod, kahit meron ka na nito dati. Ituloy?"):
            return
        try:
            with zipfile.ZipFile(src) as z:
                names = [n for n in z.namelist() if not n.endswith("/")]
            folders = set()
            for n in names:
                f = os.path.join(game, n)
                if os.path.isfile(f):
                    os.remove(f)
                d = os.path.dirname(n)
                while d not in ("", "left4dead2", "left4dead2/addons", "left4dead2/cfg"):
                    folders.add(d)
                    d = os.path.dirname(d)
            for d in sorted(folders, key=len, reverse=True):
                full = os.path.join(game, d)
                if os.path.isdir(full) and not os.listdir(full):
                    os.rmdir(full)
            messagebox.showinfo("Uninstall Mod", "Na-uninstall na ang mod.")
        except (OSError, zipfile.BadZipFile) as e:
            messagebox.showerror("Uninstall Mod", f"Hindi na-uninstall (isara muna ang L4D2):\n{e}")

    def _install_l4d2_mod(self):
        game = self.l4d2_dir.get()
        if not os.path.isfile(os.path.join(game, "left4dead2", "gameinfo.txt")):
            messagebox.showerror("Install Mod", "Piliin muna ang 'Left 4 Dead 2' folder (Select Directory).")
            return
        here = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
        places = [here, getattr(sys, "_MEIPASS", here)]
        src = next((p for p in (os.path.join(d, "l4d2_mod.zip") for d in places) if os.path.isfile(p)), None)
        if not src:
            messagebox.showerror("Install Mod", "Walang l4d2_mod.zip na kasama ang app.")
            return
        try:
            with zipfile.ZipFile(src) as z:
                z.extractall(game)
            messagebox.showinfo("Install Mod", "Na-install na! I-restart ang L4D2 at ilagay ang -insecure sa Launch Options.")
        except (OSError, zipfile.BadZipFile) as e:
            messagebox.showerror("Install Mod", f"Hindi na-install (isara muna ang L4D2):\n{e}")

    def _open_folder(self):
        folder = self.l4d2_dir.get()
        if os.path.exists(folder):
            os.startfile(folder)
        else:
            messagebox.showwarning("Folder Not Found", f"Directory does not exist:\n{folder}")

    def _edit_preset_name(self, name=None):
        old = name or self._active_preset()
        game = next(p["game"] for p in self.presets if p["name"] == old)
        new = self._ask_preset_name("Rename preset", old, art=self._art_key(old, game))
        if new and new != old:
            for t in self.triggers:
                if t.get("preset") == old:
                    t["preset"] = new
            next(p for p in self.presets if p["name"] == old)["name"] = new
            if self.active_preset == old:
                self.active_preset = new
                self.preset_name.set(new)
            self._refresh_preset_bar()
            self._save_config()

    def log(self, msg):
        def _append():
            ts = time.strftime("[%H:%M:%S]")
            self.log_text.config(state="normal")
            self.log_text.insert("end", f"{ts} {msg}\n")
            if int(self.log_text.index("end-1c").split(".")[0]) > 200:
                self.log_text.delete("1.0", "end-200l")
            self.log_text.see("end")
            self.log_text.config(state="disabled")
        self.after(0, _append)


if __name__ == "__main__":
    app = KenyselskiApp()
    start_update_checks(app)
    app.mainloop()
