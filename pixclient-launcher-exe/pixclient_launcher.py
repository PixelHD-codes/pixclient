import base64
import ctypes
import hashlib
import hmac
import io
import json
import math
import os
import random
import re
import shutil
import socket
import ssl
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import filedialog, messagebox
import urllib.parse
import urllib.request
import webbrowser
import zipfile
from datetime import datetime, timezone
from pathlib import Path

try:
    from PIL import Image, ImageChops, ImageDraw, ImageEnhance, ImageTk
    HAS_PIL = True
except Exception:
    HAS_PIL = False

try:
    import pystray
    HAS_TRAY = True
except Exception:
    pystray = None
    HAS_TRAY = False

try:
    import winreg
except Exception:
    winreg = None

APP_TITLE = "PIX CLIENT LAUNCHER"
APP_VERSION = "v1"

BROWSER_UA = (
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
    "AppleWebKit/537.36 (KHTML, like Gecko) "
    "Chrome/131.0.0.0 Safari/537.36"
)

SHOP_URL = "https://printo-shop.com/collections/pix-hacks"

VERSIONS = [
    {
        "id": "v1.8-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v1.8",
        "mc": "1.21.11",
        "mod_ver": "1.8",
        "bound_ver": "1.8.0",
        "has_ultra": False,
        "fallback_loader": "0.19.5",
        "desc": "Klassiker fuer Minecraft 1.21.11: Visual X-Ray, Freecam, Spieler-Radar, Smart-KillAura, 50ms ShieldBreak, Fly, PixVault-1.8 & Minigames.",
        "highlights": ["Visual X-Ray", "Freecam & Radar", "50ms ShieldBreak"],
        "license_files": ["pixhack_license_v1_8.dat"],
        "accent": "#b84dff",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen (Normal & Anti-Kick) + NoFall",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray (Erze & Truhen)",
                "Freecam (Geister-Kamera)",
                "Spieler-Radar & Auto-Loeschen",
                "Ultra-Fly & Minigames hosten",
            ],
            "ultra": [
                "Erst ab PixHack v2.0 verfuegbar",
                "v1.8 bietet Free & Premium",
                "Fuer Self-Fight auf v2.0+ wechseln",
                "Fuer Auto-Lava auf v2.0+ wechseln",
                "Lizenz-System: PixVault-1.8",
            ],
        },
    },
    {
        "id": "v2.0-1.21.11",
        "brand": "PixHack",
        "label": "PixHack v2.0 (1.21.11)",
        "mc": "1.21.11",
        "mod_ver": "2.0",
        "bound_ver": "2.0.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Ultra Pass Update fuer 1.21.11: Full Self Fighting, Auto-Lava, Auto-Heal, Freecam, Visual X-Ray, 48m Radar & PixVault-2.0.",
        "highlights": ["Full Self Fighting", "Auto-Lava & Heal", "Freecam & X-Ray"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#d946ef",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen (Normal & Anti-Kick) + NoFall",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Spieler-Radar & Auto-Loeschen",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Unbegrenztes Full Self Fighting",
                "Auto-Lava (Feuer-Kombo)",
                "Automatische PvP-Assistenten",
                "Lizenz-System: PixVault-2.0",
            ],
        },
    },
    {
        "id": "v2.0-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.0 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.0",
        "bound_ver": "2.0.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "26.2 Port (Java 25): Full Self Fighting (Normal & Unauffaellig), Auto-Lava, Auto-Cobweb, Freecam, /pix Tarnmodus & PixVault-2.0.",
        "highlights": ["Self-Fight Unauff.", "Auto-Lava & Cobweb", "/pix Tarnmodus"],
        "license_files": ["pixhack_license_v2_0.dat"],
        "accent": "#e040fb",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "50ms ShieldBreak & Crit-Modi",
                "Auto-Sprint & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix Service- & Tarnmodus",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal & Unauffaellig",
                "Auto-Lava & Auto-Cobweb",
                "Unbegrenzt ohne Tageslimit",
                "Lizenz-System: PixVault-2.0",
            ],
        },
    },
    {
        "id": "v2.1-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.1 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.1",
        "bound_ver": "2.1.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Team-Update fuer 26.2 (Anti-Timer-Kick gefixt): /hunt, /team create|join|hunt, Positions-Merker bei Auto-Lava, Auto-Cobweb & PixVault-2.1.",
        "highlights": ["/hunt & /team", "Anti-Timer-Fix", "Lava-Merker"],
        "license_files": ["pixhack_license_v2_1.dat"],
        "accent": "#ffbe3b",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "Anti-Timer-Kick-Fix (kein Kick!)",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & /pix Modus",
                "Minigames beitreten",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal & Unauffaellig",
                "/hunt & /team (Team-Jagd)",
                "Auto-Lava Merker & Auto-Cobweb",
                "Lizenz-System: PixVault-2.1",
            ],
        },
    },
    {
        "id": "v2.2-26.2",
        "brand": "PixHack",
        "label": "PixHack v2.2 (26.2)",
        "mc": "26.2",
        "mod_ver": "2.2",
        "bound_ver": "2.2.0",
        "has_ultra": True,
        "fallback_loader": "0.19.5",
        "desc": "Profi-Update fuer 26.2 (Anti-Timer-Kick gefixt): Self-Fight Normal / Unauffaellig / Profi + 1v1-Fix, Squad-Hunt (2-5+) & Soft-Block-Abbau.",
        "highlights": ["Profi Self-Fight", "Squad-Hunt 2-5+", "Anti-Timer-Fix"],
        "license_files": ["pixhack_license_v2_2.dat"],
        "accent": "#22d3ee",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "Anti-Timer-Kick-Fix (20 TPS safe)",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix mit Launcher-Erkennung",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal, Unauff. & PROFI",
                "1v1-Fix + Offhand-Schild-Timing",
                "Squad-Hunt 360° (2-5+) & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.2",
            ],
        },
    },
    {
        "id": "v2.2-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.2 (26.3)",
        "mc": "26.3",
        "mod_ver": "2.2",
        "bound_ver": "2.2.0",
        "has_ultra": True,
        "fallback_loader": "0.20.1",
        "desc": "Pix Client v2.2 fuer MC 26.3 (SDL3 + Anti-Timer-Fix): Profi-Modus, 1v1-Fix, Squad-Hunt 360°, Soft-Block-Abbau & PixVault-2.2.",
        "highlights": ["Profi + 1v1-Fix", "Squad-Hunt 360°", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_2.dat", "pixhack_license_v2_2.dat"],
        "accent": "#38e58d",
        "packages": {
            "free": [
                "KillAura & Smart-Stealth",
                "MC 26.3 SDL3 + Anti-Timer-Fix",
                "50ms ShieldBreak & Auto-Heal",
                "Fliegen + NoFall & Minigames",
                "/pix mit Launcher-Erkennung",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Self-Fight: Normal, Unauff. & PROFI",
                "1v1-Fix + Offhand-Schild-Timing",
                "Squad-Hunt 360° (2-5+) & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.2",
            ],
        },
    },
    {
        "id": "v2.3-26.3",
        "brand": "Pix Client",
        "label": "Pix Client v2.3 Ghost (26.3)",
        "mc": "26.3",
        "mod_ver": "2.3",
        "bound_ver": "2.3.0",
        "has_ultra": True,
        "fallback_loader": "0.20.1",
        "desc": "Neuester Pix Client v2.3 fuer MC 26.3 (Ghost-Stealth & Anti-Spam): Server-exakte Anti-Spam-Firewall, GCD-Maus-Aiming, Zero Extra-Move-Pakete, 1-Tick ShieldBreak & PixVault-2.3.",
        "highlights": ["Anti-Spam-Firewall", "GCD Ghost-Stealth", "MC 26.3 SDL3"],
        "license_files": ["pixclient_license_v2_3.dat", "pixhack_license_v2_3.dat"],
        "accent": "#00f5d4",
        "packages": {
            "free": [
                "Ghost-Stealth (GCD-Aim & Anti-Spam)",
                "Kein Spam-Kick (Vanilla Budget-Guard)",
                "1-Tick ShieldBreak & Legit-KillAura",
                "Fliegen + Safe-NoFall & Minigames",
                "/pix mit Ghost-Stealth Status",
            ],
            "premium": [
                "Alles aus FREE",
                "Visual X-Ray & Freecam",
                "48m Radar & Auto-Loeschen (MLG)",
                "Ultra-Fly & Minigames hosten",
                "10 Min/Tag Ultra-Testzeit",
            ],
            "ultra": [
                "Alles aus FREE & PREMIUM",
                "Silent Self-Fight (Normal/Unauff./Profi)",
                "Zero Extra-Rot/Crit Pakete (Anti-Cheat)",
                "Silent Squad-Hunt 360° & Weg-Abbau",
                "Auto-Lava, Cobweb & PixVault-2.3",
            ],
        },
    },
]

SKIN_POSES = [
    ("default", "Stehend"),
    ("marching", "Laufen"),
    ("lunging", "Kampf"),
    ("crouching", "Sneak"),
    ("head", "Kopf"),
]

FPS_BOOST_FLAGS = (
    "-XX:+UseG1GC -XX:+ParallelRefProcEnabled -XX:MaxGCPauseMillis=50 "
    "-XX:+UnlockExperimentalVMOptions -XX:+DisableExplicitGC "
    "-XX:G1NewSizePercent=30 -XX:G1MaxNewSizePercent=40 "
    "-XX:G1HeapRegionSize=8M -XX:G1ReservePercent=15"
)

THEMES = {
    "neon": {
        "name": "Neon Violett (Standard)",
        "BG": "#080412",
        "PANEL": "#110820",
        "CARD": "#1d0f36",
        "CARD_HOVER": "#2a164d",
        "SUB_CARD": "#150a28",
        "INPUT_BG": "#100620",
        "BORDER": "#6f2dc2",
        "BORDER_DIM": "#2e1754",
        "TEXT": "#f7f2ff",
        "MUTED": "#a896cc",
        "ACCENT": "#b84dff",
        "MAGENTA": "#f04dff",
        "CYAN": "#22d3ee",
        "GOLD": "#ffbe3b",
        "GREEN": "#38e58d",
        "RED": "#ff5c77",
        "STAGE_BG": "#080312",
    },
    "dark": {
        "name": "Dark Modus (Pitch Black)",
        "BG": "#0a0b0e",
        "PANEL": "#12141a",
        "CARD": "#1a1d24",
        "CARD_HOVER": "#252933",
        "SUB_CARD": "#14171d",
        "INPUT_BG": "#0e1015",
        "BORDER": "#3e4659",
        "BORDER_DIM": "#262b36",
        "TEXT": "#f2f4f8",
        "MUTED": "#9aa3b5",
        "ACCENT": "#7c6bff",
        "MAGENTA": "#a87dff",
        "CYAN": "#38bdf8",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#f87171",
        "STAGE_BG": "#0a0b0e",
    },
    "light": {
        "name": "Hell-Modus (Clean Light)",
        "BG": "#eaedf5",
        "PANEL": "#ffffff",
        "CARD": "#f3f5fb",
        "CARD_HOVER": "#e4e8f7",
        "SUB_CARD": "#ebeef8",
        "INPUT_BG": "#ffffff",
        "BORDER": "#7c4dff",
        "BORDER_DIM": "#cfd6e6",
        "TEXT": "#161829",
        "MUTED": "#545d78",
        "ACCENT": "#7c3aed",
        "MAGENTA": "#a21caf",
        "CYAN": "#0284c7",
        "GOLD": "#b45309",
        "GREEN": "#059669",
        "RED": "#dc2626",
        "STAGE_BG": "#130b24",
    },
    "cyber_blue": {
        "name": "Cyber Blue (Ocean Neon)",
        "BG": "#040b14",
        "PANEL": "#081524",
        "CARD": "#0f2238",
        "CARD_HOVER": "#16314f",
        "SUB_CARD": "#0b1a2c",
        "INPUT_BG": "#06101c",
        "BORDER": "#0ea5e9",
        "BORDER_DIM": "#173759",
        "TEXT": "#eef8ff",
        "MUTED": "#8cb3d4",
        "ACCENT": "#38bdf8",
        "MAGENTA": "#22d3ee",
        "CYAN": "#67e8f9",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#fb7185",
        "STAGE_BG": "#040b14",
    },
    "crimson": {
        "name": "Crimson Red (Obsidian)",
        "BG": "#100508",
        "PANEL": "#1a080e",
        "CARD": "#290e18",
        "CARD_HOVER": "#3b1422",
        "SUB_CARD": "#200a12",
        "INPUT_BG": "#14060a",
        "BORDER": "#e11d48",
        "BORDER_DIM": "#4c1727",
        "TEXT": "#fff1f4",
        "MUTED": "#c996a5",
        "ACCENT": "#f43f5e",
        "MAGENTA": "#fb7185",
        "CYAN": "#38bdf8",
        "GOLD": "#fbbf24",
        "GREEN": "#34d399",
        "RED": "#ff4d6d",
        "STAGE_BG": "#0f0407",
    },
}

BG = THEMES["neon"]["BG"]
PANEL = THEMES["neon"]["PANEL"]
CARD = THEMES["neon"]["CARD"]
CARD_HOVER = THEMES["neon"]["CARD_HOVER"]
SUB_CARD = THEMES["neon"]["SUB_CARD"]
INPUT_BG = THEMES["neon"]["INPUT_BG"]
BORDER = THEMES["neon"]["BORDER"]
BORDER_DIM = THEMES["neon"]["BORDER_DIM"]
TEXT = THEMES["neon"]["TEXT"]
MUTED = THEMES["neon"]["MUTED"]
ACCENT = THEMES["neon"]["ACCENT"]
MAGENTA = THEMES["neon"]["MAGENTA"]
CYAN = THEMES["neon"]["CYAN"]
GOLD = THEMES["neon"]["GOLD"]
GREEN = THEMES["neon"]["GREEN"]
RED = THEMES["neon"]["RED"]
STAGE_BG = THEMES["neon"]["STAGE_BG"]


def apply_global_theme(theme_key: str):
    global BG, PANEL, CARD, CARD_HOVER, SUB_CARD, INPUT_BG, BORDER, BORDER_DIM
    global TEXT, MUTED, ACCENT, MAGENTA, CYAN, GOLD, GREEN, RED, STAGE_BG
    t = THEMES.get(theme_key, THEMES["neon"])
    BG = t["BG"]
    PANEL = t["PANEL"]
    CARD = t["CARD"]
    CARD_HOVER = t["CARD_HOVER"]
    SUB_CARD = t["SUB_CARD"]
    INPUT_BG = t["INPUT_BG"]
    BORDER = t["BORDER"]
    BORDER_DIM = t["BORDER_DIM"]
    TEXT = t["TEXT"]
    MUTED = t["MUTED"]
    ACCENT = t["ACCENT"]
    MAGENTA = t["MAGENTA"]
    CYAN = t["CYAN"]
    GOLD = t["GOLD"]
    GREEN = t["GREEN"]
    RED = t["RED"]
    STAGE_BG = t["STAGE_BG"]





# ==============================================================================
# BILD-KOMPRESSION & LINK-HELPER (FUER CHATROOM & SUPPORT-TICKETS)
# ==============================================================================
def compress_image_file_to_b64(file_path: str, max_dim: int = 680, quality: int = 68) -> tuple:
    """Skaliert eine Bilddatei kompakt fuer schnelle Netzwerk-Uebertragung."""
    if not HAS_PIL:
        return False, "Pillow (PIL) ist nicht verfuegbar."
    try:
        p = Path(file_path)
        if not p.exists() or not p.is_file():
            return False, "Datei nicht gefunden."
        with Image.open(p) as im:
            im = im.convert("RGB")
            w, h = im.size
            scale = min(1.0, max_dim / float(max(w, h, 1)))
            if scale < 1.0:
                im = im.resize((max(1, int(w * scale)), max(1, int(h * scale))), Image.Resampling.LANCZOS)
            buf = io.BytesIO()
            im.save(buf, format="JPEG", quality=quality, optimize=True)
            raw = buf.getvalue()
            if len(raw) > 135000:
                im.thumbnail((480, 480), Image.Resampling.LANCZOS)
                buf = io.BytesIO()
                im.save(buf, format="JPEG", quality=54, optimize=True)
                raw = buf.getvalue()
            b64 = base64.b64encode(raw).decode("ascii")
            return True, {
                "name": p.name[:48],
                "mime": "image/jpeg",
                "w": im.size[0],
                "h": im.size[1],
                "b64": b64,
            }
    except Exception as e:
        return False, f"Bild konnte nicht geladen werden: {e}"


def decode_b64_to_pil(b64_str: str):
    if not HAS_PIL or not b64_str:
        return None
    try:
        raw = base64.b64decode(b64_str)
        return Image.open(io.BytesIO(raw)).convert("RGBA")
    except Exception:
        return None


def extract_urls_from_text(text: str) -> list:
    if not text:
        return []
    found = re.findall(r'https?://[^\s<>"\')]+', text)
    out = []
    for u in found:
        clean = u.rstrip(".,;:!?")
        if clean and clean not in out:
            out.append(clean)
    return out


# ==============================================================================
# OPENFRONT STEAM-ONLY — PRAEZISER GEWINNWAHRSCHEINLICHKEITS-ANALYZER (READ-ONLY)
# ==============================================================================
OPENFRONT_STEAM_APPID = "3560670"
OPENFRONT_CDP_PORT = 9222


def generate_openfront_analyzer_js() -> str:
    """
    100% passiver, rein lesender OpenFront Win-Probability Analyzer (fuer Steam OpenFront via CDP):
    - Klickt NICHTS an, steuert NICHTS!
    - Liest Leaderboard-Rang, Land %, Land % von Platz #1, Truppen / Max-Truppen (Fuellstand %),
      Wachstum/s, Gold & 45s-Momentum -> praezises 5-Faktoren-Modell (1% - 99%).
    """
    return r"""(function() {
  "use strict";
  if (window.__PIX_OF_ANALYZER_VER__ === 1) {
    if (window.__PIX_OF_ANALYZER_TOGGLE__) window.__PIX_OF_ANALYZER_TOGGLE__(true);
    return;
  }
  window.__PIX_OF_ANALYZER_VER__ = 1;

  let hudEl = null;
  let hudVisible = true;
  const history = [];

  let state = {
    in_match: false,
    win_prob: 0,
    confidence: "Warte auf Match",
    rank: 0,
    total_players: 0,
    my_name: "",
    my_land_pct: 0.0,
    leader_land_pct: 0.0,
    leader_name: "—",
    troops_num: 0,
    max_troops_num: 0,
    troops_text: "—",
    max_troops_text: "—",
    troop_fill_pct: 0,
    growth_per_sec: 0,
    gold_num: 0,
    gold_text: "—",
    leader_gold_num: 0,
    momentum_label: "Stabil",
    trend_delta_pct: 0.0,
    factors: { territory: 0, military: 0, economy: 0, momentum: 50, competition: 50 },
    advice: "Starte eine Runde in Steam OpenFront fuer die Live-Siegprognose.",
    prob_history: []
  };

  function queryAllDeep(selector, root) {
    const out = [];
    const seen = new Set();
    function walk(node) {
      if (!node || seen.has(node)) return;
      seen.add(node);
      try {
        if (node.querySelectorAll) {
          const found = node.querySelectorAll(selector);
          for (let i = 0; i < found.length; i++) out.push(found[i]);
        }
        const all = node.querySelectorAll ? node.querySelectorAll("*") : [];
        for (let i = 0; i < all.length; i++) {
          if (all[i].shadowRoot) walk(all[i].shadowRoot);
        }
      } catch (_e) {}
    }
    walk(root || document);
    return out;
  }

  function isVisible(el) {
    if (!el || !el.getBoundingClientRect) return false;
    const r = el.getBoundingClientRect();
    return r.width > 4 && r.height > 4 && r.bottom >= 0 && r.right >= 0;
  }

  function parseHumanNumber(txt) {
    if (!txt) return 0;
    const m = String(txt).replace(/,/g, ".").match(/(\d+(?:\.\d+)?)\s*([kKmMbB])?/);
    if (!m) return 0;
    let v = parseFloat(m[1]);
    const suf = (m[2] || "").toLowerCase();
    if (suf === "k") v *= 1e3;
    else if (suf === "m") v *= 1e6;
    else if (suf === "b") v *= 1e9;
    return Math.round(v);
  }

  function parseCssRgb(str) {
    if (!str) return null;
    const m = String(str).match(/rgba?\(\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)/i);
    if (!m) return null;
    return [parseInt(m[1], 10), parseInt(m[2], 10), parseInt(m[3], 10)];
  }

  function findGameCanvas() {
    const canvases = queryAllDeep("canvas");
    for (const cv of canvases) {
      const r = cv.getBoundingClientRect();
      if (r.width > 300 && r.height > 200) return cv;
    }
    return null;
  }

  function readBottomHud() {
    const vw = window.innerWidth || 1280;
    const vh = window.innerHeight || 720;
    const els = queryAllDeep("span, div, p, b, strong");
    let gotTroops = false;
    let gotGold = false;

    for (const el of els) {
      if (hudEl && hudEl.contains(el)) continue;
      if (el.children && el.children.length > 6) continue;
      const raw = (el.textContent || "").replace(/\s+/g, " ").trim();
      if (!raw || raw.length > 54) continue;
      const r = el.getBoundingClientRect();
      if (r.width <= 0 || r.height <= 0) continue;

      if (r.top > vh - 155 && r.left > vw * 0.16 && r.right < vw * 0.86) {
        if (!gotTroops && raw.includes("/")) {
          const sm = raw.match(/(\d+(?:[.,]\d+)?\s*[kKmMbB]?)\s*\/\s*(\d+(?:[.,]\d+)?\s*[kKmMbB]?)/);
          if (sm) {
            const curT = parseHumanNumber(sm[1]);
            const maxT = parseHumanNumber(sm[2]);
            if (maxT >= 100 && curT <= maxT * 1.15) {
              state.troops_text = sm[1].trim();
              state.max_troops_text = sm[2].trim();
              state.troops_num = curT;
              state.max_troops_num = maxT;
              state.troop_fill_pct = Math.max(0, Math.min(100, Math.round((curT / maxT) * 100)));
              gotTroops = true;
              continue;
            }
          }
        }
        const gm = raw.match(/^\+(\d+(?:[.,]\d+)?\s*[kKmM]?)\s*\/\s*s$/i);
        if (gm) {
          state.growth_per_sec = parseHumanNumber(gm[1]);
          continue;
        }
        if (!gotGold && r.left > vw * 0.46 && /^\d+(?:[.,]\d+)?\s*[kKmMbB]?$/.test(raw)) {
          const col = parseCssRgb(getComputedStyle(el).color);
          if (col && col[0] >= 175 && col[1] >= 135 && col[2] <= 130) {
            const gv = parseHumanNumber(raw);
            if (gv > 0) {
              state.gold_num = gv;
              state.gold_text = raw;
              gotGold = true;
            }
          }
        }
      }
    }
    return gotTroops;
  }

  function formatShort(n) {
    if (!n || n <= 0) return "0";
    if (n >= 1e6) return (n / 1e6).toFixed(2) + "M";
    if (n >= 1e3) return (n / 1e3).toFixed(1) + "K";
    return String(Math.round(n));
  }

  function readLeaderboard() {
    const els = queryAllDeep("tr, li, div");
    const rows = [];
    const seenTexts = new Set();

    for (const el of els) {
      if (hudEl && hudEl.contains(el)) continue;
      if (!isVisible(el)) continue;
      const r = el.getBoundingClientRect();
      if (r.left > 320 || r.top > 360 || r.height < 14 || r.height > 44 || r.width < 110 || r.width > 420) continue;
      const txt = (el.textContent || "").replace(/\s+/g, " ").trim();
      if (!txt || txt.length > 90 || seenTexts.has(txt)) continue;

      const pctMatch = txt.match(/(\d+(?:[.,]\d+)?)\s*%/);
      if (!pctMatch) continue;
      const rankMatch = txt.match(/^#?(\d{1,3})\b/);
      if (!rankMatch) continue;
      seenTexts.add(txt);

      const rankNum = parseInt(rankMatch[1], 10);
      const landPct = parseFloat(pctMatch[1].replace(",", "."));
      const afterPct = txt.slice(txt.indexOf(pctMatch[0]) + pctMatch[0].length).trim();
      const nums = afterPct.match(/\d+(?:[.,]\d+)?\s*[kKmMbB]?/g) || [];
      const col1 = nums.length >= 1 ? parseHumanNumber(nums[0]) : 0;
      const col2 = nums.length >= 2 ? parseHumanNumber(nums[1]) : 0;

      const beforePct = txt.slice(rankMatch[0].length, txt.indexOf(pctMatch[0])).trim();
      const cleanName = beforePct.replace(/^[^\w\u00C0-\u024F]+/, "").trim().slice(0, 22);

      const cs = getComputedStyle(el);
      const bg = parseCssRgb(cs.backgroundColor);
      const cls = String(el.className || "").toLowerCase();
      const isSelf = cls.includes("self") || cls.includes("own") || cls.includes("highlight") || cls.includes("bg-blue")
        || (bg && bg[2] >= 115 && (bg[2] - bg[0]) >= 20)
        || (bg && bg[1] >= 100 && bg[0] <= 90);

      rows.push({
        rank: rankNum, name: cleanName || ("Spieler #" + rankNum),
        landPct: isNaN(landPct) ? 0 : landPct, v1: col1, v2: col2, isSelf: !!isSelf
      });
    }

    if (rows.length === 0) return false;
    rows.sort((a, b) => a.rank - b.rank);

    const leader = rows[0];
    state.leader_name = leader.name;
    state.leader_land_pct = leader.landPct;
    state.leader_gold_num = Math.max(leader.v1, 1);
    state.total_players = Math.max(rows.length, rows[rows.length - 1].rank);

    let selfRow = rows.find((x) => x.isSelf);
    if (!selfRow && (state.max_troops_num > 0 || state.gold_num > 0)) {
      let bestScore = Infinity;
      for (const rw of rows) {
        let diff = 0;
        if (state.max_troops_num > 0 && rw.v2 > 0) diff += Math.abs(rw.v2 - state.max_troops_num) / Math.max(1, state.max_troops_num);
        else diff += 0.8;
        if (state.gold_num > 0 && rw.v1 > 0) diff += Math.abs(rw.v1 - state.gold_num) / Math.max(1, state.gold_num);
        if (diff < bestScore && diff < 0.25) { bestScore = diff; selfRow = rw; }
      }
    }

    if (selfRow) {
      state.rank = selfRow.rank;
      state.my_name = selfRow.name;
      state.my_land_pct = selfRow.landPct;
      if (state.gold_num === 0 && selfRow.v1 > 0) { state.gold_num = selfRow.v1; state.gold_text = formatShort(selfRow.v1); }
      if (state.max_troops_num === 0 && selfRow.v2 > 0) { state.max_troops_num = selfRow.v2; state.max_troops_text = formatShort(selfRow.v2); }
    }
    return true;
  }

  function clamp(v, lo, hi) { return Math.max(lo, Math.min(hi, v)); }

  function computePreciseWinProbability() {
    const now = Date.now();
    if (state.my_land_pct > 0 || state.troops_num > 0) {
      history.push({ t: now, pct: state.my_land_pct, troops: state.troops_num, maxTroops: state.max_troops_num, gold: state.gold_num, rank: state.rank });
      while (history.length > 0 && (now - history[0].t) > 45000) history.shift();
    }

    let fTerr = 35;
    if (state.my_land_pct > 0) {
      const lead = Math.max(state.leader_land_pct, state.my_land_pct, 0.1);
      const relToLeader = clamp(state.my_land_pct / lead, 0, 1.5);
      const absBoost = clamp((state.my_land_pct / 75.0) * 100, 0, 100);
      let rankScore = 30;
      if (state.rank === 1) rankScore = 92;
      else if (state.rank === 2) rankScore = 76;
      else if (state.rank === 3) rankScore = 64;
      else if (state.rank <= 5) rankScore = 52;
      else if (state.rank <= 10) rankScore = 36;
      else if (state.rank <= 25) rankScore = 22;
      else rankScore = clamp(18 - Math.log2(Math.max(1, state.rank)) * 2.5, 4, 20);

      fTerr = clamp((relToLeader * 52) + (rankScore * 0.36) + (absBoost * 0.25), 2, 99);
      if (state.my_land_pct >= 60) fTerr = Math.max(fTerr, 90);
      if (state.my_land_pct >= 72) fTerr = Math.max(fTerr, 96);
    }

    let fMil = 40;
    if (state.max_troops_num > 0) {
      const fill = state.troop_fill_pct;
      let fillEff = 65;
      if (fill >= 42 && fill <= 72) fillEff = 90;
      else if (fill > 72) fillEff = 84;
      else if (fill >= 28) fillEff = 58;
      else if (fill >= 15) fillEff = 30;
      else fillEff = 12;
      const capScale = clamp(Math.log10(Math.max(100, state.max_troops_num)) * 16 - 20, 15, 95);
      fMil = clamp((fillEff * 0.62) + (capScale * 0.38), 5, 98);
    }

    let fEco = 35;
    if (state.gold_num > 0) {
      const goldRatio = state.leader_gold_num > 0 ? clamp(state.gold_num / state.leader_gold_num, 0, 1.4) : 0.5;
      const goldAbs = clamp(Math.log10(Math.max(1000, state.gold_num)) * 22 - 55, 10, 95);
      fEco = clamp((goldRatio * 55) + (goldAbs * 0.45), 6, 98);
    }

    let fMom = 50;
    let deltaPct = 0.0;
    if (history.length >= 4) {
      const old = history[0];
      const cur = history[history.length - 1];
      deltaPct = cur.pct - old.pct;
      const troopDelta = old.troops > 200 ? ((cur.troops - old.troops) / old.troops) : 0;
      fMom = clamp(50 + (deltaPct * 18) + (troopDelta * 32), 4, 98);
      if (deltaPct > 0.35 || troopDelta > 0.18) state.momentum_label = "Stark steigend ▲";
      else if (deltaPct > 0.05 || troopDelta > 0.04) state.momentum_label = "Wachsend ↗";
      else if (deltaPct < -0.35 || troopDelta < -0.22) state.momentum_label = "Kritisch fallend ▼";
      else if (deltaPct < -0.05 || troopDelta < -0.06) state.momentum_label = "Ruecklaeufig ↘";
      else state.momentum_label = "Stabil ▬";
    } else {
      state.momentum_label = "Sammle Daten...";
    }
    state.trend_delta_pct = Math.round(deltaPct * 100) / 100;

    let fComp = 45;
    if (state.total_players > 0) {
      const baseChance = 100 / Math.max(2, state.total_players);
      const rankRatio = state.rank > 0 ? clamp(1.0 - ((state.rank - 1) / Math.max(1, state.total_players)), 0, 1) : 0.3;
      fComp = clamp((baseChance * 1.4) + (rankRatio * 68), 5, 98);
    }

    let rawProb = (fTerr * 0.32) + (fMil * 0.26) + (fEco * 0.16) + (fMom * 0.16) + (fComp * 0.10);
    if (state.rank > 30 && state.my_land_pct < 1.0) rawProb = Math.min(rawProb, 24);
    if (state.troop_fill_pct > 0 && state.troop_fill_pct < 12) rawProb *= 0.65;
    if (state.rank === 1 && state.my_land_pct >= 55) rawProb = Math.max(rawProb, 84);
    if (state.rank === 1 && state.my_land_pct >= 70) rawProb = Math.max(rawProb, 94);

    const finalProb = Math.round(clamp(rawProb, 1, 99));
    state.win_prob = finalProb;
    state.factors = {
      territory: Math.round(fTerr), military: Math.round(fMil),
      economy: Math.round(fEco), momentum: Math.round(fMom), competition: Math.round(fComp)
    };

    if (state.troop_fill_pct > 0 && state.troop_fill_pct < 25) {
      state.advice = "⚠ Truppen kritisch niedrig (" + state.troop_fill_pct + "%) — kurz nicht angreifen & regenerieren!";
    } else if (state.momentum_label.includes("fallend")) {
      state.advice = "🛡 Gebiet schrumpft — Verteidigungsposten setzen oder Flanken-Allianz sichern.";
    } else if (state.rank === 1 && state.my_land_pct >= 35) {
      state.advice = "👑 Du fuehrst deutlich! Halte 45–60% Truppen-Sweetspot und sichere deine Kuesten.";
    } else if (state.gold_num >= 150000 && state.max_troops_num < 80000) {
      state.advice = "🏗 Genug Gold fuer Staedte/Haefen — Ausbau steigert dein Max-Truppenlimit!";
    } else if (state.troop_fill_pct >= 78) {
      state.advice = "⚔ Truppen fast voll (" + state.troop_fill_pct + "%) — idealer Moment fuer Expansion!";
    } else {
      state.advice = "📊 Live-Analyse aktiv — optimale Truppen-Regeneration liegt bei 42%–65%.";
    }

    state.confidence = (state.rank > 0 && state.max_troops_num > 0) ? "Hoch (Leaderboard + HUD)" : (state.max_troops_num > 0 ? "Mittel (HUD)" : "Basis");

    if (state.prob_history.length === 0 || (now - state.prob_history[state.prob_history.length - 1].t) >= 2000) {
      state.prob_history.push({ t: now, p: finalProb });
      if (state.prob_history.length > 45) state.prob_history.shift();
    }
  }

  function buildHud() {
    if (hudEl) return;
    hudEl = document.createElement("div");
    hudEl.id = "pix-of-win-analyzer-hud";
    hudEl.style.cssText = [
      "position:fixed", "top:14px", "right:14px", "z-index:2147483647",
      "width:268px", "background:rgba(13,7,26,0.92)", "color:#f7f2ff",
      "border:2px solid #22d3ee", "border-radius:12px", "padding:10px 12px",
      "font-family:'Segoe UI',system-ui,sans-serif", "font-size:12px",
      "box-shadow:0 10px 28px rgba(0,0,0,0.65)", "user-select:none"
    ].join(";");

    hudEl.innerHTML = `
      <div id="pix-owa-drag" style="display:flex;justify-content:space-between;align-items:center;cursor:move;margin-bottom:6px;">
        <strong style="color:#22d3ee;font-size:12px;">📊 OPENFRONT SIEG-ANALYSE</strong>
        <span style="font-size:10px;color:#8f7cb5;">[F9]</span>
      </div>
      <div style="display:flex;align-items:baseline;justify-content:space-between;margin-bottom:4px;">
        <span style="font-size:11px;color:#b8a5e0;">Gewinnwahrscheinlichkeit:</span>
        <b id="pix-owa-prob" style="font-size:22px;color:#38e58d;">—%</b>
      </div>
      <div style="width:100%;height:7px;background:#1b1033;border-radius:4px;overflow:hidden;margin-bottom:7px;">
        <div id="pix-owa-bar" style="width:0%;height:100%;background:#38e58d;transition:width 0.35s;"></div>
      </div>
      <div id="pix-owa-grid" style="background:#110820;border-radius:7px;padding:6px 8px;font-size:11px;line-height:1.48;color:#d6c8f5;"></div>
      <div id="pix-owa-tip" style="margin-top:6px;font-size:10px;color:#ffbe3b;line-height:1.3;"></div>
    `;
    document.body.appendChild(hudEl);

    const drag = hudEl.querySelector("#pix-owa-drag");
    let ox = 0, oy = 0, down = false;
    drag.addEventListener("mousedown", (e) => {
      down = true;
      const r = hudEl.getBoundingClientRect();
      ox = e.clientX - r.left;
      oy = e.clientY - r.top;
    });
    window.addEventListener("mousemove", (e) => {
      if (!down) return;
      hudEl.style.left = Math.max(4, e.clientX - ox) + "px";
      hudEl.style.top = Math.max(4, e.clientY - oy) + "px";
      hudEl.style.right = "auto";
    });
    window.addEventListener("mouseup", () => { down = false; });

    window.__PIX_OF_ANALYZER_TOGGLE__ = (show) => {
      hudVisible = (show !== undefined) ? !!show : !hudVisible;
      if (hudEl) hudEl.style.display = hudVisible ? "block" : "none";
    };
  }

  function updateHud() {
    if (!hudEl) return;
    const p = state.win_prob;
    const col = !state.in_match ? "#8f7cb5" : (p >= 65 ? "#38e58d" : (p >= 35 ? "#ffbe3b" : "#ff5c77"));
    const pEl = hudEl.querySelector("#pix-owa-prob");
    const bEl = hudEl.querySelector("#pix-owa-bar");
    if (pEl) { pEl.textContent = state.in_match ? (p + "%") : "Lobby"; pEl.style.color = col; }
    if (bEl) { bEl.style.width = (state.in_match ? p : 0) + "%"; bEl.style.background = col; }
    const gEl = hudEl.querySelector("#pix-owa-grid");
    if (gEl) {
      if (!state.in_match) {
        gEl.innerHTML = "Status: <b>In der Lobby</b><br>Starte eine Runde fuer Live-Berechnung.";
      } else {
        const rk = state.rank > 0 ? ("#" + state.rank + " / " + state.total_players) : "—";
        const ld = state.my_land_pct > 0 ? (state.my_land_pct.toFixed(2) + "% (Top: " + state.leader_land_pct.toFixed(2) + "%)") : "—";
        const trp = state.max_troops_num > 0 ? (state.troops_text + "/" + state.max_troops_text + " (" + state.troop_fill_pct + "%)") : "—";
        gEl.innerHTML =
          "Rang: <b style='color:#22d3ee'>" + rk + "</b> • Land: <b>" + ld + "</b><br>" +
          "Truppen: <b>" + trp + "</b> • Gold: <b style='color:#ffbe3b'>" + state.gold_text + "</b><br>" +
          "Trend: <b>" + state.momentum_label + "</b>";
      }
    }
    const tEl = hudEl.querySelector("#pix-owa-tip");
    if (tEl) tEl.textContent = state.advice;
  }

  window.addEventListener("keydown", (e) => {
    if (e.key === "F9" && window.__PIX_OF_ANALYZER_TOGGLE__) window.__PIX_OF_ANALYZER_TOGGLE__();
  });

  function tick() {
    if (!document.body) return;
    if (!hudEl) buildHud();
    const cv = findGameCanvas();
    const hasHud = readBottomHud();
    const hasLb = readLeaderboard();
    state.in_match = !!(cv && (hasHud || hasLb));
    if (state.in_match) {
      computePreciseWinProbability();
    } else {
      history.length = 0;
      state.prob_history = [];
      state.win_prob = 0;
      state.rank = 0;
      state.confidence = "Lobby";
      state.advice = "Starte ein Match in Steam OpenFront fuer Live-Siegprognose.";
    }
    updateHud();
  }

  window.__PIX_OF_ANALYZER_READ__ = function() { return JSON.stringify(state); };
  setInterval(tick, 700);
  setTimeout(tick, 400);
})();
"""


def find_steam_root_dirs():
    roots = []
    if sys.platform != "win32":
        return roots
    if winreg is not None:
        for hive, sub in (
            (winreg.HKEY_CURRENT_USER, r"Software\Valve\Steam"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\WOW6432Node\Valve\Steam"),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Valve\Steam"),
        ):
            try:
                with winreg.OpenKey(hive, sub) as k:
                    val, _ = winreg.QueryValueEx(k, "SteamPath")
                    p = Path(str(val).replace("/", "\\"))
                    if p.exists() and p not in roots:
                        roots.append(p)
            except Exception:
                pass
    for fallback in (
        Path(r"C:\Program Files (x86)\Steam"),
        Path(r"C:\Program Files\Steam"),
        Path(r"D:\SteamLibrary"),
        Path(r"E:\SteamLibrary"),
    ):
        if fallback.exists() and fallback not in roots:
            roots.append(fallback)
    expanded = list(roots)
    for base in list(roots):
        vdf = base / "steamapps" / "libraryfolders.vdf"
        if not vdf.exists():
            continue
        try:
            txt = vdf.read_text(encoding="utf-8", errors="ignore")
            for m in re.finditer(r'"path"\s+"([^"]+)"', txt):
                lib_path = Path(m.group(1).replace("\\\\", "\\"))
                if lib_path.exists() and lib_path not in expanded:
                    expanded.append(lib_path)
        except Exception:
            pass
    return expanded


def find_openfront_steam_info():
    for lib in find_steam_root_dirs():
        steamapps = lib / "steamapps"
        if not steamapps.exists():
            continue
        install_dirs = []
        detected_appid = OPENFRONT_STEAM_APPID
        for acf in steamapps.glob("appmanifest_*.acf"):
            try:
                txt = acf.read_text(encoding="utf-8", errors="ignore")
                name_m = re.search(r'"name"\s+"([^"]+)"', txt)
                dir_m = re.search(r'"installdir"\s+"([^"]+)"', txt)
                aid_m = re.search(r'"appid"\s+"(\d+)"', txt)
                if (name_m and "openfront" in name_m.group(1).lower()) or (aid_m and aid_m.group(1) == OPENFRONT_STEAM_APPID):
                    if aid_m:
                        detected_appid = aid_m.group(1)
                    if dir_m:
                        install_dirs.append(steamapps / "common" / dir_m.group(1))
            except Exception:
                pass
        for cand_name in ("OpenFront", "OpenFront.io", "OpenFront Steam"):
            cand_dir = steamapps / "common" / cand_name
            if cand_dir not in install_dirs:
                install_dirs.append(cand_dir)
        for d in install_dirs:
            if not d.exists():
                continue
            for exact in ("OpenFront.exe", "openfront.exe", "OpenFrontIO.exe"):
                p = d / exact
                if p.exists():
                    return p, detected_appid
            exes = [p for p in d.glob("*.exe") if not any(bad in p.name.lower() for bad in ("unins", "crash", "helper", "update", "setup"))]
            if exes:
                exes.sort(key=lambda p: p.stat().st_size, reverse=True)
                return exes[0], detected_appid
    return None, OPENFRONT_STEAM_APPID


def detect_openfront_steam_running() -> bool:
    if sys.platform != "win32":
        return False
    try:
        flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
        res = subprocess.run(["tasklist", "/FO", "CSV", "/NH"], capture_output=True, text=True, timeout=3, creationflags=flags)
        return "openfront" in (res.stdout or "").lower()
    except Exception:
        return False


def _ws_recv_exact(sock: socket.socket, n: int) -> bytes:
    buf = bytearray()
    while len(buf) < n:
        chunk = sock.recv(n - len(buf))
        if not chunk:
            raise EOFError("WebSocket geschlossen")
        buf.extend(chunk)
    return bytes(buf)


def _ws_send_text(sock: socket.socket, text: str):
    payload = text.encode("utf-8")
    mask_key = os.urandom(4)
    header = bytearray([0x81])
    plen = len(payload)
    if plen < 126:
        header.append(0x80 | plen)
    elif plen < 65536:
        header.append(0x80 | 126)
        header.extend(struct.pack("!H", plen))
    else:
        header.append(0x80 | 127)
        header.extend(struct.pack("!Q", plen))
    header.extend(mask_key)
    masked = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
    sock.sendall(bytes(header) + masked)


def _ws_recv_frame(sock: socket.socket):
    first2 = _ws_recv_exact(sock, 2)
    b1, b2 = first2[0], first2[1]
    opcode = b1 & 0x0F
    masked = bool(b2 & 0x80)
    plen = b2 & 0x7F
    if plen == 126:
        plen = struct.unpack("!H", _ws_recv_exact(sock, 2))[0]
    elif plen == 127:
        plen = struct.unpack("!Q", _ws_recv_exact(sock, 8))[0]
    mask_key = _ws_recv_exact(sock, 4) if masked else None
    payload = _ws_recv_exact(sock, plen) if plen > 0 else b""
    if mask_key:
        payload = bytes(b ^ mask_key[i & 3] for i, b in enumerate(payload))
    return opcode, payload


def cdp_find_openfront_ws(ports=(OPENFRONT_CDP_PORT, OPENFRONT_CDP_PORT + 1, OPENFRONT_CDP_PORT + 2)):
    for port in ports:
        try:
            url = f"http://127.0.0.1:{port}/json"
            with urllib.request.urlopen(url, timeout=0.9) as resp:
                targets = json.loads(resp.read().decode("utf-8", errors="ignore"))
            if not isinstance(targets, list):
                continue
            pages = [t for t in targets if isinstance(t, dict) and t.get("type") == "page" and t.get("webSocketDebuggerUrl")]
            for t in pages:
                meta = (str(t.get("url", "")) + " " + str(t.get("title", ""))).lower()
                if "openfront" in meta and "devtools://" not in meta:
                    return t["webSocketDebuggerUrl"], port
            for t in pages:
                u = str(t.get("url", "")).lower()
                if not u.startswith("devtools://") and not u.startswith("chrome-extension://"):
                    return t["webSocketDebuggerUrl"], port
        except Exception:
            continue
    return None, 0


def cdp_eval_js(ws_url: str, expression: str, timeout: float = 3.0):
    parsed = urllib.parse.urlparse(ws_url)
    host = parsed.hostname or "127.0.0.1"
    port = parsed.port or OPENFRONT_CDP_PORT
    path = parsed.path or "/"
    if parsed.query:
        path += "?" + parsed.query
    sock = socket.create_connection((host, port), timeout=timeout)
    try:
        sock.settimeout(timeout)
        ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
        req = (
            f"GET {path} HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\n"
            f"Connection: Upgrade\r\nSec-WebSocket-Key: {ws_key}\r\nSec-WebSocket-Version: 13\r\n\r\n"
        )
        sock.sendall(req.encode("ascii"))
        hdr = bytearray()
        while b"\r\n\r\n" not in hdr:
            ch = sock.recv(1024)
            if not ch:
                raise EOFError("CDP Handshake fehlgeschlagen")
            hdr.extend(ch)
            if len(hdr) > 16384:
                raise ValueError("CDP Header zu gross")
        if b"101" not in hdr.split(b"\r\n", 1)[0]:
            raise RuntimeError("Kein WebSocket 101 Upgrade")
        msg = json.dumps({
            "id": 1, "method": "Runtime.evaluate",
            "params": {"expression": expression, "returnByValue": True, "awaitPromise": False},
        })
        _ws_send_text(sock, msg)
        deadline = time.time() + timeout
        while time.time() < deadline:
            opcode, payload = _ws_recv_frame(sock)
            if opcode == 0x8:
                break
            if opcode == 0x9:
                continue
            if opcode in (0x1, 0x0):
                try:
                    obj = json.loads(payload.decode("utf-8", errors="ignore"))
                except Exception:
                    continue
                if obj.get("id") == 1:
                    return True, obj.get("result", {}).get("result", {}).get("value")
        return False, None
    finally:
        try:
            sock.close()
        except Exception:
            pass


# ==============================================================================
# PIXWEB ONLINE-RELAY (WELTWEIT PER PIX-XXXX) & LAN — FUER MINIGAMES & SUPPORT!
# ==============================================================================
PIXNET_UDP_PORT = 47892
PIXNET_TCP_PORT = 47893
PIXNET_APP_SECRET = "PixClient#OnlineRelay2026$Stealth!"

PIXNET_ONLINE_BROKERS = [
    ("broker.emqx.io", 8883, True, "mqtt"),
    ("broker.emqx.io", 1883, False, "mqtt"),
    ("broker.emqx.io", 8084, True, "wss"),
    ("broker.hivemq.com", 8883, True, "mqtt"),
    ("broker.hivemq.com", 1883, False, "mqtt"),
    ("test.mosquitto.org", 1883, False, "mqtt"),
]

SUPPORT_TOPIC_PREFIX = "pixclient26/support/v1"
SUPPORT_TICKETS_PREFIX = f"{SUPPORT_TOPIC_PREFIX}/tickets/"
SUPPORT_TICKETS_WILDCARD = f"{SUPPORT_TICKETS_PREFIX}+"
SUPPORT_ACCOUNTS_TOPIC = f"{SUPPORT_TOPIC_PREFIX}/accounts"
SUPPORT_SETTINGS_TOPIC = f"{SUPPORT_TOPIC_PREFIX}/settings"
SUPPORT_LOCKDOWN_TOPIC = f"{SUPPORT_TOPIC_PREFIX}/lockdown"
SUPPORT_CRYPTO_KEY = "PIX_SUPPORT_VAULT_2026_MASTER"


def generate_pix_client_id() -> str:
    alphabet = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
    return "PIX-" + "".join(random.choice(alphabet) for _ in range(4))


def normalize_pix_target(raw: str) -> str:
    s = (raw or "").strip()
    if not s:
        return ""
    up = s.upper()
    if up.startswith("PIX-") and len(up) >= 6:
        return up
    if len(up) == 4 and all(c.isalnum() for c in up) and "." not in up and ":" not in up:
        return "PIX-" + up
    return s


def get_local_lan_ip() -> str:
    s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    try:
        s.connect(("192.0.2.1", 80))
        return s.getsockname()[0] or "127.0.0.1"
    except Exception:
        try:
            return socket.gethostbyname(socket.gethostname())
        except Exception:
            return "127.0.0.1"
    finally:
        try:
            s.close()
        except Exception:
            pass


def _pixnet_inbox_topic(client_id: str) -> str:
    h = hashlib.sha256(f"{PIXNET_APP_SECRET}::TOPIC::{client_id.upper()}".encode("utf-8")).hexdigest()[:22]
    return f"pixclient26/v2/{h}"


def _pixnet_derive_key(material: str) -> bytes:
    return hashlib.sha256(f"{PIXNET_APP_SECRET}::KEY::{material}".encode("utf-8")).digest()


def _pixnet_encrypt_json(obj: dict, key_material: str) -> bytes:
    plain = json.dumps(obj, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    key = _pixnet_derive_key(key_material)
    nonce = os.urandom(12)
    out = bytearray(len(plain))
    ctr = 0
    pos = 0
    while pos < len(plain):
        ks = hashlib.sha256(key + nonce + struct.pack("!I", ctr)).digest()
        take = min(len(ks), len(plain) - pos)
        for i in range(take):
            out[pos + i] = plain[pos + i] ^ ks[i]
        pos += take
        ctr += 1
    ct = bytes(out)
    tag = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]
    return base64.urlsafe_b64encode(nonce + tag + ct)


def _pixnet_decrypt_json(payload: bytes, key_material: str):
    try:
        raw = base64.urlsafe_b64decode(payload.strip())
        if len(raw) < 28:
            return None
        nonce, tag, ct = raw[:12], raw[12:28], raw[28:]
        key = _pixnet_derive_key(key_material)
        expected = hmac.new(key, nonce + ct, hashlib.sha256).digest()[:16]
        if not hmac.compare_digest(tag, expected):
            return None
        out = bytearray(len(ct))
        ctr = 0
        pos = 0
        while pos < len(ct):
            ks = hashlib.sha256(key + nonce + struct.pack("!I", ctr)).digest()
            take = min(len(ks), len(ct) - pos)
            for i in range(take):
                out[pos + i] = ct[pos + i] ^ ks[i]
            pos += take
            ctr += 1
        return json.loads(bytes(out).decode("utf-8"))
    except Exception:
        return None


def _mqtt_encode_len(n: int) -> bytes:
    out = bytearray()
    while True:
        b = n % 128
        n //= 128
        if n > 0:
            b |= 0x80
        out.append(b)
        if n == 0:
            break
    return bytes(out)


def _mqtt_str(s: str) -> bytes:
    b = s.encode("utf-8")
    return struct.pack("!H", len(b)) + b


class _MqttWssTransport:
    def __init__(self, sock: socket.socket):
        self.sock = sock
        self._buf = bytearray()

    def sendall(self, data: bytes):
        mask = os.urandom(4)
        hdr = bytearray([0x82])
        plen = len(data)
        if plen < 126:
            hdr.append(0x80 | plen)
        elif plen < 65536:
            hdr.append(0x80 | 126)
            hdr.extend(struct.pack("!H", plen))
        else:
            hdr.append(0x80 | 127)
            hdr.extend(struct.pack("!Q", plen))
        hdr.extend(mask)
        masked = bytes(b ^ mask[i & 3] for i, b in enumerate(data))
        self.sock.sendall(bytes(hdr) + masked)

    def recv(self, n: int) -> bytes:
        while not self._buf:
            op, payload = _ws_recv_frame(self.sock)
            if op == 0x8:
                return b""
            if op == 0x9:
                continue
            if payload:
                self._buf.extend(payload)
        take = min(n, len(self._buf))
        out = bytes(self._buf[:take])
        del self._buf[:take]
        return out

    def settimeout(self, t):
        self.sock.settimeout(t)

    def close(self):
        try:
            self.sock.close()
        except Exception:
            pass


class PixOnlineRelayClient:
    """MQTT 3.1.1 Online-Relay mit Multi-Topic Subscriptions & Retained Messages."""
    def __init__(self, client_id: str, on_message_cb, extra_topics=None, brokers=None):
        self.client_id = client_id.upper()
        self.inbox_topic = _pixnet_inbox_topic(self.client_id)
        self.on_message_cb = on_message_cb
        self.brokers = list(brokers) if brokers is not None else list(PIXNET_ONLINE_BROKERS)
        self.subscriptions = [self.inbox_topic]
        if extra_topics:
            for t in extra_topics:
                if t and t not in self.subscriptions:
                    self.subscriptions.append(t)

        self.lock = threading.Lock()
        self.send_lock = threading.Lock()
        self.stop_event = threading.Event()
        self.transport = None
        self.connected = False
        self.broker_label = ""
        self.last_error = ""
        self._pkt_id = 1
        self._rx_buf = bytearray()

    def start(self):
        self.stop_event.clear()
        threading.Thread(target=self._run_loop, daemon=True, name="PixWebOnlineRelay").start()

    def reconnect_online(self):
        """Startet die Online-Relay-Verbindung sauber neu (z.B. nach Klick auf 'Erneut verbinden')."""
        if not self.running:
            self.start(tcp_port=self.tcp_port, enable_udp=True, enable_online=True)
            return
        if self.relay is not None:
            try:
                self.relay._close_transport()
            except Exception:
                pass

    def stop(self):
        self.stop_event.set()
        self._close_transport()

    def _close_transport(self):
        with self.lock:
            tr = self.transport
            self.transport = None
            self.connected = False
            self.broker_label = ""
        if tr is not None:
            try:
                tr.close()
            except Exception:
                pass

    def _read_exact(self, tr, n: int) -> bytes:
        while len(self._rx_buf) < n:
            chunk = tr.recv(max(4096, n - len(self._rx_buf)))
            if not chunk:
                raise EOFError("Relay getrennt")
            self._rx_buf.extend(chunk)
        out = bytes(self._rx_buf[:n])
        del self._rx_buf[:n]
        return out

    def _read_packet(self, tr):
        first = self._read_exact(tr, 1)[0]
        mul, rem_len = 1, 0
        for _ in range(4):
            b = self._read_exact(tr, 1)[0]
            rem_len += (b & 0x7F) * mul
            if (b & 0x80) == 0:
                break
            mul *= 128
        body = self._read_exact(tr, rem_len) if rem_len > 0 else b""
        return first, body

    def _send_subscribe(self, tr, topic: str):
        self._pkt_id = (self._pkt_id % 65000) + 1
        sub_body = struct.pack("!H", self._pkt_id) + _mqtt_str(topic) + bytes([0x00])
        pkt = bytes([0x82]) + _mqtt_encode_len(len(sub_body)) + sub_body
        with self.send_lock:
            tr.sendall(pkt)

    def _connect_one(self, host: str, port: int, use_tls: bool, proto: str):
        raw_sock = socket.create_connection((host, port), timeout=5.0)
        sock = raw_sock
        if use_tls:
            ctx = ssl.create_default_context()
            sock = ctx.wrap_socket(raw_sock, server_hostname=host)
        sock.settimeout(5.0)
        if proto == "wss":
            ws_key = base64.b64encode(os.urandom(16)).decode("ascii")
            req = (
                f"GET /mqtt HTTP/1.1\r\nHost: {host}:{port}\r\nUpgrade: websocket\r\n"
                f"Connection: Upgrade\r\nSec-WebSocket-Key: {ws_key}\r\n"
                f"Sec-WebSocket-Protocol: mqtt\r\nSec-WebSocket-Version: 13\r\n\r\n"
            )
            sock.sendall(req.encode("ascii"))
            hdr = bytearray()
            while b"\r\n\r\n" not in hdr:
                ch = sock.recv(1024)
                if not ch:
                    raise EOFError("WSS Handshake fehlgeschlagen")
                hdr.extend(ch)
            if b"101" not in hdr.split(b"\r\n", 1)[0]:
                raise RuntimeError("WSS 101 abgelehnt")
            tr = _MqttWssTransport(sock)
        else:
            tr = sock

        self._rx_buf = bytearray()
        mqtt_cid = f"pix_{self.client_id.replace('-', '')}_{random.randint(1000, 9999)}"
        var_hdr = _mqtt_str("MQTT") + bytes([0x04, 0x02]) + struct.pack("!H", 45)
        payload = _mqtt_str(mqtt_cid)
        tr.sendall(bytes([0x10]) + _mqtt_encode_len(len(var_hdr) + len(payload)) + var_hdr + payload)

        ptype, pbody = self._read_packet(tr)
        if (ptype >> 4) != 2 or len(pbody) < 2 or pbody[1] != 0:
            tr.close()
            raise RuntimeError("MQTT CONNACK Fehler")

        with self.lock:
            subs = list(self.subscriptions)
        for topic in subs:
            self._send_subscribe(tr, topic)
        tr.settimeout(1.2)
        return tr

    def publish_bytes(self, topic: str, data: bytes, retain: bool = False) -> bool:
        with self.lock:
            tr = self.transport if self.connected else None
        if tr is None:
            return False
        try:
            body = _mqtt_str(topic) + data
            hdr_byte = 0x31 if retain else 0x30
            pkt = bytes([hdr_byte]) + _mqtt_encode_len(len(body)) + body
            with self.send_lock:
                tr.sendall(pkt)
            return True
        except Exception:
            self._close_transport()
            return False

    def _run_loop(self):
        while not self.stop_event.is_set():
            tr = None
            connected_host = ""
            for host, port, use_tls, proto in self.brokers:
                if self.stop_event.is_set():
                    return
                try:
                    tr = self._connect_one(host, port, use_tls, proto)
                    connected_host = f"{host}:{port}"
                    break
                except Exception as e:
                    self.last_error = str(e)
                    tr = None
            if tr is None:
                self._close_transport()
                self.stop_event.wait(3.0)
                continue

            with self.lock:
                self.transport = tr
                self.connected = True
                self.broker_label = connected_host
                self.last_error = ""

            last_ping = time.time()
            try:
                while not self.stop_event.is_set():
                    now = time.time()
                    if now - last_ping >= 24.0:
                        last_ping = now
                        with self.send_lock:
                            tr.sendall(b"\xC0\x00")
                    try:
                        ptype, pbody = self._read_packet(tr)
                    except socket.timeout:
                        continue
                    if (ptype >> 4) == 3 and len(pbody) >= 2:
                        tlen = struct.unpack("!H", pbody[:2])[0]
                        topic = pbody[2:2 + tlen].decode("utf-8", errors="ignore")
                        pos = 2 + tlen + (2 if ((ptype >> 1) & 0x03) > 0 else 0)
                        msg_bytes = pbody[pos:]
                        if self.on_message_cb:
                            try:
                                self.on_message_cb(topic, msg_bytes)
                            except Exception:
                                pass
            except Exception as e:
                self.last_error = str(e)
            finally:
                self._close_transport()
                if not self.stop_event.is_set():
                    self.stop_event.wait(2.0)


class PixWebPeerManager:
    """PixWeb Verbindungsportal — fuer die 3 Minigames (Chatroom, Pix Arena, First-Person 1v1) & Support-Sync."""
    def __init__(self, client_id: str, player_name_fn, on_event_cb=None, on_support_topic_cb=None, relay_brokers=None):
        self.client_id = (client_id or generate_pix_client_id()).upper()
        self.player_name_fn = player_name_fn
        self.on_event_cb = on_event_cb
        self.on_support_topic_cb = on_support_topic_cb
        self.relay_brokers = relay_brokers

        self.lock = threading.Lock()
        self.running = False
        self.stop_event = threading.Event()
        self.tcp_port = PIXNET_TCP_PORT
        self.udp_port = PIXNET_UDP_PORT
        self.tcp_server_sock = None
        self.udp_sock = None
        self.relay = None

        self.discovered_peers = {}
        self.transport_mode = "none"
        self.peer_sock = None
        self.peer_connected = False
        self.partner_id = ""
        self.partner_name = ""
        self.partner_ip = ""
        self.partner_tcp_port = 0
        self.session_key = ""
        self.last_partner_seen_ts = 0.0
        self.pending_request = None
        self._outgoing_wait = None
        self.auto_accept_requests = False
        self.portal_log = []

    def _emit_event(self, kind: str, payload: dict):
        if self.on_event_cb:
            try:
                self.on_event_cb(kind, payload)
            except Exception:
                pass

    def _add_log(self, text: str):
        ts = datetime.now().strftime("%H:%M:%S")
        with self.lock:
            self.portal_log.append(f"[{ts}] {text}")
            if len(self.portal_log) > 35:
                self.portal_log = self.portal_log[-35:]

    def start(self, tcp_port: int = PIXNET_TCP_PORT, enable_udp: bool = True, enable_online: bool = True) -> bool:
        if self.running:
            return True
        self.stop_event.clear()

        for cand in (tcp_port, tcp_port + 1, tcp_port + 2, tcp_port + 3):
            try:
                s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
                s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                s.bind(("0.0.0.0", cand))
                s.listen(4)
                s.settimeout(0.6)
                self.tcp_server_sock = s
                self.tcp_port = cand
                break
            except Exception:
                try:
                    s.close()
                except Exception:
                    pass

        self.udp_sock = None
        if enable_udp:
            try:
                us = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
                us.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
                us.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
                try:
                    us.bind(("0.0.0.0", self.udp_port))
                except Exception:
                    us.bind(("0.0.0.0", 0))
                us.settimeout(0.6)
                self.udp_sock = us
            except Exception:
                self.udp_sock = None

        self.relay = None
        if enable_online:
            self.relay = PixOnlineRelayClient(
                client_id=self.client_id,
                on_message_cb=self._on_relay_topic_bytes,
                extra_topics=[SUPPORT_TICKETS_WILDCARD, SUPPORT_ACCOUNTS_TOPIC, SUPPORT_SETTINGS_TOPIC, SUPPORT_LOCKDOWN_TOPIC],
                brokers=self.relay_brokers,
            )
            self.relay.start()

        self.running = True
        self._add_log(f"PixWeb gestartet (ID: {self.client_id} | Online-Relay + LAN)")
        if self.tcp_server_sock is not None:
            threading.Thread(target=self._tcp_accept_loop, daemon=True, name="PixWebAccept").start()
        if self.udp_sock is not None:
            threading.Thread(target=self._udp_discovery_loop, daemon=True, name="PixWebDiscovery").start()
        threading.Thread(target=self._keepalive_loop, daemon=True, name="PixWebKeepalive").start()
        return True

    def stop(self):
        self.running = False
        self.stop_event.set()
        self.disconnect_peer(notify=True)
        if self.relay is not None:
            try:
                self.relay.stop()
            except Exception:
                pass
            self.relay = None
        for sock_attr in ("tcp_server_sock", "udp_sock"):
            s = getattr(self, sock_attr, None)
            if s is not None:
                try:
                    s.close()
                except Exception:
                    pass
                setattr(self, sock_attr, None)

    def publish_support_retained(self, topic: str, data: bytes) -> bool:
        if self.relay is None or not self.relay.connected:
            return False
        return self.relay.publish_bytes(topic, data, retain=True)

    def _send_json_line(self, sock: socket.socket, obj: dict) -> bool:
        if sock is None:
            return False
        try:
            sock.sendall((json.dumps(obj, ensure_ascii=False) + "\n").encode("utf-8"))
            return True
        except Exception:
            return False

    def _relay_send(self, target_id: str, obj: dict, key_material: str = None) -> bool:
        if self.relay is None or not self.relay.connected:
            return False
        tid = target_id.strip().upper()
        km = key_material if key_material is not None else tid
        return self.relay.publish_bytes(_pixnet_inbox_topic(tid), _pixnet_encrypt_json(obj, km), retain=False)

    def _send_to_active_peer(self, obj: dict) -> bool:
        with self.lock:
            if not self.peer_connected:
                return False
            mode, sock, pid, skey = self.transport_mode, self.peer_sock, self.partner_id, self.session_key
        if mode == "lan" and sock is not None:
            return self._send_json_line(sock, obj)
        if mode == "online" and pid:
            env = dict(obj)
            env["from_id"] = self.client_id
            env["session_key"] = skey
            return self._relay_send(pid, env, key_material=pid)
        return False

    def send_game_packet(self, gtype: str, gdata: dict) -> bool:
        return self._send_to_active_peer({"type": "GAME_PKT", "gtype": str(gtype), "gdata": gdata if isinstance(gdata, dict) else {}})

    def send_chat_packet(self, text: str = "", links=None, image_obj=None) -> bool:
        return self._send_to_active_peer({
            "type": "CHAT_MSG",
            "sender": (self.player_name_fn() or self.client_id)[:24],
            "sender_id": self.client_id,
            "text": str(text or "")[:1200],
            "links": list(links or [])[:5],
            "image": image_obj if isinstance(image_obj, dict) else None,
            "ts": datetime.now().strftime("%H:%M:%S"),
        })

    def _on_relay_topic_bytes(self, topic: str, raw_bytes: bytes):
        if topic.startswith(SUPPORT_TOPIC_PREFIX + "/"):
            if self.on_support_topic_cb:
                try:
                    self.on_support_topic_cb(topic, raw_bytes)
                except Exception:
                    pass
            return
        if not raw_bytes:
            return
        msg = _pixnet_decrypt_json(raw_bytes, self.client_id)
        if not isinstance(msg, dict):
            return
        mtype = str(msg.get("type", ""))
        from_id = str(msg.get("from_id", msg.get("client_id", ""))).strip().upper()
        if not from_id or from_id == self.client_id:
            return

        if mtype == "PAIR_REQ":
            req_id = str(msg.get("req_id", ""))
            req_name = str(msg.get("name", "Spieler"))[:24]
            self._relay_send(from_id, {"type": "PAIR_DELIVERED", "from_id": self.client_id, "name": (self.player_name_fn() or "Spieler")[:24], "req_id": req_id})
            threading.Thread(target=self._handle_online_pair_request, args=(from_id, req_name, req_id), daemon=True).start()
            return
        if mtype == "PAIR_DELIVERED":
            with self.lock:
                ow = self._outgoing_wait
            if ow is not None and ow["target_id"] == from_id:
                ow["delivered"] = True
                ow["partner_name"] = str(msg.get("name", "Partner"))[:24]
                ow["delivered_event"].set()
                self._emit_event("pair_delivered", {"target_id": from_id, "name": ow["partner_name"]})
            return
        if mtype == "PAIR_ACCEPT":
            with self.lock:
                ow = self._outgoing_wait
            if ow is not None and ow["target_id"] == from_id:
                ow["result"] = "accept"
                ow["reply"] = msg
                ow["delivered"] = True
                ow["delivered_event"].set()
                ow["result_event"].set()
            return
        if mtype == "PAIR_REJECT":
            with self.lock:
                ow = self._outgoing_wait
            if ow is not None and ow["target_id"] == from_id:
                ow["result"] = "reject"
                ow["delivered"] = True
                ow["delivered_event"].set()
                ow["result_event"].set()
            return

        with self.lock:
            valid = (
                self.peer_connected and self.transport_mode == "online" and self.partner_id == from_id
                and (not self.session_key or msg.get("session_key") == self.session_key)
            )
            if valid:
                self.last_partner_seen_ts = time.time()
        if not valid or mtype == "PING":
            return
        self._on_peer_message(msg)

    def _handle_online_pair_request(self, req_id_cid: str, req_name: str, req_nonce: str):
        accepted = False
        if self.auto_accept_requests:
            accepted = True
        else:
            ev = threading.Event()
            req_obj = {"client_id": req_id_cid, "name": req_name, "ip": "PixWeb Online-Relay", "tcp_port": 0, "event": ev, "accepted": False}
            with self.lock:
                self.pending_request = req_obj
            self._add_log(f"Kopplungsanfrage von {req_id_cid} ({req_name}) erhalten!")
            self._emit_event("pair_request", {"client_id": req_id_cid, "name": req_name, "ip": "PixWeb Online-Relay"})
            ev.wait(timeout=35.0)
            accepted = bool(req_obj.get("accepted", False))
            with self.lock:
                if self.pending_request is req_obj:
                    self.pending_request = None
        if not accepted:
            self._relay_send(req_id_cid, {"type": "PAIR_REJECT", "from_id": self.client_id, "req_id": req_nonce})
            return

        new_skey = hashlib.sha256(os.urandom(24)).hexdigest()[:24]
        self.disconnect_peer(notify=True)
        with self.lock:
            self.transport_mode = "online"
            self.peer_sock = None
            self.peer_connected = True
            self.partner_id = req_id_cid
            self.partner_name = req_name
            self.partner_ip = "PixWeb Online"
            self.partner_tcp_port = 0
            self.session_key = new_skey
            self.last_partner_seen_ts = time.time()
        self._relay_send(req_id_cid, {
            "type": "PAIR_ACCEPT", "from_id": self.client_id, "client_id": self.client_id,
            "name": (self.player_name_fn() or "Spieler")[:24], "req_id": req_nonce, "session_key": new_skey,
        })
        self._add_log(f"Online gekoppelt mit {req_id_cid} ({req_name})!")
        self._emit_event("connected", {"partner_id": req_id_cid, "partner_name": req_name, "mode": "online"})

    def _udp_discovery_loop(self):
        last_beacon = 0.0
        while not self.stop_event.is_set() and self.udp_sock is not None:
            now = time.time()
            if now - last_beacon >= 2.0:
                last_beacon = now
                raw = json.dumps({"type": "PIX_BEACON", "client_id": self.client_id, "name": (self.player_name_fn() or "Spieler")[:24], "tcp_port": self.tcp_port}, ensure_ascii=False).encode("utf-8")
                try:
                    self.udp_sock.sendto(raw, ("255.255.255.255", self.udp_port))
                except Exception:
                    pass
            try:
                data, addr = self.udp_sock.recvfrom(2048)
                msg = json.loads(data.decode("utf-8", errors="ignore"))
                if isinstance(msg, dict) and msg.get("type") == "PIX_BEACON":
                    cid = str(msg.get("client_id", "")).strip().upper()
                    if cid and cid != self.client_id:
                        with self.lock:
                            self.discovered_peers[cid] = {"client_id": cid, "name": str(msg.get("name", "Spieler"))[:24], "ip": addr[0], "tcp_port": int(msg.get("tcp_port", PIXNET_TCP_PORT)), "last_seen": time.time()}
            except Exception:
                pass
            cutoff = time.time() - 12.0
            with self.lock:
                for k in [k for k, v in self.discovered_peers.items() if v.get("last_seen", 0) < cutoff]:
                    self.discovered_peers.pop(k, None)

    def _tcp_accept_loop(self):
        while not self.stop_event.is_set() and self.tcp_server_sock is not None:
            try:
                conn, addr = self.tcp_server_sock.accept()
            except socket.timeout:
                continue
            except Exception:
                break
            threading.Thread(target=self._handle_incoming_conn, args=(conn, addr), daemon=True).start()

    def _read_first_line(self, conn: socket.socket, timeout: float = 5.0):
        conn.settimeout(timeout)
        buf = bytearray()
        while len(buf) < 65536:
            ch = conn.recv(1024)
            if not ch:
                return None
            buf.extend(ch)
            if b"\n" in buf:
                return json.loads(buf.split(b"\n", 1)[0].decode("utf-8", errors="ignore"))
        return None

    def _handle_incoming_conn(self, conn: socket.socket, addr):
        try:
            hello = self._read_first_line(conn, timeout=5.0)
            if not isinstance(hello, dict) or hello.get("type") != "PAIR_REQ":
                conn.close()
                return
            req_id = str(hello.get("client_id", "")).strip().upper()
            req_name = str(hello.get("name", "Spieler"))[:24]
            req_port = int(hello.get("tcp_port", PIXNET_TCP_PORT))
            if not req_id or req_id == self.client_id:
                conn.close()
                return
            accepted = False
            if self.auto_accept_requests:
                accepted = True
            else:
                ev = threading.Event()
                req_obj = {"client_id": req_id, "name": req_name, "ip": f"LAN ({addr[0]})", "tcp_port": req_port, "event": ev, "accepted": False}
                with self.lock:
                    self.pending_request = req_obj
                self._emit_event("pair_request", {"client_id": req_id, "name": req_name, "ip": f"LAN ({addr[0]})"})
                ev.wait(timeout=35.0)
                accepted = bool(req_obj.get("accepted", False))
                with self.lock:
                    if self.pending_request is req_obj:
                        self.pending_request = None
            if not accepted:
                self._send_json_line(conn, {"type": "PAIR_REJECT", "client_id": self.client_id})
                conn.close()
                return
            self.disconnect_peer(notify=True)
            self._send_json_line(conn, {"type": "PAIR_ACCEPT", "client_id": self.client_id, "name": (self.player_name_fn() or "Spieler")[:24]})
            self._attach_peer_socket(conn, req_id, req_name, addr[0], req_port)
        except Exception:
            try:
                conn.close()
            except Exception:
                pass

    def respond_to_pending_request(self, accept: bool):
        with self.lock:
            req = self.pending_request
        if req is not None:
            req["accepted"] = bool(accept)
            req["event"].set()

    def connect_to_target(self, target_str: str, delivery_timeout: float = 6.5, accept_timeout: float = 35.0) -> tuple:
        if not self.running:
            return False, "PixWeb Netzwerk ist noch nicht aktiviert."
        norm = normalize_pix_target(target_str)
        if not norm:
            return False, "Bitte eine Client-ID (z.B. PIX-4K9M) oder IP:Port eingeben."
        upper = norm.upper()
        if upper == self.client_id:
            return False, "Das ist deine eigene Client-ID! Gib die ID deines Mitspielers ein."
        lan_host, lan_port = "", PIXNET_TCP_PORT
        with self.lock:
            if upper in self.discovered_peers:
                lan_host = self.discovered_peers[upper]["ip"]
                lan_port = int(self.discovered_peers[upper]["tcp_port"])
        if upper.startswith("PIX-") and not lan_host:
            return self._send_online_pair_request(upper, delivery_timeout=delivery_timeout, accept_timeout=accept_timeout)
        host, port = lan_host, lan_port
        if not host:
            if ":" in norm:
                h_part, p_part = norm.rsplit(":", 1)
                host = h_part.strip()
                try:
                    port = int(p_part.strip())
                except Exception:
                    port = PIXNET_TCP_PORT
            else:
                host = norm
        try:
            conn = socket.create_connection((host, port), timeout=5.0)
            self._send_json_line(conn, {"type": "PAIR_REQ", "client_id": self.client_id, "name": (self.player_name_fn() or "Spieler")[:24], "tcp_port": self.tcp_port})
            reply = self._read_first_line(conn, timeout=accept_timeout)
            if not isinstance(reply, dict) or reply.get("type") != "PAIR_ACCEPT":
                conn.close()
                return False, "Kopplungsanfrage abgelehnt oder Timeout."
            pid = str(reply.get("client_id", "PIX-PEER")).strip().upper()
            pname = str(reply.get("name", "Partner"))[:24]
            self.disconnect_peer(notify=True)
            self._attach_peer_socket(conn, pid, pname, host, port)
            return True, f"Verbunden (LAN) mit {pid} ({pname})!"
        except Exception as e:
            if upper.startswith("PIX-") and self.relay is not None and self.relay.connected:
                return self._send_online_pair_request(upper, delivery_timeout=delivery_timeout, accept_timeout=accept_timeout)
            return False, f"Verbindung zu {host}:{port} fehlgeschlagen ({e})"

    def _send_online_pair_request(self, target_id: str, delivery_timeout: float = 6.5, accept_timeout: float = 35.0) -> tuple:
        if self.relay is None:
            return False, "PixWeb Online-Relay ist nicht aktiv."
        wait_until = time.time() + 4.0
        while not self.relay.connected and time.time() < wait_until and not self.stop_event.is_set():
            time.sleep(0.15)
        if not self.relay.connected:
            return False, "Keine Verbindung zum PixWeb Online-Relay (Internet/Firewall pruefen)."
        req_nonce = hashlib.sha256(os.urandom(16)).hexdigest()[:12]
        ow = {"target_id": target_id, "req_id": req_nonce, "delivered": False, "partner_name": "", "result": "", "reply": None, "delivered_event": threading.Event(), "result_event": threading.Event()}
        with self.lock:
            self._outgoing_wait = ow
        self._add_log(f"Sende Online-Kopplungsanfrage an {target_id}...")
        if not self._relay_send(target_id, {"type": "PAIR_REQ", "from_id": self.client_id, "client_id": self.client_id, "name": (self.player_name_fn() or "Spieler")[:24], "req_id": req_nonce}):
            with self.lock:
                self._outgoing_wait = None
            return False, "Anfrage konnte nicht ueber das Online-Relay gesendet werden."
        try:
            if not ow["delivered_event"].wait(timeout=delivery_timeout):
                return False, f"{target_id} ist offline oder nicht erreichbar — beim Partner muss Pix Client & PixWeb AN sein!"
            if not ow["result_event"].wait(timeout=accept_timeout):
                return False, f"Anfrage bei {target_id} angekommen, aber keine Antwort nach {int(accept_timeout)}s."
            if ow["result"] != "accept":
                return False, f"{target_id} hat deine Kopplungsanfrage abgelehnt."
            reply = ow["reply"] or {}
            pid = str(reply.get("client_id", target_id)).strip().upper()
            pname = str(reply.get("name", ow["partner_name"] or "Partner"))[:24]
            skey = str(reply.get("session_key", "") or "")
            self.disconnect_peer(notify=True)
            with self.lock:
                self.transport_mode = "online"
                self.peer_sock = None
                self.peer_connected = True
                self.partner_id = pid
                self.partner_name = pname
                self.partner_ip = "PixWeb Online"
                self.partner_tcp_port = 0
                self.session_key = skey
                self.last_partner_seen_ts = time.time()
            self._add_log(f"Online gekoppelt mit {pid} ({pname})!")
            self._emit_event("connected", {"partner_id": pid, "partner_name": pname, "mode": "online"})
            return True, f"Verbunden (PixWeb Online) mit {pid} ({pname})!"
        finally:
            with self.lock:
                if self._outgoing_wait is ow:
                    self._outgoing_wait = None

    def _attach_peer_socket(self, conn: socket.socket, pid: str, pname: str, ip: str, port: int):
        with self.lock:
            self.transport_mode = "lan"
            self.peer_sock = conn
            self.peer_connected = True
            self.partner_id = pid
            self.partner_name = pname
            self.partner_ip = ip
            self.partner_tcp_port = port
            self.session_key = ""
            self.last_partner_seen_ts = time.time()
        self._add_log(f"LAN gekoppelt mit {pid} ({pname})!")
        self._emit_event("connected", {"partner_id": pid, "partner_name": pname, "mode": "lan"})
        threading.Thread(target=self._peer_recv_loop, args=(conn, pid), daemon=True).start()

    def _peer_recv_loop(self, conn: socket.socket, pid: str):
        conn.settimeout(1.5)
        buf = bytearray()
        try:
            while not self.stop_event.is_set():
                try:
                    chunk = conn.recv(8192)
                    if not chunk:
                        break
                    buf.extend(chunk)
                    while b"\n" in buf:
                        line, rest = buf.split(b"\n", 1)
                        buf = bytearray(rest)
                        if line.strip():
                            try:
                                msg = json.loads(line.decode("utf-8", errors="ignore"))
                                with self.lock:
                                    self.last_partner_seen_ts = time.time()
                                self._on_peer_message(msg)
                            except Exception:
                                pass
                except socket.timeout:
                    continue
        except Exception:
            pass
        finally:
            with self.lock:
                was_current = (self.peer_sock is conn)
            if was_current:
                self.disconnect_peer(notify=False)
                self._add_log(f"Verbindung zu {pid} getrennt.")
                self._emit_event("disconnected", {"partner_id": pid})

    def _on_peer_message(self, msg: dict):
        if not isinstance(msg, dict):
            return
        mtype = msg.get("type", "")
        if mtype == "GAME_PKT":
            gtype = str(msg.get("gtype", "") or "")
            gdata = msg.get("gdata")
            if gtype and isinstance(gdata, dict):
                self._emit_event("game_pkt", {"gtype": gtype, "gdata": gdata, "from": self.partner_id})
        elif mtype == "CHAT_MSG":
            self._emit_event("chat_msg", {
                "sender": str(msg.get("sender", self.partner_name or "Partner"))[:24],
                "sender_id": str(msg.get("sender_id", self.partner_id)),
                "text": str(msg.get("text", "")),
                "links": msg.get("links") if isinstance(msg.get("links"), list) else [],
                "image": msg.get("image") if isinstance(msg.get("image"), dict) else None,
                "ts": str(msg.get("ts", datetime.now().strftime("%H:%M:%S"))),
            })
        elif mtype == "DISCONNECT":
            pid = self.partner_id
            self.disconnect_peer(notify=False)
            self._add_log(f"Partner {pid} hat die Verbindung beendet.")
            self._emit_event("disconnected", {"partner_id": pid})

    def _keepalive_loop(self):
        while not self.stop_event.is_set():
            with self.lock:
                connected, mode, last_seen, pid = self.peer_connected, self.transport_mode, self.last_partner_seen_ts, self.partner_id
            if connected:
                if mode == "online" and last_seen > 0 and (time.time() - last_seen) > 22.0:
                    self.disconnect_peer(notify=False)
                    self._add_log(f"Verbindung zu {pid} verloren (Timeout).")
                    self._emit_event("disconnected", {"partner_id": pid})
                elif mode == "online":
                    self._send_to_active_peer({"type": "PING"})
            self.stop_event.wait(4.5)

    def disconnect_peer(self, notify: bool = True):
        if notify:
            self._send_to_active_peer({"type": "DISCONNECT"})
        with self.lock:
            sock = self.peer_sock
            self.peer_sock = None
            self.transport_mode = "none"
            self.peer_connected = False
            self.partner_id = ""
            self.partner_name = ""
            self.partner_ip = ""
            self.partner_tcp_port = 0
            self.session_key = ""
            self.last_partner_seen_ts = 0.0
        if sock is not None:
            try:
                sock.close()
            except Exception:
                pass

    def get_snapshot(self) -> dict:
        with self.lock:
            online_ok = bool(self.relay is not None and self.relay.connected)
            return {
                "running": self.running,
                "online_connected": online_ok,
                "online_broker": self.relay.broker_label if online_ok else "",
                "transport_mode": self.transport_mode,
                "client_id": self.client_id,
                "lan_ip": get_local_lan_ip(),
                "tcp_port": self.tcp_port,
                "connected": self.peer_connected,
                "partner_id": self.partner_id,
                "partner_name": self.partner_name,
                "partner_ip": self.partner_ip,
                "discovered": list(self.discovered_peers.values()),
                "log": list(self.portal_log),
            }


# ==============================================================================
# PIX SUPPORT-SYSTEM (ONLINE TICKETS, SUPPORT-NAMEN, VORLAGEN, PAUSIERUNG & REGELN)
# Haupt-Owner: Benutzername 'PixelHD' | Passwort 'PX7812' (gehasht + geschuetzt)
# ==============================================================================
def _hash_support_password(username: str, password: str, salt: str) -> str:
    return hashlib.sha256(f"PixSupport#2026::{username.lower()}::{salt}::{password}".encode("utf-8")).hexdigest()


def _default_owner_account() -> dict:
    salt = "px_owner_root_7812"
    return {
        "username": "PixelHD",
        "support_name": "PixelHD Support",
        "role": "Owner",
        "salt": salt,
        "pw_hash": _hash_support_password("PixelHD", "PX7812", salt),
        "protected": True,
        "created_at": "2026-01-01 00:00",
    }


def _default_lockdown_state() -> dict:
    return {
        "locked": False,
        "reason": "",
        "allow_support": True,
        "locked_by": "",
        "locked_at": "",
        "updated_ts": 0,
    }


def _default_support_settings() -> dict:
    return {
        "min_subject_chars": 4,
        "min_desc_chars": 20,
        "min_reply_chars": 3,
        "max_images": 2,
        "tickets_enabled": True,
        "maintenance_msg": "Der Support ist voruebergehend pausiert — bitte versuche es spaeter erneut.",
        "auto_welcome_enabled": True,
        "auto_welcome_text": "Danke fuer dein Ticket! Ein Mitglied aus dem Pix-Support-Team kuemmert sich schnellstmoeglich darum.",
        "templates": [
            {
                "id": "greet",
                "title": "Begrussung & Uebernahme",
                "status": "In Bearbeitung",
                "text": "Hallo! Ich bin {support_name} vom Pix Support-Team und schaue mir dein Anliegen jetzt direkt an.",
            },
            {
                "id": "need_info",
                "title": "Screenshot / Infos anfordern",
                "status": "Beantwortet",
                "text": "Hallo! Um dir schnell helfen zu koennen, lade bitte noch einen Screenshot oder einen Link zum Problem hier im Ticket hoch. — {support_name}",
            },
            {
                "id": "restart_fix",
                "title": "Standard-Fix (Neustart / Update)",
                "status": "Beantwortet",
                "text": "Bitte starte den Pix Client einmal komplett neu, pruefe deine PixWeb-Verbindung und schau ob die neueste Version installiert ist. Gib kurz Bescheid, ob es klappt! — {support_name}",
            },
            {
                "id": "solved_close",
                "title": "Geloest & Schliessen",
                "status": "Geschlossen",
                "text": "Dein Problem wurde geloest! Wir schliessen dieses Ticket jetzt — bei neuen Fragen kannst du jederzeit ein neues Ticket erstellen. — {support_name}",
            },
        ],
    }


class PixSupportManager:
    """
    Synchronisiert Support-Tickets (inkl. Bilder, Links & Pausierung bis Datum/Uhrzeit),
    Team-Accounts (inkl. eigenem Support-Anzeigenamen) sowie Support-Regeln (Mindestzeichen,
    Wartungsmodus, vorgefertigte Vorlagen) verschluesselt ueber PixWeb Online-Relay!
    """
    def __init__(self, data_dir: Path, pixweb_fn, on_update_cb=None):
        self.store_path = data_dir / "support_store.json"
        self.pixweb_fn = pixweb_fn
        self.on_update_cb = on_update_cb
        self.lock = threading.Lock()
        self.tickets = {}
        self.accounts = {}
        self.accounts_rev = 0
        self.settings = _default_support_settings()
        self.settings_rev = 0
        self.lockdown = _default_lockdown_state()
        self.lockdown_rev = 0
        self.logged_in_account = None
        self._load_local()
        self._ensure_owner_account()

    def _ensure_owner_account(self):
        with self.lock:
            if "pixelhd" not in self.accounts:
                self.accounts["pixelhd"] = _default_owner_account()
            else:
                self.accounts["pixelhd"]["protected"] = True
                self.accounts["pixelhd"]["role"] = "Owner"
                if not self.accounts["pixelhd"].get("support_name"):
                    self.accounts["pixelhd"]["support_name"] = "PixelHD Support"
            for acc in self.accounts.values():
                if not acc.get("support_name"):
                    acc["support_name"] = acc.get("username", "Support")

    def _load_local(self):
        if not self.store_path.exists():
            return
        try:
            data = json.loads(self.store_path.read_text(encoding="utf-8"))
            if isinstance(data.get("tickets"), dict):
                self.tickets = data["tickets"]
            if isinstance(data.get("accounts"), dict):
                self.accounts = data["accounts"]
            self.accounts_rev = int(data.get("accounts_rev", 0))
            if isinstance(data.get("settings"), dict):
                merged = _default_support_settings()
                merged.update(data["settings"])
                self.settings = merged
            self.settings_rev = int(data.get("settings_rev", 0))
            if isinstance(data.get("lockdown"), dict):
                merged_ld = _default_lockdown_state()
                merged_ld.update(data["lockdown"])
                self.lockdown = merged_ld
            self.lockdown_rev = int(data.get("lockdown_rev", 0))
        except Exception:
            pass

    def _save_local(self):
        try:
            with self.lock:
                snap = {
                    "tickets": self.tickets,
                    "accounts": self.accounts,
                    "accounts_rev": self.accounts_rev,
                    "settings": self.settings,
                    "settings_rev": self.settings_rev,
                    "lockdown": self.lockdown,
                    "lockdown_rev": self.lockdown_rev,
                }
            self.store_path.write_text(json.dumps(snap, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def _notify(self):
        if self.on_update_cb:
            try:
                self.on_update_cb()
            except Exception:
                pass

    def is_network_ready(self) -> bool:
        pw = self.pixweb_fn()
        return bool(pw is not None and pw.get_snapshot().get("online_connected", False))

    def get_lockdown(self) -> dict:
        with self.lock:
            return dict(self.lockdown)

    def get_settings(self) -> dict:
        with self.lock:
            s = dict(self.settings)
            s["templates"] = [dict(t) for t in self.settings.get("templates", [])]
            return s

    def get_active_support_name(self) -> str:
        acc = self.logged_in_account
        if not acc:
            return "Pix Support"
        return str(acc.get("support_name") or acc.get("username") or "Pix Support").strip()

    def on_mqtt_message(self, topic: str, raw_bytes: bytes):
        if topic == SUPPORT_ACCOUNTS_TOPIC:
            if not raw_bytes:
                return
            obj = _pixnet_decrypt_json(raw_bytes, SUPPORT_CRYPTO_KEY)
            if isinstance(obj, dict) and isinstance(obj.get("accounts"), dict):
                rev = int(obj.get("rev", 0))
                with self.lock:
                    if rev >= self.accounts_rev:
                        self.accounts_rev = rev
                        self.accounts = dict(obj["accounts"])
                        if self.logged_in_account:
                            lk = self.logged_in_account["username"].lower()
                            if lk in self.accounts:
                                self.logged_in_account = dict(self.accounts[lk])
                self._ensure_owner_account()
                self._save_local()
                self._notify()
            return

        if topic == SUPPORT_LOCKDOWN_TOPIC:
            if not raw_bytes:
                return
            obj = _pixnet_decrypt_json(raw_bytes, SUPPORT_CRYPTO_KEY)
            if isinstance(obj, dict) and isinstance(obj.get("lockdown"), dict):
                rev = int(obj.get("rev", 0))
                uts = int(obj["lockdown"].get("updated_ts", 0))
                with self.lock:
                    cur_uts = int(self.lockdown.get("updated_ts", 0))
                    if rev > self.lockdown_rev or uts >= cur_uts:
                        self.lockdown_rev = max(self.lockdown_rev, rev)
                        merged_ld = _default_lockdown_state()
                        merged_ld.update(obj["lockdown"])
                        self.lockdown = merged_ld
                self._save_local()
                self._notify()
            return

        if topic == SUPPORT_SETTINGS_TOPIC:
            if not raw_bytes:
                return
            obj = _pixnet_decrypt_json(raw_bytes, SUPPORT_CRYPTO_KEY)
            if isinstance(obj, dict) and isinstance(obj.get("settings"), dict):
                rev = int(obj.get("rev", 0))
                with self.lock:
                    if rev >= self.settings_rev:
                        self.settings_rev = rev
                        merged = _default_support_settings()
                        merged.update(obj["settings"])
                        self.settings = merged
                self._save_local()
                self._notify()
            return

        if topic.startswith(SUPPORT_TICKETS_PREFIX):
            tid = topic[len(SUPPORT_TICKETS_PREFIX):].strip()
            if not tid:
                return
            if not raw_bytes:
                with self.lock:
                    self.tickets.pop(tid, None)
                self._save_local()
                self._notify()
                return
            obj = _pixnet_decrypt_json(raw_bytes, SUPPORT_CRYPTO_KEY)
            if isinstance(obj, dict) and obj.get("id"):
                with self.lock:
                    existing = self.tickets.get(tid)
                    if not existing or int(obj.get("updated_ts", 0)) >= int(existing.get("updated_ts", 0)):
                        self.tickets[tid] = obj
                self._save_local()
                self._notify()

    def _publish_ticket(self, ticket: dict) -> bool:
        pw = self.pixweb_fn()
        if pw is None:
            return False
        return pw.publish_support_retained(f"{SUPPORT_TICKETS_PREFIX}{ticket['id']}", _pixnet_encrypt_json(ticket, SUPPORT_CRYPTO_KEY))

    def _publish_accounts(self) -> bool:
        pw = self.pixweb_fn()
        with self.lock:
            self.accounts_rev += 1
            blob = {"rev": self.accounts_rev, "accounts": dict(self.accounts)}
        self._save_local()
        if pw is None:
            return False
        return pw.publish_support_retained(SUPPORT_ACCOUNTS_TOPIC, _pixnet_encrypt_json(blob, SUPPORT_CRYPTO_KEY))

    def _publish_settings(self) -> bool:
        pw = self.pixweb_fn()
        with self.lock:
            self.settings_rev += 1
            blob = {"rev": self.settings_rev, "settings": dict(self.settings)}
        self._save_local()
        if pw is None:
            return False
        return pw.publish_support_retained(SUPPORT_SETTINGS_TOPIC, _pixnet_encrypt_json(blob, SUPPORT_CRYPTO_KEY))

    def _publish_lockdown(self) -> bool:
        pw = self.pixweb_fn()
        with self.lock:
            self.lockdown_rev += 1
            blob = {"rev": self.lockdown_rev, "lockdown": dict(self.lockdown)}
        self._save_local()
        if pw is None:
            return False
        return pw.publish_support_retained(SUPPORT_LOCKDOWN_TOPIC, _pixnet_encrypt_json(blob, SUPPORT_CRYPTO_KEY))

    def set_global_lockdown(self, locked: bool, reason: str = "", allow_support: bool = True, actor: str = "") -> tuple:
        """Sperrt oder entsperrt ALLE verbundenen Clients global ueber Retained MQTT mit Grund & Support-Regel."""
        if not self.is_network_ready():
            return False, "Keine Online-Verbindung zum PixWeb-Netzwerk!"
        clean_reason = (reason or "").strip()[:360]
        if locked and not clean_reason:
            clean_reason = "Wartungsarbeiten durch das Pix-Team. Bitte versuche es spaeter erneut."
        with self.lock:
            self.lockdown = {
                "locked": bool(locked),
                "reason": clean_reason if locked else "",
                "allow_support": bool(allow_support),
                "locked_by": (actor or self.get_active_support_name())[:32],
                "locked_at": datetime.now().strftime("%d.%m.%Y %H:%M"),
                "updated_ts": int(time.time() * 1000),
            }
        ok = self._publish_lockdown()
        self._notify()
        if not ok:
            return False, "Status konnte nicht ueber das Online-Netzwerk verteilt werden."
        if locked:
            sup_txt = "Support-Panel bleibt ERLAUBT" if allow_support else "Support-Panel ist GESPERRT"
            return True, f"ALLE Clients wurden gesperrt! ({sup_txt})"
        return True, "Sperre aufgehoben — alle Clients sind wieder freigegeben!"

    # --- Authentifizierung, Support-Namen & Account-Verwaltung ---
    def login(self, username: str, password: str) -> tuple:
        u = (username or "").strip().lower()
        p = (password or "").strip()
        if not u or not p:
            return False, "Bitte Benutzername und Passwort eingeben."
        self._ensure_owner_account()
        with self.lock:
            acc = self.accounts.get(u)
        if not acc:
            return False, "Benutzername nicht gefunden."
        if not hmac.compare_digest(_hash_support_password(acc["username"], p, acc["salt"]), acc["pw_hash"]):
            return False, "Falsches Passwort."
        self.logged_in_account = dict(acc)
        sname = acc.get("support_name") or acc["username"]
        return True, f"Angemeldet als {sname} ({acc['role']})!"

    def logout(self):
        self.logged_in_account = None

    def set_support_name(self, username: str, new_support_name: str) -> tuple:
        key = (username or "").strip().lower()
        sname = (new_support_name or "").strip()[:32]
        if len(sname) < 2:
            return False, "Der Support-Name muss mindestens 2 Zeichen lang sein."
        with self.lock:
            acc = self.accounts.get(key)
            if not acc:
                return False, "Account nicht gefunden."
            acc["support_name"] = sname
            if self.logged_in_account and self.logged_in_account["username"].lower() == key:
                self.logged_in_account = dict(acc)
        self._publish_accounts()
        self._notify()
        return True, f"Support-Name geaendert auf: '{sname}'!"

    def list_accounts(self) -> list:
        self._ensure_owner_account()
        with self.lock:
            vals = list(self.accounts.values())
        vals.sort(key=lambda a: (0 if a.get("protected") else 1, a["username"].lower()))
        return vals

    def create_account(self, username: str, password: str, role: str = "Supporter", support_name: str = "") -> tuple:
        uname = (username or "").strip()
        pw_txt = (password or "").strip()
        sname = (support_name or "").strip()[:32] or uname
        if len(uname) < 3 or len(uname) > 24 or " " in uname:
            return False, "Benutzername muss 3-24 Zeichen ohne Leerzeichen haben."
        if len(pw_txt) < 4:
            return False, "Passwort muss mindestens 4 Zeichen lang sein."
        if role not in ("Owner", "Admin", "Supporter"):
            role = "Supporter"
        key = uname.lower()
        with self.lock:
            if key in self.accounts:
                return False, f"Account '{uname}' existiert bereits."
            salt = hashlib.sha256(os.urandom(16)).hexdigest()[:16]
            self.accounts[key] = {
                "username": uname,
                "support_name": sname,
                "role": role,
                "salt": salt,
                "pw_hash": _hash_support_password(uname, pw_txt, salt),
                "protected": False,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            }
        self._publish_accounts()
        self._notify()
        return True, f"Account '{uname}' (Support-Name: '{sname}', {role}) erstellt!"

    def delete_account(self, username: str) -> tuple:
        key = (username or "").strip().lower()
        with self.lock:
            acc = self.accounts.get(key)
            if not acc:
                return False, "Account nicht gefunden."
            if acc.get("protected") or key == "pixelhd":
                return False, "Der Haupt-Owner Account 'PixelHD' kann nicht geloescht werden!"
            del self.accounts[key]
        self._publish_accounts()
        self._notify()
        return True, f"Account '{acc['username']}' geloescht."

    # --- Support-Regeln (Mindestzeichen, Wartungsmodus, Vorlagen) ---
    def update_settings(self, patch: dict) -> tuple:
        with self.lock:
            if "min_subject_chars" in patch:
                self.settings["min_subject_chars"] = max(0, min(80, int(patch["min_subject_chars"])))
            if "min_desc_chars" in patch:
                self.settings["min_desc_chars"] = max(0, min(500, int(patch["min_desc_chars"])))
            if "min_reply_chars" in patch:
                self.settings["min_reply_chars"] = max(0, min(200, int(patch["min_reply_chars"])))
            if "max_images" in patch:
                self.settings["max_images"] = max(1, min(3, int(patch["max_images"])))
            if "tickets_enabled" in patch:
                self.settings["tickets_enabled"] = bool(patch["tickets_enabled"])
            if "maintenance_msg" in patch:
                self.settings["maintenance_msg"] = str(patch["maintenance_msg"]).strip()[:240]
            if "auto_welcome_enabled" in patch:
                self.settings["auto_welcome_enabled"] = bool(patch["auto_welcome_enabled"])
            if "auto_welcome_text" in patch:
                self.settings["auto_welcome_text"] = str(patch["auto_welcome_text"]).strip()[:300]
        self._publish_settings()
        self._notify()
        return True, "Support-Regeln gespeichert & online synchronisiert!"

    def add_template(self, title: str, text: str, status: str = "Beantwortet") -> tuple:
        t = (title or "").strip()[:40]
        b = (text or "").strip()[:600]
        if not t or not b:
            return False, "Bitte Titel und Text fuer die Vorlage ausfuellen."
        with self.lock:
            tpls = list(self.settings.get("templates", []))
            tpls.append({
                "id": "tpl_" + hashlib.sha256(os.urandom(8)).hexdigest()[:8],
                "title": t,
                "status": status if status in ("Offen", "In Bearbeitung", "Beantwortet", "Pausiert", "Geschlossen") else "Beantwortet",
                "text": b,
            })
            self.settings["templates"] = tpls[:16]
        self._publish_settings()
        self._notify()
        return True, f"Vorlage '{t}' gespeichert!"

    def delete_template(self, tpl_id: str) -> tuple:
        with self.lock:
            tpls = [x for x in self.settings.get("templates", []) if x.get("id") != tpl_id]
            self.settings["templates"] = tpls
        self._publish_settings()
        self._notify()
        return True, "Vorlage geloescht."

    # --- Ticket-Operationen (inkl. Mindestzeichen-Pruefung & Pausierung bis Datum/Uhrzeit!) ---
    def create_ticket(self, author_name: str, author_id: str, subject: str, category: str, text: str, links=None, images=None) -> tuple:
        if not self.is_network_ready():
            return False, "Keine Online-Verbindung! Bitte verbinde dich erst mit dem PixWeb-Netzwerk."
        cfg_s = self.get_settings()
        if not cfg_s.get("tickets_enabled", True):
            return False, cfg_s.get("maintenance_msg") or "Support ist aktuell pausiert."

        subj = (subject or "").strip()[:80]
        body = (text or "").strip()[:2000]
        min_s = int(cfg_s.get("min_subject_chars", 4))
        min_d = int(cfg_s.get("min_desc_chars", 20))
        max_im = int(cfg_s.get("max_images", 2))

        if len(subj) < min_s:
            return False, f"Betreff ist zu kurz! Mindestens {min_s} Zeichen erforderlich (aktuell: {len(subj)})."
        if len(body) < min_d:
            return False, f"Beschreibung ist zu kurz! Mindestens {min_d} Zeichen erforderlich (aktuell: {len(body)})."

        now_ms = int(time.time() * 1000)
        tid = "TKT-" + "".join(random.choice("ABCDEFGHJKLMNPQRSTUVWXYZ23456789") for _ in range(5))
        clean_links = []
        for u in list(links or []) + extract_urls_from_text(body):
            u = u.strip()
            if u and u not in clean_links:
                clean_links.append(u)

        msgs = [{
            "sender": (author_name or "Spieler")[:28],
            "role": "Nutzer",
            "text": body,
            "links": clean_links[:6],
            "images": list(images or [])[:max_im],
            "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
        }]
        if cfg_s.get("auto_welcome_enabled") and cfg_s.get("auto_welcome_text"):
            msgs.append({
                "sender": "Pix Support-Bot",
                "role": "System",
                "text": cfg_s["auto_welcome_text"],
                "links": [],
                "images": [],
                "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
            })

        ticket = {
            "id": tid,
            "subject": subj,
            "category": category or "Allgemein",
            "status": "Offen",
            "priority": "Normal",
            "paused_until": "",
            "author_name": (author_name or "Spieler")[:28],
            "author_id": (author_id or "").upper(),
            "assigned_to": "",
            "internal_note": "",
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
            "updated_ts": now_ms,
            "messages": msgs,
        }
        with self.lock:
            self.tickets[tid] = ticket
        self._save_local()
        ok = self._publish_ticket(ticket)
        self._notify()
        if not ok:
            return False, "Ticket lokal gespeichert, aber Online-Uebertragung fehlgeschlagen."
        return True, tid

    def add_reply(self, ticket_id: str, sender: str, role: str, text: str, links=None, images=None, new_status: str = None, paused_until: str = None) -> tuple:
        if not self.is_network_ready():
            return False, "Keine Online-Verbindung zum Netzwerk!"
        body = (text or "").strip()[:2000]
        cfg_s = self.get_settings()
        min_r = int(cfg_s.get("min_reply_chars", 3))
        max_im = int(cfg_s.get("max_images", 2))
        if role == "Nutzer" and not images and not links and len(body) < min_r:
            return False, f"Antwort zu kurz! Mindestens {min_r} Zeichen erforderlich."
        if not body and not images and not links:
            return False, "Bitte eine Nachricht, einen Link oder ein Bild angeben."
        with self.lock:
            t = self.tickets.get(ticket_id)
            if not t:
                return False, "Ticket nicht gefunden."
            clean_links = []
            for u in list(links or []) + extract_urls_from_text(body):
                u = u.strip()
                if u and u not in clean_links:
                    clean_links.append(u)
            t["messages"].append({
                "sender": (sender or "Support")[:32],
                "role": role or "Nutzer",
                "text": body,
                "links": clean_links[:6],
                "images": list(images or [])[:max_im],
                "ts": datetime.now().strftime("%Y-%m-%d %H:%M"),
            })
            if new_status:
                t["status"] = new_status
                if new_status != "Pausiert":
                    t["paused_until"] = ""
            elif role != "Nutzer" and t["status"] == "Offen":
                t["status"] = "Beantwortet"
            if paused_until is not None:
                t["paused_until"] = str(paused_until).strip()[:40]
            if role != "Nutzer":
                t["assigned_to"] = (sender or "Support")[:32]
            t["updated_ts"] = int(time.time() * 1000)
            ticket_copy = dict(t)
        self._save_local()
        self._publish_ticket(ticket_copy)
        self._notify()
        return True, "Antwort gesendet!"

    def pause_ticket_until(self, ticket_id: str, until_str: str, support_name: str, role: str, reason: str = "") -> tuple:
        """Pausiert ein Ticket offiziell bis zu einem bestimmten Zeitpunkt & benachrichtigt den Nutzer."""
        until_clean = (until_str or "").strip()[:40]
        if not until_clean:
            return False, "Bitte einen Zeitpunkt fuer die Pausierung angeben (z.B. 21.12.2026 18:00)."
        msg_txt = f"⏸ Dein Ticket wurde von {support_name} bis {until_clean} pausiert."
        if (reason or "").strip():
            msg_txt += f"\nGrund: {reason.strip()}"
        return self.add_reply(
            ticket_id, sender=support_name, role=role, text=msg_txt,
            new_status="Pausiert", paused_until=until_clean
        )

    def update_ticket_meta(self, ticket_id: str, status: str = None, subject: str = None, priority: str = None, internal_note: str = None, assigned_to: str = None, paused_until: str = None) -> tuple:
        if not self.is_network_ready():
            return False, "Keine Online-Verbindung zum Netzwerk!"
        with self.lock:
            t = self.tickets.get(ticket_id)
            if not t:
                return False, "Ticket nicht gefunden."
            if status is not None:
                t["status"] = status
                if status != "Pausiert":
                    t["paused_until"] = ""
            if paused_until is not None:
                t["paused_until"] = paused_until.strip()[:40]
            if subject is not None and subject.strip():
                t["subject"] = subject.strip()[:80]
            if priority is not None:
                t["priority"] = priority
            if internal_note is not None:
                t["internal_note"] = internal_note.strip()[:500]
            if assigned_to is not None:
                t["assigned_to"] = assigned_to.strip()[:32]
            t["updated_ts"] = int(time.time() * 1000)
            ticket_copy = dict(t)
        self._save_local()
        self._publish_ticket(ticket_copy)
        self._notify()
        return True, "Ticket aktualisiert!"

    def delete_ticket(self, ticket_id: str) -> tuple:
        with self.lock:
            self.tickets.pop(ticket_id, None)
        self._save_local()
        pw = self.pixweb_fn()
        if pw is not None:
            pw.publish_support_retained(f"{SUPPORT_TICKETS_PREFIX}{ticket_id}", b"")
        self._notify()
        return True, f"Ticket {ticket_id} geloescht."

    def list_tickets(self, author_id_filter: str = None, status_filter: str = "Alle") -> list:
        with self.lock:
            vals = list(self.tickets.values())
        if author_id_filter:
            af = author_id_filter.upper()
            vals = [t for t in vals if str(t.get("author_id", "")).upper() == af]
        if status_filter and status_filter != "Alle":
            vals = [t for t in vals if t.get("status") == status_filter]
        vals.sort(key=lambda t: int(t.get("updated_ts", 0)), reverse=True)
        return vals


def init_windows_hidpi_and_appid():
    if sys.platform != "win32":
        return
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("PixClient.Launcher.NextGen.6")
    except Exception:
        pass
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def resource_path(rel_path: str) -> Path:
    base = getattr(sys, "_MEIPASS", None)
    if base:
        return Path(base) / rel_path
    return Path(__file__).resolve().parent / rel_path


def get_default_mc_dir() -> Path:
    if sys.platform == "win32":
        appdata = os.environ.get("APPDATA", "")
        if appdata:
            return Path(appdata) / ".minecraft"
    elif sys.platform == "darwin":
        return Path.home() / "Library" / "Application Support" / "minecraft"
    return Path.home() / ".minecraft"


def get_launcher_data_dir() -> Path:
    if sys.platform == "win32":
        local = os.environ.get("LOCALAPPDATA") or os.environ.get("APPDATA") or str(Path.home())
        base = Path(local) / "PixClientLauncher"
    else:
        base = Path.home() / ".pixclient_launcher"
    base.mkdir(parents=True, exist_ok=True)
    return base


def detect_mc_username(mc_dir: Path) -> str:
    acc_file = mc_dir / "launcher_accounts.json"
    if not acc_file.exists():
        return ""
    try:
        data = json.loads(acc_file.read_text(encoding="utf-8"))
        accounts = data.get("accounts", {})
        active_id = data.get("activeAccountLocalId", "")
        if active_id and active_id in accounts:
            prof = accounts[active_id].get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
        for acc in accounts.values():
            prof = acc.get("minecraftProfile") or {}
            if prof.get("name"):
                return str(prof["name"])
    except Exception:
        pass
    return ""


def http_get_bytes(url: str, timeout: int = 12) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": BROWSER_UA, "Accept": "*/*"})
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return resp.read()


def http_get_json(url: str, timeout: int = 12):
    return json.loads(http_get_bytes(url, timeout=timeout).decode("utf-8"))


def hex_lerp(c1: str, c2: str, t: float) -> str:
    t = max(0.0, min(1.0, t))
    r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
    r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
    return f"#{int(r1 + (r2 - r1) * t):02x}{int(g1 + (g2 - g1) * t):02x}{int(b1 + (b2 - b1) * t):02x}"


def ease_out_back(t: float) -> float:
    t = max(0.0, min(1.0, t))
    c1 = 1.70158
    c3 = c1 + 1.0
    return 1.0 + c3 * ((t - 1.0) ** 3) + c1 * ((t - 1.0) ** 2)


def ease_in_out_cubic(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return 4.0 * t * t * t if t < 0.5 else 1.0 - ((-2.0 * t + 2.0) ** 3) / 2.0


def inspect_pix_jar_bytes(jar_bytes: bytes, fallback_name: str = ""):
    """Liest fabric.mod.json direkt aus einer .jar, um exakt Version (1.8/2.0/2.1/2.2/2.3) & MC (1.21.11/26.2/26.3) zu bestimmen."""
    try:
        with zipfile.ZipFile(io.BytesIO(jar_bytes), "r") as zf:
            if "fabric.mod.json" not in zf.namelist():
                return None
            meta = json.loads(zf.read("fabric.mod.json").decode("utf-8", errors="ignore"))
            mod_id = str(meta.get("id", "")).lower()
            if mod_id not in ("pixhack", "pixclient"):
                return None
            ver = str(meta.get("version", "")).strip()
            mc_dep = str((meta.get("depends") or {}).get("minecraft", ""))
            name_str = str(meta.get("name", "")) + " " + fallback_name

            mc = ""
            for cand in ("26.3", "26.2", "1.21.11"):
                if cand in mc_dep or cand in name_str:
                    mc = cand
                    break
            if not mc:
                mc = "26.3" if mod_id == "pixclient" else "26.2"

            if ver.startswith("1.8"):
                return "v1.8-1.21.11"
            if ver.startswith("2.0"):
                return "v2.0-1.21.11" if mc == "1.21.11" else "v2.0-26.2"
            if ver.startswith("2.1"):
                return "v2.1-26.2"
            if ver.startswith("2.2"):
                return "v2.2-26.3" if (mc == "26.3" or mod_id == "pixclient") else "v2.2-26.2"
            if ver.startswith("2.3"):
                return "v2.3-26.3"
    except Exception:
        return None
    return None


# ==============================================================================
# ECHTE 3D SOFTWARE-RENDER-ENGINE FUER MINECRAFT SKINS
# ==============================================================================
def make_default_neon_skin():
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    d.rectangle((0, 0, 31, 15), fill=(26, 13, 48, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 66, 255))
    d.rectangle((9, 11, 10, 12), fill=(240, 80, 255, 255))
    d.rectangle((13, 11, 14, 12), fill=(240, 80, 255, 255))
    d.rectangle((40, 8, 47, 8), fill=(184, 77, 255, 255))
    d.rectangle((40, 15, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((40, 8, 40, 15), fill=(184, 77, 255, 255))
    d.rectangle((47, 8, 47, 15), fill=(184, 77, 255, 255))
    d.rectangle((16, 16, 39, 31), fill=(30, 14, 56, 255))
    d.rectangle((22, 22, 25, 27), fill=(184, 77, 255, 255))
    d.rectangle((23, 23, 24, 26), fill=(34, 211, 238, 255))
    d.rectangle((40, 16, 55, 31), fill=(24, 11, 46, 255))
    d.rectangle((44, 28, 47, 29), fill=(184, 77, 255, 255))
    d.rectangle((32, 48, 47, 63), fill=(24, 11, 46, 255))
    d.rectangle((36, 60, 39, 61), fill=(184, 77, 255, 255))
    d.rectangle((0, 16, 15, 31), fill=(20, 9, 38, 255))
    d.rectangle((4, 29, 7, 30), fill=(140, 55, 220, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 9, 38, 255))
    d.rectangle((20, 61, 23, 62), fill=(140, 55, 220, 255))
    return skin


def _find_perspective_coeffs(dst_quad, src_quad):
    A = []
    B = []
    for (x, y), (u, v) in zip(dst_quad, src_quad):
        A.append([x, y, 1.0, 0.0, 0.0, 0.0, -u * x, -u * y])
        B.append(u)
        A.append([0.0, 0.0, 0.0, x, y, 1.0, -v * x, -v * y])
        B.append(v)
    n = 8
    for i in range(n):
        max_row = max(range(i, n), key=lambda r: abs(A[r][i]))
        if abs(A[max_row][i]) < 1e-10:
            return None
        A[i], A[max_row] = A[max_row], A[i]
        B[i], B[max_row] = B[max_row], B[i]
        piv = A[i][i]
        for j in range(i, n):
            A[i][j] /= piv
        B[i] /= piv
        for r in range(n):
            if r != i:
                f = A[r][i]
                if f != 0.0:
                    for j in range(i, n):
                        A[r][j] -= f * A[i][j]
                    B[r] -= f * B[i]
    return tuple(B)


def _rot_x(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0], p[1] * c - p[2] * s, p[1] * s + p[2] * c)


def _rot_y(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c + p[2] * s, p[1], -p[0] * s + p[2] * c)


def _rot_z(p, rad):
    c, s = math.cos(rad), math.sin(rad)
    return (p[0] * c - p[1] * s, p[0] * s + p[1] * c, p[2])


def _v_sub(a, b):
    return (a[0] - b[0], a[1] - b[1], a[2] - b[2])


def _v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _v_dot(a, b):
    return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]


def _v_norm(a):
    l = math.sqrt(a[0] * a[0] + a[1] * a[1] + a[2] * a[2])
    return (a[0] / l, a[1] / l, a[2] / l) if l > 1e-9 else (0.0, 0.0, 1.0)


def _extract_box_uvs(skin, u: int, v: int, w: int, h: int, d: int, flip_x: bool = False):
    def crop_face(x0, y0, fw, fh, fx=False):
        im = skin.crop((x0, y0, x0 + fw, y0 + fh)).convert("RGBA")
        if fx:
            im = im.transpose(Image.Transpose.FLIP_LEFT_RIGHT)
        return im

    faces = {
        "front":  crop_face(u + d,         v + d, w, h, flip_x),
        "back":   crop_face(u + d + w + d, v + d, w, h, flip_x),
        "right":  crop_face(u,             v + d, d, h, flip_x),
        "left":   crop_face(u + d + w,     v + d, d, h, flip_x),
        "top":    crop_face(u + d,         v,     w, d, flip_x),
        "bottom": crop_face(u + d + w,     v,     w, d, flip_x),
    }
    if flip_x:
        faces["left"], faces["right"] = faces["right"], faces["left"]
    return faces


def _make_cuboid_mesh(size, offset, face_textures, inflate: float = 0.0):
    hw = size[0] * 0.5 + inflate
    hh = size[1] * 0.5 + inflate
    hd = size[2] * 0.5 + inflate
    ox, oy, oz = offset

    v000 = (ox - hw, oy - hh, oz - hd)
    v100 = (ox + hw, oy - hh, oz - hd)
    v110 = (ox + hw, oy + hh, oz - hd)
    v010 = (ox - hw, oy + hh, oz - hd)
    v001 = (ox - hw, oy - hh, oz + hd)
    v101 = (ox + hw, oy - hh, oz + hd)
    v111 = (ox + hw, oy + hh, oz + hd)
    v011 = (ox - hw, oy + hh, oz + hd)

    quads = [
        ("front",  [v011, v111, v101, v001]),
        ("back",   [v110, v010, v000, v100]),
        ("right",  [v010, v011, v001, v000]),
        ("left",   [v111, v110, v100, v101]),
        ("top",    [v010, v110, v111, v011]),
        ("bottom", [v001, v101, v100, v000]),
    ]
    out = []
    for fname, verts in quads:
        tex = face_textures.get(fname)
        if tex is None or tex.getbbox() is None:
            continue
        out.append((verts, tex, inflate > 0.0))
    return out


def make_enemy_crimson_skin():
    """Bedrohlicher 64x64 Cyber-Gegner-Skin (Obsidian & gluehendes Karmesinrot) fuer den 3D Boss-Kampf."""
    skin = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(skin)
    # Kopf dunkel-obsidian + rote gluehende Augen & Visier
    d.rectangle((0, 0, 31, 15), fill=(24, 14, 22, 255))
    d.rectangle((8, 0, 23, 7), fill=(36, 16, 28, 255))
    d.rectangle((8, 8, 15, 15), fill=(32, 18, 28, 255))
    d.rectangle((9, 11, 10, 12), fill=(255, 50, 75, 255))
    d.rectangle((13, 11, 14, 12), fill=(255, 50, 75, 255))
    d.rectangle((10, 14, 13, 14), fill=(190, 35, 55, 255))
    # Roter Helm-Rand auf Hat-Layer
    d.rectangle((40, 8, 47, 9), fill=(220, 38, 68, 255))
    d.rectangle((40, 8, 40, 15), fill=(165, 24, 48, 255))
    d.rectangle((47, 8, 47, 15), fill=(165, 24, 48, 255))
    # Ruestungs-Torso mit rotem Energie-Kern
    d.rectangle((16, 16, 39, 31), fill=(28, 16, 26, 255))
    d.rectangle((21, 21, 26, 28), fill=(160, 22, 46, 255))
    d.rectangle((22, 22, 25, 27), fill=(255, 72, 96, 255))
    # Arme mit roten Schulter- & Handgelenk-Ringen
    d.rectangle((40, 16, 55, 31), fill=(26, 14, 24, 255))
    d.rectangle((44, 20, 47, 21), fill=(210, 35, 65, 255))
    d.rectangle((44, 28, 47, 29), fill=(255, 65, 90, 255))
    d.rectangle((32, 48, 47, 63), fill=(26, 14, 24, 255))
    d.rectangle((36, 52, 39, 53), fill=(210, 35, 65, 255))
    d.rectangle((36, 60, 39, 61), fill=(255, 65, 90, 255))
    # Beine + Stiefel
    d.rectangle((0, 16, 15, 31), fill=(20, 11, 20, 255))
    d.rectangle((4, 29, 7, 31), fill=(185, 32, 58, 255))
    d.rectangle((16, 48, 31, 63), fill=(20, 11, 20, 255))
    d.rectangle((20, 61, 23, 63), fill=(185, 32, 58, 255))
    return skin


def _make_3d_sword_mesh(theme: str = "hero"):
    def solid_tex(w, h, color, hi=None):
        im = Image.new("RGBA", (w, h), color)
        if hi:
            px = im.load()
            for y in range(h):
                for x in range(w):
                    if (x + y) % 2 == 0:
                        px[x, y] = hi
        return im

    if theme == "enemy":
        blade_main = solid_tex(2, 11, (225, 42, 68, 255), (255, 118, 128, 255))
        blade_edge = solid_tex(1, 11, (168, 18, 42, 255), (255, 72, 92, 255))
        guard_tex = solid_tex(5, 2, (255, 175, 42, 255), (255, 224, 115, 255))
        handle_tex = solid_tex(2, 4, (58, 30, 34, 255), (82, 42, 48, 255))
        pommel_tex = solid_tex(2, 2, (255, 70, 95, 255), (255, 165, 175, 255))
    else:
        blade_main = solid_tex(2, 11, (182, 82, 255, 255), (232, 156, 255, 255))
        blade_edge = solid_tex(1, 11, (132, 46, 222, 255), (206, 110, 255, 255))
        guard_tex = solid_tex(5, 2, (42, 224, 140, 255), (105, 255, 185, 255))
        handle_tex = solid_tex(2, 4, (86, 54, 38, 255), (112, 72, 52, 255))
        pommel_tex = solid_tex(2, 2, (34, 211, 238, 255), (130, 245, 255, 255))

    def all_faces(f_tex, s_tex=None):
        s = s_tex or f_tex
        return {"front": f_tex, "back": f_tex, "left": s, "right": s, "top": s, "bottom": s}

    meshes = []
    meshes.extend(_make_cuboid_mesh((1.3, 1.3, 4.2), (0.0, -9.6, 0.2), all_faces(handle_tex)))
    meshes.extend(_make_cuboid_mesh((1.8, 1.8, 1.4), (0.0, -9.6, -2.2), all_faces(pommel_tex)))
    meshes.extend(_make_cuboid_mesh((1.6, 5.2, 1.5), (0.0, -9.4, 2.8), all_faces(guard_tex)))
    meshes.extend(_make_cuboid_mesh((1.0, 2.2, 11.2), (0.0, -9.0, 9.0), all_faces(blade_main, blade_edge)))
    meshes.extend(_make_cuboid_mesh((0.8, 1.4, 2.2), (0.0, -8.9, 15.2), all_faces(blade_edge)))
    return meshes


class MinecraftSkin3DRenderer:
    def __init__(self, skin_img, sword_theme: str = "hero"):
        self.skin = skin_img.convert("RGBA")
        if self.skin.width != 64 or self.skin.height not in (32, 64):
            self.skin = self.skin.resize((64, 64 if self.skin.height >= 48 else 32), Image.Resampling.NEAREST)
        self.is_modern = self.skin.height >= 64
        self.is_slim = False
        if self.is_modern:
            try:
                if self.skin.getpixel((54, 20))[3] == 0:
                    self.is_slim = True
            except Exception:
                pass
        self.arm_w = 3 if self.is_slim else 4
        self.sword_theme = sword_theme
        self._build_parts()

    def _build_parts(self):
        s = self.skin
        aw = self.arm_w

        self.head_mesh = _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 0, 0, 8, 8, 8), 0.0)
        if self.is_modern:
            self.head_mesh += _make_cuboid_mesh((8, 8, 8), (0, 4, 0), _extract_box_uvs(s, 32, 0, 8, 8, 8), 0.52)

        self.body_mesh = _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 16, 8, 12, 4), 0.0)
        if self.is_modern:
            self.body_mesh += _make_cuboid_mesh((8, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 32, 8, 12, 4), 0.32)

        self.rarm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, aw, 12, 4), 0.0)
        if self.is_modern:
            self.rarm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 32, aw, 12, 4), 0.30)

        if self.is_modern:
            self.larm_mesh = _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 32, 48, aw, 12, 4), 0.0)
            self.larm_mesh += _make_cuboid_mesh((aw, 12, 4), (0, -4, 0), _extract_box_uvs(s, 48, 48, aw, 12, 4), 0.30)
        else:
            self.larm_mesh = _make_cuboid_mesh((4, 12, 4), (0, -4, 0), _extract_box_uvs(s, 40, 16, 4, 12, 4, flip_x=True), 0.0)

        self.rleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4), 0.0)
        if self.is_modern:
            self.rleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 32, 4, 12, 4), 0.28)

        if self.is_modern:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 16, 48, 4, 12, 4), 0.0)
            self.lleg_mesh += _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 48, 4, 12, 4), 0.28)
        else:
            self.lleg_mesh = _make_cuboid_mesh((4, 12, 4), (0, -6, 0), _extract_box_uvs(s, 0, 16, 4, 12, 4, flip_x=True), 0.0)

        self.sword_mesh = _make_3d_sword_mesh(self.sword_theme)

    def render_frame(
        self,
        pose: str,
        t: float,
        width: int,
        height: int,
        cam_yaw_deg: float,
        cam_pitch_deg: float,
        red_flash: bool = False,
        fall_tilt_deg: float = 0.0,
    ):
        s = math.sin(t)
        c_val = math.cos(t)

        head_rot = (s * 4.0, math.sin(t * 0.5) * 14.0, 0.0)
        body_rot = (0.0, 0.0, 0.0)
        rarm_rot = (s * 7.0, 0.0, -4.0 - s * 2.0)
        larm_rot = (-s * 7.0, 0.0, 4.0 + s * 2.0)
        rleg_rot = (0.0, 0.0, 0.0)
        lleg_rot = (0.0, 0.0, 0.0)
        hip_offset = (0.0, 0.0, 0.0)
        show_sword = False

        if pose == "marching":
            head_rot = (3.0 + s * 3.0, c_val * 7.0, 0.0)
            body_rot = (5.0, s * 4.5, 0.0)
            rarm_rot = (-s * 48.0, 0.0, -5.0)
            larm_rot = (s * 48.0, 0.0, 5.0)
            rleg_rot = (s * 44.0, 0.0, 0.0)
            lleg_rot = (-s * 44.0, 0.0, 0.0)
            hip_offset = (0.0, abs(s) * 1.4, 0.0)
        elif pose == "lunging":
            swing = s + 0.35 * math.sin(2.0 * t)
            head_rot = (-5.0, -14.0 + s * 6.0, 0.0)
            body_rot = (10.0, -16.0 + swing * 10.0, 0.0)
            rarm_rot = (58.0 + swing * 48.0, -12.0 + swing * 18.0, -10.0)
            larm_rot = (-28.0 - s * 10.0, 12.0, 16.0)
            rleg_rot = (26.0, 0.0, -3.0)
            lleg_rot = (-26.0, 0.0, 3.0)
            hip_offset = (0.0, -0.7 + abs(s) * 0.9, 1.0)
            show_sword = True
        elif pose == "hurt":
            # Zurueckgeschleudert bei Treffer
            head_rot = (-22.0, 12.0, -8.0)
            body_rot = (-18.0, 8.0, 0.0)
            rarm_rot = (32.0, 0.0, -36.0)
            larm_rot = (26.0, 0.0, 36.0)
            rleg_rot = (-24.0, 0.0, -6.0)
            lleg_rot = (16.0, 0.0, 6.0)
            hip_offset = (0.0, 1.5, -2.5)
            show_sword = True
        elif pose == "victory":
            # Heroische Sieger-Pose: Arme & Schwert triumphierend nach oben!
            head_rot = (-8.0 + s * 4.0, math.sin(t * 0.6) * 14.0, 0.0)
            body_rot = (-4.0, 0.0, 0.0)
            rarm_rot = (142.0 + s * 14.0, -10.0, -18.0)
            larm_rot = (128.0 - s * 12.0, 10.0, 22.0)
            rleg_rot = (6.0, 0.0, -4.0)
            lleg_rot = (-6.0, 0.0, 4.0)
            hip_offset = (0.0, abs(s) * 1.8, 0.0)
            show_sword = True
        elif pose == "crouching":
            head_rot = (-8.0 + s * 2.5, math.sin(t * 0.5) * 12.0, 0.0)
            body_rot = (28.0, 0.0, 0.0)
            rarm_rot = (24.0 + s * 5.0, 0.0, -6.0)
            larm_rot = (24.0 - s * 5.0, 0.0, 6.0)
            rleg_rot = (-12.0, 0.0, 0.0)
            lleg_rot = (-12.0, 0.0, 0.0)
            hip_offset = (0.0, -2.5, -2.5)
        elif pose == "head":
            head_rot = (s * 9.0, 0.0, 0.0)

        arm_x = 4.0 + self.arm_w * 0.5
        sh_world = (0.0, 9.8, 3.2) if pose == "crouching" else (hip_offset[0], 12.0 + hip_offset[1], hip_offset[2])

        parts_to_draw = []
        if pose == "head":
            parts_to_draw.append((self.head_mesh, (0.0, -4.0, 0.0), head_rot))
        else:
            parts_to_draw.append((self.head_mesh, sh_world, head_rot))
            parts_to_draw.append((self.body_mesh, sh_world, body_rot))
            rarm_pos = (sh_world[0] - arm_x, sh_world[1] - 2.0, sh_world[2])
            larm_pos = (sh_world[0] + arm_x, sh_world[1] - 2.0, sh_world[2])
            parts_to_draw.append((self.rarm_mesh, rarm_pos, rarm_rot))
            if show_sword:
                parts_to_draw.append((self.sword_mesh, rarm_pos, rarm_rot))
            parts_to_draw.append((self.larm_mesh, larm_pos, larm_rot))
            parts_to_draw.append((self.rleg_mesh, (hip_offset[0] - 2.0, hip_offset[1], hip_offset[2]), rleg_rot))
            parts_to_draw.append((self.lleg_mesh, (hip_offset[0] + 2.0, hip_offset[1], hip_offset[2]), lleg_rot))

        yaw_r = math.radians(cam_yaw_deg)
        pitch_r = math.radians(cam_pitch_deg)
        tilt_r = math.radians(fall_tilt_deg)
        cam_dist = 30.0 if pose == "head" else 56.0
        focal = (width / 260.0) * (280.0 if pose == "head" else 315.0)
        center_y_world = 0.0 if pose == "head" else 3.2
        light_dir = _v_norm((0.35, 0.65, 0.75))

        render_list = []
        for mesh, pos, rot_deg in parts_to_draw:
            rx, ry, rz = math.radians(rot_deg[0]), math.radians(rot_deg[1]), math.radians(rot_deg[2])
            for verts, tex, is_overlay in mesh:
                cam_verts = []
                for p in verts:
                    q = _rot_z(p, rz)
                    q = _rot_x(q, rx)
                    q = _rot_y(q, ry)
                    q = (q[0] + pos[0], q[1] + pos[1] - center_y_world, q[2] + pos[2])
                    if abs(fall_tilt_deg) > 0.1:
                        # Minecraft-Todes-Kippung um die Fuesse (y = -15)
                        q = (q[0], q[1] + 14.0, q[2])
                        q = _rot_z(q, tilt_r)
                        q = (q[0], q[1] - 14.0, q[2])
                    q = _rot_y(q, yaw_r)
                    q = _rot_x(q, pitch_r)
                    cam_verts.append(q)

                e1 = _v_sub(cam_verts[1], cam_verts[0])
                e2 = _v_sub(cam_verts[3], cam_verts[0])
                normal = _v_cross(e2, e1)

                proj = []
                z_sum = 0.0
                behind = False
                for cv in cam_verts:
                    zc = cam_dist - cv[2]
                    if zc < 2.0:
                        behind = True
                        break
                    sx = width * 0.5 + (cv[0] * focal) / zc
                    sy = height * 0.52 - (cv[1] * focal) / zc
                    proj.append((sx, sy))
                    z_sum += cv[2]
                if behind:
                    continue

                s_cross = (proj[1][0] - proj[0][0]) * (proj[3][1] - proj[0][1]) - (proj[1][1] - proj[0][1]) * (proj[3][0] - proj[0][0])
                if s_cross <= 0.5:
                    continue

                ndotl = max(0.0, _v_dot(_v_norm(normal), light_dir))
                shade = 0.60 + 0.44 * ndotl
                avg_z = z_sum * 0.25 + (0.20 if is_overlay else 0.0)
                render_list.append((avg_z, proj, tex, shade))

        render_list.sort(key=lambda item: item[0])
        canvas = Image.new("RGBA", (width, height), (0, 0, 0, 0))

        for _z, proj, tex, shade in render_list:
            xs = [p[0] for p in proj]
            ys = [p[1] for p in proj]
            min_x = max(0, int(math.floor(min(xs))) - 1)
            max_x = min(width, int(math.ceil(max(xs))) + 1)
            min_y = max(0, int(math.floor(min(ys))) - 1)
            max_y = min(height, int(math.ceil(max(ys))) + 1)
            bw, bh = max_x - min_x, max_y - min_y
            if bw <= 1 or bh <= 1:
                continue

            local_dst = [(p[0] - min_x, p[1] - min_y) for p in proj]
            tw, th = tex.size
            src_quad = [(0.0, 0.0), (float(tw), 0.0), (float(tw), float(th)), (0.0, float(th))]
            coeffs = _find_perspective_coeffs(local_dst, src_quad)
            if coeffs is None:
                continue

            shaded_tex = ImageEnhance.Brightness(tex).enhance(shade) if abs(shade - 1.0) > 0.04 else tex
            warped = shaded_tex.transform((bw, bh), Image.Transform.PERSPECTIVE, coeffs, Image.Resampling.NEAREST)
            mask = Image.new("L", (bw, bh), 0)
            ImageDraw.Draw(mask).polygon(local_dst, fill=255)
            r, g, b, a = warped.split()
            final_a = ImageChops.multiply(a, mask)
            warped = Image.merge("RGBA", (r, g, b, final_a))
            canvas.alpha_composite(warped, (min_x, min_y))

        if red_flash:
            # Echter Minecraft-Schadens-Rotstich (nur auf sichtbare Pixel)
            r, g, b, a = canvas.split()
            red_layer = Image.new("RGBA", (width, height), (255, 38, 56, 130))
            rl_r, rl_g, rl_b, rl_a = red_layer.split()
            red_layer = Image.merge("RGBA", (rl_r, rl_g, rl_b, ImageChops.multiply(rl_a, a)))
            canvas = Image.alpha_composite(canvas, red_layer)

        return canvas

# ==============================================================================
# ERSTEINRICHTUNG: EXAKTER MINECRAFT-NAME (EINMALIG BEIM ALLERERSTEN START)
# ==============================================================================
class FirstRunSetupOverlay:
    """
    Erscheint einmalig beim ersten Start von Pix Client v1:
    Fragt den exakten Minecraft-Namen ab, damit 3D-Skin & Client-Daten geladen werden koennen,
    und startet danach sofort die 30-Sekunden Epic-Startanimation.
    """
    def __init__(self, app, on_confirmed):
        self.app = app
        self.root = app.root
        self.on_confirmed = on_confirmed
        self.active = False
        self.overlay_frame = None
        self.bg_canvas = None
        self.phase = 0.0
        self.stars = []
        self.err_var = tk.StringVar(value="")

    def start(self):
        if self.active:
            return
        self.active = True
        self.phase = 0.0
        self.stars = [
            {
                "x": random.uniform(20, 1180),
                "y": random.uniform(20, 690),
                "vy": random.uniform(12.0, 34.0),
                "s": random.choice([2, 3, 4]),
                "col": random.choice([ACCENT, MAGENTA, CYAN, "#ffffff"]),
            }
            for _ in range(36)
        ]

        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.bg_canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.bg_canvas.place(x=0, y=0, relwidth=1.0, relheight=1.0)

        # Zentrierte Neon-Setup-Karte
        card = tk.Frame(
            self.overlay_frame, bg="#130826",
            highlightbackground=MAGENTA, highlightthickness=2
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=540)

        top_bar = tk.Frame(card, bg="#1c0d38", height=6)
        top_bar.pack(fill="x")
        tk.Frame(top_bar, bg=CYAN, height=2).pack(fill="x", side="bottom")

        body = tk.Frame(card, bg="#130826")
        body.pack(fill="both", expand=True, padx=32, pady=24)

        if self.app.logo_card_photo:
            tk.Label(body, image=self.app.logo_card_photo, bg="#130826").pack(pady=(0, 10))

        tk.Label(
            body, text=f"WILLKOMMEN BEI PIX CLIENT {APP_VERSION}",
            bg="#130826", fg="#ffffff", font=("Segoe UI", 16, "bold")
        ).pack()
        tk.Label(
            body, text="ERSTEINRICHTUNG  •  EINMALIGE ANMELDUNG",
            bg="#130826", fg=CYAN, font=("Segoe UI", 8, "bold")
        ).pack(pady=(2, 12))

        tk.Label(
            body,
            text="Gib einmalig deinen exakten Minecraft-Namen an (Gross-/Kleinschreibung beachten),\ndamit dein echter 3D-Skin und alle Client-Daten direkt geladen werden koennen:",
            bg="#130826", fg=MUTED, font=("Segoe UI", 9), justify="center"
        ).pack(pady=(0, 14))

        # Eingabefeld mit Neon-Rahmen
        entry_wrap = tk.Frame(body, bg=ACCENT, padx=2, pady=2)
        entry_wrap.pack(fill="x", pady=(0, 6))
        self.name_var = tk.StringVar(value=self.app.player_name_var.get().strip())
        if self.name_var.get() == "Steve":
            self.name_var.set("")
        self.entry = tk.Entry(
            entry_wrap, textvariable=self.name_var,
            bg="#0b0418", fg="#ffffff", insertbackground=CYAN,
            relief="flat", font=("Segoe UI", 13, "bold"), justify="center"
        )
        self.entry.pack(fill="x", ipady=9)
        self.entry.focus_set()
        self.entry.bind("<Return>", lambda _e: self._submit())

        tk.Label(
            body, textvariable=self.err_var,
            bg="#130826", fg=RED, font=("Segoe UI", 8, "bold")
        ).pack(pady=(2, 10))

        btn = tk.Button(
            body,
            text="▶  BESTAETIGEN & 30s STARTANIMATION LADEN",
            command=self._submit,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 11, "bold"), relief="flat", cursor="hand2", pady=12
        )
        btn.pack(fill="x")

        tk.Label(
            body,
            text="Tipp: Du kannst deinen Namen & die 30s Startanimation spaeter jederzeit in den Einstellungen aendern.",
            bg="#130826", fg="#7e6aa6", font=("Segoe UI", 8)
        ).pack(pady=(12, 0))

        self._tick_bg()

    def _tick_bg(self):
        if not self.active or self.bg_canvas is None:
            return
        try:
            c = self.bg_canvas
            w = max(600, c.winfo_width())
            h = max(400, c.winfo_height())
            cx, cy = w // 2, h // 2
            self.phase = (self.phase + 0.05) % (math.pi * 200.0)
            c.delete("all")

            pulse = 0.5 + 0.5 * math.sin(self.phase)
            c.create_oval(cx - 420, cy - 260, cx + 420, cy + 260, fill=hex_lerp("#110524", "#1f0a42", pulse), outline="")
            c.create_oval(cx - 290, cy - 200, cx + 290, cy + 200, fill=hex_lerp("#1a0836", "#2f0e63", pulse), outline="")

            for st in self.stars:
                st["y"] -= st["vy"] * 0.04
                if st["y"] < -8:
                    st["y"] = float(h + 8)
                    st["x"] = random.uniform(12, w - 12)
                s = st["s"]
                c.create_rectangle(st["x"] - s, st["y"] - s, st["x"] + s, st["y"] + s, fill=st["col"], outline="")
        except Exception:
            pass
        if self.active:
            self.root.after(40, self._tick_bg)

    def _submit(self):
        name = self.name_var.get().strip()
        if len(name) < 3 or len(name) > 16 or not all(ch.isalnum() or ch == "_" for ch in name):
            self.err_var.set("Bitte gib einen gueltigen Minecraft-Namen ein (3–16 Zeichen: Buchstaben, Zahlen, _).")
            return
        self.close()
        self.on_confirmed(name)

    def close(self):
        self.active = False
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
            self.bg_canvas = None


# ==============================================================================
# 30-SEKUNDEN EPIC CINEMATIC STARTANIMATION (6 AKTE INKL. 3D BOSS-PVP-KAMPF!)
# ==============================================================================
class CinematicIntroOverlay:
    """
    30.0-Sekunden Epic Startanimation fuer Pix Client v1:
      Akt 1 (0.0s - 3.5s)  : Hyperspace Warp, 3D Synthwave-Gitter, Cyber-Hexagone & Plasma-Reaktor-Aufladung
      Akt 2 (3.5s - 7.5s)  : Supernova-Impact + Camera-Shake + echtes Neon-Logo Pop-In + Dual-Laser-Scan + PIX CLIENT v1
      Akt 3 (7.5s - 13.5s) : Live 3D-Skin Holo-Teleport & 3-Posen-Show (Laufen -> Kampf -> 360° Stehend) + Feature-Karten
      Akt 4 (13.5s - 17.5s): 6-Versionen-Matrix (v1.8 bis v2.2 26.3) + 18-Balken Neon-Equalizer + 3D-Held
      Akt 5 (17.5s - 27.5s): 3D PVP BOSS-KAMPF! Dein Skin kaempft gegen SHADOW_BOSS (Combos, Crits, Hit-Flash, K.O. & SIEG!)
      Akt 6 (27.5s - 30.0s): Hyper-Ignition "WILLKOMMEN, <Name>!" + Cyber-Shutter-Reveal direkt in den Launcher
    """
    DURATION_30S = 30.0
    DURATION_6S = 6.0

    def __init__(self, app):
        self.app = app
        self.root = app.root
        self.active = False
        self.mode = "30s"
        self.duration = self.DURATION_30S
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.stars = []
        self.orbs = []
        self.death_sparks = []
        self.confetti = []
        self.logo_frames = []
        self.skin_photo_ref = None
        self.enemy_photo_ref = None
        self.enemy_renderer = MinecraftSkin3DRenderer(make_enemy_crimson_skin(), sword_theme="enemy") if HAS_PIL else None
        self._prepare_logo_zoom_frames()

    def _prepare_logo_zoom_frames(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            base = Image.open(p).convert("RGBA")
            self.logo_frames = []
            for i in range(14):
                sc = 0.24 + (i / 13.0) * 0.76
                sz = max(32, int(236 * sc))
                im = base.resize((sz, sz), Image.Resampling.LANCZOS)
                self.logo_frames.append(ImageTk.PhotoImage(im))
        except Exception:
            self.logo_frames = []

    def start(self, mode: str = "30s"):
        if self.active:
            return
        self.mode = "6s" if mode == "6s" else "30s"
        self.duration = self.DURATION_6S if self.mode == "6s" else self.DURATION_30S
        self.active = True
        self.start_t = time.perf_counter()

        self.stars = []
        for _ in range(72):
            ang = random.uniform(0.0, math.pi * 2.0)
            self.stars.append({
                "ang": ang,
                "dist": random.uniform(0.03, 1.0),
                "speed": random.uniform(0.45, 1.45),
                "col": random.choice(["#ffffff", MAGENTA, CYAN, ACCENT, "#d8a8ff"]),
                "w": random.choice([1, 2]),
            })

        self.orbs = []
        for i in range(16):
            self.orbs.append({
                "ang": (i / 16.0) * math.pi * 2.0,
                "col": CYAN if i % 2 == 0 else MAGENTA,
                "size": random.choice([5, 7, 9]),
            })

        # Vorgenerierte K.O.-Explosion & XP-Orbs fuer Akt 5 (deterministisch reproduzierbar)
        self.death_sparks = []
        for i in range(38):
            ang = (i / 38.0) * math.pi * 2.0 + random.uniform(-0.15, 0.15)
            spd = random.uniform(80.0, 290.0)
            is_xp = (i % 4 == 0)
            self.death_sparks.append({
                "vx": math.cos(ang) * spd,
                "vy": math.sin(ang) * spd - random.uniform(25.0, 95.0),
                "size": random.choice([4, 6, 8]) if not is_xp else 5,
                "col": GREEN if is_xp else random.choice([RED, "#ff8899", MAGENTA, "#ffffff", GOLD]),
                "is_xp": is_xp,
            })

        self.confetti = []
        for _ in range(44):
            self.confetti.append({
                "x_frac": random.uniform(0.08, 0.92),
                "y0": random.uniform(-160.0, 60.0),
                "vy": random.uniform(90.0, 210.0),
                "sway": random.uniform(18.0, 52.0),
                "phase": random.uniform(0.0, math.pi * 2.0),
                "size": random.choice([4, 5, 7]),
                "col": random.choice([GOLD, GREEN, CYAN, MAGENTA, "#ffffff"]),
            })

        # Sicherer Frame-Container (vermeidet Tkinter Canvas.lift() Bug!)
        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Double-Button-1>", self._on_skip_event)
        self.root.bind("<Escape>", self._on_skip_event)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _on_skip_event(self, _e):
        min_wait = 0.8 if self.mode == "6s" else 1.5
        if self.active and (time.perf_counter() - self.start_t) >= min_wait:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.canvas is not None:
            try:
                self.canvas.destroy()
            except Exception:
                pass
            self.canvas = None
        if self.overlay_frame is not None:
            try:
                self.overlay_frame.destroy()
            except Exception:
                pass
            self.overlay_frame = None
        self.app.on_intro_finished()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.duration:
            self.finish()
            return

        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return

        if self.active and self.canvas is not None:
            self.root.after(28, self._tick)

    def _draw_synthwave_backdrop(self, c, w: int, h: int, cx: int, cy: int, t: float, warp_mul: float, battle_tint: bool = False):
        horizon_y = int(h * 0.68)
        pulse = 0.5 + 0.5 * math.sin(t * 3.4)

        if battle_tint:
            glow_out = hex_lerp("#1b061e", "#360a2e", pulse)
            glow_in = hex_lerp("#2b0926", "#4d1038", pulse)
            line_col = hex_lerp(MAGENTA, RED, 0.45)
        else:
            glow_out = hex_lerp("#120526", "#250b4f", pulse)
            glow_in = hex_lerp("#1d083d", "#3d107d", pulse)
            line_col = ACCENT

        c.create_oval(cx - 480, horizon_y - 180, cx + 480, horizon_y + 200, fill=glow_out, outline="")
        c.create_oval(cx - 300, horizon_y - 125, cx + 300, horizon_y + 135, fill=glow_in, outline="")

        c.create_line(0, horizon_y, w, horizon_y, fill=line_col, width=2)
        for i in range(-12, 13):
            bx = cx + i * int(w * 0.11)
            tx = cx + i * 24
            c.create_line(tx, horizon_y, bx, h, fill="#38134f" if battle_tint else "#321261", width=1)
        scroll = (t * (1.2 if t < 3.5 else 0.75)) % 1.0
        for row in range(1, 11):
            depth = ((row - scroll) / 10.0) ** 1.85
            gy = int(horizon_y + depth * (h - horizon_y))
            if horizon_y < gy < h:
                c.create_line(0, gy, w, gy, fill=hex_lerp("#220b42", "#9e2e70" if battle_tint else "#7932d6", depth), width=1)

        for st in self.stars:
            st["dist"] += st["speed"] * warp_mul * 0.024
            if st["dist"] > 1.28:
                st["dist"] = 0.025
                st["ang"] = random.uniform(0.0, math.pi * 2.0)
            d1 = st["dist"]
            d0 = max(0.01, d1 - (0.12 if warp_mul > 1.2 else 0.028))
            rad_max = max(w, h) * 0.66
            x0 = cx + math.cos(st["ang"]) * d0 * rad_max
            y0 = (cy - 30) + math.sin(st["ang"]) * d0 * rad_max * 0.70
            x1 = cx + math.cos(st["ang"]) * d1 * rad_max
            y1 = (cy - 30) + math.sin(st["ang"]) * d1 * rad_max * 0.70
            c.create_line(x0, y0, x1, y1, fill=st["col"], width=st["w"])

    def _draw_wire_hexagon(self, c, cx: int, cy: int, radius: float, rot_rad: float, color: str, width: int = 2):
        pts = []
        for i in range(6):
            a = rot_rad + i * (math.pi / 3.0)
            pts.extend([cx + math.cos(a) * radius, cy + math.sin(a) * radius])
        c.create_polygon(pts, fill="", outline=color, width=width)

    def _draw_hp_bar(self, c, x1: int, y1: int, bar_w: int, name: str, hp: float, max_hp: float, bar_col: str, align_right: bool = False):
        bar_h = 18
        ratio = max(0.0, min(1.0, hp / max(1.0, max_hp)))
        c.create_rectangle(x1, y1, x1 + bar_w, y1 + bar_h, fill="#120722", outline=bar_col, width=2)
        fw = int((bar_w - 4) * ratio)
        if fw > 1:
            if align_right:
                c.create_rectangle(x1 + bar_w - 2 - fw, y1 + 2, x1 + bar_w - 2, y1 + bar_h - 2, fill=bar_col, outline="")
            else:
                c.create_rectangle(x1 + 2, y1 + 2, x1 + 2 + fw, y1 + bar_h - 2, fill=bar_col, outline="")
        hp_txt = f"{int(round(hp))}/{int(max_hp)} ❤"
        if align_right:
            c.create_text(x1 + bar_w, y1 - 12, text=name, fill="#ffffff", font=("Segoe UI", 11, "bold"), anchor="e")
            c.create_text(x1, y1 - 12, text=hp_txt, fill=bar_col, font=("Segoe UI", 10, "bold"), anchor="w")
        else:
            c.create_text(x1, y1 - 12, text=name, fill="#ffffff", font=("Segoe UI", 11, "bold"), anchor="w")
            c.create_text(x1 + bar_w, y1 - 12, text=hp_txt, fill=bar_col, font=("Segoe UI", 10, "bold"), anchor="e")

    def _draw_progress_hud(self, c, w: int, h: int, cx: int, t: float, status_text: str = ""):
        target_dur = 5.20 if self.mode == "6s" else 28.0
        prog = min(1.0, t / target_dur)
        bar_w = min(660, w - 120)
        bx1 = cx - bar_w // 2
        by1 = h - 54
        bx2 = cx + bar_w // 2
        by2 = h - 42

        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fill_w = int((bar_w - 4) * prog)
        if fill_w > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fill_w, by2 - 2, fill=hex_lerp(ACCENT, GREEN, prog), outline="")
            c.create_oval(bx1 + fill_w - 4, by1 - 2, bx1 + fill_w + 8, by2 + 2, fill="#ffffff", outline=CYAN, width=1)

        # Clean: NUR die Prozentzahl ueber dem Ladebalken (kein Akt-Text, keine Sekunden!)
        pct = int(prog * 100)
        c.create_text(cx, by1 - 14, text=f"{pct}%", fill=GREEN if pct >= 95 else "#eef4ff", font=("Segoe UI", 11, "bold"))

        min_skip = 0.8 if self.mode == "6s" else 1.5
        if t >= min_skip:
            c.create_text(w - 18, h - 16, text="ESC oder Doppelklick zum Ueberspringen", fill="#735c9e", font=("Segoe UI", 8), anchor="e")
        c.create_text(18, h - 16, text=f"PIX CLIENT {APP_VERSION.upper()}  •  THE NEXT GENERATION", fill="#5f4787", font=("Segoe UI", 8, "bold"), anchor="w")

    def _render_6s_intro(self, c, w: int, h: int, cx: int, cy: int, t: float, pname: str):
        """Schnelles 6-Sekunden Cyber-Intro ab dem 2. Start (mit sauberer Prozentanzeige)."""
        if t >= 5.25:
            open_p = ease_in_out_cubic((t - 5.25) / 0.75)
            if open_p >= 0.94:
                self.finish()
                return
            shutter_h = int((h * 0.52) * (1.0 - open_p))
            c.configure(bg=hex_lerp("#070312", "#170930", open_p))
            r_glow = int(65 + open_p * max(w, h) * 0.72)
            c.create_oval(cx - r_glow, cy - r_glow // 2, cx + r_glow, cy + r_glow // 2, outline=hex_lerp(MAGENTA, CYAN, open_p), width=4)
            c.create_oval(cx - int(r_glow * 0.6), cy - int(r_glow * 0.3), cx + int(r_glow * 0.6), cy + int(r_glow * 0.3), outline="#ffffff", width=2)
            c.create_rectangle(0, 0, w, shutter_h, fill="#080314", outline="")
            c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
            c.create_rectangle(0, h - shutter_h, w, h, fill="#080314", outline="")
            c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
            c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 26, "bold"))
            return

        c.configure(bg="#060210")
        self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.8 if t < 1.4 else 0.48)

        if t < 1.4:
            p1 = t / 1.4
            core_r = int(14 + p1 * 58 + math.sin(t * 22.0) * 5)
            c.create_oval(cx - core_r * 2, cy - core_r * 2, cx + core_r * 2, cy + core_r * 2, outline=ACCENT, width=2)
            c.create_oval(cx - core_r, cy - core_r, cx + core_r, cy + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)
            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 310.0 + 20.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (3.2 + p1 * 4.0)
                ox = cx + math.cos(ang) * orbit_r
                oy = cy + math.sin(ang) * orbit_r * 0.65
                s = orb["size"]
                c.create_line(cx, cy, ox, oy, fill="#4c1b8f", width=1)
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)
            c.create_text(cx, cy + 165, text=f"STARTE PIX CLIENT {APP_VERSION.upper()}...", fill=CYAN, font=("Segoe UI", 12, "bold"))
        else:
            since_hit = t - 1.4
            if since_hit < 0.7:
                fp = since_hit / 0.7
                fr = int(40 + fp * max(w, h) * 0.72)
                c.create_oval(cx - fr, cy - fr, cx + fr, cy + fr, outline=hex_lerp("#ffffff", MAGENTA, fp), width=max(1, int(8 * (1.0 - fp))))
                fr2 = int(20 + fp * max(w, h) * 0.52)
                c.create_oval(cx - fr2, cy - fr2, cx + fr2, cy + fr2, outline=hex_lerp(CYAN, "#220a44", fp), width=max(1, int(5 * (1.0 - fp))))

            split_p = ease_in_out_cubic((t - 3.15) / 0.75) if t >= 3.15 else 0.0
            logo_cx = int(cx - split_p * 195)
            logo_cy = int(cy - 68)

            for r_rad, spd, col in ((146, 1.8, MAGENTA), (164, -1.3, CYAN)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad, start=ang_deg, extent=110, style="arc", outline=col, width=3)
                c.create_arc(logo_cx - r_rad, logo_cy - r_rad, logo_cx + r_rad, logo_cy + r_rad, start=ang_deg + 180, extent=90, style="arc", outline=ACCENT, width=2)

            if self.logo_frames:
                pop_p = min(1.0, since_hit / 0.45)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(logo_cx, logo_cy, image=self.logo_frames[idx])

            if 0.4 <= since_hit <= 1.35:
                sp = (since_hit - 0.4) / 0.95
                ly = int((logo_cy - 118) + sp * 236)
                c.create_line(logo_cx - 122, ly, logo_cx + 122, ly, fill=CYAN, width=3)
                c.create_line(logo_cx - 118, ly, logo_cx + 118, ly, fill="#ffffff", width=1)

            title_y = logo_cy + 148
            c.create_text(logo_cx + 2, title_y + 2, text=f"PIX CLIENT {APP_VERSION}", fill="#541299", font=("Segoe UI", 34, "bold"))
            c.create_text(logo_cx, title_y, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 34, "bold"))
            if since_hit >= 0.35:
                c.create_text(logo_cx, title_y + 34, text=f"THE NEXT GENERATION  •  v1.8 – v2.3", fill=CYAN, font=("Segoe UI", 11, "bold"))

            if split_p > 0.08:
                skin_cx = int(cx + 225)
                skin_cy = int(cy - 30)
                prx = int(95 * split_p)
                pry = int(22 * split_p)
                c.create_oval(skin_cx - prx, skin_cy + 110 - pry, skin_cx + prx, skin_cy + 110 + pry, outline=CYAN, width=2)
                c.create_oval(skin_cx - int(prx * 0.65), skin_cy + 110 - int(pry * 0.65), skin_cx + int(prx * 0.65), skin_cy + 110 + int(pry * 0.65), fill="#170933", outline=MAGENTA, width=2)

                if HAS_PIL and self.app.renderer_3d is not None:
                    spin_yaw = -160.0 + split_p * 135.0 + (t - 3.15) * 45.0
                    fr = self.app.renderer_3d.render_frame(
                        pose="lunging",
                        t=t * 5.2,
                        width=250,
                        height=260,
                        cam_yaw_deg=spin_yaw,
                        cam_pitch_deg=11.0,
                    )
                    self.skin_photo_ref = ImageTk.PhotoImage(fr)
                    c.create_image(skin_cx, skin_cy, image=self.skin_photo_ref)

                nw = max(100, min(230, len(pname) * 9 + 30))
                c.create_rectangle(skin_cx - nw // 2, skin_cy - 146, skin_cx + nw // 2, skin_cy - 122, fill="#15082b", outline=MAGENTA, width=1)
                c.create_text(skin_cx, skin_cy - 134, text=pname, fill="#ffffff", font=("Segoe UI", 10, "bold"))

                checks = [
                    (3.40, "✔  TRUE 3D SKIN ENGINE", GREEN),
                    (3.90, "✔  FABRIC LOADER & API", CYAN),
                    (4.40, "✔  ANTI-TIMER-KICK & PROFI PVP", MAGENTA),
                ]
                by = title_y + 68
                for threshold, label, col in checks:
                    if t >= threshold:
                        c.create_rectangle(logo_cx - 155, by - 12, logo_cx + 155, by + 12, fill="#160a2c", outline=col, width=1)
                        c.create_text(logo_cx, by, text=label, fill=col, font=("Segoe UI", 9, "bold"))
                    by += 30

        self._draw_progress_hud(c, w, h, cx, t)

    def _render_battle_act(self, c, w: int, h: int, cx: int, cy: int, t: float, s5: float, pname: str):
        """
        Akt 5 (10.0 Sekunden: t = 17.5s -> 27.5s):
        Dein echter 3D-Skin kaempft in einer Neon-Arena gegen SHADOW_BOSS und gewinnt!
        """
        victory_phase = s5 >= 7.2
        self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55 if not victory_phase else 0.8, battle_tint=(not victory_phase))

        # Camera-Shake bei Treffern!
        shake_x = 0
        shake_y = 0
        for hit_t, mag in ((1.65, 11), (2.45, 9), (3.45, 8), (4.65, 13), (5.55, 16)):
            dt_h = s5 - hit_t
            if 0.0 <= dt_h < 0.35:
                decay = 1.0 - (dt_h / 0.35)
                shake_x += int(math.sin(dt_h * 75.0) * mag * decay)
                shake_y += int(math.cos(dt_h * 62.0) * (mag * 0.6) * decay)

        arena_y = cy + 124 + shake_y
        # Leuchtender Kampf-Ring am Boden
        ring_col = GREEN if victory_phase else (GOLD if s5 >= 5.5 else MAGENTA)
        c.create_oval(cx - 340 + shake_x, arena_y - 46, cx + 340 + shake_x, arena_y + 46, fill="#110524", outline=ring_col, width=3)
        c.create_oval(cx - 250 + shake_x, arena_y - 30, cx + 250 + shake_x, arena_y + 30, outline=CYAN if victory_phase else RED, width=2)

        # HP-Verlauf (glatt interpoliert an den Treffer-Zeitpunkten)
        hero_hp = 20.0
        if s5 >= 3.45:
            hero_hp = 17.0
        if s5 >= 7.2:
            hero_hp = 20.0  # Auto-Heal / Sieg-Regeneration!

        enemy_hp = 20.0
        if s5 >= 5.55:
            enemy_hp = 0.0
        elif s5 >= 4.65:
            enemy_hp = 6.0
        elif s5 >= 2.45:
            enemy_hp = 12.0
        elif s5 >= 1.65:
            enemy_hp = 16.0

        # Oben: Kampf-HUD (2 HP-Balken + VS-Emblem)
        hud_y = 58
        bar_w = min(310, int(w * 0.28))
        self._draw_hp_bar(c, cx - bar_w - 64, hud_y, bar_w, f"★ {pname}", hero_hp, 20.0, GREEN if hero_hp > 10 else GOLD, align_right=False)
        self._draw_hp_bar(c, cx + 64, hud_y, bar_w, "SHADOW_BOSS", enemy_hp, 20.0, RED, align_right=True)

        # Mittiges VS / SIEG Badge
        badge_bg = "#133022" if victory_phase else "#2c0b24"
        badge_ol = GREEN if victory_phase else GOLD
        c.create_oval(cx - 32, hud_y - 18, cx + 32, hud_y + 32, fill=badge_bg, outline=badge_ol, width=2)
        c.create_text(cx, hud_y + 7, text="WIN!" if victory_phase else "VS", fill=GREEN if victory_phase else GOLD, font=("Segoe UI", 14, "bold"))

        # Berechne Positionen, Posen, Hit-Flash & Sprung fuer Hero & Enemy
        hero_x = float(cx - 145)
        hero_y = float(cy - 10)
        hero_pose = "lunging"
        hero_yaw = 58.0
        hero_flash = False

        enemy_x = float(cx + 145)
        enemy_y = float(cy - 10)
        enemy_pose = "lunging"
        enemy_yaw = -58.0
        enemy_flash = False
        enemy_tilt = 0.0
        enemy_visible = True

        banner_text = ""
        banner_col = CYAN
        popups = []

        if s5 < 1.4:
            # Intro-Anlauf aufeinander zu
            p = ease_in_out_cubic(s5 / 1.4)
            hero_x = (cx - 410) + p * 265
            enemy_x = (cx + 410) - p * 265
            hero_pose = "marching"
            enemy_pose = "marching"
            banner_text = "⚠  GEGNER ENTDECKT — PROFI SELF-FIGHTING AKTIVIERT!"
            banner_col = RED
        elif s5 < 3.0:
            # Hero landet erste 2 Schwert-Treffer!
            dash = math.sin(min(1.0, (s5 - 1.4) / 0.5) * math.pi) * 48.0
            hero_x = (cx - 140) + dash
            hero_pose = "lunging"
            if 1.65 <= s5 < 2.05:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 140) + ((s5 - 1.65) / 0.4) * 55
                popups.append((enemy_x, enemy_y - 110 - (s5 - 1.65) * 90, "-4.0 HIT!", CYAN))
            elif 2.45 <= s5 < 2.85:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 150) + ((s5 - 2.45) / 0.4) * 60
                popups.append((enemy_x, enemy_y - 110 - (s5 - 2.45) * 90, "-4.0 COMBO!", MAGENTA))
            else:
                enemy_x = cx + 145
                enemy_pose = "lunging"
            banner_text = "⚡  PROFI COMBO-LOCK  •  W-TAP SPRINT-RESET"
            banner_col = CYAN
        elif s5 < 4.2:
            # Gegner-Konter (kurzer Treffer auf Hero), dann sofort Konter-Vorbereitung!
            p_c = (s5 - 3.0) / 1.2
            enemy_x = (cx + 145) - math.sin(min(1.0, p_c * 1.6) * math.pi) * 55
            enemy_pose = "lunging"
            if 3.45 <= s5 < 3.80:
                hero_flash = True
                hero_pose = "hurt"
                hero_x = (cx - 145) - ((s5 - 3.45) / 0.35) * 38
                popups.append((hero_x, hero_y - 110 - (s5 - 3.45) * 80, "-3.0", RED))
            else:
                hero_x = cx - 145
                hero_pose = "lunging"
            banner_text = "🛡  COUNTER-STRAFE & CRIT-CHAIN VORBEREITET!"
            banner_col = GOLD
        elif s5 < 6.0:
            # EPIK CRIT-SPRUNG & FINISHER K.O.!
            sub = s5 - 4.2
            # Hero macht 2 hohe Crit-Spruenge Richtung Gegner
            jump1 = math.sin(min(1.0, sub / 0.85) * math.pi) * 74.0 if sub < 0.85 else 0.0
            jump2 = math.sin(min(1.0, max(0.0, sub - 0.85) / 0.85) * math.pi) * 92.0 if sub >= 0.85 else 0.0
            hero_y = (cy - 10) - max(jump1, jump2)
            hero_x = (cx - 145) + min(1.0, sub / 1.4) * 90
            hero_pose = "lunging"

            if 4.65 <= s5 < 5.15:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 145) + ((s5 - 4.65) / 0.5) * 65
                popups.append((enemy_x, enemy_y - 115 - (s5 - 4.65) * 100, "-6.0 CRIT!!", GOLD))
            elif s5 >= 5.55:
                enemy_flash = True
                enemy_pose = "hurt"
                enemy_x = (cx + 165) + ((s5 - 5.55) / 0.45) * 85
                enemy_y = (cy - 10) - math.sin(min(1.0, (s5 - 5.55) / 0.45) * math.pi) * 40
                popups.append((enemy_x, enemy_y - 125 - (s5 - 5.55) * 110, "★ -6.0 K.O.!! ★", GREEN))
            else:
                enemy_x = cx + 150
                enemy_pose = "hurt" if s5 >= 4.65 else "lunging"

            # Elektrische Crit-Slash-Boegen beim Finisher!
            if 4.60 <= s5 <= 5.95:
                sl = ((s5 * 290.0) % 130.0) - 55.0
                c.create_arc(enemy_x - 120, enemy_y - 110, enemy_x + 120, enemy_y + 110, start=sl, extent=68, style="arc", outline=GOLD, width=5)
                c.create_arc(enemy_x - 100, enemy_y - 95, enemy_x + 100, enemy_y + 95, start=sl + 18, extent=55, style="arc", outline=CYAN, width=3)
            banner_text = "💥  PROFI FALL-CRIT FINISHER!"
            banner_col = GOLD
        elif s5 < 7.2:
            # Minecraft Death-Tilt + Explosion in rote/violette Pixel & gruene XP-Orbs!
            dp = (s5 - 6.0) / 1.2
            hero_x = (cx - 55) + dp * 55  # Hero gleitet langsam in die Mitte
            hero_pose = "victory"
            hero_yaw = 58.0 - dp * 78.0
            if dp < 0.62:
                enemy_x = cx + 235
                enemy_pose = "hurt"
                enemy_flash = True
                enemy_tilt = -(dp / 0.62) * 88.0
            else:
                enemy_visible = False

            # Explosions-Funken & fliegende XP-Orbs ab dp >= 0.35
            if dp >= 0.25:
                ep = (dp - 0.25) / 0.75
                ex0, ey0 = cx + 235, cy + 10
                for spk in self.death_sparks:
                    if spk["is_xp"]:
                        # Gruene XP-Orbs fliegen direkt zum Hero!
                        px = ex0 + (hero_x - ex0) * ease_in_out_cubic(ep) + spk["vx"] * 0.18 * math.sin(ep * math.pi)
                        py = ey0 + (hero_y - ey0) * ease_in_out_cubic(ep) + spk["vy"] * 0.18 * math.sin(ep * math.pi)
                        s = spk["size"]
                        c.create_oval(px - s, py - s, px + s, py + s, fill=GREEN, outline="#ffffff", width=1)
                    else:
                        px = ex0 + spk["vx"] * ep
                        py = ey0 + spk["vy"] * ep + 190.0 * (ep * ep)
                        s = max(2, int(spk["size"] * (1.0 - ep * 0.6)))
                        c.create_rectangle(px - s, py - s, px + s, py + s, fill=spk["col"], outline="")
            banner_text = "☠  SHADOW_BOSS BESIEGT!"
            banner_col = GREEN
        else:
            # 7.2s -> 10.0s: TRIUMPHALER SIEG! Hero im Zentrum in Victory-Pose + Konfetti + Gold-Portal!
            vp = s5 - 7.2
            enemy_visible = False
            hero_x = float(cx)
            hero_y = float(cy - 8)
            hero_pose = "victory"
            hero_yaw = -20.0 + math.sin(vp * 2.2) * 35.0

            # Strahlende Sieges-Ringe hinter dem Hero
            for rr, col in ((135, GOLD), (162, GREEN), (190, CYAN)):
                ang = (t * 85.0) % 360.0
                c.create_arc(cx - rr, cy - rr, cx + rr, cy + rr, start=ang, extent=110, style="arc", outline=col, width=3)
                c.create_arc(cx - rr, cy - rr, cx + rr, cy + rr, start=ang + 180, extent=90, style="arc", outline=MAGENTA, width=2)

            # Fallendes Neon-Konfetti
            for cf in self.confetti:
                cy_cf = (cf["y0"] + vp * cf["vy"]) % (h + 40) - 20
                cx_cf = cf["x_frac"] * w + math.sin(vp * 3.5 + cf["phase"]) * cf["sway"]
                sz = cf["size"]
                c.create_rectangle(cx_cf - sz, cy_cf - sz // 2, cx_cf + sz, cy_cf + sz // 2, fill=cf["col"], outline="")

            banner_text = f"★  SIEG!  {pname.upper()} GEWINNT DAS DUELL!  ★"
            banner_col = GREEN

        # Schatten unter den beiden Figuren
        c.create_oval(hero_x - 42 + shake_x, arena_y - 10, hero_x + 42 + shake_x, arena_y + 10, fill="#06020e", outline="")
        if enemy_visible:
            c.create_oval(enemy_x - 42 + shake_x, arena_y - 10, enemy_x + 42 + shake_x, arena_y + 10, fill="#06020e", outline="")

        # Echte 3D-Renders beider Kaempfer!
        if HAS_PIL and self.app.renderer_3d is not None:
            h_img = self.app.renderer_3d.render_frame(
                pose=hero_pose,
                t=t * (6.2 if hero_pose == "lunging" else 4.2),
                width=235,
                height=245,
                cam_yaw_deg=hero_yaw,
                cam_pitch_deg=10.0,
                red_flash=hero_flash,
            )
            self.skin_photo_ref = ImageTk.PhotoImage(h_img)
            c.create_image(int(hero_x) + shake_x, int(hero_y) + shake_y, image=self.skin_photo_ref)

        if enemy_visible and HAS_PIL and self.enemy_renderer is not None:
            e_img = self.enemy_renderer.render_frame(
                pose=enemy_pose,
                t=t * 5.4 + 1.2,
                width=235,
                height=245,
                cam_yaw_deg=enemy_yaw,
                cam_pitch_deg=10.0,
                red_flash=enemy_flash,
                fall_tilt_deg=enemy_tilt,
            )
            self.enemy_photo_ref = ImageTk.PhotoImage(e_img)
            c.create_image(int(enemy_x) + shake_x, int(enemy_y) + shake_y, image=self.enemy_photo_ref)

        # Schwebende Schadens-Popups (-4.0 HIT!, -6.0 CRIT!!, K.O.!!)
        for px, py, ptxt, pcol in popups:
            c.create_text(int(px) + 2, int(py) + 2, text=ptxt, fill="#1a0414", font=("Segoe UI", 16, "bold"))
            c.create_text(int(px), int(py), text=ptxt, fill=pcol, font=("Segoe UI", 16, "bold"))

        # Grosses Kampf-/Sieges-Banner unten ueber der Progress-Leiste
        if banner_text:
            by = arena_y + 62
            bw = min(680, w - 80)
            c.create_rectangle(cx - bw // 2, by - 18, cx + bw // 2, by + 18, fill="#120624", outline=banner_col, width=2)
            c.create_text(cx, by, text=banner_text, fill=banner_col, font=("Segoe UI", 13 if victory_phase else 11, "bold"))

        hud_msg = "AKT 5/5  •  SIEG! DU HAST DEN BOSS BESIEGT!" if victory_phase else "AKT 5/5  •  3D PVP BOSS-KAMPF: DEIN SKIN vs. SHADOW_BOSS"
        self._draw_progress_hud(c, w, h, cx, t, hud_msg)

    def _render(self, t: float):
        c = self.canvas
        w = max(720, c.winfo_width())
        h = max(460, c.winfo_height())
        cx, cy = w // 2, h // 2
        pname = self.app.player_name_var.get().strip() or "Spieler"
        c.delete("all")

        if self.mode == "6s":
            self._render_6s_intro(c, w, h, cx, cy, t, pname)
            return

        # ==============================================================
        # AKT 6 (27.5s -> 30.0s): HYPER-IGNITION & CYBER-SHUTTER REVEAL
        # ==============================================================
        if t >= 27.5:
            sub = t - 27.5
            if sub < 1.3:
                p6 = sub / 1.3
                self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.9)
                r1 = int(50 + p6 * max(w, h) * 0.65)
                r2 = int(20 + p6 * max(w, h) * 0.45)
                c.create_oval(cx - r1, cy - r1 // 2, cx + r1, cy + r1 // 2, outline=hex_lerp(MAGENTA, CYAN, p6), width=4)
                c.create_oval(cx - r2, cy - r2 // 2, cx + r2, cy + r2 // 2, outline="#ffffff", width=2)
                c.create_text(cx + 3, cy - 22 + 3, text=f"WILLKOMMEN, {pname.upper()}!", fill="#4c118f", font=("Segoe UI", 30, "bold"))
                c.create_text(cx, cy - 22, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 30, "bold"))
                c.create_text(cx, cy + 28, text=f"PIX CLIENT {APP_VERSION.upper()}  •  CHAMPION BEREIT ZUM SPIELEN", fill=GREEN, font=("Segoe UI", 12, "bold"))
                self._draw_progress_hud(c, w, h, cx, t, "STARTE PIX CLIENT OBERFLAECHE...")
            else:
                open_p = ease_in_out_cubic((sub - 1.3) / 1.2)
                if open_p >= 0.94:
                    self.finish()
                    return
                shutter_h = int((h * 0.52) * (1.0 - open_p))
                c.configure(bg=hex_lerp("#070312", "#170930", open_p))
                rg = int(80 + open_p * max(w, h) * 0.72)
                c.create_oval(cx - rg, cy - rg // 2, cx + rg, cy + rg // 2, outline=hex_lerp(CYAN, GREEN, open_p), width=4)
                c.create_rectangle(0, 0, w, shutter_h, fill="#080314", outline="")
                c.create_line(0, shutter_h, w, shutter_h, fill=MAGENTA, width=3)
                c.create_rectangle(0, h - shutter_h, w, h, fill="#080314", outline="")
                c.create_line(0, h - shutter_h, w, h - shutter_h, fill=CYAN, width=3)
                c.create_text(cx, cy, text=f"WILLKOMMEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 26, "bold"))
            return

        c.configure(bg="#060210")

        # ==============================================================
        # AKT 1 (0.0s -> 3.5s): DEEP SPACE WARP & PLASMA-REAKTOR-AUFLADUNG
        # ==============================================================
        if t < 3.5:
            p1 = t / 3.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=1.5 + p1 * 1.4)

            hex_r1 = 230.0 - ease_in_out_cubic(p1) * 115.0
            hex_r2 = 175.0 - ease_in_out_cubic(p1) * 85.0
            self._draw_wire_hexagon(c, cx, cy - 20, hex_r1, t * 0.9, ACCENT, width=2)
            self._draw_wire_hexagon(c, cx, cy - 20, hex_r2, -t * 1.3, CYAN, width=2)

            core_r = int(16 + p1 * 64 + math.sin(t * 24.0) * 5)
            c.create_oval(cx - core_r * 2, cy - 20 - core_r * 2, cx + core_r * 2, cy - 20 + core_r * 2, outline=MAGENTA, width=2)
            c.create_oval(cx - core_r, cy - 20 - core_r, cx + core_r, cy - 20 + core_r, fill=hex_lerp("#3d1280", MAGENTA, p1), outline="#ffffff", width=2)

            orbit_r = (1.0 - ease_in_out_cubic(p1)) * 340.0 + 22.0
            for orb in self.orbs:
                ang = orb["ang"] + t * (2.6 + p1 * 4.5)
                ox = cx + math.cos(ang) * orbit_r
                oy = (cy - 20) + math.sin(ang) * orbit_r * 0.62
                s = orb["size"]
                c.create_line(cx, cy - 20, ox, oy, fill="#4e1d91", width=1)
                c.create_rectangle(ox - s, oy - s, ox + s, oy + s, fill=orb["col"], outline="#ffffff", width=1)

            full_msg = f"VERIFIZIERE SPIELER-ACCOUNT: {pname}" if t >= 1.5 else "INITIALISIERE PIX CLIENT CORE..."
            chars = max(1, int(((t % 1.5) / 1.1) * len(full_msg))) if t < 2.8 else len(full_msg)
            c.create_text(cx, cy + 165, text=full_msg[:chars] + ("_" if int(t * 8) % 2 == 0 else ""), fill=CYAN, font=("Segoe UI", 13, "bold"))
            self._draw_progress_hud(c, w, h, cx, t, "AKT 1/5  •  HYPERSPACE REAKTOR-ZUENDUNG...")
            return

        # ==============================================================
        # AKT 2 (3.5s -> 7.5s): SUPERNOVA IMPACT + NEON LOGO + LASER-SCAN
        # ==============================================================
        if t < 7.5:
            s2 = t - 3.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55)

            shake_x = int(math.sin(s2 * 65.0) * 10 * max(0.0, 1.0 - s2 / 0.45))
            shake_y = int(math.cos(s2 * 52.0) * 7 * max(0.0, 1.0 - s2 / 0.45))
            lcx = cx + shake_x
            lcy = (cy - 68) + shake_y

            if s2 < 1.0:
                fp = s2 / 1.0
                for mult, col, wd in ((0.85, "#ffffff", 8), (0.65, MAGENTA, 6), (0.45, CYAN, 4)):
                    fr = int(30 + fp * max(w, h) * mult)
                    c.create_oval(lcx - fr, lcy - fr, lcx + fr, lcy + fr, outline=hex_lerp(col, "#180633", fp), width=max(1, int(wd * (1.0 - fp))))

            for r_rad, spd, col in ((146, 1.9, MAGENTA), (166, -1.4, CYAN), (186, 0.9, ACCENT)):
                ang_deg = (t * spd * 60.0) % 360.0
                c.create_arc(lcx - r_rad, lcy - r_rad, lcx + r_rad, lcy + r_rad, start=ang_deg, extent=110, style="arc", outline=col, width=3)
                c.create_arc(lcx - r_rad, lcy - r_rad, lcx + r_rad, lcy + r_rad, start=ang_deg + 180, extent=85, style="arc", outline=col, width=2)

            if self.logo_frames:
                pop_p = min(1.0, s2 / 0.55)
                idx = min(len(self.logo_frames) - 1, int(pop_p * (len(self.logo_frames) - 1)))
                c.create_image(lcx, lcy, image=self.logo_frames[idx])

            if 0.7 <= s2 <= 3.3:
                if s2 <= 2.0:
                    sp = (s2 - 0.7) / 1.3
                    lcol = CYAN
                else:
                    sp = 1.0 - ((s2 - 2.0) / 1.3)
                    lcol = MAGENTA
                ly = int((lcy - 118) + sp * 236)
                c.create_line(lcx - 130, ly, lcx + 130, ly, fill=lcol, width=4)
                c.create_line(lcx - 124, ly, lcx + 124, ly, fill="#ffffff", width=1)

            ty = lcy + 154
            c.create_text(lcx + 3, ty + 3, text=f"PIX CLIENT {APP_VERSION}", fill="#4f1296", font=("Segoe UI", 36, "bold"))
            c.create_text(lcx, ty, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 36, "bold"))
            if s2 >= 0.55:
                c.create_text(lcx, ty + 38, text="THE NEXT GENERATION  •  ALL-IN-ONE MINECRAFT ENGINE", fill=CYAN, font=("Segoe UI", 11, "bold"))
            if s2 >= 1.4:
                c.create_rectangle(lcx - 140, ty + 56, lcx + 140, ty + 82, fill="#15082c", outline=MAGENTA, width=1)
                c.create_text(lcx, ty + 69, text=f"ANGEMELDET ALS: {pname}", fill="#f5e6ff", font=("Segoe UI", 10, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, "AKT 2/5  •  SCANNED PIX CLIENT ENGINE & ARTWORK...")
            return

        # ==============================================================
        # AKT 3 (7.5s -> 13.5s): LIVE 3D SKIN HOLOGRAM SHOWCASE (3 POSEN!)
        # ==============================================================
        if t < 13.5:
            s3 = t - 7.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.38)

            split_p = ease_in_out_cubic(min(1.0, s3 / 0.85))
            left_x = int(cx - split_p * 235)
            right_x = int(cx + 225)
            logo_y = int(cy - 125)

            if self.logo_frames:
                logo_idx = min(len(self.logo_frames) - 1, 8)
                c.create_image(left_x, logo_y, image=self.logo_frames[logo_idx])
            c.create_text(left_x, logo_y + 112, text=f"PIX CLIENT {APP_VERSION}", fill="#ffffff", font=("Segoe UI", 22, "bold"))
            c.create_text(left_x, logo_y + 136, text="NEXT-GEN FEATURE SUITE", fill=CYAN, font=("Segoe UI", 9, "bold"))

            features = [
                (0.7, "✦  PROFI SELF-FIGHTING & 1v1 COMBO-LOCK", MAGENTA),
                (1.5, "✦  SQUAD-HUNT 360° (2–5+ SPIELER)", CYAN),
                (2.3, "✦  ANTI-TIMER-KICK & FPS-BOOST ENGINE", GREEN),
                (3.1, "✦  FABRIC LOADER & API FEST INTEGRIERT", GOLD),
            ]
            fy = logo_y + 168
            for delay, label, col in features:
                if s3 >= delay:
                    slide = ease_in_out_cubic(min(1.0, (s3 - delay) / 0.45))
                    fx = int(left_x - (1.0 - slide) * 140)
                    c.create_rectangle(fx - 195, fy - 14, fx + 195, fy + 14, fill="#160a2e", outline=col, width=1)
                    c.create_rectangle(fx - 195, fy - 14, fx - 189, fy + 14, fill=col, outline="")
                    c.create_text(fx + 4, fy, text=label, fill="#f3e8ff", font=("Segoe UI", 9, "bold"))
                fy += 36

            skin_cy = int(cy - 22)
            ped_y = skin_cy + 126

            if s3 < 1.15:
                bp = s3 / 1.15
                bw = int(80 * (1.0 - abs(bp - 0.5) * 1.4))
                c.create_rectangle(right_x - bw, 0, right_x + bw, ped_y, fill="#220c4a", outline="")
                c.create_line(right_x - bw, 0, right_x - bw, ped_y, fill=CYAN, width=2)
                c.create_line(right_x + bw, 0, right_x + bw, ped_y, fill=MAGENTA, width=2)

            prx = int(112 * split_p)
            pry = int(26 * split_p)
            c.create_oval(right_x - prx, ped_y - pry, right_x + prx, ped_y + pry, outline=CYAN, width=2)
            c.create_oval(right_x - int(prx * 0.68), ped_y - int(pry * 0.68), right_x + int(prx * 0.68), ped_y + int(pry * 0.68), fill="#180936", outline=MAGENTA, width=2)
            for off in (0.0, math.pi):
                a = t * 2.2 + off
                ox = right_x + math.cos(a) * prx
                oy = ped_y + math.sin(a) * pry
                c.create_oval(ox - 5, oy - 5, ox + 5, oy + 5, fill="#ffffff", outline=MAGENTA, width=1)

            if s3 < 2.1:
                cur_pose = "marching"
                pose_badge = "3D SHOWCASE: LAUFEN & MOVEMENT"
                pose_col = CYAN
                spin_yaw = -110.0 + (s3 / 2.1) * 85.0
                pose_speed = 5.6
            elif s3 < 4.2:
                cur_pose = "lunging"
                pose_badge = "3D SHOWCASE: PROFI KAMPF-MODUS"
                pose_col = MAGENTA
                spin_yaw = -32.0 + math.sin((s3 - 2.1) * 1.6) * 26.0
                pose_speed = 6.2
                sl_ang = ((s3 * 220.0) % 120.0) - 40.0
                c.create_arc(right_x - 138, skin_cy - 110, right_x + 138, skin_cy + 110, start=sl_ang, extent=55, style="arc", outline=MAGENTA, width=4)
                c.create_arc(right_x - 122, skin_cy - 96, right_x + 122, skin_cy + 96, start=sl_ang + 15, extent=45, style="arc", outline=CYAN, width=2)
            else:
                cur_pose = "default"
                pose_badge = f"3D SKIN GELADEN: {pname}"
                pose_col = GREEN
                spin_yaw = -20.0 + (s3 - 4.2) * 195.0
                pose_speed = 2.5

            if HAS_PIL and self.app.renderer_3d is not None:
                fr = self.app.renderer_3d.render_frame(
                    pose=cur_pose,
                    t=t * pose_speed,
                    width=280,
                    height=290,
                    cam_yaw_deg=spin_yaw,
                    cam_pitch_deg=10.0,
                )
                self.skin_photo_ref = ImageTk.PhotoImage(fr)
                c.create_image(right_x, skin_cy, image=self.skin_photo_ref)

            nw = max(110, min(250, len(pname) * 9 + 34))
            c.create_rectangle(right_x - nw // 2, skin_cy - 166, right_x + nw // 2, skin_cy - 140, fill="#15082c", outline=MAGENTA, width=2)
            c.create_text(right_x, skin_cy - 153, text=pname, fill="#ffffff", font=("Segoe UI", 11, "bold"))

            c.create_rectangle(right_x - 145, ped_y + 34, right_x + 145, ped_y + 58, fill="#130726", outline=pose_col, width=1)
            c.create_text(right_x, ped_y + 46, text=pose_badge, fill=pose_col, font=("Segoe UI", 9, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, f"AKT 3/5  •  {pose_badge}...")
            return

        # ==============================================================
        # AKT 4 (13.5s -> 17.5s): 6-VERSIONEN-MATRIX + NEON EQUALIZER + 3D HELD
        # ==============================================================
        if t < 17.5:
            s4 = t - 13.5
            self._draw_synthwave_backdrop(c, w, h, cx, cy, t, warp_mul=0.55)

            left_x = int(cx - 210)
            right_x = int(cx + 235)

            c.create_text(left_x, cy - 208, text="ALL-IN-ONE VERSION MATRIX", fill="#ffffff", font=("Segoe UI", 18, "bold"))
            c.create_text(left_x, cy - 184, text="VON PIXHACK v1.8 BIS PIX CLIENT v2.3 GHOST (26.3)", fill=CYAN, font=("Segoe UI", 9, "bold"))

            vy = cy - 152
            for idx, v in enumerate(VERSIONS):
                unlock_t = idx * 0.44
                ready = s4 >= unlock_t
                border_c = v["accent"] if ready else "#2c164f"
                bg_c = "#1b0d38" if ready else "#100622"
                c.create_rectangle(left_x - 220, vy - 15, left_x + 220, vy + 15, fill=bg_c, outline=border_c, width=2 if ready else 1)
                c.create_rectangle(left_x - 220, vy - 15, left_x - 213, vy + 15, fill=border_c, outline="")
                c.create_text(left_x - 200, vy, text=v["label"], fill="#ffffff" if ready else "#634f85", font=("Segoe UI", 9, "bold"), anchor="w")
                c.create_text(left_x + 76, vy, text=f"MC {v['mc']}", fill=v["accent"] if ready else "#513e70", font=("Segoe UI", 8, "bold"), anchor="w")
                status_mark = "✔ BEREIT" if ready else "•••"
                c.create_text(left_x + 208, vy, text=status_mark, fill=GREEN if ready else "#4b3969", font=("Segoe UI", 8, "bold"), anchor="e")
                vy += 38

            eq_y = cy + 148
            bar_count = 18
            total_eq_w = 410
            step_x = total_eq_w / bar_count
            eq_x0 = left_x - total_eq_w // 2
            for bi in range(bar_count):
                amp = 0.25 + 0.75 * abs(math.sin(t * 6.5 + bi * 0.55) * math.cos(t * 2.8 - bi * 0.25))
                bh = int(8 + amp * 34)
                bx = int(eq_x0 + bi * step_x)
                col = hex_lerp(ACCENT, CYAN, bi / max(1, bar_count - 1))
                c.create_rectangle(bx, eq_y - bh, bx + int(step_x - 6), eq_y, fill=col, outline="")

            skin_cy = int(cy - 18)
            ped_y = skin_cy + 126
            c.create_oval(right_x - 108, ped_y - 25, right_x + 108, ped_y + 25, outline=GREEN, width=2)
            c.create_oval(right_x - 74, ped_y - 16, right_x + 74, ped_y + 16, fill="#160830", outline=MAGENTA, width=2)
            if HAS_PIL and self.app.renderer_3d is not None:
                fr = self.app.renderer_3d.render_frame(
                    pose="lunging",
                    t=t * 4.5,
                    width=275,
                    height=285,
                    cam_yaw_deg=-26.0 + math.sin(s4 * 1.4) * 24.0,
                    cam_pitch_deg=10.0,
                )
                self.skin_photo_ref = ImageTk.PhotoImage(fr)
                c.create_image(right_x, skin_cy, image=self.skin_photo_ref)

            nw = max(110, min(250, len(pname) * 9 + 34))
            c.create_rectangle(right_x - nw // 2, skin_cy - 164, right_x + nw // 2, skin_cy - 138, fill="#15082c", outline=GREEN, width=2)
            c.create_text(right_x, skin_cy - 151, text=f"★ {pname}", fill="#ffffff", font=("Segoe UI", 11, "bold"))

            self._draw_progress_hud(c, w, h, cx, t, "AKT 4/5  •  VERIFIZIERE ALLE 6 PIX CLIENT VERSIONEN...")
            return

        # ==============================================================
        # AKT 5 (17.5s -> 27.5s): 3D PVP BOSS-KAMPF (DEIN SKIN GEWINNT!)
        # ==============================================================
        self._render_battle_act(c, w, h, cx, cy, t, t - 17.5, pname)


# ==============================================================================
# 3-SEKUNDEN CYBER SCHLIESS-ANIMATION (IN DEN EINSTELLUNGEN ABSCHALTBAR)
# ==============================================================================
class CinematicCloseOverlay:
    """
    3.0-Sekunden Cyber Power-Down Schliess-Animation beim Beenden von Pix Client v1:
      0.0s - 1.1s : Neon-Shutters fahren hinein, Energie-Partikel ziehen ins Zentrum, Logo + Ringe fahren herunter
      1.1s - 2.2s : Plasma-Kern komprimiert sich, "AUF WIEDERSEHEN, <Name>!" + Power-Down Balken (100% -> 0%)
      2.2s - 3.0s : Cyber-CRT Horizontal-Collapse zu leuchtender Linie -> Blitzpunkt -> Fenster schliesst sauber
    """
    DURATION = 3.0

    def __init__(self, app, on_done):
        self.app = app
        self.root = app.root
        self.on_done = on_done
        self.active = False
        self.start_t = 0.0
        self.overlay_frame = None
        self.canvas = None
        self.sparks = []
        self.logo_photo = None
        self._load_logo()

    def _load_logo(self):
        if not HAS_PIL:
            return
        p = resource_path("assets/intro_art.png")
        if not p.exists():
            return
        try:
            im = Image.open(p).convert("RGBA").resize((160, 160), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(im)
        except Exception:
            self.logo_photo = None

    def start(self):
        if self.active:
            return
        self.active = True
        self.start_t = time.perf_counter()

        self.sparks = [
            {
                "ang": (i / 36.0) * math.pi * 2.0 + random.uniform(-0.1, 0.1),
                "dist": random.uniform(0.35, 1.05),
                "size": random.choice([3, 4, 5]),
                "col": random.choice([CYAN, MAGENTA, ACCENT, "#ffffff"]),
            }
            for i in range(36)
        ]

        self.overlay_frame = tk.Frame(self.root, bg="#060210")
        self.overlay_frame.place(x=0, y=0, relwidth=1.0, relheight=1.0)
        self.overlay_frame.lift()

        self.canvas = tk.Canvas(self.overlay_frame, bg="#060210", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

        self.canvas.bind("<Button-1>", self._skip_now)
        self.root.bind("<Escape>", self._skip_now)
        try:
            self.root.update_idletasks()
        except Exception:
            pass
        self._tick()

    def _skip_now(self, _e=None):
        if self.active:
            self.finish()

    def finish(self):
        if not self.active:
            return
        self.active = False
        try:
            self.root.unbind("<Escape>")
        except Exception:
            pass
        if self.on_done:
            self.on_done()

    def _tick(self):
        if not self.active or self.canvas is None:
            return
        elapsed = time.perf_counter() - self.start_t
        if elapsed >= self.DURATION:
            self.finish()
            return
        try:
            self._render(elapsed)
        except Exception:
            self.finish()
            return
        if self.active and self.canvas is not None:
            self.root.after(26, self._tick)

    def _render(self, t: float):
        c = self.canvas
        w = max(600, c.winfo_width())
        h = max(400, c.winfo_height())
        cx, cy = w // 2, h // 2
        pname = self.app.player_name_var.get().strip() or "Spieler"
        c.delete("all")

        # Phase 3 (2.2s -> 3.0s): CRT Cyber-Collapse zu einer einzigen leuchtenden Linie -> Lichtpunkt
        if t >= 2.2:
            p3 = min(1.0, (t - 2.2) / 0.8)
            c.configure(bg="#030108")
            if p3 < 0.55:
                # Vertikales Zusammenziehen in eine scharfe Neon-Linie
                sub = p3 / 0.55
                band_h = max(2, int((h * 0.42) * (1.0 - ease_in_out_cubic(sub))))
                c.create_rectangle(0, cy - band_h, w, cy + band_h, fill=hex_lerp("#160730", MAGENTA, sub * 0.7), outline="")
                c.create_line(0, cy - band_h, w, cy - band_h, fill=CYAN, width=2)
                c.create_line(0, cy + band_h, w, cy + band_h, fill=MAGENTA, width=2)
                c.create_line(0, cy, w, cy, fill="#ffffff", width=max(1, int(3 * sub)))
            else:
                # Horizontales Zusammenziehen in den zentralen Blitzpunkt
                sub = (p3 - 0.55) / 0.45
                line_half = max(0, int((w * 0.5) * (1.0 - ease_in_out_cubic(sub))))
                if line_half > 2:
                    c.create_line(cx - line_half, cy, cx + line_half, cy, fill=CYAN, width=5)
                    c.create_line(cx - line_half, cy, cx + line_half, cy, fill="#ffffff", width=2)
                dot_r = max(1, int(18 * (1.0 - sub)))
                c.create_oval(cx - dot_r * 2, cy - dot_r * 2, cx + dot_r * 2, cy + dot_r * 2, outline=MAGENTA, width=2)
                c.create_oval(cx - dot_r, cy - dot_r, cx + dot_r, cy + dot_r, fill="#ffffff", outline=CYAN, width=2)
            return

        # Phase 1 & 2 (0.0s -> 2.2s): Cyber Power-Down
        p = t / 2.2
        c.configure(bg="#060210")

        # Abdunkelnder Hintergrund-Glow
        r_bg = int(340 * (1.0 - p * 0.55))
        c.create_oval(cx - r_bg, cy - r_bg // 2, cx + r_bg, cy + r_bg // 2, fill=hex_lerp("#210945", "#0c041a", p), outline="")

        # Partikel werden ins Zentrum gesaugt
        rad_max = max(w, h) * 0.55
        pull = 1.0 - ease_in_out_cubic(p)
        for sp in self.sparks:
            ang = sp["ang"] - t * 2.2
            d = sp["dist"] * pull * rad_max
            px = cx + math.cos(ang) * d
            py = cy + math.sin(ang) * d * 0.65
            s = max(1, int(sp["size"] * (0.4 + 0.6 * pull)))
            c.create_rectangle(px - s, py - s, px + s, py + s, fill=sp["col"], outline="")

        # Gegenlaeufige Ringe fahren zusammen
        for base_r, spd, col in ((130, -2.5, MAGENTA), (156, 2.0, CYAN)):
            rr = max(18, int(base_r * (1.0 - p * 0.45)))
            ang = (t * spd * 90.0) % 360.0
            c.create_arc(cx - rr, cy - 35 - rr, cx + rr, cy - 35 + rr, start=ang, extent=115, style="arc", outline=col, width=3)
            c.create_arc(cx - rr, cy - 35 - rr, cx + rr, cy - 35 + rr, start=ang + 180, extent=95, style="arc", outline=ACCENT, width=2)

        if self.logo_photo and t < 1.85:
            c.create_image(cx, cy - 35, image=self.logo_photo)
        else:
            cr = max(10, int(44 * (1.0 - (t - 1.85) / 0.35))) if t >= 1.85 else 36
            c.create_oval(cx - cr, cy - 35 - cr, cx + cr, cy - 35 + cr, fill=MAGENTA, outline="#ffffff", width=2)

        # Cyber-Shutters fahren sanft von oben & unten ein
        sh_h = int((h * 0.14) * ease_in_out_cubic(min(1.0, t / 0.9)))
        c.create_rectangle(0, 0, w, sh_h, fill="#090416", outline="")
        c.create_line(0, sh_h, w, sh_h, fill=MAGENTA, width=2)
        c.create_rectangle(0, h - sh_h, w, h, fill="#090416", outline="")
        c.create_line(0, h - sh_h, w, h - sh_h, fill=CYAN, width=2)

        # Text & Power-Down Balken (100% -> 0%)
        c.create_text(cx + 2, cy + 90 + 2, text=f"AUF WIEDERSEHEN, {pname.upper()}!", fill="#471080", font=("Segoe UI", 22, "bold"))
        c.create_text(cx, cy + 90, text=f"AUF WIEDERSEHEN, {pname.upper()}!", fill="#ffffff", font=("Segoe UI", 22, "bold"))
        c.create_text(cx, cy + 124, text="PIX CLIENT FAEHRT HERUNTER...", fill=CYAN, font=("Segoe UI", 9, "bold"))

        bar_w = min(460, w - 160)
        bx1 = cx - bar_w // 2
        by1 = cy + 148
        bx2 = cx + bar_w // 2
        by2 = cy + 158
        rem = max(0.0, 1.0 - p)
        c.create_rectangle(bx1, by1, bx2, by2, fill="#140826", outline="#5a26a3", width=1)
        fw = int((bar_w - 4) * rem)
        if fw > 2:
            c.create_rectangle(bx1 + 2, by1 + 2, bx1 + 2 + fw, by2 - 2, fill=hex_lerp(RED, CYAN, rem), outline="")
        c.create_text(cx, by2 + 16, text="Klick / ESC zum sofortigen Schliessen", fill="#735c9e", font=("Segoe UI", 8))



# ==============================================================================
# PIX ARENA: NEON STRIKE — EINGEBAUTES SINGLEPLAYER & MULTIPLAYER WAFFEN-GAME!
# Verbunden ueber das PixNet Verbindungsportal (Online-Relay per PIX-XXXX & LAN)
# ==============================================================================
ARENA_W = 900.0
ARENA_H = 520.0

ARENA_WEAPONS = [
    {
        "id": "rifle", "key": "1", "name": "Sturmgewehr", "short": "1: Rifle",
        "color": "#22d3ee", "dmg": 19, "fire_rate": 0.135, "speed": 690.0,
        "spread": 0.055, "pellets": 1, "mag": 30, "reload": 1.15,
        "pierce": False, "splash": 0.0, "chain": 0, "radius": 4,
    },
    {
        "id": "shotgun", "key": "2", "name": "Schrotflinte", "short": "2: Shotgun",
        "color": "#ffbe3b", "dmg": 13, "fire_rate": 0.62, "speed": 580.0,
        "spread": 0.24, "pellets": 6, "mag": 8, "reload": 1.35,
        "pierce": False, "splash": 0.0, "chain": 0, "radius": 4,
    },
    {
        "id": "sniper", "key": "3", "name": "Rail-Sniper", "short": "3: Sniper",
        "color": "#38e58d", "dmg": 82, "fire_rate": 0.88, "speed": 1220.0,
        "spread": 0.006, "pellets": 1, "mag": 5, "reload": 1.55,
        "pierce": True, "splash": 0.0, "chain": 0, "radius": 5,
    },
    {
        "id": "rpg", "key": "4", "name": "Raketenwerfer", "short": "4: RPG",
        "color": "#ff5c77", "dmg": 96, "fire_rate": 1.12, "speed": 430.0,
        "spread": 0.025, "pellets": 1, "mag": 4, "reload": 1.85,
        "pierce": False, "splash": 88.0, "chain": 0, "radius": 7,
    },
    {
        "id": "minigun", "key": "5", "name": "Vulcan Minigun", "short": "5: Minigun",
        "color": "#f97316", "dmg": 11, "fire_rate": 0.068, "speed": 730.0,
        "spread": 0.11, "pellets": 1, "mag": 80, "reload": 2.0,
        "pierce": False, "splash": 0.0, "chain": 0, "radius": 3,
    },
    {
        "id": "shock", "key": "6", "name": "Schock-Kanone", "short": "6: Plasma",
        "color": "#c084fc", "dmg": 44, "fire_rate": 0.46, "speed": 520.0,
        "spread": 0.03, "pellets": 1, "mag": 6, "reload": 1.35,
        "pierce": False, "splash": 0.0, "chain": 3, "radius": 6,
    },
]

# Symmetrische Neon-Deckungen in der 900x520 Arena (fair fuer Co-op & 1v1 PvP)
ARENA_WALLS = [
    (185, 115, 255, 145),
    (645, 115, 715, 145),
    (185, 375, 255, 405),
    (645, 375, 715, 405),
    (415, 195, 485, 225),
    (415, 295, 485, 325),
    (315, 240, 345, 280),
    (555, 240, 585, 280),
]


class PixArenaGame:
    """
    Komplettes 60-FPS Top-Down Neon-Shooter Spiel direkt im Pix Client Launcher!
    Modi:
      - 'sp'   : Singleplayer Wellen-Ueberleben mit Bossen, 6 Waffen & Highscore
      - 'coop' : Multiplayer Co-op ueber das PixNet Verbindungsportal (gemeinsam Wellen & Bosse!)
      - 'pvp'  : Multiplayer 1v1 Duell ueber das PixNet Verbindungsportal!
    """
    def __init__(self, app):
        self.app = app
        self.canvas = None
        self.cw = int(ARENA_W)
        self.ch = int(ARENA_H)
        self.sx = 1.0
        self.sy = 1.0

        self.mode = "idle"  # "idle" | "sp" | "coop" | "pvp"
        self.is_host = True
        self.paused = False
        self.game_over = False
        self.winner_banner = ""
        self.wave = 1
        self.wave_clear_at = 0.0
        self.next_enemy_id = 1
        self.next_pickup_id = 1
        self.last_pickup_spawn = 0.0

        # Eingabe-Zustand
        self.keys_down = set()
        self.mouse_down = False
        self.mouse_wx = ARENA_W * 0.5
        self.mouse_wy = ARENA_H * 0.5

        # Lokaler Spieler
        self.me = self._make_player(120.0, ARENA_H * 0.5, "#22d3ee", "Du")
        self.ammo = [w["mag"] for w in ARENA_WEAPONS]
        self.reload_until = 0.0
        self.last_shot_at = 0.0
        self.overdrive_until = 0.0
        self.dash_until = 0.0
        self.dash_cd_until = 0.0
        self.dash_vx = 0.0
        self.dash_vy = 0.0
        self.revive_progress = 0.0

        # Remote Partner (Multiplayer ueber PixNet!)
        self.partner = self._make_player(ARENA_W - 120.0, ARENA_H * 0.5, "#38e58d", "Partner")
        self.partner["active"] = False
        self.partner_target_x = self.partner["x"]
        self.partner_target_y = self.partner["y"]

        # Welt-Objekte
        self.bullets = []     # {x, y, vx, vy, dmg, color, owner, radius, pierce, splash, chain, hit_ids, life}
        self.enemies = []     # {id, kind, x, y, hp, max_hp, speed, radius, color, shoot_cd, stun_until, score}
        self.pickups = []     # {id, kind, x, y, color, label}
        self.particles = []   # {x, y, vx, vy, color, size, life, max_life}
        self.float_texts = [] # {x, y, text, color, life}
        self.beams = []       # {x1, y1, x2, y2, color, width, life}
        self.shake = 0.0

        self.last_frame_t = time.perf_counter()
        self.last_net_state_t = 0.0
        self.last_net_enemies_t = 0.0
        self.loop_scheduled = False
        self.weapon_btns = []

    def _make_player(self, x: float, y: float, color: str, name: str) -> dict:
        return {
            "x": x, "y": y, "aim": 0.0, "hp": 100.0, "max_hp": 100.0,
            "shield": 40.0, "max_shield": 50.0, "weapon": 0, "alive": True,
            "respawn_at": 0.0, "score": 0, "kills": 0, "color": color, "name": name,
            "dashing": False, "active": True,
        }

    def attach_canvas(self, canvas: tk.Canvas, weapon_btns: list):
        self.canvas = canvas
        self.weapon_btns = weapon_btns
        canvas.bind("<Configure>", self._on_resize)
        canvas.bind("<Motion>", self._on_mouse_move)
        canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        canvas.bind("<MouseWheel>", self._on_mouse_wheel)
        canvas.bind("<Button-4>", lambda _e: self.cycle_weapon(-1))
        canvas.bind("<Button-5>", lambda _e: self.cycle_weapon(1))

        # Tastatur-Events auf dem Root-Fenster (nur aktiv wenn Pix Arena Tab offen ist!)
        self.app.root.bind("<KeyPress>", self._on_key_down, add="+")
        self.app.root.bind("<KeyRelease>", self._on_key_up, add="+")

        self._update_weapon_bar_ui()
        self._ensure_loop()

    def _on_resize(self, event):
        self.cw = max(320, int(event.width))
        self.ch = max(220, int(event.height))
        self.sx = self.cw / ARENA_W
        self.sy = self.ch / ARENA_H
        if self.mode == "idle":
            self._render()

    def _on_mouse_move(self, event):
        self.mouse_wx = max(0.0, min(ARENA_W, event.x / max(0.01, self.sx)))
        self.mouse_wy = max(0.0, min(ARENA_H, event.y / max(0.01, self.sy)))

    def _on_mouse_down(self, event):
        self._on_mouse_move(event)
        if self.canvas is not None:
            try:
                self.canvas.focus_set()
            except Exception:
                pass
        if self.mode == "idle" or self.game_over:
            self.start_singleplayer()
            return
        self.mouse_down = True

    def _on_mouse_up(self, _event):
        self.mouse_down = False

    def _on_mouse_wheel(self, event):
        if (self.app.active_tab != "minigames" or self.app.active_minigame != "arena") or self.mode == "idle":
            return
        delta = -1 if event.delta > 0 else 1
        self.cycle_weapon(delta)

    def _on_key_down(self, event):
        if (self.app.active_tab != "minigames" or self.app.active_minigame != "arena"):
            return
        # Nicht abfangen wenn Benutzer gerade in ein Textfeld tippt
        if isinstance(event.widget, tk.Entry):
            return
        k = (event.keysym or "").lower()
        self.keys_down.add(k)
        if k in ("1", "2", "3", "4", "5", "6"):
            self.select_weapon(int(k) - 1)
        elif k == "r":
            self.start_reload()
        elif k in ("space", "shift_l", "shift_r"):
            self.trigger_dash()
        elif k in ("p", "escape") and self.mode != "idle":
            self.paused = not self.paused

    def _on_key_up(self, event):
        k = (event.keysym or "").lower()
        self.keys_down.discard(k)

    def select_weapon(self, idx: int):
        idx = max(0, min(len(ARENA_WEAPONS) - 1, int(idx)))
        if self.me["weapon"] != idx:
            self.me["weapon"] = idx
            self.reload_until = 0.0
            self._update_weapon_bar_ui()

    def cycle_weapon(self, step: int):
        self.select_weapon((self.me["weapon"] + step) % len(ARENA_WEAPONS))

    def start_reload(self):
        w = ARENA_WEAPONS[self.me["weapon"]]
        now = time.perf_counter()
        if self.reload_until > now or self.ammo[self.me["weapon"]] >= w["mag"]:
            return
        self.reload_until = now + w["reload"]
        self._add_float(self.me["x"], self.me["y"] - 22, "Nachladen...", "#ffbe3b")

    def trigger_dash(self):
        if self.mode == "idle" or self.paused or not self.me["alive"]:
            return
        now = time.perf_counter()
        if now < self.dash_cd_until:
            return
        dx, dy = self._get_move_vector()
        if dx == 0.0 and dy == 0.0:
            dx = math.cos(self.me["aim"])
            dy = math.sin(self.me["aim"])
        self.dash_vx = dx * 640.0
        self.dash_vy = dy * 640.0
        self.dash_until = now + 0.18
        self.dash_cd_until = now + 1.65
        self.me["dashing"] = True
        self._spawn_particles(self.me["x"], self.me["y"], self.me["color"], 10, 140.0)

    def _get_move_vector(self):
        dx = 0.0
        dy = 0.0
        if "w" in self.keys_down or "up" in self.keys_down:
            dy -= 1.0
        if "s" in self.keys_down or "down" in self.keys_down:
            dy += 1.0
        if "a" in self.keys_down or "left" in self.keys_down:
            dx -= 1.0
        if "d" in self.keys_down or "right" in self.keys_down:
            dx += 1.0
        mag = math.hypot(dx, dy)
        if mag > 0.01:
            dx /= mag
            dy /= mag
        return dx, dy

    # ------------------------------------------------------------------
    # SPIEL-MODI STARTEN (SP, MP CO-OP, MP 1v1 PvP)
    # ------------------------------------------------------------------
    def _reset_world(self, mode: str, is_host: bool, partner_name: str = "Partner"):
        self.mode = mode
        self.is_host = is_host
        self.paused = False
        self.game_over = False
        self.winner_banner = ""
        self.wave = 1
        self.wave_clear_at = 0.0
        self.bullets.clear()
        self.enemies.clear()
        self.pickups.clear()
        self.particles.clear()
        self.float_texts.clear()
        self.beams.clear()
        self.shake = 0.0
        self.ammo = [w["mag"] for w in ARENA_WEAPONS]
        self.reload_until = 0.0
        self.overdrive_until = 0.0
        self.revive_progress = 0.0
        self.last_pickup_spawn = time.perf_counter()

        my_name = self.app.player_name_var.get().strip() or self.app.client_id_var.get()
        if mode == "sp":
            self.me = self._make_player(ARENA_W * 0.5, ARENA_H * 0.5, "#22d3ee", my_name)
            self.partner["active"] = False
            self._spawn_wave(1)
        elif mode == "coop":
            sx = 120.0 if is_host else (ARENA_W - 120.0)
            px = (ARENA_W - 120.0) if is_host else 120.0
            self.me = self._make_player(sx, ARENA_H * 0.5, "#22d3ee" if is_host else "#38e58d", my_name)
            self.partner = self._make_player(px, ARENA_H * 0.5, "#38e58d" if is_host else "#22d3ee", partner_name)
            self.partner["active"] = True
            self.partner_target_x, self.partner_target_y = px, ARENA_H * 0.5
            if is_host:
                self._spawn_wave(1)
        elif mode == "pvp":
            sx = 95.0 if is_host else (ARENA_W - 95.0)
            px = (ARENA_W - 95.0) if is_host else 95.0
            self.me = self._make_player(sx, ARENA_H * 0.5, "#22d3ee" if is_host else "#ff5c77", my_name)
            self.partner = self._make_player(px, ARENA_H * 0.5, "#ff5c77" if is_host else "#22d3ee", partner_name)
            self.partner["active"] = True
            self.partner_target_x, self.partner_target_y = px, ARENA_H * 0.5
            if is_host:
                self._spawn_pickup("medkit", ARENA_W * 0.5, 85.0)
                self._spawn_pickup("shield", ARENA_W * 0.5, ARENA_H - 85.0)

        self._update_weapon_bar_ui()
        if self.canvas is not None:
            try:
                self.canvas.focus_set()
            except Exception:
                pass
        self._ensure_loop()

    def start_singleplayer(self):
        self._reset_world("sp", True)
        self.app.set_status("Pix Arena Singleplayer gestartet! WASD = Bewegen, Maus = Zielen/Schiessen, 1-6 = Waffen, Space = Dash.", ok=True)

    def start_multiplayer(self, mp_mode: str):
        snap = self.app.pixweb.get_snapshot()
        if not snap["connected"]:
            self.app.open_pixweb_dialog()
            self.app.set_status("Bitte verbinde dich zuerst im Verbindungsportal (PIX-XXXX), um Multiplayer zu spielen!", error=True)
            return
        pname = snap.get("partner_name") or snap.get("partner_id") or "Partner"
        self._reset_world(mp_mode, is_host=True, partner_name=pname)
        self.app.pixweb.send_game_packet("GAME_START", {
            "mode": mp_mode,
            "host_id": snap["client_id"],
            "host_name": self.me["name"],
        })
        lbl = "CO-OP (Gemeinsam gegen Wellen)" if mp_mode == "coop" else "1v1 PvP Duell"
        self.app.set_status(f"Pix Arena Multiplayer {lbl} mit {snap['partner_id']} gestartet!", ok=True)

    def stop_game(self, notify_peer: bool = True):
        was_mp = self.mode in ("coop", "pvp")
        self.mode = "idle"
        self.paused = False
        self.mouse_down = False
        if notify_peer and was_mp:
            self.app.pixweb.send_game_packet("GAME_STOP", {})
        self._render()

    # ------------------------------------------------------------------
    # NETZWERK-EMPFANG VOM PIXNET VERBINDUNGSPORTAL!
    # ------------------------------------------------------------------
    def handle_network_packet(self, gtype: str, gdata: dict, from_id: str):
        if gtype == "GAME_START":
            mp_mode = gdata.get("mode", "coop")
            if mp_mode not in ("coop", "pvp"):
                mp_mode = "coop"
            hname = str(gdata.get("host_name", from_id or "Partner"))[:20]
            # Partner automatisch in den Pix Arena Tab holen!
            if (self.app.active_tab != "minigames" or self.app.active_minigame != "arena"):
                self.app.switch_game_tab("minigames", save=False); self.app.switch_minigame("arena")
            self._reset_world(mp_mode, is_host=False, partner_name=hname)
            lbl = "CO-OP" if mp_mode == "coop" else "1v1 PvP"
            self.app.set_status(f"🎮 {hname} hat Pix Arena {lbl} gestartet — du bist live dabei!", ok=True)

        elif gtype == "GAME_STOP":
            if self.mode in ("coop", "pvp"):
                self.mode = "idle"
                self.app.set_status("Multiplayer-Runde wurde vom Partner beendet.", ok=False)
                self._render()

        elif gtype == "GAME_STATE" and self.mode in ("coop", "pvp"):
            self.partner["active"] = True
            self.partner_target_x = float(gdata.get("x", self.partner["x"]))
            self.partner_target_y = float(gdata.get("y", self.partner["y"]))
            self.partner["aim"] = float(gdata.get("aim", 0.0))
            self.partner["hp"] = float(gdata.get("hp", 100.0))
            self.partner["max_hp"] = float(gdata.get("max_hp", 100.0))
            self.partner["shield"] = float(gdata.get("shield", 0.0))
            self.partner["weapon"] = int(gdata.get("weapon", 0)) % len(ARENA_WEAPONS)
            self.partner["alive"] = bool(gdata.get("alive", True))
            self.partner["score"] = int(gdata.get("score", 0))
            self.partner["kills"] = int(gdata.get("kills", 0))
            self.partner["dashing"] = bool(gdata.get("dashing", False))

        elif gtype == "GAME_SHOOT" and self.mode in ("coop", "pvp"):
            w_idx = int(gdata.get("w", 0)) % len(ARENA_WEAPONS)
            sx = float(gdata.get("x", self.partner["x"]))
            sy = float(gdata.get("y", self.partner["y"]))
            ang = float(gdata.get("ang", 0.0))
            self._spawn_weapon_projectiles(w_idx, sx, sy, ang, owner="partner")

        elif gtype == "GAME_ENEMIES" and self.mode in ("coop", "pvp") and not self.is_host:
            self.wave = int(gdata.get("wave", self.wave))
            raw_e = gdata.get("enemies")
            if isinstance(raw_e, list):
                self.enemies = [
                    {
                        "id": int(e["id"]), "kind": str(e["k"]),
                        "x": float(e["x"]), "y": float(e["y"]),
                        "hp": float(e["hp"]), "max_hp": float(e["mhp"]),
                        "speed": float(e.get("sp", 80)), "radius": float(e.get("r", 15)),
                        "color": str(e.get("c", "#ff5c77")), "shoot_cd": 99.0,
                        "stun_until": 0.0, "score": int(e.get("sc", 50)),
                    }
                    for e in raw_e
                ]
            raw_p = gdata.get("pickups")
            if isinstance(raw_p, list):
                self.pickups = [
                    {"id": int(p["id"]), "kind": str(p["k"]), "x": float(p["x"]), "y": float(p["y"]), "color": str(p["c"]), "label": str(p["l"])}
                    for p in raw_p
                ]

        elif gtype == "GAME_HIT" and self.mode in ("coop", "pvp"):
            kind = gdata.get("kind", "")
            dmg = float(gdata.get("dmg", 0))
            if kind == "enemy" and self.is_host:
                eid = int(gdata.get("eid", -1))
                for en in self.enemies:
                    if en["id"] == eid:
                        en["hp"] -= dmg
                        self._spawn_particles(en["x"], en["y"], en["color"], 5, 110.0)
                        if en["hp"] <= 0:
                            self._on_enemy_killed(en, by_partner=True)
                        break
            elif kind == "pvp_player" and self.mode == "pvp" and self.me["alive"]:
                self._damage_local_player(dmg, from_pvp=True)
            elif kind == "revive" and self.mode == "coop" and not self.me["alive"]:
                self.me["alive"] = True
                self.me["hp"] = 70.0
                self.me["shield"] = 25.0
                self._add_float(self.me["x"], self.me["y"] - 24, "WIEDERBELEBT!", "#38e58d")
                self._spawn_particles(self.me["x"], self.me["y"], "#38e58d", 16, 170.0)
            elif kind == "pickup_taken" and self.is_host:
                pid = int(gdata.get("pid", -1))
                self.pickups = [p for p in self.pickups if p["id"] != pid]

    # ------------------------------------------------------------------
    # WELLEN, GEGNER, PICKUPS & WAFFEN-PHYSIK
    # ------------------------------------------------------------------
    def _spawn_wave(self, wave_num: int):
        self.wave = wave_num
        base_count = 4 + wave_num * 2 + (2 if self.mode == "coop" else 0)
        self._add_float(ARENA_W * 0.5, 68.0, f"WELLE {wave_num}!", "#ffbe3b")

        for i in range(base_count):
            edge = random.randint(0, 3)
            if edge == 0:
                ex, ey = random.uniform(40, ARENA_W - 40), 26.0
            elif edge == 1:
                ex, ey = random.uniform(40, ARENA_W - 40), ARENA_H - 26.0
            elif edge == 2:
                ex, ey = 26.0, random.uniform(40, ARENA_H - 40)
            else:
                ex, ey = ARENA_W - 26.0, random.uniform(40, ARENA_H - 40)

            roll = random.random()
            if wave_num >= 3 and roll < 0.22:
                kind, hp, spd, rad, col, sc = "tank", 110 + wave_num * 22, 62.0, 19.0, "#f97316", 120
            elif wave_num >= 2 and roll < 0.52:
                kind, hp, spd, rad, col, sc = "shooter", 48 + wave_num * 10, 88.0, 14.0, "#c084fc", 80
            else:
                kind, hp, spd, rad, col, sc = "runner", 32 + wave_num * 8, 125.0 + min(45.0, wave_num * 4.0), 12.0, "#ff5c77", 50

            self.enemies.append({
                "id": self.next_enemy_id, "kind": kind, "x": ex, "y": ey,
                "hp": float(hp), "max_hp": float(hp), "speed": spd, "radius": rad,
                "color": col, "shoot_cd": random.uniform(1.2, 2.6), "stun_until": 0.0, "score": sc,
            })
            self.next_enemy_id += 1

        # Alle 3 Wellen ein riesiger Neon-Boss!
        if wave_num % 3 == 0:
            boss_hp = 380.0 + wave_num * 120.0
            self.enemies.append({
                "id": self.next_enemy_id, "kind": "boss", "x": ARENA_W * 0.5, "y": 42.0,
                "hp": boss_hp, "max_hp": boss_hp, "speed": 68.0, "radius": 28.0,
                "color": "#ff2255", "shoot_cd": 1.4, "stun_until": 0.0, "score": 500,
            })
            self.next_enemy_id += 1
            self._add_float(ARENA_W * 0.5, 98.0, "⚠ MEGA-BOSS ERSCHIENEN! ⚠", "#ff3b3b")

    def _spawn_pickup(self, kind: str, x: float, y: float):
        meta = {
            "medkit": ("#38e58d", "+HP"),
            "shield": ("#22d3ee", "+SHD"),
            "overdrive": ("#ffbe3b", "2x!"),
        }.get(kind, ("#38e58d", "+HP"))
        self.pickups.append({
            "id": self.next_pickup_id, "kind": kind, "x": x, "y": y,
            "color": meta[0], "label": meta[1],
        })
        self.next_pickup_id += 1

    def _circle_hits_wall(self, x: float, y: float, r: float) -> bool:
        if x - r < 10 or x + r > ARENA_W - 10 or y - r < 10 or y + r > ARENA_H - 10:
            return True
        for x1, y1, x2, y2 in ARENA_WALLS:
            cx = max(x1, min(x, x2))
            cy = max(y1, min(y, y2))
            if (x - cx) ** 2 + (y - cy) ** 2 < r * r:
                return True
        return False

    def _move_with_walls(self, x: float, y: float, dx: float, dy: float, r: float):
        nx = x + dx
        if not self._circle_hits_wall(nx, y, r):
            x = nx
        ny = y + dy
        if not self._circle_hits_wall(x, ny, r):
            y = ny
        return x, y

    def _spawn_weapon_projectiles(self, w_idx: int, sx: float, sy: float, ang: float, owner: str):
        w = ARENA_WEAPONS[w_idx]
        muzzle_x = sx + math.cos(ang) * 20.0
        muzzle_y = sy + math.sin(ang) * 20.0
        self._spawn_particles(muzzle_x, muzzle_y, w["color"], 4, 120.0)
        for _ in range(w["pellets"]):
            a = ang + random.uniform(-w["spread"], w["spread"])
            self.bullets.append({
                "x": muzzle_x, "y": muzzle_y,
                "vx": math.cos(a) * w["speed"], "vy": math.sin(a) * w["speed"],
                "dmg": float(w["dmg"]), "color": w["color"], "owner": owner,
                "radius": w["radius"], "pierce": w["pierce"], "splash": w["splash"],
                "chain": w["chain"], "hit_ids": set(), "life": 1.6,
            })

    def _fire_local_weapon(self, now: float):
        w_idx = self.me["weapon"]
        w = ARENA_WEAPONS[w_idx]
        if self.reload_until > now:
            return
        rate = w["fire_rate"] * (0.52 if now < self.overdrive_until else 1.0)
        if now - self.last_shot_at < rate:
            return
        if self.ammo[w_idx] <= 0:
            self.start_reload()
            return

        self.last_shot_at = now
        self.ammo[w_idx] -= 1
        ang = self.me["aim"]
        self._spawn_weapon_projectiles(w_idx, self.me["x"], self.me["y"], ang, owner="me")
        if w["id"] in ("shotgun", "rpg", "sniper"):
            self.shake = min(9.0, self.shake + (5.0 if w["id"] == "rpg" else 2.5))
        if self.mode in ("coop", "pvp"):
            self.app.pixweb.send_game_packet("GAME_SHOOT", {
                "w": w_idx, "x": round(self.me["x"], 1), "y": round(self.me["y"], 1), "ang": round(ang, 3)
            })
        if self.ammo[w_idx] <= 0:
            self.start_reload()

    def _spawn_particles(self, x: float, y: float, color: str, count: int, speed: float):
        for _ in range(count):
            a = random.uniform(0, math.tau)
            sp = random.uniform(speed * 0.25, speed)
            life = random.uniform(0.18, 0.45)
            self.particles.append({
                "x": x, "y": y, "vx": math.cos(a) * sp, "vy": math.sin(a) * sp,
                "color": color, "size": random.uniform(2.0, 4.8), "life": life, "max_life": life,
            })

    def _add_float(self, x: float, y: float, text: str, color: str):
        self.float_texts.append({"x": x, "y": y, "text": text, "color": color, "life": 0.85})

    def _damage_local_player(self, dmg: float, from_pvp: bool = False):
        now = time.perf_counter()
        if not self.me["alive"] or now < self.dash_until:
            return
        rem = dmg
        if self.me["shield"] > 0:
            absorbed = min(self.me["shield"], rem)
            self.me["shield"] -= absorbed
            rem -= absorbed
        if rem > 0:
            self.me["hp"] = max(0.0, self.me["hp"] - rem)
        self.shake = min(10.0, self.shake + 4.0)
        self._spawn_particles(self.me["x"], self.me["y"], "#ff5c77", 8, 160.0)
        self._add_float(self.me["x"], self.me["y"] - 18, f"-{int(dmg)}", "#ff5c77")

        if self.me["hp"] <= 0:
            self.me["alive"] = False
            self._spawn_particles(self.me["x"], self.me["y"], "#ff3b3b", 22, 220.0)
            if self.mode == "sp":
                self.game_over = True
                self._save_highscore()
            elif self.mode == "pvp":
                self.me["respawn_at"] = now + 2.4
                self._add_float(self.me["x"], self.me["y"] - 32, "KO! Respawn in 2.4s", "#ffbe3b")
            elif self.mode == "coop":
                self._add_float(self.me["x"], self.me["y"] - 32, "AM BODEN! Partner kann dich heilen!", "#ffbe3b")

    def _on_enemy_killed(self, en: dict, by_partner: bool = False):
        self._spawn_particles(en["x"], en["y"], en["color"], 16 if en["kind"] != "boss" else 34, 210.0)
        if not by_partner:
            self.me["score"] += en["score"]
            self.me["kills"] += 1
            self._add_float(en["x"], en["y"] - 16, f"+{en['score']}", "#38e58d")
        if self.is_host and random.random() < (0.85 if en["kind"] == "boss" else 0.16):
            pkind = random.choice(["medkit", "shield", "overdrive"])
            self._spawn_pickup(pkind, en["x"], en["y"])

    def _save_highscore(self):
        best_s = int(self.app.config.get("arena_highscore", 0))
        best_w = int(self.app.config.get("arena_best_wave", 1))
        if self.me["score"] > best_s:
            self.app.config["arena_highscore"] = int(self.me["score"])
        if self.wave > best_w:
            self.app.config["arena_best_wave"] = int(self.wave)
        self.app.save_config()

    # ------------------------------------------------------------------
    # HAUPTSCHLEIFE (60 FPS UPDATE + RENDER + MULTIPLAYER SYNC)
    # ------------------------------------------------------------------
    def _ensure_loop(self):
        if not self.loop_scheduled:
            self.loop_scheduled = True
            self.last_frame_t = time.perf_counter()
            self.app.root.after(18, self._tick_loop)

    def _tick_loop(self):
        self.loop_scheduled = False
        if self.app._closing:
            return
        now = time.perf_counter()
        dt = min(0.05, max(0.005, now - self.last_frame_t))
        self.last_frame_t = now

        # Schneller MP-Paket-Empfang (auch wenn noch ein anderer Tab offen ist, damit GAME_START sofort greift!)
        try:
            q = self.app._pixweb_event_queue
            if q:
                keep = []
                while q:
                    ev_k, ev_p = q.pop(0)
                    if ev_k == "game_pkt":
                        gt = ev_p.get("gtype", "")
                        if gt.startswith("FPS_") and hasattr(self.app, "fps_game"):
                            self.app.fps_game.handle_network_packet(gt, ev_p.get("gdata", {}), ev_p.get("from", ""))
                        else:
                            self.handle_network_packet(gt, ev_p.get("gdata", {}), ev_p.get("from", ""))
                    else:
                        keep.append((ev_k, ev_p))
                if keep:
                    q[:0] = keep
        except Exception:
            pass

        if (self.app.active_tab == "minigames" and self.app.active_minigame == "arena") and not self.app.window_hidden_to_tray:
            if self.mode != "idle" and not self.paused and not self.game_over:
                self._update(dt, now)
            self._render()
            delay = 16 if self.mode != "idle" else 120
        else:
            delay = 220

        self.loop_scheduled = True
        self.app.root.after(delay, self._tick_loop)

    def _update(self, dt: float, now: float):
        # 1. Nachladen fertig?
        if self.reload_until > 0 and now >= self.reload_until:
            self.reload_until = 0.0
            self.ammo[self.me["weapon"]] = ARENA_WEAPONS[self.me["weapon"]]["mag"]

        # 2. PvP Respawn
        if self.mode == "pvp" and not self.me["alive"] and now >= self.me["respawn_at"]:
            self.me["alive"] = True
            self.me["hp"] = 100.0
            self.me["shield"] = 40.0
            self.me["x"] = 95.0 if self.is_host else (ARENA_W - 95.0)
            self.me["y"] = random.uniform(90.0, ARENA_H - 90.0)
            self._spawn_particles(self.me["x"], self.me["y"], self.me["color"], 14, 150.0)

        # 3. Lokale Bewegung + Zielen + Schiessen
        if self.me["alive"]:
            self.me["aim"] = math.atan2(self.mouse_wy - self.me["y"], self.mouse_wx - self.me["x"])
            if now < self.dash_until:
                self.me["dashing"] = True
                self.me["x"], self.me["y"] = self._move_with_walls(self.me["x"], self.me["y"], self.dash_vx * dt, self.dash_vy * dt, 14.0)
                if random.random() < 0.65:
                    self._spawn_particles(self.me["x"], self.me["y"], self.me["color"], 1, 40.0)
            else:
                self.me["dashing"] = False
                dx, dy = self._get_move_vector()
                spd = 235.0 * (1.22 if now < self.overdrive_until else 1.0)
                self.me["x"], self.me["y"] = self._move_with_walls(self.me["x"], self.me["y"], dx * spd * dt, dy * spd * dt, 14.0)

            # Leichte Schild-Regeneration im Frieden
            if self.me["shield"] < self.me["max_shield"]:
                self.me["shield"] = min(self.me["max_shield"], self.me["shield"] + 2.2 * dt)

            if self.mouse_down:
                self._fire_local_weapon(now)

        # 4. Partner interpolieren + Co-op Wiederbelebung
        if self.partner["active"]:
            self.partner["x"] += (self.partner_target_x - self.partner["x"]) * min(1.0, dt * 14.0)
            self.partner["y"] += (self.partner_target_y - self.partner["y"]) * min(1.0, dt * 14.0)
            if self.mode == "coop":
                if self.me["alive"] and not self.partner["alive"]:
                    if math.hypot(self.me["x"] - self.partner["x"], self.me["y"] - self.partner["y"]) < 52.0:
                        self.revive_progress += dt
                        if self.revive_progress >= 2.0:
                            self.revive_progress = 0.0
                            self.app.pixweb.send_game_packet("GAME_HIT", {"kind": "revive", "dmg": 0})
                            self._add_float(self.partner["x"], self.partner["y"] - 24, "PARTNER GEHEILT!", "#38e58d")
                    else:
                        self.revive_progress = max(0.0, self.revive_progress - dt)
                elif not self.me["alive"] and not self.partner["alive"]:
                    self.game_over = True
                    self._save_highscore()

        # 5. Pickups einsammeln & im PvP nachspawnen
        if self.me["alive"]:
            for pk in list(self.pickups):
                if math.hypot(self.me["x"] - pk["x"], self.me["y"] - pk["y"]) < 26.0:
                    if pk["kind"] == "medkit":
                        self.me["hp"] = min(self.me["max_hp"], self.me["hp"] + 38.0)
                        self._add_float(pk["x"], pk["y"] - 14, "+38 HP", "#38e58d")
                    elif pk["kind"] == "shield":
                        self.me["shield"] = min(self.me["max_shield"], self.me["shield"] + 40.0)
                        self._add_float(pk["x"], pk["y"] - 14, "+40 SCHILD", "#22d3ee")
                    elif pk["kind"] == "overdrive":
                        self.overdrive_until = now + 7.5
                        self._add_float(pk["x"], pk["y"] - 14, "⚡ 2x OVERDRIVE!", "#ffbe3b")
                    self._spawn_particles(pk["x"], pk["y"], pk["color"], 12, 130.0)
                    self.pickups.remove(pk)
                    if self.mode in ("coop", "pvp") and not self.is_host:
                        self.app.pixweb.send_game_packet("GAME_HIT", {"kind": "pickup_taken", "pid": pk["id"]})

        if self.mode == "pvp" and self.is_host and len(self.pickups) < 2 and (now - self.last_pickup_spawn) > 10.0:
            self.last_pickup_spawn = now
            self._spawn_pickup(random.choice(["medkit", "shield", "overdrive"]), ARENA_W * 0.5, random.choice([85.0, ARENA_H - 85.0]))

        # 6. Gegner-KI (Host-authoritative in SP & Co-op)
        if self.mode in ("sp", "coop") and self.is_host:
            targets = []
            if self.me["alive"]:
                targets.append(("me", self.me["x"], self.me["y"]))
            if self.mode == "coop" and self.partner["active"] and self.partner["alive"]:
                targets.append(("partner", self.partner["x"], self.partner["y"]))

            for en in list(self.enemies):
                if en["hp"] <= 0:
                    continue
                if not targets:
                    continue
                t_who, tx, ty = min(targets, key=lambda t: (t[1] - en["x"]) ** 2 + (t[2] - en["y"]) ** 2)
                dist = max(1.0, math.hypot(tx - en["x"], ty - en["y"]))
                spd_mult = 0.32 if now < en["stun_until"] else 1.0
                vx = ((tx - en["x"]) / dist) * en["speed"] * spd_mult
                vy = ((ty - en["y"]) / dist) * en["speed"] * spd_mult
                en["x"], en["y"] = self._move_with_walls(en["x"], en["y"], vx * dt, vy * dt, en["radius"])

                # Kontakt-Schaden am lokalen Spieler
                if self.me["alive"] and math.hypot(self.me["x"] - en["x"], self.me["y"] - en["y"]) < (en["radius"] + 14.0):
                    self._damage_local_player((28.0 if en["kind"] == "boss" else 16.0) * dt * 2.2)

                # Fernkampf-Gegner & Boss-Salven
                if en["kind"] in ("shooter", "boss"):
                    en["shoot_cd"] -= dt
                    if en["shoot_cd"] <= 0:
                        en["shoot_cd"] = 1.65 if en["kind"] == "boss" else 2.25
                        base_a = math.atan2(ty - en["y"], tx - en["x"])
                        angles = [base_a - 0.25, base_a, base_a + 0.25] if en["kind"] == "boss" else [base_a]
                        for ba in angles:
                            self.bullets.append({
                                "x": en["x"], "y": en["y"],
                                "vx": math.cos(ba) * 290.0, "vy": math.sin(ba) * 290.0,
                                "dmg": 14.0 if en["kind"] == "boss" else 10.0,
                                "color": "#ff3b7f", "owner": "enemy", "radius": 5,
                                "pierce": False, "splash": 0.0, "chain": 0, "hit_ids": set(), "life": 2.6,
                            })

            self.enemies = [e for e in self.enemies if e["hp"] > 0]
            if len(self.enemies) == 0:
                if self.wave_clear_at == 0.0:
                    self.wave_clear_at = now + 2.2
                    self._add_float(ARENA_W * 0.5, ARENA_H * 0.45, f"WELLE {self.wave} GESCHAFFT!", "#38e58d")
                elif now >= self.wave_clear_at:
                    self.wave_clear_at = 0.0
                    self._spawn_wave(self.wave + 1)

        # 7. Projektile bewegen & Treffer auswerten
        new_bullets = []
        for b in self.bullets:
            b["life"] -= dt
            if b["life"] <= 0:
                continue
            ox, oy = b["x"], b["y"]
            b["x"] += b["vx"] * dt
            b["y"] += b["vy"] * dt

            if self._circle_hits_wall(b["x"], b["y"], b["radius"]):
                if b["splash"] > 0:
                    self._trigger_explosion(b)
                else:
                    self._spawn_particles(b["x"], b["y"], b["color"], 4, 90.0)
                continue

            if b["pierce"]:
                self.beams.append({"x1": ox, "y1": oy, "x2": b["x"], "y2": b["y"], "color": b["color"], "width": 3, "life": 0.14})

            consumed = False
            # Treffer gegen Gegner (SP & Co-op)
            if b["owner"] in ("me", "partner") and self.mode in ("sp", "coop"):
                for en in list(self.enemies):
                    if en["hp"] <= 0 or en["id"] in b["hit_ids"]:
                        continue
                    if math.hypot(b["x"] - en["x"], b["y"] - en["y"]) <= (en["radius"] + b["radius"]):
                        b["hit_ids"].add(en["id"])
                        if b["splash"] > 0:
                            self._trigger_explosion(b)
                            consumed = True
                            break
                        self._apply_bullet_hit_enemy(b, en, now)
                        if b["chain"] > 0:
                            self._trigger_chain_lightning(b, en, now)
                        if not b["pierce"]:
                            consumed = True
                            break

            # Treffer im 1v1 PvP
            if not consumed and self.mode == "pvp":
                if b["owner"] == "me" and self.partner["active"] and self.partner["alive"]:
                    if math.hypot(b["x"] - self.partner["x"], b["y"] - self.partner["y"]) <= (15.0 + b["radius"]):
                        if b["splash"] > 0:
                            self._trigger_explosion(b)
                        else:
                            self.app.pixweb.send_game_packet("GAME_HIT", {"kind": "pvp_player", "dmg": b["dmg"]})
                            self._spawn_particles(b["x"], b["y"], b["color"], 10, 150.0)
                            self._add_float(self.partner["x"], self.partner["y"] - 20, f"-{int(b['dmg'])}", b["color"])
                            if self.partner["hp"] + self.partner["shield"] <= b["dmg"]:
                                self.me["kills"] += 1
                                self.me["score"] += 100
                        consumed = True
                elif b["owner"] == "partner" and self.me["alive"]:
                    if math.hypot(b["x"] - self.me["x"], b["y"] - self.me["y"]) <= (15.0 + b["radius"]):
                        self._spawn_particles(b["x"], b["y"], b["color"], 8, 130.0)
                        consumed = True

            # Gegner-Schuesse auf lokalen Spieler
            if not consumed and b["owner"] == "enemy" and self.me["alive"]:
                if math.hypot(b["x"] - self.me["x"], b["y"] - self.me["y"]) <= (14.0 + b["radius"]):
                    self._damage_local_player(b["dmg"])
                    consumed = True

            if not consumed:
                new_bullets.append(b)
        self.bullets = new_bullets
        if self.is_host:
            self.enemies = [e for e in self.enemies if e["hp"] > 0]

        # 8. Partikel, Blitze, Texte & Screen-Shake abklingen lassen
        self.particles = [p for p in self.particles if (p["life"] - dt) > 0]
        for p in self.particles:
            p["life"] -= dt
            p["x"] += p["vx"] * dt
            p["y"] += p["vy"] * dt
            p["vx"] *= 0.94
            p["vy"] *= 0.94

        self.beams = [bm for bm in self.beams if (bm["life"] - dt) > 0]
        for bm in self.beams:
            bm["life"] -= dt

        self.float_texts = [ft for ft in self.float_texts if (ft["life"] - dt) > 0]
        for ft in self.float_texts:
            ft["life"] -= dt
            ft["y"] -= 26.0 * dt

        self.shake = max(0.0, self.shake - 22.0 * dt)

        # 9. Multiplayer Netzwerk-Sync ueber PixNet!
        if self.mode in ("coop", "pvp"):
            if (now - self.last_net_state_t) >= 0.06:
                self.last_net_state_t = now
                self.app.pixweb.send_game_packet("GAME_STATE", {
                    "x": round(self.me["x"], 1), "y": round(self.me["y"], 1),
                    "aim": round(self.me["aim"], 3), "hp": round(self.me["hp"], 1),
                    "max_hp": self.me["max_hp"], "shield": round(self.me["shield"], 1),
                    "weapon": self.me["weapon"], "alive": self.me["alive"],
                    "score": self.me["score"], "kills": self.me["kills"],
                    "dashing": self.me["dashing"],
                })
            if self.is_host and (now - self.last_net_enemies_t) >= 0.11:
                self.last_net_enemies_t = now
                self.app.pixweb.send_game_packet("GAME_ENEMIES", {
                    "wave": self.wave,
                    "enemies": [
                        {
                            "id": e["id"], "k": e["kind"], "x": round(e["x"], 1), "y": round(e["y"], 1),
                            "hp": round(e["hp"], 1), "mhp": round(e["max_hp"], 1),
                            "r": e["radius"], "c": e["color"], "sc": e["score"],
                        }
                        for e in self.enemies[:28]
                    ],
                    "pickups": [
                        {"id": p["id"], "k": p["kind"], "x": round(p["x"], 1), "y": round(p["y"], 1), "c": p["color"], "l": p["label"]}
                        for p in self.pickups[:8]
                    ],
                })

    def _apply_bullet_hit_enemy(self, b: dict, en: dict, now: float):
        if b["owner"] == "me":
            if self.is_host:
                en["hp"] -= b["dmg"]
                if en["hp"] <= 0:
                    self._on_enemy_killed(en, by_partner=False)
            else:
                en["hp"] -= b["dmg"]
                self.app.pixweb.send_game_packet("GAME_HIT", {"kind": "enemy", "eid": en["id"], "dmg": b["dmg"]})
                if en["hp"] <= 0:
                    self.me["score"] += en["score"]
                    self.me["kills"] += 1
            self._add_float(en["x"], en["y"] - 14, f"-{int(b['dmg'])}", b["color"])
        self._spawn_particles(b["x"], b["y"], b["color"], 6, 120.0)

    def _trigger_explosion(self, b: dict):
        rad = b["splash"]
        self.shake = min(11.0, self.shake + 6.5)
        self._spawn_particles(b["x"], b["y"], "#ff5c77", 20, 240.0)
        self._spawn_particles(b["x"], b["y"], "#ffbe3b", 14, 180.0)
        if b["owner"] == "me":
            if self.mode in ("sp", "coop"):
                for en in list(self.enemies):
                    if en["hp"] <= 0:
                        continue
                    d = math.hypot(en["x"] - b["x"], en["y"] - b["y"])
                    if d <= rad + en["radius"]:
                        dmg = b["dmg"] * max(0.35, 1.0 - (d / (rad + 25.0)) * 0.65)
                        self._apply_bullet_hit_enemy({"owner": "me", "dmg": dmg, "color": "#ffbe3b", "x": en["x"], "y": en["y"]}, en, time.perf_counter())
            elif self.mode == "pvp" and self.partner["active"] and self.partner["alive"]:
                d = math.hypot(self.partner["x"] - b["x"], self.partner["y"] - b["y"])
                if d <= rad + 15.0:
                    dmg = b["dmg"] * max(0.35, 1.0 - (d / (rad + 25.0)) * 0.65)
                    self.app.pixweb.send_game_packet("GAME_HIT", {"kind": "pvp_player", "dmg": dmg})
                    self._add_float(self.partner["x"], self.partner["y"] - 20, f"-{int(dmg)} 💥", "#ffbe3b")

    def _trigger_chain_lightning(self, b: dict, first_en: dict, now: float):
        first_en["stun_until"] = now + 1.4
        prev = first_en
        used = {first_en["id"]}
        for _ in range(b["chain"]):
            best = None
            best_d = 155.0
            for en in self.enemies:
                if en["hp"] <= 0 or en["id"] in used:
                    continue
                d = math.hypot(en["x"] - prev["x"], en["y"] - prev["y"])
                if d < best_d:
                    best_d = d
                    best = en
            if not best:
                break
            used.add(best["id"])
            best["stun_until"] = now + 1.4
            self.beams.append({"x1": prev["x"], "y1": prev["y"], "x2": best["x"], "y2": best["y"], "color": "#c084fc", "width": 3, "life": 0.22})
            self._apply_bullet_hit_enemy({"owner": b["owner"], "dmg": b["dmg"] * 0.65, "color": "#c084fc", "x": best["x"], "y": best["y"]}, best, now)
            prev = best

    # ------------------------------------------------------------------
    # NEON RENDERING (60 FPS TKINTER CANVAS)
    # ------------------------------------------------------------------
    def _render(self):
        c = self.canvas
        if c is None:
            return
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return

        c.delete("all")
        sx, sy = self.sx, self.sy
        ox = random.uniform(-self.shake, self.shake) if self.shake > 0.3 else 0.0
        oy = random.uniform(-self.shake, self.shake) if self.shake > 0.3 else 0.0

        def tx(x): return x * sx + ox
        def ty(y): return y * sy + oy

        # Hintergrund + dezentes Cyber-Gitter
        c.create_rectangle(0, 0, self.cw, self.ch, fill="#0b0618", outline="")
        for gx in range(60, int(ARENA_W), 60):
            c.create_line(tx(gx), 0, tx(gx), self.ch, fill="#160c2e", width=1)
        for gy in range(60, int(ARENA_H), 60):
            c.create_line(0, ty(gy), self.cw, ty(gy), fill="#160c2e", width=1)
        c.create_rectangle(tx(8), ty(8), tx(ARENA_W - 8), ty(ARENA_H - 8), outline="#3a1d6e", width=2)

        # Neon-Deckungen
        for x1, y1, x2, y2 in ARENA_WALLS:
            c.create_rectangle(tx(x1), ty(y1), tx(x2), ty(y2), fill="#1c1038", outline="#7c3aed", width=2)

        # Pickups
        for pk in self.pickups:
            px, py = tx(pk["x"]), ty(pk["y"])
            r = 11 * min(sx, sy)
            c.create_oval(px - r, py - r, px + r, py + r, fill="#110822", outline=pk["color"], width=2)
            c.create_text(px, py, text=pk["label"], fill=pk["color"], font=("Segoe UI", 7, "bold"))

        # Blitze / Railgun-Strahlen
        for bm in self.beams:
            c.create_line(tx(bm["x1"]), ty(bm["y1"]), tx(bm["x2"]), ty(bm["y2"]), fill=bm["color"], width=bm["width"])

        # Gegner
        for en in self.enemies:
            ex, ey = tx(en["x"]), ty(en["y"])
            er = en["radius"] * min(sx, sy)
            c.create_oval(ex - er, ey - er, ex + er, ey + er, fill="#240b1d" if en["kind"] != "boss" else "#3a0719", outline=en["color"], width=3 if en["kind"] == "boss" else 2)
            if en["kind"] == "boss":
                c.create_text(ex, ey, text="BOSS", fill="#ffffff", font=("Segoe UI", 8, "bold"))
            # HP-Balken
            bw = max(24, er * 2.2)
            ratio = max(0.0, min(1.0, en["hp"] / max(1.0, en["max_hp"])))
            c.create_rectangle(ex - bw * 0.5, ey - er - 9, ex + bw * 0.5, ey - er - 4, fill="#1a0c2e", outline="")
            c.create_rectangle(ex - bw * 0.5, ey - er - 9, ex - bw * 0.5 + bw * ratio, ey - er - 4, fill=en["color"], outline="")

        # Spieler zeichnen (Partner + Du)
        players_to_draw = []
        if self.partner["active"]:
            players_to_draw.append(self.partner)
        if self.mode != "idle":
            players_to_draw.append(self.me)

        for pl in players_to_draw:
            px, py = tx(pl["x"]), ty(pl["y"])
            pr = 14.0 * min(sx, sy)
            w_col = ARENA_WEAPONS[pl["weapon"]]["color"]
            if pl["alive"]:
                # Schild-Ring
                if pl["shield"] > 2:
                    sr = pr + 4
                    c.create_oval(px - sr, py - sr, px + sr, py + sr, outline="#22d3ee", width=1, dash=(3, 2))
                # Koerper
                c.create_oval(px - pr, py - pr, px + pr, py + pr, fill="#111a2e", outline=pl["color"], width=3)
                # Waffen-Lauf in Zielrichtung
                gx2 = px + math.cos(pl["aim"]) * (pr + 10)
                gy2 = py + math.sin(pl["aim"]) * (pr + 10)
                c.create_line(px, py, gx2, gy2, fill=w_col, width=4)
                # HP-Balken + Name
                bw = 34
                hp_r = max(0.0, min(1.0, pl["hp"] / max(1.0, pl["max_hp"])))
                c.create_rectangle(px - bw / 2, py - pr - 11, px + bw / 2, py - pr - 6, fill="#1a0c2e", outline="")
                c.create_rectangle(px - bw / 2, py - pr - 11, px - bw / 2 + bw * hp_r, py - pr - 6, fill="#38e58d" if hp_r > 0.35 else "#ff3b3b", outline="")
                c.create_text(px, py - pr - 18, text=pl["name"][:14], fill=pl["color"], font=("Segoe UI", 8, "bold"))
            else:
                c.create_oval(px - pr, py - pr, px + pr, py + pr, fill="#240b14", outline="#ff5c77", width=2, dash=(4, 3))
                c.create_text(px, py, text="✖", fill="#ff5c77", font=("Segoe UI", 11, "bold"))
                if self.mode == "coop" and pl is self.partner:
                    c.create_text(px, py - pr - 14, text="Zum Heilen herkommen!", fill="#38e58d", font=("Segoe UI", 8, "bold"))

        # Projektile
        for b in self.bullets:
            bx, by = tx(b["x"]), ty(b["y"])
            br = b["radius"] * min(sx, sy)
            c.create_oval(bx - br, by - br, bx + br, by + br, fill=b["color"], outline="#ffffff", width=1)

        # Partikel
        for p in self.particles:
            px, py = tx(p["x"]), ty(p["y"])
            sz = p["size"] * max(0.25, p["life"] / p["max_life"])
            c.create_oval(px - sz, py - sz, px + sz, py + sz, fill=p["color"], outline="")

        # Schwebende Schadens- & Info-Texte
        for ft in self.float_texts:
            c.create_text(tx(ft["x"]), ty(ft["y"]), text=ft["text"], fill=ft["color"], font=("Segoe UI", 9, "bold"))

        # Fadenkreuz im Spiel
        if self.mode != "idle" and not self.paused and not self.game_over:
            mx, my = tx(self.mouse_wx), ty(self.mouse_wy)
            wc = ARENA_WEAPONS[self.me["weapon"]]["color"]
            c.create_oval(mx - 8, my - 8, mx + 8, my + 8, outline=wc, width=1)
            c.create_line(mx - 12, my, mx - 4, my, fill=wc, width=1)
            c.create_line(mx + 4, my, mx + 12, my, fill=wc, width=1)
            c.create_line(mx, my - 12, mx, my - 4, fill=wc, width=1)
            c.create_line(mx, my + 4, mx, my + 12, fill=wc, width=1)

        # In-Canvas HUD oben links & oben rechts
        if self.mode != "idle":
            w = ARENA_WEAPONS[self.me["weapon"]]
            now = time.perf_counter()
            reloading = self.reload_until > now
            ammo_txt = "NACHLADEN..." if reloading else f"{self.ammo[self.me['weapon']]} / {w['mag']}"
            dash_ok = now >= self.dash_cd_until
            od_txt = "  •  ⚡ 2x OVERDRIVE!" if now < self.overdrive_until else ""
            c.create_rectangle(10, 10, 355, 52, fill="#110824", outline="#3c1f75", width=1)
            c.create_text(
                20, 23, anchor="w",
                text=f"HP: {int(self.me['hp'])}  |  Schild: {int(self.me['shield'])}  |  Waffe: {w['name']} ({ammo_txt})",
                fill="#f7f2ff", font=("Segoe UI", 8, "bold")
            )
            c.create_text(
                20, 40, anchor="w",
                text=f"Dash [Space]: {'BEREIT' if dash_ok else 'Laedt...'}{od_txt}",
                fill="#38e58d" if dash_ok else "#ffbe3b", font=("Segoe UI", 8, "bold")
            )

            mode_lbl = "SINGLEPLAYER" if self.mode == "sp" else ("MP CO-OP" if self.mode == "coop" else "MP 1v1 PvP")
            right_txt = (
                f"{mode_lbl}  •  Du {self.me['kills']} : {self.partner['kills']} {self.partner['name']}"
                if self.mode == "pvp"
                else f"{mode_lbl}  •  Welle {self.wave}  •  Score: {self.me['score']}"
            )
            c.create_rectangle(self.cw - 310, 10, self.cw - 10, 38, fill="#110824", outline="#3c1f75", width=1)
            c.create_text(self.cw - 20, 24, anchor="e", text=right_txt, fill="#22d3ee", font=("Segoe UI", 9, "bold"))

        # Startbildschirm / Pause / Game Over Overlay
        if self.mode == "idle":
            best_s = int(self.app.config.get("arena_highscore", 0))
            best_w = int(self.app.config.get("arena_best_wave", 1))
            c.create_rectangle(self.cw * 0.16, self.ch * 0.20, self.cw * 0.84, self.ch * 0.80, fill="#120826", outline="#c084fc", width=2)
            c.create_text(self.cw * 0.5, self.ch * 0.31, text="PIX ARENA: NEON STRIKE", fill="#22d3ee", font=("Segoe UI", 22, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.40, text="Singleplayer Wellen-Shooter  •  Multiplayer Co-op & 1v1 PvP ueber Verbindungsportal!", fill="#d6c8f5", font=("Segoe UI", 10, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.51, text="6 Waffen [1–6]: Sturmgewehr • Schrotflinte • Rail-Sniper • Raketenwerfer • Minigun • Schock-Kanone", fill="#ffbe3b", font=("Segoe UI", 9, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.60, text="Steuerung: WASD = Laufen  |  Maus = Zielen & Schiessen  |  R = Nachladen  |  Space = Dash", fill="#38e58d", font=("Segoe UI", 9, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.70, text=f"Dein Highscore: {best_s} Punkte (Welle {best_w})  —  Klicke oben auf STARTEN oder hier ins Feld!", fill="#a896cc", font=("Segoe UI", 9, "bold"))
        elif self.paused:
            c.create_rectangle(self.cw * 0.30, self.ch * 0.36, self.cw * 0.70, self.ch * 0.64, fill="#120826", outline="#ffbe3b", width=2)
            c.create_text(self.cw * 0.5, self.ch * 0.47, text="PAUSIERT", fill="#ffbe3b", font=("Segoe UI", 20, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.56, text="Druecke [P] oder [ESC] zum Weiterspielen", fill="#f7f2ff", font=("Segoe UI", 10))
        elif self.game_over:
            c.create_rectangle(self.cw * 0.24, self.ch * 0.28, self.cw * 0.76, self.ch * 0.72, fill="#1a0820", outline="#ff5c77", width=2)
            c.create_text(self.cw * 0.5, self.ch * 0.39, text="GAME OVER!", fill="#ff5c77", font=("Segoe UI", 22, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.50, text=f"Welle {self.wave} erreicht  •  Score: {self.me['score']}  •  Kills: {self.me['kills']}", fill="#f7f2ff", font=("Segoe UI", 11, "bold"))
            c.create_text(self.cw * 0.5, self.ch * 0.61, text="Klicke ins Spielfeld oder auf STARTEN fuer eine neue Runde!", fill="#38e58d", font=("Segoe UI", 9, "bold"))

    def _update_weapon_bar_ui(self):
        cur = self.me["weapon"]
        for idx, btn in enumerate(self.weapon_btns):
            try:
                if not btn.winfo_exists():
                    continue
                w = ARENA_WEAPONS[idx]
                if idx == cur:
                    btn.configure(bg=w["color"], fg="#061218")
                else:
                    btn.configure(bg=SUB_CARD, fg=w["color"])
            except Exception:
                pass



# ==============================================================================
# MINIGAME 3: FIRST-PERSON 1v1 ARENA (ECHTES 3D RAYCASTING + 3-AUS-15 WAFFEN-DRAFT!)
# Singleplayer (vs. 3D KI-Bot) & Multiplayer 1v1 ueber das PixWeb Verbindungsportal!
# ==============================================================================
FPS_WEAPONS_15 = [
    {"id": "ak_neon",   "name": "AK-Neon",        "cat": "Sturmgewehr", "color": "#22d3ee", "dmg": 22, "rate": 0.14, "mag": 30, "reload": 1.35, "pellets": 1, "spread": 0.030, "range": 14.0, "splash": 0.0, "slow": 0.0, "style": "rifle"},
    {"id": "m4_pulse",  "name": "M4-Pulse",       "cat": "Carbine",     "color": "#38e58d", "dmg": 18, "rate": 0.11, "mag": 32, "reload": 1.20, "pellets": 1, "spread": 0.018, "range": 15.0, "splash": 0.0, "slow": 0.0, "style": "rifle"},
    {"id": "vector_x",  "name": "Vector-X",       "cat": "SMG",         "color": "#a855f7", "dmg": 13, "rate": 0.072,"mag": 36, "reload": 1.05, "pellets": 1, "spread": 0.048, "range": 10.5, "splash": 0.0, "slow": 0.0, "style": "smg"},
    {"id": "breacher",  "name": "Breacher Pump",  "cat": "Shotgun",     "color": "#ffbe3b", "dmg": 14, "rate": 0.72, "mag": 6,  "reload": 1.45, "pellets": 6, "spread": 0.115, "range": 7.5,  "splash": 0.0, "slow": 0.0, "style": "shotgun"},
    {"id": "striker12", "name": "Striker-12",     "cat": "Auto-Shotgun","color": "#f97316", "dmg": 10, "rate": 0.34, "mag": 12, "reload": 1.65, "pellets": 5, "spread": 0.135, "range": 6.8,  "splash": 0.0, "slow": 0.0, "style": "shotgun"},
    {"id": "awp_rail",  "name": "AWP-Rail",       "cat": "Sniper",      "color": "#00ffcc", "dmg": 88, "rate": 1.15, "mag": 4,  "reload": 1.75, "pellets": 1, "spread": 0.003, "range": 22.0, "splash": 0.0, "slow": 0.0, "style": "sniper"},
    {"id": "marksman",  "name": "Marksman DMR",   "cat": "DMR",         "color": "#60a5fa", "dmg": 42, "rate": 0.36, "mag": 12, "reload": 1.35, "pellets": 1, "spread": 0.010, "range": 19.0, "splash": 0.0, "slow": 0.0, "style": "sniper"},
    {"id": "magnum50",  "name": ".50 Magnum",     "cat": "Revolver",    "color": "#facc15", "dmg": 54, "rate": 0.56, "mag": 6,  "reload": 1.30, "pellets": 1, "spread": 0.015, "range": 15.0, "splash": 0.0, "slow": 0.0, "style": "pistol"},
    {"id": "dual_neon", "name": "Dual-Neon",      "cat": "Pistolen",    "color": "#f472b6", "dmg": 15, "rate": 0.11, "mag": 24, "reload": 1.00, "pellets": 1, "spread": 0.042, "range": 11.5, "splash": 0.0, "slow": 0.0, "style": "pistol"},
    {"id": "vulcan",    "name": "Vulcan Minigun", "cat": "Heavy",       "color": "#fb923c", "dmg": 11, "rate": 0.062,"mag": 65, "reload": 2.10, "pellets": 1, "spread": 0.068, "range": 12.5, "splash": 0.0, "slow": 0.0, "style": "heavy"},
    {"id": "plasma_br", "name": "Plasma-Rifle",   "cat": "Sci-Fi",      "color": "#c084fc", "dmg": 20, "rate": 0.24, "mag": 21, "reload": 1.30, "pellets": 2, "spread": 0.025, "range": 15.0, "splash": 0.0, "slow": 0.0, "style": "rifle"},
    {"id": "rpg_7x",    "name": "RPG-7X",         "cat": "Rakete",      "color": "#ff4d6d", "dmg": 78, "rate": 1.25, "mag": 3,  "reload": 1.95, "pellets": 1, "spread": 0.014, "range": 16.0, "splash": 1.75,"slow": 0.0, "style": "heavy"},
    {"id": "mgl_40",    "name": "MGL-40",         "cat": "Granaten",    "color": "#ef4444", "dmg": 52, "rate": 0.68, "mag": 6,  "reload": 1.75, "pellets": 1, "spread": 0.045, "range": 12.5, "splash": 1.45,"slow": 0.0, "style": "heavy"},
    {"id": "hyper_lsr", "name": "Hyper-Laser",    "cat": "Laser",       "color": "#2dd4bf", "dmg": 10, "rate": 0.060,"mag": 50, "reload": 1.45, "pellets": 1, "spread": 0.008, "range": 18.0, "splash": 0.0, "slow": 0.0, "style": "sniper"},
    {"id": "volt_stun", "name": "Volt-Stunner",   "cat": "Schock",      "color": "#818cf8", "dmg": 34, "rate": 0.44, "mag": 8,  "reload": 1.25, "pellets": 1, "spread": 0.022, "range": 12.0, "splash": 0.0, "slow": 1.6, "style": "smg"},
]

FPS_MAP = [
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,2,0,0,0,0,2,0,0,0,0,1],
    [1,0,0,1,1,0,0,0,0,0,0,1,1,0,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,0,1,0,0,1],
    [1,0,2,0,0,0,0,2,2,0,0,0,0,2,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,0,0,0,2,0,0,0,0,2,0,0,0,0,1],
    [1,0,0,0,0,2,0,0,0,0,2,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,0,2,0,0,0,0,2,2,0,0,0,0,2,0,1],
    [1,0,0,1,0,0,0,0,0,0,0,0,1,0,0,1],
    [1,0,0,1,1,0,0,0,0,0,0,1,1,0,0,1],
    [1,0,0,0,0,2,0,0,0,0,2,0,0,0,0,1],
    [1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1],
    [1,1,1,1,1,1,1,1,1,1,1,1,1,1,1,1],
]
FPS_MAP_W = 16
FPS_MAP_H = 16
FPS_FOV = math.radians(66.0)
FPS_WIN_KILLS = 5


class PixFps1v1Game:
    """Echtes First-Person 3D Raycasting 1v1 Spiel mit 3-aus-15 Waffen-Draft (Singleplayer & PixWeb MP)."""
    def __init__(self, app):
        self.app = app
        self.canvas = None
        self.draft_frame = None
        self.draft_btns = []
        self.draft_info_lbl = None
        self.draft_ready_btn = None
        self.slot_btns = []

        self.cw = 860
        self.ch = 470
        self.state = "idle"
        self.mode = "sp"
        self.is_host = True

        self.draft_selected = [0, 3, 5]
        self.my_ready = False
        self.enemy_ready = False
        self.enemy_loadout = [1, 4, 7]

        self.px, self.py, self.angle = 2.0, 2.0, 0.78
        self.hp, self.shield, self.alive, self.respawn_at = 100.0, 25.0, True, 0.0
        self.kills, self.slot = 0, 0
        self.ammo = [30, 6, 4]
        self.reload_until = 0.0
        self.last_shot_at = 0.0
        self.slow_until = 0.0
        self.bob_phase = 0.0
        self.recoil = 0.0
        self.muzzle_until = 0.0
        self.hitmarker_until = 0.0
        self.damage_flash_until = 0.0
        self.tracer_color = "#22d3ee"
        self.tracer_until = 0.0
        self.status_banner = ""
        self.banner_until = 0.0

        self.ex, self.ey, self.e_target_x, self.e_target_y = 13.5, 13.5, 13.5, 13.5
        self.e_angle, self.e_hp, self.e_shield, self.e_alive = -2.35, 100.0, 25.0, True
        self.e_respawn_at, self.e_kills, self.e_weapon_id = 0.0, 0, 1
        self.e_name = "3D-Taktik-Bot"
        self.e_hit_flash_until = 0.0
        self.bot_ai_dir_t = 0.0
        self.bot_strafe = 1.0
        self.bot_shoot_cd = 0.8

        self.keys_down = set()
        self.mouse_down = False
        self.mouse_look_locked = False
        self.last_mouse_x = None
        self.last_frame_t = time.perf_counter()
        self.last_net_sync_t = 0.0
        self.loop_scheduled = False

    def attach_widgets(self, canvas, draft_frame, draft_btns, draft_info_lbl, draft_ready_btn, slot_btns):
        self.canvas = canvas
        self.draft_frame = draft_frame
        self.draft_btns = draft_btns
        self.draft_info_lbl = draft_info_lbl
        self.draft_ready_btn = draft_ready_btn
        self.slot_btns = slot_btns

        canvas.bind("<Configure>", self._on_resize)
        canvas.bind("<ButtonPress-1>", self._on_mouse_down)
        canvas.bind("<ButtonRelease-1>", self._on_mouse_up)
        canvas.bind("<Motion>", self._on_mouse_move)
        canvas.bind("<FocusOut>", lambda _e: self._set_mouse_lock(False))
        canvas.bind("<MouseWheel>", self._on_mouse_wheel)

        self.app.root.bind("<KeyPress>", self._on_key_down, add="+")
        self.app.root.bind("<KeyRelease>", self._on_key_up, add="+")

        self._refresh_draft_ui()
        self._refresh_slot_ui()
        self._ensure_loop()

    def _on_resize(self, event):
        self.cw = max(360, int(event.width))
        self.ch = max(240, int(event.height))

    def _set_mouse_lock(self, locked: bool):
        self.mouse_look_locked = bool(locked)
        self.last_mouse_x = None
        if self.canvas is not None:
            try:
                self.canvas.configure(cursor="none" if locked else "crosshair")
            except Exception:
                pass

    def _on_mouse_down(self, event):
        if self.canvas is not None:
            try:
                self.canvas.focus_set()
            except Exception:
                pass
        if self.state == "idle":
            self.open_draft("sp")
            return
        if self.state == "gameover":
            self.open_draft(self.mode)
            return
        if self.state == "playing":
            if not self.mouse_look_locked:
                self._set_mouse_lock(True)
            self.last_mouse_x = event.x
            self.mouse_down = True

    def _on_mouse_up(self, _event):
        self.mouse_down = False

    def _on_mouse_move(self, event):
        if self.state != "playing" or self.app.active_tab != "minigames" or self.app.active_minigame != "fps":
            return
        if self.mouse_look_locked:
            cx = self.cw // 2
            dx = event.x - cx
            if 0 < abs(dx) < 350:
                self.angle = (self.angle + dx * 0.0046) % math.tau
            if abs(dx) >= 3 and self.canvas is not None:
                try:
                    if sys.platform == "win32":
                        ctypes.windll.user32.SetCursorPos(int(self.canvas.winfo_rootx() + cx), int(self.canvas.winfo_rooty() + self.ch // 2))
                    else:
                        self.canvas.event_generate("<Motion>", warp=True, x=cx, y=self.ch // 2)
                except Exception:
                    pass
        else:
            if self.last_mouse_x is not None:
                dx = event.x - self.last_mouse_x
                if abs(dx) < 120:
                    self.angle = (self.angle + dx * 0.0042) % math.tau
            self.last_mouse_x = event.x

    def _on_mouse_wheel(self, event):
        if self.state != "playing" or self.app.active_tab != "minigames" or self.app.active_minigame != "fps":
            return
        self.select_slot((self.slot + (-1 if event.delta > 0 else 1)) % 3)

    def _on_key_down(self, event):
        if self.app.active_tab != "minigames" or self.app.active_minigame != "fps":
            return
        if isinstance(event.widget, tk.Entry):
            return
        k = (event.keysym or "").lower()
        self.keys_down.add(k)
        if k == "escape":
            self._set_mouse_lock(False)
        elif k == "m" and self.state == "playing":
            self._set_mouse_lock(not self.mouse_look_locked)
        elif k in ("1", "2", "3") and self.state == "playing":
            self.select_slot(int(k) - 1)
        elif k == "r" and self.state == "playing":
            self.start_reload()

    def _on_key_up(self, event):
        self.keys_down.discard((event.keysym or "").lower())

    def open_draft(self, mode: str, is_host: bool = True, partner_name: str = None, notify_peer: bool = True):
        self._set_mouse_lock(False)
        if mode == "mp":
            snap = self.app.pixweb.get_snapshot()
            if not snap["connected"]:
                self.app.open_pixweb_dialog()
                self.app.set_status("Fuer First-Person 1v1 Multiplayer zuerst im PixWeb Portal koppeln!", error=True)
                return
            self.e_name = partner_name or snap.get("partner_name") or snap.get("partner_id") or "Partner"
            if notify_peer and is_host:
                my_name = self.app.player_name_var.get().strip() or snap["client_id"]
                self.app.pixweb.send_game_packet("FPS_START", {"host_name": my_name})
        else:
            self.e_name = "3D-Taktik-Bot"

        self.mode = mode
        self.is_host = is_host
        self.state = "draft"
        self.my_ready = False
        self.enemy_ready = (mode == "sp")
        if mode == "sp":
            self.enemy_loadout = random.sample(range(len(FPS_WEAPONS_15)), 3)
        self._show_draft_overlay(True)
        self._refresh_draft_ui()

    def toggle_draft_weapon(self, w_idx: int):
        if self.my_ready:
            return
        if w_idx in self.draft_selected:
            self.draft_selected.remove(w_idx)
        elif len(self.draft_selected) < 3:
            self.draft_selected.append(w_idx)
        else:
            self.app.set_status("Du hast schon 3 Waffen gewaehlt — klicke erst eine ab zum Tauschen!", ok=False)
        self._refresh_draft_ui()

    def randomize_draft(self):
        if not self.my_ready:
            self.draft_selected = random.sample(range(len(FPS_WEAPONS_15)), 3)
            self._refresh_draft_ui()

    def confirm_draft_ready(self):
        if len(self.draft_selected) != 3:
            self.app.set_status("Bitte waehle genau 3 aus 15 Waffen aus!", error=True)
            return
        self.my_ready = True
        if self.mode == "mp":
            self.app.pixweb.send_game_packet("FPS_DRAFT", {"weapons": list(self.draft_selected), "ready": True})
        if self.enemy_ready:
            self._start_match_now()
        else:
            self._refresh_draft_ui()
            self.app.set_status("3 Waffen gewaehlt — warte bis dein Partner auch 3 Waffen gewaehlt hat...", ok=True)

    def _show_draft_overlay(self, show: bool):
        if self.draft_frame is None:
            return
        try:
            if show:
                self.draft_frame.place(relx=0.03, rely=0.03, relwidth=0.94, relheight=0.94)
                self.draft_frame.lift()
            else:
                self.draft_frame.place_forget()
        except Exception:
            pass

    def _refresh_draft_ui(self):
        try:
            for idx, btn in enumerate(self.draft_btns):
                if not btn.winfo_exists():
                    continue
                w = FPS_WEAPONS_15[idx]
                sel = idx in self.draft_selected
                slot_num = (self.draft_selected.index(idx) + 1) if sel else 0
                prefix = f"★[{slot_num}] " if sel else ""
                btn.configure(
                    text=f"{prefix}{w['name']}\n{w['cat']} • {w['dmg']} DMG",
                    bg=w["color"] if sel else SUB_CARD,
                    fg="#061218" if sel else w["color"],
                    highlightbackground=w["color"] if sel else BORDER_DIM,
                    highlightthickness=2 if sel else 1,
                )
            if self.draft_info_lbl and self.draft_info_lbl.winfo_exists():
                chosen_names = " | ".join(FPS_WEAPONS_15[i]["name"] for i in self.draft_selected) or "Keine"
                p_st = "✔ Partner bereit!" if self.enemy_ready else "⏳ Warte auf Partner-Draft..."
                m_txt = "SINGLEPLAYER vs. 3D-BOT" if self.mode == "sp" else f"MULTIPLAYER 1v1 vs. {self.e_name} ({p_st})"
                self.draft_info_lbl.configure(text=f"{m_txt}   •   Gewaehlt ({len(self.draft_selected)}/3): {chosen_names}")
            if self.draft_ready_btn and self.draft_ready_btn.winfo_exists():
                if self.my_ready and not self.enemy_ready:
                    self.draft_ready_btn.configure(text="⏳ BEREIT — WARTE AUF GEGNER...", bg=GOLD, fg="#120800")
                elif len(self.draft_selected) == 3:
                    self.draft_ready_btn.configure(text="✔  MIT DIESEN 3 WAFFEN KAEMPFEN!", bg=GREEN, fg="#06190f")
                else:
                    self.draft_ready_btn.configure(text=f"NOCH {3 - len(self.draft_selected)} WAFFE(N) WAEHLEN...", bg=CARD, fg=MUTED)
        except Exception:
            pass

    def _start_match_now(self):
        self._show_draft_overlay(False)
        self.state = "playing"
        self.kills, self.e_kills, self.slot = 0, 0, 0
        self.ammo = [FPS_WEAPONS_15[i]["mag"] for i in self.draft_selected]
        self.reload_until = self.last_shot_at = self.slow_until = 0.0
        self._respawn_local(initial=True)
        self._respawn_enemy_pos(initial=True)
        self.status_banner = f"FIRST-PERSON 1v1 — ERSTER BIS {FPS_WIN_KILLS} KILLS!"
        self.banner_until = time.perf_counter() + 2.6
        self._refresh_slot_ui()
        if self.canvas is not None:
            try:
                self.canvas.focus_set()
            except Exception:
                pass
        self._ensure_loop()

    def _respawn_local(self, initial: bool = False):
        if initial:
            self.px, self.py, self.angle = (2.0, 2.0, 0.78) if self.is_host else (13.8, 13.8, -2.35)
        else:
            spawns = [(2.0, 2.0, 0.78), (13.8, 2.0, 2.35), (2.0, 13.8, -0.78), (13.8, 13.8, -2.35)]
            self.px, self.py, self.angle = max(spawns, key=lambda sp: math.hypot(sp[0] - self.ex, sp[1] - self.ey))
        self.hp, self.shield, self.alive = 100.0, 25.0, True
        self.ammo = [FPS_WEAPONS_15[i]["mag"] for i in self.draft_selected]
        self.reload_until = 0.0

    def _respawn_enemy_pos(self, initial: bool = False):
        if initial:
            self.ex, self.ey, self.e_angle = (13.8, 13.8, -2.35) if self.is_host else (2.0, 2.0, 0.78)
        else:
            spawns = [(2.0, 2.0, 0.78), (13.8, 2.0, 2.35), (2.0, 13.8, -0.78), (13.8, 13.8, -2.35)]
            self.ex, self.ey, self.e_angle = max(spawns, key=lambda sp: math.hypot(sp[0] - self.px, sp[1] - self.py))
        self.e_target_x, self.e_target_y = self.ex, self.ey
        self.e_hp, self.e_shield, self.e_alive = 100.0, 25.0, True
        self.e_weapon_id = self.enemy_loadout[0] if self.enemy_loadout else 0

    def select_slot(self, s_idx: int):
        s_idx = max(0, min(2, int(s_idx)))
        if self.slot != s_idx:
            self.slot = s_idx
            self.reload_until = 0.0
            self._refresh_slot_ui()

    def _refresh_slot_ui(self):
        for i, btn in enumerate(self.slot_btns):
            try:
                if not btn.winfo_exists() or i >= len(self.draft_selected):
                    continue
                w = FPS_WEAPONS_15[self.draft_selected[i]]
                sel = (i == self.slot)
                btn.configure(text=f"[{i+1}] {w['name']} ({w['cat']})", bg=w["color"] if sel else SUB_CARD, fg="#061218" if sel else w["color"])
            except Exception:
                pass

    def start_reload(self):
        now = time.perf_counter()
        w = FPS_WEAPONS_15[self.draft_selected[self.slot]]
        if self.reload_until <= now and self.ammo[self.slot] < w["mag"]:
            self.reload_until = now + w["reload"]

    def stop_game(self, notify_peer: bool = True):
        self._set_mouse_lock(False)
        was_mp = (self.mode == "mp" and self.state != "idle")
        self.state = "idle"
        self.mouse_down = False
        self._show_draft_overlay(False)
        if notify_peer and was_mp:
            self.app.pixweb.send_game_packet("FPS_STOP", {})

    def handle_network_packet(self, gtype: str, gdata: dict, from_id: str):
        if gtype == "FPS_START":
            hname = str(gdata.get("host_name", from_id or "Partner"))[:20]
            self.app.switch_game_tab("minigames", save=False)
            self.app.switch_minigame("fps")
            self.open_draft("mp", is_host=False, partner_name=hname, notify_peer=False)
            self.app.set_status(f"🎯 {hname} fordert dich zu First-Person 1v1 heraus! Waehle deine 3 Waffen!", ok=True)
        elif gtype == "FPS_DRAFT":
            wpns = gdata.get("weapons")
            if isinstance(wpns, list) and len(wpns) == 3:
                self.enemy_loadout = [int(x) % len(FPS_WEAPONS_15) for x in wpns]
            self.enemy_ready = bool(gdata.get("ready", True))
            if self.state == "draft":
                if self.my_ready and self.enemy_ready:
                    self._start_match_now()
                else:
                    self._refresh_draft_ui()
        elif gtype == "FPS_STATE" and self.mode == "mp" and self.state == "playing":
            self.e_target_x = float(gdata.get("x", self.ex))
            self.e_target_y = float(gdata.get("y", self.ey))
            self.e_angle = float(gdata.get("a", self.e_angle))
            self.e_hp = float(gdata.get("hp", self.e_hp))
            self.e_shield = float(gdata.get("sh", self.e_shield))
            self.e_alive = bool(gdata.get("al", True))
            self.e_kills = int(gdata.get("k", self.e_kills))
            self.e_weapon_id = int(gdata.get("w", 0)) % len(FPS_WEAPONS_15)
            if self.e_kills >= FPS_WIN_KILLS:
                self.state = "gameover"
                self._set_mouse_lock(False)
        elif gtype == "FPS_HIT" and self.mode == "mp" and self.state == "playing":
            dmg = float(gdata.get("dmg", 0))
            slow = float(gdata.get("slow", 0))
            if dmg > 0 and self.alive:
                self._damage_local(dmg, slow)
        elif gtype == "FPS_STOP":
            if self.mode == "mp" and self.state != "idle":
                self.stop_game(notify_peer=False)
                self.app.set_status("First-Person 1v1 wurde vom Partner beendet.", ok=False)

    def _is_wall(self, x: float, y: float) -> int:
        ix, iy = int(x), int(y)
        if ix < 0 or iy < 0 or ix >= FPS_MAP_W or iy >= FPS_MAP_H:
            return 1
        return FPS_MAP[iy][ix]

    def _move_entity(self, x: float, y: float, dx: float, dy: float, r: float = 0.24):
        nx = x + dx
        if not (self._is_wall(nx - r, y - r) or self._is_wall(nx + r, y - r) or self._is_wall(nx - r, y + r) or self._is_wall(nx + r, y + r)):
            x = nx
        ny = y + dy
        if not (self._is_wall(x - r, ny - r) or self._is_wall(x + r, ny - r) or self._is_wall(x - r, ny + r) or self._is_wall(x + r, ny + r)):
            y = ny
        return x, y

    def _cast_ray(self, ox: float, oy: float, ang: float, max_dist: float = 22.0):
        dx = math.cos(ang) or 1e-6
        dy = math.sin(ang) or 1e-6
        map_x, map_y = int(ox), int(oy)
        delta_x, delta_y = abs(1.0 / dx), abs(1.0 / dy)
        step_x, side_x = (-1, (ox - map_x) * delta_x) if dx < 0 else (1, (map_x + 1.0 - ox) * delta_x)
        step_y, side_y = (-1, (oy - map_y) * delta_y) if dy < 0 else (1, (map_y + 1.0 - oy) * delta_y)
        side, dist = 0, 0.0
        for _ in range(48):
            if side_x < side_y:
                side_x += delta_x; map_x += step_x; side = 0; dist = side_x - delta_x
            else:
                side_y += delta_y; map_y += step_y; side = 1; dist = side_y - delta_y
            if dist > max_dist:
                return max_dist, 0, side
            if map_x < 0 or map_y < 0 or map_x >= FPS_MAP_W or map_y >= FPS_MAP_H:
                return dist, 1, side
            wt = FPS_MAP[map_y][map_x]
            if wt > 0:
                return max(0.05, dist), wt, side
        return max_dist, 0, side

    def _has_line_of_sight(self, x1: float, y1: float, x2: float, y2: float) -> bool:
        d = math.hypot(x2 - x1, y2 - y1)
        if d < 0.05:
            return True
        wall_d, _wt, _s = self._cast_ray(x1, y1, math.atan2(y2 - y1, x2 - x1), max_dist=d + 0.2)
        return wall_d >= (d - 0.15)

    def _damage_local(self, dmg: float, slow_sec: float = 0.0):
        now = time.perf_counter()
        if not self.alive:
            return
        if slow_sec > 0:
            self.slow_until = max(self.slow_until, now + slow_sec)
        rem = dmg
        if self.shield > 0:
            ab = min(self.shield, rem); self.shield -= ab; rem -= ab
        if rem > 0:
            self.hp = max(0.0, self.hp - rem)
        self.damage_flash_until = now + 0.22
        if self.hp <= 0:
            self.alive = False
            self.respawn_at = now + 2.2
            if self.mode == "sp":
                self.e_kills += 1
                if self.e_kills >= FPS_WIN_KILLS:
                    self.state = "gameover"
                    self._set_mouse_lock(False)

    def _fire_weapon(self, now: float):
        w = FPS_WEAPONS_15[self.draft_selected[self.slot]]
        if self.reload_until > now or (now - self.last_shot_at) < w["rate"]:
            return
        if self.ammo[self.slot] <= 0:
            self.start_reload()
            return
        self.last_shot_at = now
        self.ammo[self.slot] -= 1
        self.recoil = min(22.0, self.recoil + (14.0 if w["style"] in ("shotgun", "sniper", "heavy") else 5.5))
        self.muzzle_until = now + 0.075
        self.tracer_color = w["color"]
        self.tracer_until = now + 0.11

        total_dmg = 0.0
        if self.e_alive:
            dx, dy = self.ex - self.px, self.ey - self.py
            edist = math.hypot(dx, dy)
            e_ang = math.atan2(dy, dx)
            for _ in range(w["pellets"]):
                shot_ang = self.angle + random.uniform(-w["spread"], w["spread"])
                wall_d, _wt, _sd = self._cast_ray(self.px, self.py, shot_ang, max_dist=w["range"])
                ang_diff = (e_ang - shot_ang + math.pi) % math.tau - math.pi
                perp_err = abs(math.sin(ang_diff) * edist)
                if edist <= w["range"] and edist <= wall_d + 0.18 and abs(ang_diff) < 0.7 and perp_err <= 0.42:
                    total_dmg += w["dmg"]
                elif w["splash"] > 0:
                    hx = self.px + math.cos(shot_ang) * wall_d
                    hy = self.py + math.sin(shot_ang) * wall_d
                    sd = math.hypot(self.ex - hx, self.ey - hy)
                    if sd <= w["splash"]:
                        total_dmg += w["dmg"] * max(0.30, 1.0 - sd / (w["splash"] + 0.4))

        if total_dmg > 0:
            self.hitmarker_until = now + 0.16
            self.e_hit_flash_until = now + 0.14
            if self.mode == "mp":
                self.app.pixweb.send_game_packet("FPS_HIT", {"dmg": round(total_dmg, 1), "slow": w["slow"]})
                if self.e_hp + self.e_shield <= total_dmg:
                    self.kills += 1
                    self.status_banner = f"KILL! ({self.kills} : {self.e_kills})"
                    self.banner_until = now + 1.5
                    if self.kills >= FPS_WIN_KILLS:
                        self.state = "gameover"
                        self._set_mouse_lock(False)
            else:
                rem = total_dmg
                if self.e_shield > 0:
                    ab = min(self.e_shield, rem); self.e_shield -= ab; rem -= ab
                self.e_hp = max(0.0, self.e_hp - rem)
                if self.e_hp <= 0:
                    self.e_alive = False
                    self.e_respawn_at = now + 2.2
                    self.kills += 1
                    self.status_banner = f"ELIMINIERT! ({self.kills} : {self.e_kills})"
                    self.banner_until = now + 1.6
                    if self.kills >= FPS_WIN_KILLS:
                        self.state = "gameover"
                        self._set_mouse_lock(False)

        if self.ammo[self.slot] <= 0:
            self.start_reload()

    def _update_bot_ai(self, dt: float, now: float):
        if not self.e_alive:
            if now >= self.e_respawn_at:
                self._respawn_enemy_pos(initial=False)
                self.e_weapon_id = random.choice(self.enemy_loadout)
            return
        dx, dy = self.px - self.ex, self.py - self.ey
        dist = max(0.01, math.hypot(dx, dy))
        to_player = math.atan2(dy, dx)
        los = self._has_line_of_sight(self.ex, self.ey, self.px, self.py)
        if now > self.bot_ai_dir_t:
            self.bot_ai_dir_t = now + random.uniform(1.1, 2.4)
            self.bot_strafe = random.choice([-1.0, 1.0])
            if random.random() < 0.35 and self.enemy_loadout:
                self.e_weapon_id = random.choice(self.enemy_loadout)
        ang = to_player + (self.bot_strafe * (math.pi * 0.45) if (los and dist < 6.0) else (self.bot_strafe * 0.35 if not los else 0.0))
        self.ex, self.ey = self._move_entity(self.ex, self.ey, math.cos(ang) * 2.65 * dt, math.sin(ang) * 2.65 * dt, 0.28)
        self.e_angle = to_player
        if los and self.alive:
            self.bot_shoot_cd -= dt
            if self.bot_shoot_cd <= 0:
                bw = FPS_WEAPONS_15[self.e_weapon_id]
                self.bot_shoot_cd = max(0.32, bw["rate"] * 2.1)
                if random.random() < max(0.22, min(0.74, 0.85 - dist * 0.045)):
                    self._damage_local(bw["dmg"] * (0.72 if bw["pellets"] == 1 else 1.8), bw["slow"])

    def _ensure_loop(self):
        if not self.loop_scheduled:
            self.loop_scheduled = True
            self.last_frame_t = time.perf_counter()
            self.app.root.after(22, self._tick_loop)

    def _tick_loop(self):
        self.loop_scheduled = False
        if self.app._closing:
            return
        now = time.perf_counter()
        dt = min(0.05, max(0.008, now - self.last_frame_t))
        self.last_frame_t = now
        on_fps = (self.app.active_tab == "minigames" and self.app.active_minigame == "fps" and not self.app.window_hidden_to_tray)
        if not on_fps and self.mouse_look_locked:
            self._set_mouse_lock(False)
        if on_fps:
            if self.state == "playing":
                self._update(dt, now)
            if self.state != "draft":
                self._render(now)
            delay = 22 if self.state == "playing" else 110
        else:
            delay = 220
        self.loop_scheduled = True
        self.app.root.after(delay, self._tick_loop)

    def _update(self, dt: float, now: float):
        if self.reload_until > 0 and now >= self.reload_until:
            self.reload_until = 0.0
            self.ammo[self.slot] = FPS_WEAPONS_15[self.draft_selected[self.slot]]["mag"]
        if not self.alive and now >= self.respawn_at:
            self._respawn_local(initial=False)
        if self.alive:
            if "left" in self.keys_down or "q" in self.keys_down:
                self.angle = (self.angle - 2.6 * dt) % math.tau
            if "right" in self.keys_down or "e" in self.keys_down:
                self.angle = (self.angle + 2.6 * dt) % math.tau
            fwd = (1.0 if ("w" in self.keys_down or "up" in self.keys_down) else 0.0) - (1.0 if ("s" in self.keys_down or "down" in self.keys_down) else 0.0)
            strf = (1.0 if "d" in self.keys_down else 0.0) - (1.0 if "a" in self.keys_down else 0.0)
            if fwd != 0.0 or strf != 0.0:
                spd = 3.7 * (1.35 if ("shift_l" in self.keys_down or "shift_r" in self.keys_down) else 1.0) * (0.45 if now < self.slow_until else 1.0)
                ca, sa = math.cos(self.angle), math.sin(self.angle)
                vx, vy = (ca * fwd - sa * strf), (sa * fwd + ca * strf)
                mag = max(0.01, math.hypot(vx, vy))
                self.px, self.py = self._move_entity(self.px, self.py, (vx / mag) * spd * dt, (vy / mag) * spd * dt)
                self.bob_phase += dt * 11.0
            else:
                self.bob_phase *= 0.9
            if self.shield < 25.0:
                self.shield = min(25.0, self.shield + 1.5 * dt)
            if self.mouse_down or "f" in self.keys_down or "space" in self.keys_down:
                self._fire_weapon(now)
        self.recoil = max(0.0, self.recoil - 48.0 * dt)
        if self.mode == "sp":
            self._update_bot_ai(dt, now)
        elif self.mode == "mp":
            self.ex += (self.e_target_x - self.ex) * min(1.0, dt * 14.0)
            self.ey += (self.e_target_y - self.ey) * min(1.0, dt * 14.0)
            if (now - self.last_net_sync_t) >= 0.065:
                self.last_net_sync_t = now
                self.app.pixweb.send_game_packet("FPS_STATE", {
                    "x": round(self.px, 2), "y": round(self.py, 2), "a": round(self.angle, 3),
                    "hp": round(self.hp, 1), "sh": round(self.shield, 1),
                    "al": self.alive, "k": self.kills, "w": self.draft_selected[self.slot],
                })

    def _render(self, now: float):
        c = self.canvas
        if c is None:
            return
        try:
            if not c.winfo_exists():
                return
        except Exception:
            return
        c.delete("all")
        W, H = self.cw, self.ch
        half_h = H * 0.5

        if self.state == "idle":
            c.create_rectangle(0, 0, W, H, fill="#0a0616", outline="")
            c.create_rectangle(W * 0.14, H * 0.18, W * 0.86, H * 0.82, fill="#130929", outline="#22d3ee", width=2)
            c.create_text(W * 0.5, H * 0.30, text="FIRST-PERSON 1v1 ARENA", fill="#22d3ee", font=("Segoe UI", 22, "bold"))
            c.create_text(W * 0.5, H * 0.40, text="Echtes 3D First-Person Duell  •  3 aus 15 Waffen waehlen!", fill="#f7f2ff", font=("Segoe UI", 11, "bold"))
            c.create_text(W * 0.5, H * 0.51, text="Singleplayer (vs. 3D-Bot) oder Multiplayer 1v1 ueber PixWeb Verbindungsportal", fill="#ffbe3b", font=("Segoe UI", 9, "bold"))
            c.create_text(W * 0.5, H * 0.61, text="WASD = Laufen • Maus / Q&E / Pfeile = Drehen • Klick / F = Schiessen • 1-3 = Waffen • ESC = Maus frei", fill="#38e58d", font=("Segoe UI", 8, "bold"))
            c.create_text(W * 0.5, H * 0.72, text="Klicke oben auf STARTEN oder hier ins Feld fuer den 3-aus-15 Waffen-Draft!", fill="#a896cc", font=("Segoe UI", 9, "bold"))
            return

        c.create_rectangle(0, 0, W, half_h, fill="#0c071c", outline="")
        c.create_rectangle(0, half_h, W, H, fill="#151026", outline="")
        c.create_rectangle(0, half_h - 18, W, half_h + 18, fill="#120b24", outline="")

        num_rays = 96
        col_w = W / num_rays
        z_buf = [99.0] * num_rays
        bob_y = math.sin(self.bob_phase) * 4.5 if self.alive else 0.0

        for i in range(num_rays):
            cam_x = (2.0 * i / num_rays) - 1.0
            ray_ang = self.angle + math.atan(cam_x * math.tan(FPS_FOV * 0.5))
            dist, wt, side = self._cast_ray(self.px, self.py, ray_ang, max_dist=20.0)
            perp_dist = max(0.12, dist * math.cos(ray_ang - self.angle))
            z_buf[i] = perp_dist
            if wt == 0:
                continue
            wall_h = min(H * 1.45, (H * 0.92) / perp_dist)
            y1, y2 = half_h - wall_h * 0.5 + bob_y, half_h + wall_h * 0.5 + bob_y
            shade = max(0.16, min(1.0, 1.15 - (perp_dist / 15.0))) * (0.74 if side == 1 else 1.0)
            col = f"#{int(22*shade):02x}{int(195*shade):02x}{int(235*shade):02x}" if wt == 2 else f"#{int(128*shade):02x}{int(58*shade):02x}{int(218*shade):02x}"
            x1 = i * col_w
            c.create_rectangle(x1, y1, x1 + col_w + 1, y2, fill=col, outline="")

        if self.e_alive:
            dx, dy = self.ex - self.px, self.ey - self.py
            edist = max(0.25, math.hypot(dx, dy))
            spr_ang = (math.atan2(dy, dx) - self.angle + math.pi) % math.tau - math.pi
            if abs(spr_ang) < FPS_FOV * 0.72:
                scr_x = (0.5 + math.tan(spr_ang) / (2.0 * math.tan(FPS_FOV * 0.5))) * W
                col_idx = int(max(0, min(num_rays - 1, scr_x / col_w)))
                if edist < z_buf[col_idx] + 0.18:
                    sh = min(H * 1.1, (H * 0.85) / edist)
                    sw = sh * 0.44
                    sy_top, sy_bot = half_h - sh * 0.46 + bob_y, half_h + sh * 0.52 + bob_y
                    body_col = "#ffffff" if now < self.e_hit_flash_until else ("#ff3b5c" if self.mode == "mp" else "#f97316")
                    ew_col = FPS_WEAPONS_15[self.e_weapon_id]["color"]
                    c.create_rectangle(scr_x - sw * 0.38, sy_top + sh * 0.25, scr_x + sw * 0.38, sy_bot - sh * 0.22, fill="#1a0d26", outline=body_col, width=2)
                    c.create_rectangle(scr_x - sw * 0.30, sy_bot - sh * 0.22, scr_x - sw * 0.06, sy_bot, fill="#140920", outline=body_col, width=1)
                    c.create_rectangle(scr_x + sw * 0.06, sy_bot - sh * 0.22, scr_x + sw * 0.30, sy_bot, fill="#140920", outline=body_col, width=1)
                    hr = sw * 0.28
                    c.create_oval(scr_x - hr, sy_top, scr_x + hr, sy_top + hr * 2, fill="#140b24", outline=body_col, width=2)
                    c.create_rectangle(scr_x - hr * 0.65, sy_top + hr * 0.75, scr_x + hr * 0.65, sy_top + hr * 1.18, fill="#22d3ee", outline="")
                    c.create_rectangle(scr_x + sw * 0.18, sy_top + sh * 0.42, scr_x + sw * 0.62, sy_top + sh * 0.54, fill=ew_col, outline="#ffffff", width=1)
                    bw = max(34, sw * 1.1)
                    hp_r = max(0.0, min(1.0, self.e_hp / 100.0))
                    c.create_rectangle(scr_x - bw * 0.5, sy_top - 14, scr_x + bw * 0.5, sy_top - 8, fill="#160a24", outline="")
                    c.create_rectangle(scr_x - bw * 0.5, sy_top - 14, scr_x - bw * 0.5 + bw * hp_r, sy_top - 8, fill="#ff4d6d", outline="")
                    c.create_text(scr_x, sy_top - 22, text=self.e_name, fill="#ffbe3b", font=("Segoe UI", 8, "bold"))

        w = FPS_WEAPONS_15[self.draft_selected[self.slot]]
        if now < self.tracer_until:
            c.create_line(W * 0.66, H * 0.78, W * 0.5, H * 0.5, fill=self.tracer_color, width=3)
        if self.alive:
            vx = W * 0.68 + math.cos(self.bob_phase * 0.5) * 7.0
            vy = H * 0.80 + abs(math.sin(self.bob_phase)) * 6.0 + self.recoil
            if now < self.muzzle_until:
                c.create_oval(vx - 54, vy - 78, vx - 6, vy - 30, fill=w["color"], outline="#ffffff", width=2)
            c.create_polygon(vx - 38, vy - 56, vx + 16, vy - 46, vx + 68, vy + 78, vx - 10, vy + 78, fill="#19112b", outline=w["color"], width=2)
            c.create_rectangle(vx - 44, vy - 62, vx - 18, vy - 40, fill=w["color"], outline="#ffffff", width=1)
            c.create_text(vx + 22, vy + 18, text=w["name"], fill=w["color"], font=("Segoe UI", 8, "bold"))

        cx, cy = W * 0.5, H * 0.5
        c.create_line(cx - 11, cy, cx - 4, cy, fill=w["color"], width=2)
        c.create_line(cx + 4, cy, cx + 11, cy, fill=w["color"], width=2)
        c.create_line(cx, cy - 11, cx, cy - 4, fill=w["color"], width=2)
        c.create_line(cx, cy + 4, cx, cy + 11, fill=w["color"], width=2)
        if now < self.hitmarker_until:
            c.create_line(cx - 9, cy - 9, cx - 3, cy - 3, fill="#ff3b5c", width=2)
            c.create_line(cx + 9, cy - 9, cx + 3, cy - 3, fill="#ff3b5c", width=2)
            c.create_line(cx - 9, cy + 9, cx - 3, cy + 3, fill="#ff3b5c", width=2)
            c.create_line(cx + 9, cy + 9, cx + 3, cy + 3, fill="#ff3b5c", width=2)
        if now < self.damage_flash_until:
            c.create_rectangle(3, 3, W - 3, H - 3, outline="#ff2255", width=8)

        ms, mx0, my0 = 7, 12, 12
        c.create_rectangle(mx0 - 2, my0 - 2, mx0 + FPS_MAP_W * ms + 2, my0 + FPS_MAP_H * ms + 2, fill="#0c0618", outline="#3c1f75", width=1)
        for ry in range(FPS_MAP_H):
            for rx in range(FPS_MAP_W):
                if FPS_MAP[ry][rx] > 0:
                    c.create_rectangle(mx0 + rx * ms, my0 + ry * ms, mx0 + (rx + 1) * ms, my0 + (ry + 1) * ms, fill="#4c2889" if FPS_MAP[ry][rx] == 1 else "#177b96", outline="")
        c.create_oval(mx0 + self.px * ms - 3, my0 + self.py * ms - 3, mx0 + self.px * ms + 3, my0 + self.py * ms + 3, fill="#38e58d", outline="")
        c.create_line(mx0 + self.px * ms, my0 + self.py * ms, mx0 + (self.px + math.cos(self.angle) * 1.4) * ms, my0 + (self.py + math.sin(self.angle) * 1.4) * ms, fill="#38e58d", width=1)
        if self.e_alive:
            c.create_oval(mx0 + self.ex * ms - 3, my0 + self.ey * ms - 3, mx0 + self.ex * ms + 3, my0 + self.ey * ms + 3, fill="#ff4d6d", outline="")

        c.create_rectangle(W * 0.5 - 145, 10, W * 0.5 + 145, 42, fill="#110824", outline="#3c1f75", width=1)
        c.create_text(W * 0.5, 26, text=f"DU  {self.kills}  :  {self.e_kills}  {self.e_name}   (Ziel: {FPS_WIN_KILLS})", fill="#22d3ee", font=("Segoe UI", 10, "bold"))

        ammo_txt = "NACHLADEN..." if self.reload_until > now else f"{self.ammo[self.slot]} / {w['mag']}"
        ml_txt = "Maus: GESPERRT [ESC]" if self.mouse_look_locked else "Klick = Maus-Look | Q/E = Drehen"
        c.create_rectangle(12, H - 54, 340, H - 10, fill="#110824", outline="#3c1f75", width=1)
        c.create_text(22, H - 39, anchor="w", text=f"HP: {int(self.hp)}  |  Schild: {int(self.shield)}  |  {w['name']}: {ammo_txt}", fill="#f7f2ff", font=("Segoe UI", 8, "bold"))
        c.create_text(22, H - 22, anchor="w", text=ml_txt, fill="#38e58d" if self.mouse_look_locked else "#ffbe3b", font=("Segoe UI", 8, "bold"))

        if now < self.banner_until and self.status_banner:
            c.create_text(W * 0.5, 68, text=self.status_banner, fill="#ffbe3b", font=("Segoe UI", 13, "bold"))
        if not self.alive and self.state == "playing":
            c.create_rectangle(W * 0.30, H * 0.38, W * 0.70, H * 0.60, fill="#1d0818", outline="#ff4d6d", width=2)
            c.create_text(W * 0.5, H * 0.46, text="ELIMINIERT!", fill="#ff4d6d", font=("Segoe UI", 18, "bold"))
            c.create_text(W * 0.5, H * 0.54, text=f"Respawn in {max(0.0, self.respawn_at - now):.1f}s...", fill="#f7f2ff", font=("Segoe UI", 10, "bold"))
        if self.state == "gameover":
            won = self.kills >= FPS_WIN_KILLS
            c.create_rectangle(W * 0.22, H * 0.26, W * 0.78, H * 0.74, fill="#140929", outline="#38e58d" if won else "#ff4d6d", width=3)
            c.create_text(W * 0.5, H * 0.39, text="🏆 DU HAST GEWONNEN!" if won else "💀 NIEDERLAGE!", fill="#38e58d" if won else "#ff4d6d", font=("Segoe UI", 22, "bold"))
            c.create_text(W * 0.5, H * 0.51, text=f"Endstand: Du {self.kills} : {self.e_kills} {self.e_name}", fill="#f7f2ff", font=("Segoe UI", 12, "bold"))
            c.create_text(W * 0.5, H * 0.63, text="Klicke ins Feld oder auf STARTEN fuer einen neuen 3-aus-15 Waffen-Draft!", fill="#22d3ee", font=("Segoe UI", 9, "bold"))


class NeonPlayButton(tk.Canvas):
    def __init__(self, parent, text: str, command, height: int = 58):
        super().__init__(parent, height=height, bg=PANEL, highlightthickness=0, cursor="hand2")
        self.command = command
        self.btn_text = text
        self.hover = False
        self.pressed = False
        self.busy = False
        self.phase = 0.0
        self.progress = 0.0

        self.bind("<Enter>", self._on_enter)
        self.bind("<Leave>", self._on_leave)
        self.bind("<ButtonPress-1>", self._on_press)
        self.bind("<ButtonRelease-1>", self._on_release)
        self.bind("<Configure>", lambda _e: self.redraw())

    def set_text(self, text: str):
        self.btn_text = text
        self.redraw()

    def set_busy(self, busy: bool, text: str = None, progress: float = 0.0):
        self.busy = busy
        if text is not None:
            self.btn_text = text
        self.progress = max(0.0, min(1.0, progress))
        self.configure(cursor="watch" if busy else "hand2")
        self.redraw()

    def _on_enter(self, _e):
        self.hover = True
        self.redraw()

    def _on_leave(self, _e):
        self.hover = False
        self.pressed = False
        self.redraw()

    def _on_press(self, _e):
        if not self.busy:
            self.pressed = True
            self.redraw()

    def _on_release(self, _e):
        was_pressed = self.pressed
        self.pressed = False
        self.redraw()
        if was_pressed and not self.busy and self.command:
            self.command()

    def tick(self, dt: float):
        self.phase = (self.phase + dt * 2.5) % (math.pi * 2.0)
        self.redraw()

    def redraw(self):
        w = max(20, self.winfo_width())
        h = max(20, self.winfo_height())
        self.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.phase)
        if self.busy:
            fill = hex_lerp("#5e24b8", "#9c3dff", pulse)
            outline = "#e0b3ff"
            txt_col = "#ffffff"
        elif self.pressed:
            fill = "#1ea866"
            outline = "#ffffff"
            txt_col = "#06190f"
        elif self.hover:
            fill = hex_lerp("#2ae386", "#64ffb5", 0.35 + 0.45 * pulse)
            outline = "#d8ffee"
            txt_col = "#06190f"
        else:
            fill = hex_lerp("#20c472", "#38e58d", pulse)
            outline = hex_lerp("#7333cc", "#85ffc4", 0.45 + 0.4 * pulse)
            txt_col = "#06190f"

        self._round_rect(2, 2, w - 2, h - 2, 14, fill=fill, outline=outline, width=2)

        sweep_x = int(((self.phase / (math.pi * 2.0)) * (w + 150)) - 75)
        self.create_polygon(
            sweep_x, 4,
            sweep_x + 42, 4,
            sweep_x + 14, h - 4,
            sweep_x - 28, h - 4,
            fill=hex_lerp(fill, "#ffffff", 0.28 if self.hover else 0.14),
            outline="",
        )

        if self.busy and self.progress > 0.0:
            pw = int((w - 16) * self.progress)
            self.create_rectangle(8, h - 8, 8 + pw, h - 4, fill="#38e58d", outline="")

        self.create_text(w // 2, h // 2, text=self.btn_text, fill=txt_col, font=("Segoe UI", 12, "bold"))

    def _round_rect(self, x1, y1, x2, y2, r, **kwargs):
        pts = [
            x1 + r, y1, x2 - r, y1, x2, y1, x2, y1 + r,
            x2, y2 - r, x2, y2, x2 - r, y2, x1 + r, y2,
            x1, y2, x1, y2 - r, x1, y1 + r, x1, y1,
        ]
        return self.create_polygon(pts, smooth=True, **kwargs)


class PixClientLauncherApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title(f"{APP_TITLE} {APP_VERSION} — The Next Generation")
        self.root.geometry("1200x710")
        self.root.minsize(1040, 640)
        self.root.configure(bg=BG)

        self._icon_refs = []
        self._set_crisp_window_icons()

        self.data_dir = get_launcher_data_dir()
        self.vault_dir = self.data_dir / "jars"
        self.fabric_cache_dir = self.data_dir / "fabric_cache"
        self.skin_cache_dir = self.data_dir / "raw_skins"
        self.vault_dir.mkdir(parents=True, exist_ok=True)
        self.fabric_cache_dir.mkdir(parents=True, exist_ok=True)
        self.skin_cache_dir.mkdir(parents=True, exist_ok=True)
        self.config_path = self.data_dir / "config.json"

        self.config = self.load_config()
        saved_theme = self.config.get("theme", "neon")
        if saved_theme not in THEMES:
            saved_theme = "neon"
        apply_global_theme(saved_theme)
        self.root.configure(bg=BG)

        self.selected_id = self.config.get("selected_version", VERSIONS[-1]["id"])
        if not any(v["id"] == self.selected_id for v in VERSIONS):
            self.selected_id = VERSIONS[-1]["id"]

        self.main_shell = None
        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []
        self.pkg_col_widgets = {}

        self.theme_var = tk.StringVar(value=saved_theme)
        self.ram_var = tk.IntVar(value=int(self.config.get("ram_gb", 4)))
        self.fps_boost_var = tk.BooleanVar(value=bool(self.config.get("fps_boost", True)))
        self.auto_minimize_var = tk.BooleanVar(value=bool(self.config.get("auto_minimize", False)))
        self.auto_rotate_3d_var = tk.BooleanVar(value=bool(self.config.get("auto_rotate_3d", True)))
        self.close_anim_var = tk.BooleanVar(value=bool(self.config.get("close_anim", True)))
        self.close_overlay = None
        self._closing = False

        # Tab-Steuerung: Minecraft | OpenFront (Steam Analyse) | Minigames (PixWeb)
        self.active_tab = self.config.get("active_tab", "minecraft")
        if self.active_tab not in ("minecraft", "openfront", "minigames"):
            self.active_tab = "minecraft"
        self.active_minigame = self.config.get("active_minigame", "chat")
        if self.active_minigame not in ("chat", "arena", "fps"):
            self.active_minigame = "chat"

        self.run_in_bg_var = tk.BooleanVar(value=bool(self.config.get("run_in_background", True)))
        self.window_hidden_to_tray = False
        self.tray_icon = None
        self.tray_thread = None

        saved_cid = str(self.config.get("client_id", "") or "").strip().upper()
        if not saved_cid or not saved_cid.startswith("PIX-"):
            saved_cid = generate_pix_client_id()
            self.config["client_id"] = saved_cid
        self.client_id_var = tk.StringVar(value=saved_cid)
        self.net_allowed_var = tk.BooleanVar(value=bool(self.config.get("network_permission_granted", False)))
        self.net_connect_input_var = tk.StringVar(value=str(self.config.get("last_peer_target", "") or ""))
        self._pixweb_dialog = None
        self._pixweb_event_queue = []
        self._support_dirty = False
        self._support_user_win = None
        self._support_admin_win = None

        self.support = PixSupportManager(
            data_dir=self.data_dir,
            pixweb_fn=lambda: getattr(self, "pixweb", None),
            on_update_cb=self._on_support_updated_bg,
        )
        self.pixweb = PixWebPeerManager(
            client_id=saved_cid,
            player_name_fn=lambda: self.player_name_var.get().strip() or "Spieler",
            on_event_cb=self._on_pixweb_bg_event,
            on_support_topic_cb=self.support.on_mqtt_message,
        )
        # Pflicht-Netzwerkverbindung: Jeder Client verbindet sich direkt beim Start mit PixWeb!
        self.net_allowed_var.set(True)
        self.pixweb.start()
        self._startup_connect_ts = time.time()
        self._online_first_connected_at = 0.0
        self._offline_since_ts = 0.0
        self._security_overlay = None
        self._security_mode = ""  # "" | "connecting" | "lockdown"
        self._sec_secret_keys = set()

        self.arena_game = PixArenaGame(self)
        self.fps_game = PixFps1v1Game(self)

        self.of_steam_state = {
            "installed": False,
            "exe_path": "",
            "running": False,
            "cdp_connected": False,
            "cdp_port": 0,
        }
        self.of_live_data = {}
        self._monitor_stop = threading.Event()
        threading.Thread(target=self._openfront_steam_worker, daemon=True, name="PixOpenFrontSteamAnalyzer").start()

        self.mc_dir_var = tk.StringVar(value=self.config.get("mc_dir", str(get_default_mc_dir())))
        self.custom_launcher_var = tk.StringVar(value=self.config.get("custom_launcher", ""))
        self.anim_enabled_var = tk.BooleanVar(value=bool(self.config.get("animations", True)))
        saved_intro_mode = self.config.get("intro_mode")
        if saved_intro_mode not in ("default", "always_30s", "none"):
            saved_intro_mode = "always_30s" if self.config.get("always_long_intro", False) else "default"
        self.intro_mode_var = tk.StringVar(value=saved_intro_mode)
        self.first_run_completed = bool(self.config.get("first_run_completed", False))

        default_player = self.config.get("player_name", "").strip()
        if not default_player:
            default_player = detect_mc_username(Path(self.mc_dir_var.get())) or "Steve"
        self.player_name_var = tk.StringVar(value=default_player)

        saved_pose = self.config.get("skin_pose", "default")
        if saved_pose not in {p[0] for p in SKIN_POSES}:
            saved_pose = "default"
        self.skin_pose_var = tk.StringVar(value=saved_pose)

        self.status_var = tk.StringVar(value="Bereit — waehle links deine Version und klicke auf START!")

        self.logo_small_photo = self._load_tk_image(resource_path("assets/logo_small.png"))
        self.logo_card_photo = self._load_tk_image(resource_path("assets/logo_card.png"))

        self.skin_pil_image = make_default_neon_skin() if HAS_PIL else None
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image) if HAS_PIL else None
        self.current_3d_photo = None

        self.skin_is_live = False
        self.skin_loading = False
        self.skin_status_note = ""
        self._skin_req_id = 0
        self._launching = False

        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.dragging_3d = False
        self.drag_last_x = 0
        self.drag_last_y = 0
        self.user_orbited = False

        self.window_focused = True
        self.anim_phase = 0.0
        self.pose_phase = 0.0
        self.last_anim_time = time.perf_counter()
        self.particles = self._init_particles(24)
        self.mouse_in_stage = False

        # Alte im Launcher eingegebene Codes automatisch entfernen (Lizenzen gelten nur ueber /code im Spiel!)
        self._purge_old_launcher_licenses()

        # Tiefen-Scan (liest fabric.mod.json auch in Unterordnern & ZIP-Artefakten!)
        self._import_local_jars(silent=True)

        self.build_ui()
        self.root.protocol("WM_DELETE_WINDOW", self.on_close_requested)
        self.root.bind("<FocusIn>", lambda _e: setattr(self, "window_focused", True))
        self.root.bind("<FocusOut>", lambda _e: setattr(self, "window_focused", False))
        self.root.after(120, self._apply_win32_taskbar_icon)

        self.select_version(self.selected_id)

        self.intro = CinematicIntroOverlay(self)
        self.setup_overlay = None

        if not self.first_run_completed:
            # 1. Start: Einmalig exakten Minecraft-Namen abfragen -> dann 30s Epic-Startanimation!
            self.setup_overlay = FirstRunSetupOverlay(self, self._on_first_run_confirmed)
            self.root.after(40, self.setup_overlay.start)
        else:
            self.load_player_skin(force_refresh=False)
            mode = self.intro_mode_var.get()
            if self.anim_enabled_var.get() and mode != "none":
                if mode == "always_30s":
                    self.root.after(40, lambda: self.intro.start("30s"))
                else:
                    # Standard ab dem 2. Oeffnen: schnelles 6-Sekunden Intro!
                    self.root.after(40, lambda: self.intro.start("6s"))

        self._animation_loop()
        self.root.after(900, self._poll_live_services_ui)

    def _on_first_run_confirmed(self, exact_name: str):
        self.player_name_var.set(exact_name)
        self.first_run_completed = True
        self.save_config()
        # Sofort echten 3D-Skin im Hintergrund laden (waehrend des 30s Intros!)
        self.load_player_skin(force_refresh=True)
        self.set_status(f"Willkommen, {exact_name}! Dein 3D-Skin & Client werden geladen...", ok=True)
        if self.intro_mode_var.get() != "none":
            self.intro.start("30s")

    def on_intro_finished(self):
        self.draw_skin_stage()
        self.play_btn.redraw()
        self._enforce_network_and_lockdown_gate()

    def replay_intro(self):
        if hasattr(self, "intro") and not self.intro.active:
            self.intro.start("30s")

    # ------------------------------------------------------------------
    # SCHARFES WINDOWS TASKBAR & WINDOW ICON
    # ------------------------------------------------------------------
    def _set_crisp_window_icons(self):
        photos = []
        for sz in (256, 64, 48, 32, 16):
            p = resource_path(f"assets/icons/icon_{sz}.png")
            if p.exists():
                try:
                    photos.append(tk.PhotoImage(file=str(p)))
                except Exception:
                    pass
        if photos:
            self._icon_refs = photos
            try:
                self.root.iconphoto(True, *photos)
            except Exception:
                pass
        ico = resource_path("assets/pixclient.ico")
        if sys.platform == "win32" and ico.exists():
            try:
                self.root.iconbitmap(default=str(ico))
            except Exception:
                pass

    def _apply_win32_taskbar_icon(self):
        if sys.platform != "win32":
            return
        ico = resource_path("assets/pixclient.ico")
        if not ico.exists():
            return
        try:
            self.root.update_idletasks()
            user32 = ctypes.windll.user32
            hwnd = user32.GetParent(self.root.winfo_id()) or self.root.winfo_id()
            IMAGE_ICON = 1
            LR_LOADFROMFILE = 0x0010
            WM_SETICON = 0x0080
            hicon_big = user32.LoadImageW(0, str(ico), IMAGE_ICON, 48, 48, LR_LOADFROMFILE)
            hicon_small = user32.LoadImageW(0, str(ico), IMAGE_ICON, 24, 24, LR_LOADFROMFILE)
            if hicon_big:
                user32.SendMessageW(hwnd, WM_SETICON, 1, hicon_big)
            if hicon_small:
                user32.SendMessageW(hwnd, WM_SETICON, 0, hicon_small)
        except Exception:
            pass

    def _load_tk_image(self, path: Path):
        if not path.exists():
            return None
        try:
            if HAS_PIL:
                return ImageTk.PhotoImage(Image.open(path))
            return tk.PhotoImage(file=str(path))
        except Exception:
            return None

    # ------------------------------------------------------------------
    # CONFIG
    # ------------------------------------------------------------------
    def load_config(self) -> dict:
        if self.config_path.exists():
            try:
                return json.loads(self.config_path.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {
            "selected_version": VERSIONS[-1]["id"],
            "mc_dir": str(get_default_mc_dir()),
            "theme": "neon",
            "ram_gb": 4,
            "fps_boost": True,
            "auto_minimize": False,
            "auto_rotate_3d": True,
            "close_anim": True,
            "custom_launcher": "",
            "player_name": "",
            "skin_pose": "default",
            "animations": True,
            "first_run_completed": False,
            "intro_mode": "default",
            "active_tab": "minecraft",
            "active_minigame": "chat",
            "run_in_background": True,
            "client_id": generate_pix_client_id(),
            "network_permission_granted": True,
            "last_peer_target": "",
            "arena_highscore": 0,
            "arena_best_wave": 1,
            "jars": {},
        }

    def save_config(self):
        self.config["selected_version"] = self.selected_id
        self.config["mc_dir"] = self.mc_dir_var.get().strip()
        self.config["theme"] = self.theme_var.get()
        self.config["ram_gb"] = int(self.ram_var.get())
        self.config["fps_boost"] = bool(self.fps_boost_var.get())
        self.config["auto_minimize"] = bool(self.auto_minimize_var.get())
        self.config["auto_rotate_3d"] = bool(self.auto_rotate_3d_var.get())
        self.config["close_anim"] = bool(self.close_anim_var.get())
        self.config["custom_launcher"] = self.custom_launcher_var.get().strip()
        self.config["player_name"] = self.player_name_var.get().strip()
        self.config["skin_pose"] = self.skin_pose_var.get()
        self.config["animations"] = bool(self.anim_enabled_var.get())
        self.config["first_run_completed"] = bool(self.first_run_completed)
        self.config["intro_mode"] = self.intro_mode_var.get()
        self.config["active_tab"] = self.active_tab
        self.config["active_minigame"] = self.active_minigame
        self.config["run_in_background"] = bool(self.run_in_bg_var.get())
        if hasattr(self, "client_id_var"):
            self.config["client_id"] = self.client_id_var.get().strip().upper()
            self.config["network_permission_granted"] = bool(self.net_allowed_var.get())
            self.config["last_peer_target"] = self.net_connect_input_var.get().strip()
        self.config.pop("licenses", None)
        try:
            self.config_path.write_text(json.dumps(self.config, indent=2, ensure_ascii=False), encoding="utf-8")
        except Exception:
            pass

    def get_mc_dir(self) -> Path:
        return Path(self.mc_dir_var.get().strip() or str(get_default_mc_dir()))

    def get_version_info(self, vid: str) -> dict:
        for v in VERSIONS:
            if v["id"] == vid:
                return v
        return VERSIONS[-1]

    def set_status(self, msg: str, error: bool = False, ok: bool = False):
        self.status_var.set(msg)
        if hasattr(self, "status_lbl"):
            color = RED if error else (GREEN if ok else MUTED)
            self.status_lbl.configure(fg=color)

    # ------------------------------------------------------------------
    # UI AUFBAU (CLIPPING-FREI BEI JEDER WINDOWS-SKALIERUNG)
    # ------------------------------------------------------------------
    def rebuild_ui(self):
        """Baut die Oberflaeche sauber mit dem neu gewaehlten Theme neu auf (z. B. Dark Modus / Hell-Modus)."""
        apply_global_theme(self.theme_var.get())
        self.root.configure(bg=BG)
        if self.main_shell is not None:
            try:
                self.main_shell.destroy()
            except Exception:
                pass
            self.main_shell = None
        self.version_buttons = {}
        self.pose_buttons = {}
        self.highlight_labels = []
        self.pkg_col_widgets = {}
        self.build_ui()
        self.refresh_ui()
        self.draw_skin_stage()

    def build_ui(self):
        self.root.configure(bg=BG)
        shell = tk.Frame(self.root, bg=BG)
        shell.pack(fill="both", expand=True)
        self.main_shell = shell

        # 1. Header Bar
        header = tk.Frame(shell, bg=PANEL, height=76)
        header.pack(fill="x", side="top")
        header.pack_propagate(False)

        top_btns = tk.Frame(header, bg=PANEL)
        top_btns.pack(side="right", padx=14, pady=18)
        self.make_btn(top_btns, "▶ 30s Intro", self.replay_intro, bg=CARD_HOVER, fg=CYAN).pack(side="left", padx=4)
        self.anim_btn = self.make_btn(top_btns, "Animationen: AN", self.toggle_animations, bg=CARD, fg=MAGENTA)
        self.anim_btn.pack(side="left", padx=4)
        self.make_btn(top_btns, "JARs suchen", lambda: self._import_local_jars(silent=False), bg=CARD, fg=GOLD).pack(side="left", padx=4)
        self.make_btn(top_btns, "🗕 Hintergrund", self.minimize_to_background, bg=CARD, fg=CYAN).pack(side="left", padx=4)
        self.make_btn(top_btns, "Einstellungen", self.open_settings_dialog, bg=CARD, fg=TEXT).pack(side="left", padx=4)

        brand_wrap = tk.Frame(header, bg=PANEL)
        brand_wrap.pack(side="left", padx=16, pady=10)
        if self.logo_small_photo:
            tk.Label(brand_wrap, image=self.logo_small_photo, bg=PANEL).pack(side="left", padx=(0, 12))

        title_col = tk.Frame(brand_wrap, bg=PANEL)
        title_col.pack(side="left")
        t_row = tk.Frame(title_col, bg=PANEL)
        t_row.pack(anchor="w")
        tk.Label(t_row, text="PIX", bg=PANEL, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=" CLIENT", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 15, "bold")).pack(side="left")
        tk.Label(t_row, text=f"  {APP_VERSION}  •  Mods v1.8 – v2.3", bg=PANEL, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(side="left", pady=(3, 0))
        tk.Label(title_col, text="THE NEXT GENERATION  •  TRUE 3D ENGINE", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", pady=(1, 0))

        tk.Frame(shell, bg=BORDER, height=2).pack(fill="x", side="top")

        # 1b. Game Tab Switcher Bar (Minecraft | OpenFront | Minigames)
        tab_bar = tk.Frame(shell, bg=SUB_CARD, height=40)
        tab_bar.pack(fill="x", side="top")
        tab_bar.pack_propagate(False)

        self.tab_buttons = {}
        tab_inner = tk.Frame(tab_bar, bg=SUB_CARD)
        tab_inner.pack(side="left", padx=14, pady=4)
        for tkey, tlabel in (
            ("minecraft", "⛏  MINECRAFT"),
            ("openfront", "⚔  OPENFRONT (STEAM ANALYSE)"),
            ("minigames", "🎮  MINIGAMES (PIXWEB)"),
        ):
            tb = tk.Button(
                tab_inner, text=tlabel, command=lambda k=tkey: self.switch_game_tab(k),
                bg=CARD, fg=MUTED, activebackground=CARD_HOVER, activeforeground=TEXT,
                font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=14, pady=5
            )
            tb.pack(side="left", padx=(0, 8))
            self.tab_buttons[tkey] = tb

        self.header_status_badge = tk.Label(
            tab_bar, text=f"○ ID: {self.client_id_var.get()}",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), padx=10, pady=3
        )
        self.header_status_badge.pack(side="right", padx=14, pady=6)

        tk.Frame(shell, bg=BORDER_DIM, height=1).pack(fill="x", side="top")

        # Container fuer alle 3 Tabs (Minecraft, OpenFront & Minigames)
        self.tab_container = tk.Frame(shell, bg=BG)
        self.tab_container.pack(fill="both", expand=True)

        # --- TAB 1: MINECRAFT 3-Column Grid ---
        body = tk.Frame(self.tab_container, bg=BG)
        self.mc_tab_frame = body
        body.grid_rowconfigure(0, weight=1)
        body.grid_columnconfigure(0, weight=0, minsize=250)
        body.grid_columnconfigure(1, weight=1, minsize=460)
        body.grid_columnconfigure(2, weight=0, minsize=320)

        # --- COLUMN 0: Version Switcher ---
        sidebar = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        sidebar.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        badge_box = tk.Frame(sidebar, bg=SUB_CARD, highlightbackground=BORDER, highlightthickness=1)
        badge_box.pack(side="bottom", fill="x", padx=9, pady=7)
        for feat in ("✔ Fabric + Clients eingebaut", "✔ Echte 3D Skin-Engine", "✔ v2.3 Ghost-Stealth & Anti-Spam"):
            tk.Label(badge_box, text=feat, bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x", padx=9, pady=1)

        tk.Label(sidebar, text="VERSIONEN", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=14, pady=(8, 3))

        for v in VERSIONS:
            card_wrap = tk.Frame(sidebar, bg=CARD, cursor="hand2", highlightbackground=BORDER_DIM, highlightthickness=1)
            card_wrap.pack(fill="x", padx=9, pady=2)

            accent_bar = tk.Frame(card_wrap, bg=BORDER_DIM, width=4)
            accent_bar.pack(side="left", fill="y")

            inner = tk.Frame(card_wrap, bg=CARD)
            inner.pack(side="left", fill="both", expand=True)

            top_row = tk.Frame(inner, bg=CARD)
            top_row.pack(fill="x", padx=8, pady=(4, 1))
            lbl_name = tk.Label(top_row, text=v["label"], bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"))
            lbl_name.pack(side="left")
            lbl_mc = tk.Label(top_row, text=v["mc"], bg=SUB_CARD, fg=v["accent"], font=("Segoe UI", 7, "bold"), padx=5, pady=1)
            lbl_mc.pack(side="right")

            lbl_sub = tk.Label(inner, text="Bereit", bg=CARD, fg=MUTED, font=("Segoe UI", 7))
            lbl_sub.pack(anchor="w", padx=8, pady=(0, 4))

            for w in (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub):
                w.bind("<Button-1>", lambda _e, vid=v["id"]: self.select_version(vid))
                w.bind("<Enter>", lambda _e, vid=v["id"]: self._hover_version(vid, True))
                w.bind("<Leave>", lambda _e, vid=v["id"]: self._hover_version(vid, False))

            self.version_buttons[v["id"]] = (card_wrap, accent_bar, inner, top_row, lbl_name, lbl_mc, lbl_sub)

        # --- COLUMN 1: Hero Card + Status + PAKETE + 1-Click START ---
        center = tk.Frame(body, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        center.grid(row=0, column=1, sticky="nsew", padx=(0, 10))

        hero = tk.Frame(center, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        hero.pack(fill="x", padx=14, pady=(12, 8))

        if self.logo_card_photo:
            tk.Label(hero, image=self.logo_card_photo, bg=CARD).pack(side="left", padx=12, pady=10)

        hero_txt = tk.Frame(hero, bg=CARD)
        hero_txt.pack(side="left", fill="both", expand=True, padx=(4, 12), pady=8)

        self.det_mc_badge = tk.Label(hero_txt, text="", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), padx=9, pady=2)
        self.det_mc_badge.pack(anchor="w")

        self.det_title = tk.Label(hero_txt, text="", bg=CARD, fg=TEXT, font=("Segoe UI", 14, "bold"), anchor="w")
        self.det_title.pack(anchor="w", pady=(3, 0))

        self.det_desc = tk.Label(hero_txt, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8), justify="left", anchor="w")
        self.det_desc.pack(fill="x", pady=(3, 0))
        hero_txt.bind("<Configure>", lambda e: self.det_desc.configure(wraplength=max(180, e.width - 12)))

        chips_row = tk.Frame(center, bg=PANEL)
        chips_row.pack(fill="x", padx=14, pady=(0, 7))
        for _ in range(3):
            chip = tk.Label(
                chips_row, text="", bg=SUB_CARD, fg=TEXT,
                font=("Segoe UI", 8, "bold"), padx=8, pady=4,
                highlightbackground=BORDER, highlightthickness=1
            )
            chip.pack(side="left", expand=True, fill="x", padx=3)
            self.highlight_labels.append(chip)

        # Status & Lizenz Card
        info_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        info_card.pack(fill="x", padx=14, pady=(0, 8))

        r_fab = tk.Frame(info_card, bg=CARD)
        r_fab.pack(fill="x", padx=12, pady=(8, 4))
        tk.Label(r_fab, text="Fabric Paket:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.fabric_auto_lbl = tk.Label(r_fab, text="", bg=CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), anchor="w")
        self.fabric_auto_lbl.pack(side="left", fill="x", expand=True)

        tk.Frame(info_card, bg=BORDER_DIM, height=1).pack(fill="x", padx=12)

        r_jar = tk.Frame(info_card, bg=CARD)
        r_jar.pack(fill="x", padx=12, pady=4)
        tk.Label(r_jar, text="Client-Datei:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_jar, "JAR / ZIP...", self.import_mod_jar, bg=CARD_HOVER, fg=TEXT).pack(side="right")
        self.jar_status_lbl = tk.Label(r_jar, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        self.jar_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        tk.Frame(info_card, bg=BORDER_DIM, height=1).pack(fill="x", padx=12)

        r_lic = tk.Frame(info_card, bg=CARD)
        r_lic.pack(fill="x", padx=12, pady=(4, 8))
        tk.Label(r_lic, text="Lizenz:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), width=12, anchor="w").pack(side="left")
        self.make_btn(r_lic, "Ordner", self.open_current_instance_dir, bg=SUB_CARD, fg=CYAN).pack(side="right")
        self.lic_status_lbl = tk.Label(r_lic, text="", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
        self.lic_status_lbl.pack(side="left", fill="x", expand=True, padx=(0, 8))

        # --- PAKETE CARD (Individualisiert pro Version + Shop-Link!) ---
        pkg_card = tk.Frame(center, bg=CARD, highlightbackground=BORDER, highlightthickness=1)
        pkg_card.pack(fill="both", expand=True, padx=14, pady=(0, 8))

        pkg_head = tk.Frame(pkg_card, bg=SUB_CARD)
        pkg_head.pack(fill="x")
        self.pkg_title_lbl = tk.Label(
            pkg_head, text="PAKETE", bg=SUB_CARD, fg=TEXT,
            font=("Segoe UI", 9, "bold"), padx=10, pady=5
        )
        self.pkg_title_lbl.pack(side="left")
        self.pkg_sub_lbl = tk.Label(
            pkg_head, text="Free • Premium • Ultra Pass", bg=SUB_CARD, fg=MUTED,
            font=("Segoe UI", 8, "bold"), padx=10, pady=5
        )
        self.pkg_sub_lbl.pack(side="right")

        pkg_grid = tk.Frame(pkg_card, bg=CARD)
        pkg_grid.pack(fill="both", expand=True, padx=8, pady=(6, 4))
        pkg_grid.grid_rowconfigure(0, weight=1)

        col_specs = [
            ("free", "FREE", GREEN),
            ("premium", "PREMIUM", GOLD),
            ("ultra", "ULTRA PASS", CYAN),
        ]
        for ci, (ckey, ctitle, ccol) in enumerate(col_specs):
            pkg_grid.grid_columnconfigure(ci, weight=1, uniform="pkgcol")
            col_frame = tk.Frame(pkg_grid, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
            col_frame.grid(row=0, column=ci, sticky="nsew", padx=3, pady=2)

            top_strip = tk.Frame(col_frame, bg=ccol, height=3)
            top_strip.pack(fill="x")

            hdr_lbl = tk.Label(col_frame, text=ctitle, bg=SUB_CARD, fg=ccol, font=("Segoe UI", 9, "bold"), anchor="w")
            hdr_lbl.pack(fill="x", padx=8, pady=(5, 2))

            body_lbl = tk.Label(
                col_frame, text="", bg=SUB_CARD, fg=TEXT,
                font=("Segoe UI", 8), justify="left", anchor="nw"
            )
            body_lbl.pack(fill="both", expand=True, padx=8, pady=(0, 6))
            col_frame.bind("<Configure>", lambda e, bl=body_lbl: bl.configure(wraplength=max(110, e.width - 18)))

            self.pkg_col_widgets[ckey] = (col_frame, top_strip, hdr_lbl, body_lbl, ccol)

        # Shop Footer inside PAKETE card
        shop_bar = tk.Frame(pkg_card, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        shop_bar.pack(fill="x", padx=8, pady=(2, 7))

        self.make_btn(shop_bar, "Shop oeffnen ↗", self.open_shop_url, bg=ACCENT, fg="#ffffff").pack(side="right", padx=6, pady=4)
        shop_txt = tk.Frame(shop_bar, bg=SUB_CARD)
        shop_txt.pack(side="left", fill="x", expand=True, padx=8, pady=4)
        tk.Label(shop_txt, text="Alle Lizenzen erwerben unter:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        shop_link = tk.Label(
            shop_txt, text=f"  {SHOP_URL}", bg=SUB_CARD, fg=CYAN,
            font=("Segoe UI", 8, "bold underline"), cursor="hand2"
        )
        shop_link.pack(side="left")
        shop_link.bind("<Button-1>", lambda _e: self.open_shop_url())

        # Bottom 1-Click START Bar
        action_bar = tk.Frame(center, bg=PANEL)
        action_bar.pack(fill="x", side="bottom", padx=14, pady=(2, 12))

        self.play_btn = NeonPlayButton(action_bar, "▶  START", self.launch_selected, height=54)
        self.play_btn.pack(fill="x")

        self.hint_lbl = tk.Label(
            action_bar,
            text="Klicke auf START — Fabric Loader, Fabric API & dein Profil-Logo werden automatisch eingerichtet. Lizenzen loest du im Spiel per /code ein.",
            bg=PANEL, fg=MUTED, font=("Segoe UI", 8), justify="center"
        )
        self.hint_lbl.pack(fill="x", pady=(6, 0))
        action_bar.bind("<Configure>", lambda e: self.hint_lbl.configure(wraplength=max(220, e.width - 10)))

        # --- COLUMN 2: TRUE 3D Skin Viewport ---
        right_panel = tk.Frame(body, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right_panel.grid(row=0, column=2, sticky="nsew")

        stage_head = tk.Frame(right_panel, bg=PANEL)
        stage_head.pack(fill="x", padx=12, pady=(10, 4))
        tk.Label(stage_head, text="ECHTER 3D SKIN", bg=PANEL, fg=MAGENTA, font=("Segoe UI", 9, "bold")).pack(side="left")
        self.skin_state_lbl = tk.Label(stage_head, text="LIVE 3D", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 7, "bold"), padx=7, pady=2)
        self.skin_state_lbl.pack(side="right")

        self.stage_w = 294
        self.stage_h = 370
        self.stage_canvas = tk.Canvas(
            right_panel, width=self.stage_w, height=self.stage_h,
            bg=STAGE_BG, highlightthickness=1, highlightbackground=BORDER, cursor="fleur"
        )
        self.stage_canvas.pack(padx=12, pady=4)
        self.stage_canvas.bind("<Enter>", lambda _e: setattr(self, "mouse_in_stage", True))
        self.stage_canvas.bind("<Leave>", self._on_stage_leave)
        self.stage_canvas.bind("<ButtonPress-1>", self._on_drag_start)
        self.stage_canvas.bind("<B1-Motion>", self._on_drag_move)
        self.stage_canvas.bind("<ButtonRelease-1>", self._on_drag_end)
        self.stage_canvas.bind("<Double-Button-1>", self._reset_3d_camera)

        pose_row = tk.Frame(right_panel, bg=PANEL)
        pose_row.pack(fill="x", padx=12, pady=(4, 6))
        for idx, (pose_key, pose_label) in enumerate(SKIN_POSES):
            pose_row.grid_columnconfigure(idx, weight=1, uniform="pose")
            pb = tk.Button(
                pose_row, text=pose_label, command=lambda p=pose_key: self.set_skin_pose(p),
                bg=CARD, fg=MUTED, font=("Segoe UI", 7, "bold"),
                relief="flat", cursor="hand2", padx=2, pady=5
            )
            pb.grid(row=0, column=idx, sticky="ew", padx=2)
            self.pose_buttons[pose_key] = pb

        name_box = tk.Frame(right_panel, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        name_box.pack(fill="x", padx=12, pady=(2, 10))
        tk.Label(name_box, text="Minecraft-Name (Ziehen = 360° Drehen):", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=9, pady=(6, 2))
        n_row = tk.Frame(name_box, bg=CARD)
        n_row.pack(fill="x", padx=8, pady=(0, 8))
        self.make_btn(n_row, "Laden", self.apply_player_name, bg=ACCENT, fg="#ffffff").pack(side="right", padx=(6, 0))
        name_entry = tk.Entry(
            n_row, textvariable=self.player_name_var, bg=INPUT_BG, fg=TEXT,
            insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold")
        )
        name_entry.pack(side="left", fill="x", expand=True, ipady=5)
        name_entry.bind("<Return>", lambda _e: self.apply_player_name())

        # --- TAB 2: OPENFRONT (NUR STEAM — PRAEZISE GEWINNWAHRSCHEINLICHKEIT) ---
        self.openfront_tab_frame = tk.Frame(self.tab_container, bg=BG)
        self._build_openfront_tab(self.openfront_tab_frame)

        # --- TAB 3: MINIGAMES (PIXWEB: CHATROOM | PIX ARENA | FIRST-PERSON 1v1) ---
        self.minigames_tab_frame = tk.Frame(self.tab_container, bg=BG)
        self._build_minigames_tab(self.minigames_tab_frame)

        # Aktiven Tab sichtbar schalten
        self.switch_game_tab(self.active_tab, save=False)

        status_bar = tk.Frame(shell, bg=SUB_CARD, height=28, highlightbackground=BORDER_DIM, highlightthickness=1)
        status_bar.pack(fill="x", side="bottom")
        status_bar.pack_propagate(False)
        self.status_lbl = tk.Label(status_bar, textvariable=self.status_var, bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8))
        self.status_lbl.pack(side="left", padx=12)

    def switch_game_tab(self, tab_key: str, save: bool = True):
        if tab_key not in ("minecraft", "openfront", "minigames"):
            tab_key = "minecraft"
        self.active_tab = tab_key
        if tab_key != "minigames" and hasattr(self, "fps_game"):
            self.fps_game._set_mouse_lock(False)
        for fr in (self.mc_tab_frame, self.openfront_tab_frame, self.minigames_tab_frame):
            fr.pack_forget()
        if self.active_tab == "minecraft":
            self.mc_tab_frame.pack(fill="both", expand=True, padx=12, pady=10)
        elif self.active_tab == "openfront":
            self.openfront_tab_frame.pack(fill="both", expand=True, padx=12, pady=10)
            self._refresh_openfront_analyzer_ui()
        else:
            self.minigames_tab_frame.pack(fill="both", expand=True, padx=12, pady=10)
            self._refresh_pixweb_ui()

        active_colors = {
            "minecraft": (ACCENT, "#ffffff"),
            "openfront": (CYAN, "#041924"),
            "minigames": (MAGENTA, "#ffffff"),
        }
        for k, btn in self.tab_buttons.items():
            if k == self.active_tab:
                bg_c, fg_c = active_colors[k]
                btn.configure(bg=bg_c, fg=fg_c)
            else:
                btn.configure(bg=CARD, fg=MUTED)
        if save:
            self.save_config()

    # ------------------------------------------------------------------
    # HINTERGRUND-MODUS & WINDOWS SYSTEM-TRAY
    # ------------------------------------------------------------------
    def _ensure_tray_icon(self):
        if not HAS_TRAY or not HAS_PIL or self.tray_icon is not None:
            return
        try:
            icon_img = None
            for rel in ("assets/icons/icon_64.png", "assets/mc_profile_icon.png", "assets/logo_small.png"):
                p = resource_path(rel)
                if p.exists():
                    icon_img = Image.open(p).convert("RGBA").resize((64, 64), Image.Resampling.LANCZOS)
                    break
            if icon_img is None:
                icon_img = Image.new("RGBA", (64, 64), (140, 45, 225, 255))

            menu = pystray.Menu(
                pystray.MenuItem("Pix Client oeffnen", lambda _i, _it: self.root.after(0, self.restore_from_background), default=True),
                pystray.MenuItem("Minecraft Tab", lambda _i, _it: self.root.after(0, lambda: (self.restore_from_background(), self.switch_game_tab("minecraft")))),
                pystray.MenuItem("OpenFront (Steam Analyse)", lambda _i, _it: self.root.after(0, lambda: (self.restore_from_background(), self.switch_game_tab("openfront")))),
                pystray.MenuItem("Minigames (PixWeb)", lambda _i, _it: self.root.after(0, lambda: (self.restore_from_background(), self.switch_game_tab("minigames")))),
                pystray.Menu.SEPARATOR,
                pystray.MenuItem("Beenden", lambda _i, _it: self.root.after(0, self.force_quit_app)),
            )
            self.tray_icon = pystray.Icon("PixClientLauncher", icon_img, f"Pix Client {APP_VERSION} (Im Hintergrund aktiv)", menu)
            self.tray_thread = threading.Thread(target=self.tray_icon.run, daemon=True, name="PixSystemTray")
            self.tray_thread.start()
        except Exception:
            self.tray_icon = None

    def _stop_tray_icon(self):
        if self.tray_icon is not None:
            try:
                self.tray_icon.stop()
            except Exception:
                pass
            self.tray_icon = None

    def minimize_to_background(self):
        self.save_config()
        if HAS_TRAY and HAS_PIL:
            self._ensure_tray_icon()
            self.window_hidden_to_tray = True
            try:
                self.root.withdraw()
            except Exception:
                pass
            try:
                if self.tray_icon is not None:
                    self.tray_icon.notify("Pix Client laeuft im Hintergrund weiter (Klick aufs Symbol zum Oeffnen).", "Pix Client v1")
            except Exception:
                pass
        else:
            self.set_status("Pix Client minimiert — PixWeb & OpenFront Analyse laufen im Hintergrund weiter.", ok=True)
            try:
                self.root.iconify()
            except Exception:
                pass

    def restore_from_background(self):
        self.window_hidden_to_tray = False
        try:
            self.root.deiconify()
            self.root.state("normal")
            self.root.lift()
            self.root.focus_force()
            self.draw_skin_stage()
        except Exception:
            pass

    # ------------------------------------------------------------------
    # LIVE POLL LOOP (OPENFRONT STEAM ANALYSE + PIXWEB + SUPPORT SYNC)
    # ------------------------------------------------------------------
    def _poll_live_services_ui(self):
        if self._closing:
            return
        try:
            self._refresh_openfront_analyzer_ui()
        except Exception:
            pass
        try:
            if hasattr(self, "pixweb") and self.pixweb is not None:
                self._process_pixweb_events_on_ui()
        except Exception:
            pass
        try:
            self._enforce_network_and_lockdown_gate()
        except Exception:
            pass
        if not self._closing:
            self.root.after(650, self._poll_live_services_ui)

    # ------------------------------------------------------------------
    # TAB 2: OPENFRONT (NUR STEAM — PRAEZISE GEWINNWAHRSCHEINLICHKEITS-ANALYSE)
    # ------------------------------------------------------------------
    def _build_openfront_tab(self, parent):
        parent.grid_rowconfigure(0, weight=1)
        parent.grid_columnconfigure(0, weight=1, uniform="ofcol")
        parent.grid_columnconfigure(1, weight=1, uniform="ofcol")

        left = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        of_bar = tk.Frame(left, bg=PANEL)
        of_bar.pack(fill="x", side="bottom", padx=14, pady=(6, 12))
        of_bar.grid_columnconfigure(0, weight=2)
        of_bar.grid_columnconfigure(1, weight=1)

        tk.Button(
            of_bar, text="🎮  STEAM OPENFRONT STARTEN (MIT LIVE-ANALYSE)",
            command=self.launch_openfront_steam,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=11
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))

        tk.Button(
            of_bar, text="📋 Steam-Option kopieren", command=self.copy_openfront_steam_option,
            bg=CYAN, fg="#041924", activebackground="#67e8f9", activeforeground="#041924",
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=11
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        hero = tk.Frame(left, bg=CARD, highlightbackground=CYAN, highlightthickness=1)
        hero.pack(fill="x", padx=14, pady=(12, 8))
        h_in = tk.Frame(hero, bg=CARD)
        h_in.pack(fill="x", padx=12, pady=9)

        h_top = tk.Frame(h_in, bg=CARD)
        h_top.pack(fill="x")
        tk.Label(h_top, text="OPENFRONT  •  STEAM EDITION ONLY", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), padx=8, pady=2).pack(side="left")
        self.of_live_badge = tk.Label(h_top, text="○ WARTET AUF STEAM OPENFRONT", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), padx=8, pady=2)
        self.of_live_badge.pack(side="right")

        tk.Label(h_in, text="Praezise Gewinnwahrscheinlichkeit", bg=CARD, fg=TEXT, font=("Segoe UI", 15, "bold")).pack(anchor="w", pady=(4, 0))
        sub = tk.Label(
            h_in,
            text="100% passiver Live-Analyzer fuer Steam OpenFront (greift nicht ins Spiel ein): berechnet deine exakte Siegchance aus Leaderboard-Rang, Gebiets-Anteil, Truppen-Sweetspot, Gold & 45s-Momentum.",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), justify="left", anchor="w"
        )
        sub.pack(fill="x", pady=(2, 0))
        h_in.bind("<Configure>", lambda e: sub.configure(wraplength=max(220, e.width - 12)))

        gauge_card = tk.Frame(left, bg=CARD, highlightbackground=GREEN, highlightthickness=1)
        gauge_card.pack(fill="both", expand=True, padx=14, pady=(0, 6))
        tk.Label(gauge_card, text="LIVE SIEG-PROGNOSE & VERLAUFS-GRAPH (STEAM CDP)", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        g_in = tk.Frame(gauge_card, bg=CARD)
        g_in.pack(fill="both", expand=True, padx=12, pady=8)

        p_row = tk.Frame(g_in, bg=CARD)
        p_row.pack(fill="x")
        self.of_big_prob_lbl = tk.Label(p_row, text="—%", bg=CARD, fg=MUTED, font=("Segoe UI", 36, "bold"))
        self.of_big_prob_lbl.pack(side="left")
        p_meta = tk.Frame(p_row, bg=CARD)
        p_meta.pack(side="left", padx=14, fill="x", expand=True)
        self.of_conf_lbl = tk.Label(p_meta, text="Messgenauigkeit: Warte auf Match", bg=CARD, fg=CYAN, font=("Segoe UI", 9, "bold"), anchor="w")
        self.of_conf_lbl.pack(fill="x")
        self.of_mom_lbl = tk.Label(p_meta, text="Momentum (45s): —", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), anchor="w")
        self.of_mom_lbl.pack(fill="x", pady=(2, 0))
        self.of_steam_lbl = tk.Label(p_meta, text="Steam OpenFront: Pruefe Installation...", bg=CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w")
        self.of_steam_lbl.pack(fill="x", pady=(2, 0))

        self.of_graph_canvas = tk.Canvas(g_in, bg="#0d071c", height=145, highlightthickness=1, highlightbackground=BORDER_DIM)
        self.of_graph_canvas.pack(fill="both", expand=True, pady=(8, 4))
        self.of_graph_canvas.bind("<Configure>", lambda _e: self._draw_openfront_prob_graph())

        self.of_advice_lbl = tk.Label(
            g_in, text="Starte Steam OpenFront ueber den gruenen Button unten (im Spiel: F9 = HUD ein/aus).",
            bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), anchor="w", padx=9, pady=6
        )
        self.of_advice_lbl.pack(fill="x", pady=(2, 0))

        right = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        fac_card = tk.Frame(right, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        fac_card.pack(fill="x", padx=14, pady=(12, 8))
        tk.Label(fac_card, text="5-FAKTOREN PRAEZISIONS-MODELL (GEWICHTETE BEWERTUNG)", bg=SUB_CARD, fg=MAGENTA, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        f_in = tk.Frame(fac_card, bg=CARD)
        f_in.pack(fill="x", padx=12, pady=9)
        self.of_factor_bars = {}
        for fkey, flabel, fcol in (
            ("territory", "Territorium & Rang (32%)", CYAN),
            ("military", "Militaer & Truppen-Sweetspot (26%)", GREEN),
            ("economy", "Wirtschaft & Gold (16%)", GOLD),
            ("momentum", "Momentum / 45s-Trend (16%)", MAGENTA),
            ("competition", "Lobby-Konkurrenz (10%)", ACCENT),
        ):
            row = tk.Frame(f_in, bg=CARD)
            row.pack(fill="x", pady=4)
            top_r = tk.Frame(row, bg=CARD)
            top_r.pack(fill="x")
            tk.Label(top_r, text=flabel, bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(side="left")
            val_lbl = tk.Label(top_r, text="—", bg=CARD, fg=fcol, font=("Segoe UI", 8, "bold"))
            val_lbl.pack(side="right")
            bar_cv = tk.Canvas(row, bg=SUB_CARD, height=9, highlightthickness=0)
            bar_cv.pack(fill="x", pady=(2, 0))
            self.of_factor_bars[fkey] = (val_lbl, bar_cv, fcol)

        tel_card = tk.Frame(right, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        tel_card.pack(fill="both", expand=True, padx=14, pady=(0, 12))
        tk.Label(tel_card, text="LIVE MATCH-TELEMETRIE (DU VS. PLATZ #1)", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")

        t_in = tk.Frame(tel_card, bg=CARD)
        t_in.pack(fill="both", expand=True, padx=12, pady=10)

        self.of_metric_labels = {}
        for mkey, mtitle in (
            ("rank", "Aktueller Rang:"),
            ("land", "Dein Gebiet vs. Platz #1:"),
            ("troops", "Truppen / Max (Sweetspot 42-68%):"),
            ("growth", "Truppen-Wachstum:"),
            ("gold", "Dein Gold vs. Platz #1:"),
        ):
            mr = tk.Frame(t_in, bg=SUB_CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
            mr.pack(fill="x", pady=3)
            tk.Label(mr, text=mtitle, bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), padx=10, pady=6).pack(side="left")
            vl = tk.Label(mr, text="—", bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 9, "bold"), padx=10, pady=6)
            vl.pack(side="right")
            self.of_metric_labels[mkey] = vl

        note = tk.Label(
            t_in,
            text="Hinweis: OpenFront laeuft rein ueber Steam — ohne Auto-Steuerung. Dieser Tab zeigt nur die hochpraezise Live-Gewinnwahrscheinlichkeit (F9 im Spiel = HUD ein/aus).",
            bg=CARD, fg=MUTED, font=("Segoe UI", 8), justify="left", anchor="w"
        )
        note.pack(fill="x", side="bottom", pady=(8, 0))
        t_in.bind("<Configure>", lambda e: note.configure(wraplength=max(220, e.width - 12)))

    def _openfront_steam_worker(self):
        last_scan_exe = 0.0
        last_proc_check = 0.0
        cached_exe = None
        running = False
        while not self._monitor_stop.is_set():
            now = time.time()
            if now - last_scan_exe > 20.0:
                last_scan_exe = now
                cached_exe, _aid = find_openfront_steam_info()
            if now - last_proc_check > 2.5:
                last_proc_check = now
                running = detect_openfront_steam_running()

            ws_url, cdp_port = cdp_find_openfront_ws() if (running or self.active_tab == "openfront") else (None, 0)
            cdp_ok = False
            if ws_url:
                try:
                    ok_chk, ver = cdp_eval_js(ws_url, "window.__PIX_OF_ANALYZER_VER__ || 0", timeout=2.5)
                    if ok_chk and ver != 1:
                        cdp_eval_js(ws_url, generate_openfront_analyzer_js(), timeout=3.5)
                    ok_rd, raw = cdp_eval_js(ws_url, "(typeof window.__PIX_OF_ANALYZER_READ__ === 'function' ? window.__PIX_OF_ANALYZER_READ__() : '')", timeout=2.5)
                    if ok_rd:
                        cdp_ok = True
                        if isinstance(raw, str) and raw.startswith("{"):
                            try:
                                self.of_live_data = json.loads(raw)
                            except Exception:
                                pass
                except Exception:
                    cdp_ok = False

            self.of_steam_state = {
                "installed": cached_exe is not None,
                "exe_path": str(cached_exe) if cached_exe else "",
                "running": running or cdp_ok,
                "cdp_connected": cdp_ok,
                "cdp_port": cdp_port,
            }
            self._monitor_stop.wait(0.9 if cdp_ok else 1.8)

    def _draw_openfront_prob_graph(self):
        cv = getattr(self, "of_graph_canvas", None)
        if cv is None:
            return
        try:
            if not cv.winfo_exists():
                return
        except Exception:
            return
        cv.delete("all")
        w, h = max(200, cv.winfo_width()), max(100, cv.winfo_height())
        for pct in (25, 50, 75):
            y = h - (pct / 100.0) * (h - 20) - 10
            cv.create_line(28, y, w - 10, y, fill="#1d1238", dash=(3, 3))
            cv.create_text(14, y, text=f"{pct}%", fill="#6e5c99", font=("Segoe UI", 7))

        hist = (self.of_live_data or {}).get("prob_history") or []
        if len(hist) < 2:
            cv.create_text(w * 0.5, h * 0.5, text="Verlaufs-Graph erscheint sobald ein Steam-Match laeuft...", fill="#735c9e", font=("Segoe UI", 8, "bold"))
            return

        pts = []
        n = len(hist)
        for i, item in enumerate(hist):
            px = 32 + (i / max(1, n - 1)) * (w - 44)
            p_val = max(0, min(100, float(item.get("p", 0))))
            py = h - 10 - (p_val / 100.0) * (h - 20)
            pts.extend([px, py])
        last_p = float(hist[-1].get("p", 0))
        line_col = GREEN if last_p >= 65 else (GOLD if last_p >= 35 else RED)
        cv.create_line(*pts, fill=line_col, width=2.5, smooth=True)
        cv.create_oval(pts[-2] - 4, pts[-1] - 4, pts[-2] + 4, pts[-1] + 4, fill=line_col, outline="#ffffff")

    def _refresh_openfront_analyzer_ui(self):
        st = self.of_steam_state
        d = self.of_live_data or {}
        cdp = st.get("cdp_connected", False)
        in_match = bool(cdp and d.get("in_match"))

        if hasattr(self, "header_status_badge") and self.header_status_badge.winfo_exists():
            pw_snap = self.pixweb.get_snapshot()
            if in_match:
                self.header_status_badge.configure(text=f"📊 OPENFRONT SIEGCHANCE: {d.get('win_prob', 0)}%", fg=GREEN)
            elif pw_snap["connected"]:
                self.header_status_badge.configure(text=f"● PIXWEB GEKOPPELT: {pw_snap['partner_id']}", fg=GREEN)
            elif pw_snap["online_connected"]:
                self.header_status_badge.configure(text=f"● PIXWEB ONLINE ({pw_snap['client_id']})", fg=CYAN)
            else:
                self.header_status_badge.configure(text=f"○ ID: {self.client_id_var.get()}", fg=MUTED)

        if not hasattr(self, "of_live_badge") or not self.of_live_badge.winfo_exists():
            return

        if cdp and in_match:
            self.of_live_badge.configure(text="● STEAM ANALYSE LIVE", fg=GREEN)
        elif cdp:
            self.of_live_badge.configure(text="● STEAM VERBUNDEN (LOBBY)", fg=CYAN)
        elif st.get("running"):
            self.of_live_badge.configure(text="⚠ STEAM OHNE PORT 9222", fg=GOLD)
        else:
            self.of_live_badge.configure(text="○ WARTET AUF STEAM OPENFRONT", fg=MUTED)

        if cdp:
            self.of_steam_lbl.configure(text=f"✔ Steam OpenFront verbunden (CDP Port {st.get('cdp_port', OPENFRONT_CDP_PORT)})", fg=GREEN)
        elif st.get("running"):
            self.of_steam_lbl.configure(text="⚠ Laeuft ohne Port 9222 — unten 'STEAM OPENFRONT STARTEN' klicken!", fg=GOLD)
        elif st.get("installed"):
            self.of_steam_lbl.configure(text="✔ Steam OpenFront gefunden (AppID 3560670)", fg=CYAN)
        else:
            self.of_steam_lbl.configure(text="• Steam OpenFront ueber den Button unten starten", fg=MUTED)

        if in_match:
            p = int(d.get("win_prob", 0))
            pcol = GREEN if p >= 65 else (GOLD if p >= 35 else RED)
            self.of_big_prob_lbl.configure(text=f"{p}%", fg=pcol)
            self.of_conf_lbl.configure(text=f"Messgenauigkeit: {d.get('confidence', 'Hoch')}")
            self.of_mom_lbl.configure(text=f"Momentum (45s): {d.get('momentum_label', 'Stabil')} ({d.get('trend_delta_pct', 0):+.2f}% Land)")
            self.of_advice_lbl.configure(text=d.get("advice", ""), fg=pcol)
            facs = d.get("factors") or {}
            for fk, (vlbl, bcv, fcol) in self.of_factor_bars.items():
                val = max(0, min(100, int(facs.get(fk, 0))))
                vlbl.configure(text=f"{val} / 100")
                bcv.delete("all")
                bw = max(80, bcv.winfo_width())
                bcv.create_rectangle(0, 0, int(bw * (val / 100.0)), 9, fill=fcol, outline="")
            rk = f"#{d.get('rank', 0)} von {d.get('total_players', 0)}" if d.get("rank", 0) > 0 else "—"
            self.of_metric_labels["rank"].configure(text=rk, fg=CYAN)
            self.of_metric_labels["land"].configure(text=f"{float(d.get('my_land_pct', 0)):.2f}%  vs.  {float(d.get('leader_land_pct', 0)):.2f}% ({d.get('leader_name', '—')})")
            self.of_metric_labels["troops"].configure(text=f"{d.get('troops_text', '—')} / {d.get('max_troops_text', '—')} ({d.get('troop_fill_pct', 0)}%)", fg=GREEN if 40 <= int(d.get("troop_fill_pct", 0)) <= 70 else GOLD)
            g_s = int(d.get("growth_per_sec", 0))
            self.of_metric_labels["growth"].configure(text=f"+{g_s}/s" if g_s > 0 else "—")
            self.of_metric_labels["gold"].configure(text=f"{d.get('gold_text', '—')}  (Top: {int(d.get('leader_gold_num', 0)):,})".replace(",", "."), fg=GOLD)
        else:
            self.of_big_prob_lbl.configure(text="—%", fg=MUTED)
            self.of_conf_lbl.configure(text="Messgenauigkeit: Warte auf Steam-Match")
            self.of_mom_lbl.configure(text="Momentum (45s): —")
            for fk, (vlbl, bcv, _fcol) in self.of_factor_bars.items():
                vlbl.configure(text="—")
                bcv.delete("all")
            for vl in self.of_metric_labels.values():
                vl.configure(text="—", fg=TEXT)
        self._draw_openfront_prob_graph()

    def launch_openfront_steam(self):
        ws_now, _ = cdp_find_openfront_ws()
        if detect_openfront_steam_running() and not ws_now:
            restart = messagebox.askyesno(
                "OpenFront laeuft ohne Analyse-Port",
                "Steam OpenFront ist bereits offen, aber ohne den Analyse-Port (9222).\n\n"
                "Soll der Launcher Steam OpenFront kurz schliessen und mit Live-Sieg-Analyse neu starten?"
            )
            if restart and sys.platform == "win32":
                try:
                    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)
                    subprocess.run(["taskkill", "/F", "/IM", "OpenFront.exe"], capture_output=True, timeout=4, creationflags=flags)
                    time.sleep(0.8)
                except Exception:
                    pass
        exe, appid = find_openfront_steam_info()
        if exe and exe.exists():
            try:
                env = os.environ.copy()
                env["SteamAppId"] = appid
                env["SteamGameId"] = appid
                subprocess.Popen([str(exe), f"--remote-debugging-port={OPENFRONT_CDP_PORT}", "--remote-allow-origins=*"], cwd=str(exe.parent), env=env, close_fds=True)
                self.set_status("Steam OpenFront mit Live-Sieg-Analyse gestartet! (F9 im Spiel = HUD ein/aus)", ok=True)
                return
            except Exception as e:
                self.set_status(f"Direktstart fehlgeschlagen ({e}) — starte ueber Steam...", error=True)
        try:
            webbrowser.open(f"steam://run/{appid}//--remote-debugging-port={OPENFRONT_CDP_PORT} --remote-allow-origins=*/")
            self.set_status("Steam OpenFront ueber Steam gestartet!", ok=True)
        except Exception as e:
            self.set_status(f"Konnte Steam OpenFront nicht starten: {e}", error=True)

    def copy_openfront_steam_option(self):
        opt = f"--remote-debugging-port={OPENFRONT_CDP_PORT} --remote-allow-origins=*"
        self.root.clipboard_clear()
        self.root.clipboard_append(opt)
        self.set_status(f"Kopiert: '{opt}' — in Steam unter OpenFront -> Eigenschaften -> Startoptionen einfuegen!", ok=True)
        messagebox.showinfo(
            "Steam Startoption kopiert!",
            f"Kopiert:\n{opt}\n\n1. Rechtsklick auf OpenFront in Steam -> Eigenschaften -> Allgemein.\n"
            "2. Bei 'Startoptionen' einfuegen.\n3. Die praezise Gewinnwahrscheinlichkeit verbindet sich dann automatisch."
        )

    # ------------------------------------------------------------------
    # TAB 3: MINIGAMES (PIXWEB) — 3 MINIGAMES: CHATROOM | PIX ARENA | FIRST-PERSON 1v1
    # ------------------------------------------------------------------
    def _build_minigames_tab(self, parent):
        sub_bar = tk.Frame(parent, bg=PANEL, highlightbackground=MAGENTA, highlightthickness=1)
        sub_bar.pack(fill="x", side="top", pady=(0, 8))
        sb_in = tk.Frame(sub_bar, bg=PANEL)
        sb_in.pack(fill="x", padx=12, pady=6)

        self.mg_buttons = {}
        for mkey, mlbl in (
            ("chat", "💬  1. CHATROOM"),
            ("arena", "🔫  2. PIX ARENA (SP & MP)"),
            ("fps", "🎯  3. FIRST-PERSON 1v1 (3 AUS 15 WAFFEN)"),
        ):
            b = tk.Button(
                sb_in, text=mlbl, command=lambda k=mkey: self.switch_minigame(k),
                bg=CARD, fg=MUTED, activebackground=CARD_HOVER, activeforeground=TEXT,
                font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=6
            )
            b.pack(side="left", padx=(0, 6))
            self.mg_buttons[mkey] = b

        tk.Button(
            sb_in, text="🌐 PixWeb Portal", command=self.open_pixweb_dialog,
            bg=ACCENT, fg="#ffffff", activebackground=CARD_HOVER, activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=6
        ).pack(side="right")

        self.mg_portal_lbl = tk.Label(sb_in, text="○ PixWeb: Bereit", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="e")
        self.mg_portal_lbl.pack(side="right", padx=10)

        self.mg_container = tk.Frame(parent, bg=BG)
        self.mg_container.pack(fill="both", expand=True)

        self.mg_chat_frame = tk.Frame(self.mg_container, bg=BG)
        self._build_chatroom_view(self.mg_chat_frame)

        self.mg_arena_frame = tk.Frame(self.mg_container, bg=BG)
        self._build_arena_view(self.mg_arena_frame)

        self.mg_fps_frame = tk.Frame(self.mg_container, bg=BG)
        self._build_fps_view(self.mg_fps_frame)

        self.switch_minigame(self.active_minigame)

    def switch_minigame(self, mkey: str):
        if mkey not in ("chat", "arena", "fps"):
            mkey = "chat"
        self.active_minigame = mkey
        if mkey != "fps" and hasattr(self, "fps_game"):
            self.fps_game._set_mouse_lock(False)
        for fr in (self.mg_chat_frame, self.mg_arena_frame, self.mg_fps_frame):
            fr.pack_forget()
        if mkey == "chat":
            self.mg_chat_frame.pack(fill="both", expand=True)
        elif mkey == "arena":
            self.mg_arena_frame.pack(fill="both", expand=True)
        else:
            self.mg_fps_frame.pack(fill="both", expand=True)

        cols = {"chat": (CYAN, "#041924"), "arena": (GREEN, "#06190f"), "fps": (MAGENTA, "#ffffff")}
        for k, btn in self.mg_buttons.items():
            bg_c, fg_c = cols[k] if k == mkey else (CARD, MUTED)
            btn.configure(bg=bg_c, fg=fg_c)

    # --- MINIGAME 1: CHATROOM ---
    def _build_chatroom_view(self, parent):
        inp_card = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        inp_card.pack(fill="x", side="bottom", pady=(8, 0))

        emoji_row = tk.Frame(inp_card, bg=SUB_CARD)
        emoji_row.pack(fill="x", padx=10, pady=(6, 0))
        tk.Label(emoji_row, text="Schnell:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), padx=6).pack(side="left")
        for emo in ("👍", "🔥", "😂", "🎯", "GG!", "Bereit?", "👑"):
            tk.Button(emoji_row, text=emo, command=lambda e=emo: self._chat_insert_emoji(e), bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=7, pady=2).pack(side="left", padx=2, pady=3)
        self.chat_attach_lbl = tk.Label(emoji_row, text="", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"))
        self.chat_attach_lbl.pack(side="right", padx=8)

        send_row = tk.Frame(inp_card, bg=PANEL)
        send_row.pack(fill="x", padx=10, pady=8)

        self.chat_input_var = tk.StringVar(value="")
        self.chat_pending_image = None
        self.chat_image_refs = []

        entry = tk.Entry(send_row, textvariable=self.chat_input_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10))
        entry.pack(side="left", fill="x", expand=True, ipady=6, padx=(0, 6))
        entry.bind("<Return>", lambda _e: self.send_chatroom_message())
        tk.Button(send_row, text="🖼 Bild", command=self.pick_chatroom_image, bg=CARD, fg=GOLD, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=10, pady=6).pack(side="left", padx=(0, 5))
        tk.Button(send_row, text="📨 Senden", command=self.send_chatroom_message, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=14, pady=6).pack(side="left")

        head = tk.Frame(parent, bg=PANEL, highlightbackground=CYAN, highlightthickness=1)
        head.pack(fill="x", side="top", pady=(0, 8))
        h_in = tk.Frame(head, bg=PANEL)
        h_in.pack(fill="x", padx=12, pady=7)
        self.chat_partner_lbl = tk.Label(h_in, text="💬 PIXWEB CHATROOM — Kopple dich ueber das PixWeb Portal!", bg=PANEL, fg=CYAN, font=("Segoe UI", 9, "bold"))
        self.chat_partner_lbl.pack(side="left")
        tk.Button(h_in, text="Chat leeren", command=self.clear_chatroom, bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=9, pady=4).pack(side="right")

        wrap = tk.Frame(parent, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        wrap.pack(fill="both", expand=True)
        self.chat_canvas = tk.Canvas(wrap, bg=CARD, highlightthickness=0)
        sb = tk.Scrollbar(wrap, orient="vertical", command=self.chat_canvas.yview)
        self.chat_canvas.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self.chat_canvas.pack(side="left", fill="both", expand=True)
        self.chat_msg_container = tk.Frame(self.chat_canvas, bg=CARD)
        self._chat_win_id = self.chat_canvas.create_window((0, 0), window=self.chat_msg_container, anchor="nw")
        self.chat_msg_container.bind("<Configure>", lambda _e: self.chat_canvas.configure(scrollregion=self.chat_canvas.bbox("all")))
        self.chat_canvas.bind("<Configure>", lambda e: self.chat_canvas.itemconfigure(self._chat_win_id, width=e.width))
        self._append_chat_bubble("PixWeb System", "Willkommen im verschluesselten PixWeb Chatroom! Du kannst Texte, anklickbare Links (https://...) und Bilder direkt senden.", is_sys=True)

    def _chat_insert_emoji(self, emo: str):
        self.chat_input_var.set((self.chat_input_var.get() + " " + emo).strip())

    def pick_chatroom_image(self):
        fp = filedialog.askopenfilename(title="Bild fuer Chatroom waehlen", filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp *.gif"), ("Alle Dateien", "*.*")])
        if not fp:
            return
        ok, res = compress_image_file_to_b64(fp)
        if not ok:
            self.set_status(str(res), error=True)
            return
        self.chat_pending_image = res
        self.chat_attach_lbl.configure(text=f"📎 Bild bereit: {res['name']}")

    def clear_chatroom(self):
        for w in self.chat_msg_container.winfo_children():
            w.destroy()
        self.chat_image_refs.clear()

    def send_chatroom_message(self):
        if not self.pixweb.get_snapshot()["connected"]:
            self.open_pixweb_dialog()
            self.set_status("Bitte verbinde dich zuerst im PixWeb Portal mit deinem Chat-Partner!", error=True)
            return
        txt = self.chat_input_var.get().strip()
        img = self.chat_pending_image
        if not txt and not img:
            return
        links = extract_urls_from_text(txt)
        if not self.pixweb.send_chat_packet(text=txt, links=links, image_obj=img):
            self.set_status("Nachricht konnte nicht gesendet werden.", error=True)
            return
        my_name = self.player_name_var.get().strip() or self.client_id_var.get()
        self._append_chat_bubble(my_name, txt, links=links, image_obj=img, is_me=True, ts=datetime.now().strftime("%H:%M:%S"))
        self.chat_input_var.set("")
        self.chat_pending_image = None
        self.chat_attach_lbl.configure(text="")

    def _open_image_viewer_popup(self, b64_str: str, title: str = "Bild-Vorschau"):
        pil_img = decode_b64_to_pil(b64_str)
        if pil_img is None:
            return
        win = tk.Toplevel(self.root)
        win.title(title)
        win.configure(bg=BG)
        im_copy = pil_img.copy()
        im_copy.thumbnail((860, 640), Image.Resampling.LANCZOS)
        tk_im = ImageTk.PhotoImage(im_copy)
        lbl = tk.Label(win, image=tk_im, bg=BG)
        lbl._img_ref = tk_im
        lbl.pack(padx=12, pady=12)

    def _append_chat_bubble(self, sender: str, text: str, links=None, image_obj=None, is_me: bool = False, is_sys: bool = False, ts: str = None):
        ts_txt = ts or datetime.now().strftime("%H:%M:%S")
        row = tk.Frame(self.chat_msg_container, bg=CARD)
        row.pack(fill="x", padx=10, pady=4)
        bg_col = SUB_CARD if is_sys else ("#1a1036" if is_me else "#0e2230")
        bd_col = BORDER_DIM if is_sys else (MAGENTA if is_me else CYAN)
        bubble = tk.Frame(row, bg=bg_col, highlightbackground=bd_col, highlightthickness=1)
        bubble.pack(anchor="center" if is_sys else ("e" if is_me else "w"), padx=4)
        hdr_col = GOLD if is_sys else (MAGENTA if is_me else CYAN)
        tk.Label(bubble, text=f"{sender}  •  {ts_txt}", bg=bg_col, fg=hdr_col, font=("Segoe UI", 8, "bold"), anchor="w").pack(fill="x", padx=10, pady=(5, 1))
        if text:
            tk.Label(bubble, text=text, bg=bg_col, fg=TEXT, font=("Segoe UI", 9), justify="left", wraplength=540, anchor="w").pack(fill="x", padx=10, pady=(0, 5))
        for url in (links or []):
            lnk = tk.Label(bubble, text=f"🔗 {url}", bg=bg_col, fg=CYAN, font=("Segoe UI", 8, "underline"), cursor="hand2", anchor="w")
            lnk.pack(fill="x", padx=10, pady=(0, 4))
            lnk.bind("<Button-1>", lambda _e, u=url: webbrowser.open(u))
        if isinstance(image_obj, dict) and image_obj.get("b64"):
            pil_im = decode_b64_to_pil(image_obj["b64"])
            if pil_im is not None:
                pil_im.thumbnail((280, 190), Image.Resampling.LANCZOS)
                tk_im = ImageTk.PhotoImage(pil_im)
                self.chat_image_refs.append(tk_im)
                if len(self.chat_image_refs) > 40:
                    self.chat_image_refs = self.chat_image_refs[-40:]
                im_lbl = tk.Label(bubble, image=tk_im, bg=bg_col, cursor="hand2")
                im_lbl.pack(anchor="w", padx=10, pady=(2, 6))
                im_lbl.bind("<Button-1>", lambda _e, b=image_obj["b64"], n=image_obj.get("name", "Bild"): self._open_image_viewer_popup(b, n))
        self.root.after(40, lambda: self.chat_canvas.yview_moveto(1.0))

    # --- MINIGAME 2: PIX ARENA ---
    def _build_arena_view(self, parent):
        top_bar = tk.Frame(parent, bg=PANEL, highlightbackground=GREEN, highlightthickness=1)
        top_bar.pack(fill="x", side="top", pady=(0, 6))
        r1 = tk.Frame(top_bar, bg=PANEL)
        r1.pack(fill="x", padx=12, pady=6)
        tk.Button(r1, text="▶  SINGLEPLAYER", command=self.arena_game.start_singleplayer, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=(0, 6))
        tk.Button(r1, text="🤝  MP CO-OP (WELLEN)", command=lambda: self.arena_game.start_multiplayer("coop"), bg=CYAN, fg="#041924", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=(0, 6))
        tk.Button(r1, text="⚔  MP 1v1 PvP", command=lambda: self.arena_game.start_multiplayer("pvp"), bg=RED, fg="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=(0, 6))
        tk.Button(r1, text="⏹ Stop", command=lambda: self.arena_game.stop_game(True), bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left")

        w_bar = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        w_bar.pack(fill="x", side="bottom", pady=(6, 0))
        w_in = tk.Frame(w_bar, bg=PANEL)
        w_in.pack(fill="x", padx=10, pady=5)
        weapon_btns = []
        for idx, w in enumerate(ARENA_WEAPONS):
            w_in.grid_columnconfigure(idx, weight=1, uniform="awpn")
            b = tk.Button(w_in, text=w["short"], command=lambda i=idx: self.arena_game.select_weapon(i), bg=SUB_CARD, fg=w["color"], font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", pady=5)
            b.grid(row=0, column=idx, sticky="ew", padx=3)
            weapon_btns.append(b)

        arena_wrap = tk.Frame(parent, bg="#0b0618", highlightbackground=BORDER, highlightthickness=2)
        arena_wrap.pack(fill="both", expand=True)
        arena_cv = tk.Canvas(arena_wrap, bg="#0b0618", highlightthickness=0, cursor="crosshair")
        arena_cv.pack(fill="both", expand=True)
        self.arena_game.attach_canvas(arena_cv, weapon_btns)

    # --- MINIGAME 3: FIRST-PERSON 1v1 (3 AUS 15 WAFFEN) ---
    def _build_fps_view(self, parent):
        top_bar = tk.Frame(parent, bg=PANEL, highlightbackground=MAGENTA, highlightthickness=1)
        top_bar.pack(fill="x", side="top", pady=(0, 6))
        r1 = tk.Frame(top_bar, bg=PANEL)
        r1.pack(fill="x", padx=12, pady=6)
        tk.Button(r1, text="▶  1v1 vs. 3D-BOT (WAFFEN-DRAFT)", command=lambda: self.fps_game.open_draft("sp"), bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=(0, 6))
        tk.Button(r1, text="🎯  MP 1v1 UEBER PIXWEB (3 AUS 15 WAFFEN)", command=lambda: self.fps_game.open_draft("mp"), bg=MAGENTA, fg="#ffffff", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=5).pack(side="left", padx=(0, 6))
        tk.Button(r1, text="⏹ Beenden", command=lambda: self.fps_game.stop_game(True), bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="left")
        tk.Label(r1, text="WASD = Laufen • Maus / Q&E = Drehen • Klick/F = Schiessen • 1-3 = Waffen • ESC = Maus frei", bg=PANEL, fg=MUTED, font=("Segoe UI", 7, "bold")).pack(side="right")

        slot_bar = tk.Frame(parent, bg=PANEL, highlightbackground=BORDER_DIM, highlightthickness=1)
        slot_bar.pack(fill="x", side="bottom", pady=(6, 0))
        s_in = tk.Frame(slot_bar, bg=PANEL)
        s_in.pack(fill="x", padx=10, pady=5)
        slot_btns = []
        for i in range(3):
            s_in.grid_columnconfigure(i, weight=1, uniform="fpsslot")
            sb = tk.Button(s_in, text=f"[{i+1}] Waffe {i+1}", command=lambda idx=i: self.fps_game.select_slot(idx), bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=6)
            sb.grid(row=0, column=i, sticky="ew", padx=4)
            slot_btns.append(sb)

        fps_wrap = tk.Frame(parent, bg="#0a0616", highlightbackground=BORDER, highlightthickness=2)
        fps_wrap.pack(fill="both", expand=True)
        fps_cv = tk.Canvas(fps_wrap, bg="#0a0616", highlightthickness=0, cursor="crosshair")
        fps_cv.pack(fill="both", expand=True)

        draft_frame = tk.Frame(fps_wrap, bg=PANEL, highlightbackground=MAGENTA, highlightthickness=2)
        dh = tk.Frame(draft_frame, bg=SUB_CARD)
        dh.pack(fill="x")
        tk.Label(dh, text="🎯 WAFFEN-DRAFT: WAEHLE GENAU 3 AUS 15 WAFFEN FUER DEIN 1v1!", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 10, "bold"), padx=12, pady=7).pack(side="left")
        tk.Button(dh, text="🎲 Zufaellig 3", command=self.fps_game.randomize_draft, bg=CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=10, pady=4).pack(side="right", padx=10, pady=5)
        draft_info_lbl = tk.Label(draft_frame, text="", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold"), padx=12, pady=5, anchor="w")
        draft_info_lbl.pack(fill="x")
        d_foot = tk.Frame(draft_frame, bg=SUB_CARD)
        d_foot.pack(fill="x", side="bottom")
        draft_ready_btn = tk.Button(d_foot, text="✔  MIT DIESEN 3 WAFFEN KAEMPFEN!", command=self.fps_game.confirm_draft_ready, bg=GREEN, fg="#06190f", font=("Segoe UI", 10, "bold"), relief="flat", cursor="hand2", pady=9)
        draft_ready_btn.pack(fill="x", padx=14, pady=8)

        d_grid = tk.Frame(draft_frame, bg=PANEL)
        d_grid.pack(fill="both", expand=True, padx=10, pady=6)
        for ci in range(5):
            d_grid.grid_columnconfigure(ci, weight=1, uniform="dwcol")
        for ri in range(3):
            d_grid.grid_rowconfigure(ri, weight=1, uniform="dwrow")
        draft_btns = []
        for idx, w in enumerate(FPS_WEAPONS_15):
            b = tk.Button(d_grid, text=f"{w['name']}\n{w['cat']} • {w['dmg']} DMG", command=lambda i=idx: self.fps_game.toggle_draft_weapon(i), bg=SUB_CARD, fg=w["color"], font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2")
            b.grid(row=idx // 5, column=idx % 5, sticky="nsew", padx=4, pady=4)
            draft_btns.append(b)
        self.fps_game.attach_widgets(fps_cv, draft_frame, draft_btns, draft_info_lbl, draft_ready_btn, slot_btns)

    # ------------------------------------------------------------------
    # PIXWEB VERBINDUNGSPORTAL (NUR FUER DIE 3 MINIGAMES + SUPPORT-ONLINE-BASIS)
    # ------------------------------------------------------------------
    def _on_pixweb_bg_event(self, kind: str, payload: dict):
        self._pixweb_event_queue.append((kind, payload))

    def _on_support_updated_bg(self):
        self._support_dirty = True

    def _set_pixweb_dialog_feedback(self, msg: str, color=None):
        dlg = getattr(self, "_pixweb_dialog", None)
        if dlg is not None:
            try:
                if dlg.winfo_exists() and hasattr(dlg, "_feedback_lbl") and dlg._feedback_lbl.winfo_exists():
                    dlg._feedback_lbl.configure(text=msg, fg=color or CYAN)
            except Exception:
                pass

    def copy_my_client_id(self):
        cid = self.client_id_var.get().strip().upper()
        self.root.clipboard_clear()
        self.root.clipboard_append(cid)
        msg = f"Deine PixWeb Client-ID kopiert: {cid}"
        self.set_status(msg, ok=True)
        self._set_pixweb_dialog_feedback("✔ " + msg, GREEN)

    def ensure_network_permission(self, silent_if_denied: bool = False) -> bool:
        if self.net_allowed_var.get() and self.pixweb.running:
            return True
        if not self.net_allowed_var.get():
            ok = messagebox.askyesno(
                "PixWeb Online-Netzwerk erlauben?",
                f"Deine PixWeb Client-ID:  {self.client_id_var.get()}\n\n"
                "PixWeb benoetigt Netzwerk- & Internetzugriff fuer:\n"
                "• Die 3 Multiplayer-Minigames (Chatroom, Pix Arena, First-Person 1v1) weltweit per PIX-XXXX ID\n"
                "• Das Online Support-Ticket-System in den Einstellungen\n\n"
                "Netzwerkzugriff jetzt erlauben?"
            )
            if not ok:
                if not silent_if_denied:
                    self.set_status("Netzwerkzugriff abgelehnt — bleibt lokal.", error=True)
                return False
            self.net_allowed_var.set(True)
            self.save_config()

        if not self.pixweb.start():
            self.set_status("PixWeb Netzwerk konnte nicht gestartet werden.", error=True)
            return False
        self.set_status(f"PixWeb Online-Netzwerk startet... ID: {self.pixweb.client_id}", ok=True)
        return True

    def _process_pixweb_events_on_ui(self):
        while self._pixweb_event_queue:
            kind, payload = self._pixweb_event_queue.pop(0)
            if kind == "pair_request":
                cid = payload.get("client_id", "PIX-????")
                cname = payload.get("name", "Spieler")
                cip = payload.get("ip", "PixWeb Online")
                if getattr(self, "window_hidden_to_tray", False):
                    self.restore_from_background()
                accept = messagebox.askyesno(
                    "Eingehende PixWeb Kopplungsanfrage",
                    f"Ein anderer Pix Client moechte sich fuer die Minigames koppeln:\n\n"
                    f"• Client-ID:  {cid}\n• Name:       {cname}\n• Verbindung: {cip}\n\nKopplungsanfrage annehmen?"
                )
                self.pixweb.respond_to_pending_request(accept)
            elif kind == "pair_delivered":
                msg = f"✔ Anfrage bei {payload.get('target_id', '')} ({payload.get('name', 'Partner')}) angekommen! Warte auf Annahme..."
                self.set_status(msg, ok=True)
                self._set_pixweb_dialog_feedback(msg, CYAN)
            elif kind == "connected":
                pid, pname = payload.get("partner_id", ""), payload.get("partner_name", "")
                m = "Online" if payload.get("mode") == "online" else "LAN"
                msg = f"✔ PixWeb gekoppelt ({m}) mit {pid} ({pname}) — starte Chatroom, Pix Arena oder First-Person 1v1!"
                self.set_status(msg, ok=True)
                self._set_pixweb_dialog_feedback(msg, GREEN)
                if hasattr(self, "chat_msg_container"):
                    self._append_chat_bubble("PixWeb", f"Verbunden mit {pname} ({pid})! Ihr koennt jetzt chatten.", is_sys=True)
            elif kind == "chat_msg":
                self._append_chat_bubble(
                    payload.get("sender", "Partner"), payload.get("text", ""),
                    links=payload.get("links"), image_obj=payload.get("image"),
                    is_me=False, ts=payload.get("ts")
                )
                if self.active_tab != "minigames" or self.active_minigame != "chat":
                    self.set_status(f"💬 Neue Chatroom-Nachricht von {payload.get('sender', 'Partner')}!", ok=True)
            elif kind == "game_pkt":
                gt, gd, fr = payload.get("gtype", ""), payload.get("gdata", {}), payload.get("from", "")
                if gt.startswith("FPS_"):
                    self.fps_game.handle_network_packet(gt, gd, fr)
                else:
                    self.arena_game.handle_network_packet(gt, gd, fr)
            elif kind == "disconnected":
                msg = "PixWeb-Verbindung zum Partner getrennt."
                self.set_status(msg, error=True)
                self._set_pixweb_dialog_feedback("○ " + msg, GOLD)

        if self._support_dirty:
            self._support_dirty = False
            self._refresh_open_support_windows()
        self._refresh_pixweb_ui()

    def _refresh_pixweb_ui(self):
        snap = self.pixweb.get_snapshot()
        try:
            if hasattr(self, "mg_portal_lbl") and self.mg_portal_lbl.winfo_exists():
                if snap["connected"]:
                    via = "Online" if snap["transport_mode"] == "online" else "LAN"
                    self.mg_portal_lbl.configure(text=f"● PIXWEB GEKOPPELT ({via}): {snap['partner_id']} ({snap['partner_name']})", fg=GREEN)
                elif snap["running"] and snap["online_connected"]:
                    self.mg_portal_lbl.configure(text=f"● PixWeb Online (ID: {snap['client_id']})", fg=CYAN)
                else:
                    self.mg_portal_lbl.configure(text=f"○ PixWeb aus (ID: {snap['client_id']})", fg=MUTED)
            if hasattr(self, "chat_partner_lbl") and self.chat_partner_lbl.winfo_exists():
                if snap["connected"]:
                    self.chat_partner_lbl.configure(text=f"💬 CHATROOM LIVE mit {snap['partner_name']} ({snap['partner_id']}) — Texte, Links & Bilder!", fg=GREEN)
                else:
                    self.chat_partner_lbl.configure(text="💬 PIXWEB CHATROOM — Klicke oben rechts auf '🌐 PixWeb Portal' um deinen Partner zu koppeln!", fg=CYAN)

            dlg = getattr(self, "_pixweb_dialog", None)
            if dlg is not None and dlg.winfo_exists():
                if hasattr(dlg, "_status_lbl") and dlg._status_lbl.winfo_exists():
                    if snap["connected"]:
                        via_txt = "PixWeb Online (Internet)" if snap["transport_mode"] == "online" else f"LAN ({snap['partner_ip']})"
                        dlg._status_lbl.configure(text=f"● GEKOPPELT ({via_txt}) mit {snap['partner_id']} ({snap['partner_name']}) — bereit fuer alle 3 Minigames!", fg=GREEN)
                    elif snap["running"] and snap["online_connected"]:
                        dlg._status_lbl.configure(text=f"● PIXWEB ONLINE AKTIV ({snap['online_broker']}) — weltweit erreichbar per Client-ID '{snap['client_id']}'!", fg=GREEN)
                    elif snap["running"]:
                        dlg._status_lbl.configure(text=f"○ Verbinde mit PixWeb Online-Relay... (LAN bereit: {snap['lan_ip']}:{snap['tcp_port']})", fg=GOLD)
                    else:
                        dlg._status_lbl.configure(text="○ Netzwerkzugriff gesperrt.", fg=RED)
                if hasattr(dlg, "_peers_list") and dlg._peers_list.winfo_exists():
                    new_items = [f"{p['client_id']}  •  {p['name']}  (LAN {p['ip']}:{p['tcp_port']})" for p in snap["discovered"]]
                    if not new_items:
                        new_items = ["(Fuer Freunde an anderen Orten einfach oben direkt die PIX-XXXX Client-ID eingeben!)"]
                    if list(dlg._peers_list.get(0, "end")) != new_items:
                        dlg._peers_list.delete(0, "end")
                        for it in new_items:
                            dlg._peers_list.insert("end", it)
                if hasattr(dlg, "_log_lbl") and dlg._log_lbl.winfo_exists():
                    tail = snap["log"][-5:]
                    dlg._log_lbl.configure(text="\n".join(tail) if tail else "Bereit fuer Kopplungsanfragen.")
        except Exception:
            pass

    def open_pixweb_dialog(self):
        if not self.ensure_network_permission():
            return
        existing = getattr(self, "_pixweb_dialog", None)
        if existing is not None:
            try:
                if existing.winfo_exists():
                    existing.lift(); existing.focus_force(); self._refresh_pixweb_ui(); return
            except Exception:
                pass
        win = tk.Toplevel(self.root)
        win.title("PixWeb Verbindungsportal — Minigames (Chatroom, Pix Arena & First-Person 1v1)")
        win.geometry("740x480")
        win.minsize(660, 440)
        win.configure(bg=PANEL)
        win.transient(self.root)
        self._pixweb_dialog = win

        def do_connect():
            raw_target = self.net_connect_input_var.get().strip()
            if not raw_target and hasattr(win, "_peers_list"):
                sel = win._peers_list.curselection()
                if sel and win._peers_list.get(sel[0]).startswith("PIX-"):
                    raw_target = win._peers_list.get(sel[0]).split()[0]
                    self.net_connect_input_var.set(raw_target)
            target = normalize_pix_target(raw_target)
            if target:
                self.net_connect_input_var.set(target)
            self.save_config()
            if not target:
                self._set_pixweb_dialog_feedback("⚠ Bitte die Client-ID deines Partners (z.B. PIX-4K9M) eingeben!", GOLD)
                return
            win._conn_btn.configure(text="⏳ Sende Anfrage...", state="disabled")
            self._set_pixweb_dialog_feedback(f"⏳ Sende PixWeb Kopplungsanfrage an {target}...", GOLD)

            def _worker():
                ok, msg = self.pixweb.connect_to_target(target)
                def _fin():
                    if win.winfo_exists():
                        win._conn_btn.configure(text="📨 Kopplungsanfrage senden", state="normal")
                    self.set_status(msg, ok=ok, error=not ok)
                    self._set_pixweb_dialog_feedback(("✔ " if ok else "⚠ ") + msg, GREEN if ok else RED)
                    self._refresh_pixweb_ui()
                self.root.after(0, _fin)
            threading.Thread(target=_worker, daemon=True).start()

        def reconnect_net():
            self.pixweb.reconnect_online()
            self._set_pixweb_dialog_feedback("⏳ Verbinde neu mit dem PixWeb Online-Netzwerk...", GOLD)
            self._refresh_pixweb_ui()

        tk.Frame(win, bg=BORDER, height=2).pack(fill="x", side="bottom")
        foot = tk.Frame(win, bg=SUB_CARD, height=52)
        foot.pack(fill="x", side="bottom")
        foot.pack_propagate(False)
        self.make_btn(foot, "🔄 Neu verbinden", reconnect_net, bg=CARD, fg=CYAN).pack(side="left", padx=12, pady=10)
        self.make_btn(foot, "Partner trennen", lambda: (self.pixweb.disconnect_peer(True), self._refresh_pixweb_ui(), self._set_pixweb_dialog_feedback("○ Getrennt.", GOLD)), bg=CARD, fg=GOLD).pack(side="left", padx=4, pady=10)
        self.make_btn(foot, "Schliessen", win.destroy, bg=ACCENT, fg="#ffffff").pack(side="right", padx=12, pady=10)

        body = tk.Frame(win, bg=PANEL)
        body.pack(fill="both", expand=True, padx=14, pady=10)
        id_box = tk.Frame(body, bg=CARD, highlightbackground=CYAN, highlightthickness=1)
        id_box.pack(fill="x", pady=(0, 8))
        id_row = tk.Frame(id_box, bg=CARD)
        id_row.pack(fill="x", padx=12, pady=8)
        tk.Label(id_row, text="DEINE PIXWEB ID:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        tk.Label(id_row, text=self.pixweb.client_id, bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 12, "bold"), padx=10, pady=2).pack(side="left", padx=8)
        self.make_btn(id_row, "📋 ID kopieren", self.copy_my_client_id, bg=SUB_CARD, fg=GOLD).pack(side="left", padx=4)
        tk.Label(id_row, text=f"LAN: {get_local_lan_ip()}:{self.pixweb.tcp_port}", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="right")
        win._status_lbl = tk.Label(id_box, text="", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), justify="left", anchor="w", padx=10, pady=5)
        win._status_lbl.pack(fill="x", padx=10, pady=(0, 8))

        conn_box = tk.Frame(body, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        conn_box.pack(fill="x", pady=(0, 8))
        tk.Label(conn_box, text="MIT FREUND FUER MINIGAMES KOPPELN (WELTWEIT PER PIX-XXXX ID)", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")
        c_in = tk.Frame(conn_box, bg=CARD)
        c_in.pack(fill="x", padx=10, pady=8)
        inp_r = tk.Frame(c_in, bg=CARD)
        inp_r.pack(fill="x", pady=(0, 6))
        tk.Label(inp_r, text="Partner Client-ID:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        e_peer = tk.Entry(inp_r, textvariable=self.net_connect_input_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10, "bold"))
        e_peer.pack(side="left", fill="x", expand=True, ipady=5)
        e_peer.bind("<Return>", lambda _e: do_connect())
        win._conn_btn = tk.Button(inp_r, text="📨 Kopplungsanfrage senden", command=do_connect, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=12, pady=6)
        win._conn_btn.pack(side="left", padx=(8, 0))
        win._feedback_lbl = tk.Label(c_in, text="Fuer Chatroom, Pix Arena Co-op/PvP und First-Person 1v1!", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w", padx=8, pady=5)
        win._feedback_lbl.pack(fill="x", pady=(0, 6))
        win._peers_list = tk.Listbox(c_in, height=3, bg=INPUT_BG, fg=TEXT, selectbackground=ACCENT, selectforeground="#ffffff", relief="flat", font=("Segoe UI", 8, "bold"))
        win._peers_list.pack(fill="x")
        win._peers_list.bind("<<ListboxSelect>>", lambda _e: (self.net_connect_input_var.set(win._peers_list.get(win._peers_list.curselection()[0]).split()[0]) if win._peers_list.curselection() and win._peers_list.get(win._peers_list.curselection()[0]).startswith("PIX-") else None))

        log_box = tk.Frame(body, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        log_box.pack(fill="both", expand=True)
        tk.Label(log_box, text="PIXWEB VERBINDUNGS-LOG", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w", padx=10, pady=3).pack(fill="x")
        win._log_lbl = tk.Label(log_box, text="", bg=CARD, fg=CYAN, font=("Segoe UI", 8), justify="left", anchor="nw", padx=10, pady=6)
        win._log_lbl.pack(fill="both", expand=True)
        self._refresh_pixweb_ui()

    # ------------------------------------------------------------------
    # SUPPORT-SYSTEM (USER-TICKETS MIT MINDESTZEICHEN/BILDERN/LINKS + OWNER/TEAM PANEL!)
    # ------------------------------------------------------------------
    # ------------------------------------------------------------------
    # PFLICHT-NETZWERK-GATE BEIM START & GLOBALE CLIENT-SPERRE (MIT SUPPORT-OPTION)
    # ------------------------------------------------------------------
    def _is_intro_or_setup_active(self) -> bool:
        try:
            if getattr(self, "intro", None) is not None and getattr(self.intro, "active", False):
                return True
            if getattr(self, "setup_overlay", None) is not None and getattr(self.setup_overlay, "active", False):
                return True
        except Exception:
            pass
        return False

    def _hide_security_overlay(self):
        ov = getattr(self, "_security_overlay", None)
        if ov is not None:
            try:
                ov.place_forget()
                ov.destroy()
            except Exception:
                pass
            self._security_overlay = None
        self._security_mode = ""

    def _bind_secret_123_on_overlay(self, widget):
        """Erlaubt dem Owner auch waehrend einer Sperrung per 1+2+3 den Admin-Login zu oeffnen!"""
        pressed = self._sec_secret_keys
        pressed.clear()

        def _norm(ev):
            ks = (ev.keysym or "").lower()
            ch = (ev.char or "")
            if ks in ("1", "kp_1", "exclam") or ch == "1":
                return "1"
            if ks in ("2", "kp_2", "quotedbl", "at") or ch == "2":
                return "2"
            if ks in ("3", "kp_3", "section", "numbersign") or ch == "3":
                return "3"
            return ""

        def _kd(ev):
            if isinstance(ev.widget, tk.Entry):
                return
            k = _norm(ev)
            if k:
                pressed.add(k)
                if {"1", "2", "3"}.issubset(pressed):
                    pressed.clear()
                    self.root.after(10, lambda: self.open_owner_login_dialog(parent_win=self.root))

        def _ku(ev):
            k = _norm(ev)
            if k:
                pressed.discard(k)

        widget.bind("<KeyPress>", _kd)
        widget.bind("<KeyRelease>", _ku)
        try:
            widget.focus_set()
        except Exception:
            pass

    def _show_or_update_connecting_overlay(self, err_hint: str = ""):
        if self._security_mode != "connecting" or self._security_overlay is None or not self._security_overlay.winfo_exists():
            self._hide_security_overlay()
            self._security_mode = "connecting"
            ov = tk.Frame(self.root, bg=BG)
            ov.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            ov.lift()
            self._security_overlay = ov
            self._bind_secret_123_on_overlay(ov)

            card = tk.Frame(ov, bg=PANEL, highlightbackground=CYAN, highlightthickness=2)
            card.place(relx=0.5, rely=0.5, anchor="center", width=580)
            tk.Label(card, text="🌐 PIXWEB NETZWERK-VERBINDUNG ERFORDERLICH", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 11, "bold"), pady=12).pack(fill="x")

            body = tk.Frame(card, bg=PANEL)
            body.pack(fill="both", expand=True, padx=26, pady=20)
            tk.Label(
                body,
                text="Jeder Pix Client muss sich beim Start mit dem PixWeb-Netzwerk verbinden, um den aktuellen Client-Status, Support-Regeln und Multiplayer-Dienste zu laden.",
                bg=PANEL, fg=TEXT, font=("Segoe UI", 9), wraplength=510, justify="center"
            ).pack(pady=(0, 12))

            ov._status_lbl = tk.Label(body, text="⏳ Verbinde mit PixWeb Online-Relay...", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 10, "bold"), padx=14, pady=10)
            ov._status_lbl.pack(fill="x", pady=(0, 10))

            tk.Label(body, text=f"Deine Client-ID: {self.client_id_var.get()}", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(pady=(0, 14))

            btn_r = tk.Frame(body, bg=PANEL)
            btn_r.pack()
            tk.Button(
                btn_r, text="🔄  Erneut verbinden", command=self.pixweb.reconnect_online,
                bg=CYAN, fg="#041924", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=16, pady=8
            ).pack(side="left", padx=6)
            tk.Button(
                btn_r, text="✖  App Beenden", command=self.force_quit_app,
                bg=CARD, fg=RED, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=16, pady=8
            ).pack(side="left", padx=6)

        ov = self._security_overlay
        if ov is not None and hasattr(ov, "_status_lbl") and ov._status_lbl.winfo_exists():
            txt = f"⏳ Verbinde mit PixWeb Netzwerk... ({err_hint})" if err_hint else "⏳ Verbinde mit PixWeb Online-Relay (bitte kurz warten)..."
            ov._status_lbl.configure(text=txt)
            ov.lift()

    def _show_or_update_lockdown_overlay(self, ld: dict):
        # Laufende Minigames sauber pausieren/stoppen
        try:
            if hasattr(self, "arena_game") and self.arena_game.mode != "idle":
                self.arena_game.stop_game(notify_peer=True)
            if hasattr(self, "fps_game") and self.fps_game.state != "idle":
                self.fps_game.stop_game(notify_peer=True)
        except Exception:
            pass

        # Falls Support waehrend Sperrung deaktiviert wurde -> ggf. offenes User-Supportfenster schliessen!
        allow_sup = bool(ld.get("allow_support", True))
        if not allow_sup and getattr(self, "_support_user_win", None) is not None:
            try:
                if self._support_user_win.winfo_exists():
                    self._support_user_win.destroy()
            except Exception:
                pass

        if self._security_mode != "lockdown" or self._security_overlay is None or not self._security_overlay.winfo_exists():
            self._hide_security_overlay()
            self._security_mode = "lockdown"
            ov = tk.Frame(self.root, bg=BG)
            ov.place(relx=0.0, rely=0.0, relwidth=1.0, relheight=1.0)
            ov.lift()
            self._security_overlay = ov
            self._bind_secret_123_on_overlay(ov)

            card = tk.Frame(ov, bg=PANEL, highlightbackground=RED, highlightthickness=2)
            card.place(relx=0.5, rely=0.5, anchor="center", width=620)
            tk.Label(card, text="🔒  PIX CLIENT AKTUELL GESPERRT", bg="#3d0e1c", fg="#ff6b85", font=("Segoe UI", 13, "bold"), pady=13).pack(fill="x")

            body = tk.Frame(card, bg=PANEL)
            body.pack(fill="both", expand=True, padx=26, pady=18)

            tk.Label(body, text="GRUND DER SPERRUNG:", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(anchor="w")
            ov._reason_lbl = tk.Label(
                body, text="", bg=SUB_CARD, fg=TEXT, font=("Segoe UI", 10, "bold"),
                wraplength=540, justify="left", anchor="w", padx=14, pady=12,
                highlightbackground=BORDER_DIM, highlightthickness=1
            )
            ov._reason_lbl.pack(fill="x", pady=(4, 10))

            ov._meta_lbl = tk.Label(body, text="", bg=PANEL, fg=MUTED, font=("Segoe UI", 8, "bold"), anchor="w")
            ov._meta_lbl.pack(fill="x", pady=(0, 12))

            ov._sup_info_lbl = tk.Label(body, text="", bg=PANEL, fg=CYAN, font=("Segoe UI", 8, "bold"), anchor="w")
            ov._sup_info_lbl.pack(fill="x", pady=(0, 6))

            ov._btn_row = tk.Frame(body, bg=PANEL)
            ov._btn_row.pack(fill="x", pady=(4, 0))

            ov._sup_btn = tk.Button(
                ov._btn_row, text="🎫  SUPPORT-PANEL OEFFNEN (TICKET ERSTELLEN / ANSEHEN)",
                command=self.open_support_dialog,
                bg=CYAN, fg="#041924", activebackground="#67e8f9", activeforeground="#041924",
                font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=14, pady=9
            )
            ov._quit_btn = tk.Button(
                ov._btn_row, text="✖  App Beenden", command=self.force_quit_app,
                bg=CARD, fg=RED, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=14, pady=9
            )
            ov._quit_btn.pack(side="right")

        ov = self._security_overlay
        if ov is not None and ov.winfo_exists():
            reason_txt = str(ld.get("reason") or "Dieser Client wurde voruebergehend vom Owner gesperrt.")
            by_txt = str(ld.get("locked_by") or "Owner")
            at_txt = str(ld.get("locked_at") or "—")
            ov._reason_lbl.configure(text=reason_txt)
            ov._meta_lbl.configure(text=f"Gesperrt von: {by_txt}  •  Zeitpunkt: {at_txt}  •  Deine Client-ID: {self.client_id_var.get()}")
            if allow_sup:
                ov._sup_info_lbl.configure(text="✔ Du kannst waehrend dieser Sperrung weiterhin das Support-Panel nutzen.", fg=GREEN)
                ov._sup_btn.pack(side="left", fill="x", expand=True, padx=(0, 8))
            else:
                ov._sup_info_lbl.configure(text="✖ Der Zugang zum Support-Panel wurde waehrend dieser Sperrung deaktiviert.", fg=RED)
                ov._sup_btn.pack_forget()
            ov.lift()

    def _enforce_network_and_lockdown_gate(self):
        """
        Prueft laufend:
        1. Ist der Client mit dem PixWeb Online-Netzwerk verbunden? (Pflicht beim Start!)
        2. Hat der Owner alle Clients gesperrt? (Zeigt Sperr-Bildschirm + optional Support-Panel!)
        Hinweis: Angemeldete Owner/Admin-Accounts werden fuer die Verwaltung nicht ausgesperrt.
        """
        if self._closing or self._is_intro_or_setup_active():
            return

        now = time.time()
        snap = self.pixweb.get_snapshot()
        online = bool(snap.get("online_connected", False))
        is_staff_logged_in = bool(self.support.logged_in_account is not None)

        if online:
            if self._online_first_connected_at == 0.0:
                self._online_first_connected_at = now
            self._offline_since_ts = 0.0
        else:
            if self._offline_since_ts == 0.0:
                self._offline_since_ts = now

        # 1. Pflicht-Netzwerkverbindung (direkt beim Start ODER nach > 6s Verbindungsabbruch)
        if not is_staff_logged_in:
            if not online:
                if self._online_first_connected_at == 0.0 or (now - self._offline_since_ts) >= 6.0:
                    err_hint = ""
                    if self.pixweb.relay is not None and self.pixweb.relay.last_error:
                        err_hint = self.pixweb.relay.last_error[:45]
                    self._show_or_update_connecting_overlay(err_hint)
                    return
            elif (now - self._online_first_connected_at) < 0.75:
                # 0.75s warten damit Retained Lockdown-Nachrichten sicher eintreffen bevor die UI frei wird
                self._show_or_update_connecting_overlay("Pruefe Client-Status...")
                return

        # 2. Globale Client-Sperrung pruefen!
        ld = self.support.get_lockdown()
        if ld.get("locked") and not is_staff_logged_in:
            self._show_or_update_lockdown_overlay(ld)
            return

        # Alles OK -> Overlay entfernen!
        if self._security_mode:
            self._hide_security_overlay()

    def _refresh_open_support_windows(self):
        for ref_attr in ("_support_user_win", "_support_admin_win"):
            w = getattr(self, ref_attr, None)
            if w is not None:
                try:
                    if w.winfo_exists() and hasattr(w, "_refresh_fn"):
                        w._refresh_fn()
                except Exception:
                    pass

    def _render_ticket_messages(self, container: tk.Frame, ticket: dict, img_refs: list):
        for ch in container.winfo_children():
            ch.destroy()
        img_refs.clear()
        for msg in ticket.get("messages", []):
            role = msg.get("role", "Nutzer")
            is_staff = role not in ("Nutzer", "System")
            bg_c = "#1a0e36" if is_staff else ("#121b2b" if role == "System" else SUB_CARD)
            bd_c = MAGENTA if is_staff else (CYAN if role == "System" else BORDER_DIM)
            box = tk.Frame(container, bg=bg_c, highlightbackground=bd_c, highlightthickness=1)
            box.pack(fill="x", padx=6, pady=4)
            role_col = GOLD if role == "Owner" else (MAGENTA if is_staff else (GREEN if role == "System" else CYAN))
            tk.Label(
                box, text=f"{msg.get('sender', '?')} [{role}]  •  {msg.get('ts', '')}",
                bg=bg_c, fg=role_col, font=("Segoe UI", 8, "bold"), anchor="w"
            ).pack(fill="x", padx=8, pady=(5, 2))
            if msg.get("text"):
                tk.Label(
                    box, text=msg["text"], bg=bg_c, fg=TEXT, font=("Segoe UI", 9),
                    justify="left", wraplength=440, anchor="w"
                ).pack(fill="x", padx=8, pady=(0, 4))
            for url in (msg.get("links") or []):
                lnk = tk.Label(box, text=f"🔗 {url}", bg=bg_c, fg=CYAN, font=("Segoe UI", 8, "underline"), cursor="hand2", anchor="w")
                lnk.pack(fill="x", padx=8, pady=(0, 3))
                lnk.bind("<Button-1>", lambda _e, u=url: webbrowser.open(u))
            for im_obj in (msg.get("images") or []):
                if isinstance(im_obj, dict) and im_obj.get("b64"):
                    pil_im = decode_b64_to_pil(im_obj["b64"])
                    if pil_im is not None:
                        pil_im.thumbnail((250, 165), Image.Resampling.LANCZOS)
                        tk_im = ImageTk.PhotoImage(pil_im)
                        img_refs.append(tk_im)
                        il = tk.Label(box, image=tk_im, bg=bg_c, cursor="hand2")
                        il.pack(anchor="w", padx=8, pady=(2, 6))
                        il.bind("<Button-1>", lambda _e, b=im_obj["b64"], n=im_obj.get("name", "Anhang"): self._open_image_viewer_popup(b, n))

    def open_support_dialog(self):
        """User Support-Fenster mit Live-Mindestzeichen-Pruefung, Pausierungs-Anzeige, Bildern & Links."""
        ld = self.support.get_lockdown()
        if ld.get("locked") and not ld.get("allow_support", True) and not self.support.logged_in_account:
            messagebox.showwarning(
                "Support-Panel gesperrt",
                "Das Support-Panel ist waehrend der aktuellen Client-Sperrung deaktiviert."
            )
            return
        if not self.ensure_network_permission():
            return

        win = tk.Toplevel(self.root)
        win.title("Pix Client — Support & Tickets")
        win.geometry("930x600")
        win.minsize(820, 540)
        win.configure(bg=PANEL)
        win.transient(self.root)
        self._support_user_win = win

        pending_images, pending_links, reply_images, msg_img_refs = [], [], [], []
        selected_tid = [None]

        top = tk.Frame(win, bg=SUB_CARD, highlightbackground=CYAN, highlightthickness=1)
        top.pack(fill="x", side="top")
        net_lbl = tk.Label(top, text="Pruefe Online-Verbindung...", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 9, "bold"), padx=12, pady=7, anchor="w")
        net_lbl.pack(side="left", fill="x", expand=True)
        tk.Button(top, text="Schliessen", command=win.destroy, bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=10, pady=4).pack(side="right", padx=10, pady=5)

        grid = tk.Frame(win, bg=PANEL)
        grid.pack(fill="both", expand=True, padx=12, pady=10)
        grid.grid_columnconfigure(0, weight=1, uniform="supcol")
        grid.grid_columnconfigure(1, weight=1, uniform="supcol")
        grid.grid_rowconfigure(0, weight=1)

        # === LINKE SPALTE: NEUES TICKET ===
        left = tk.Frame(grid, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 6))
        tk.Label(left, text="🎫 NEUES SUPPORT-TICKET ERSTELLEN", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")

        l_in = tk.Frame(left, bg=CARD)
        l_in.pack(fill="both", expand=True, padx=12, pady=8)

        maint_lbl = tk.Label(l_in, text="", bg="#3b1622", fg="#ff8ca1", font=("Segoe UI", 8, "bold"), wraplength=390, justify="left", padx=8, pady=5)

        subj_var = tk.StringVar()
        cat_var = tk.StringVar(value="Allgemein")
        link_var = tk.StringVar()

        s_hdr = tk.Frame(l_in, bg=CARD)
        s_hdr.pack(fill="x")
        tk.Label(s_hdr, text="Betreff:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(side="left")
        subj_cnt_lbl = tk.Label(s_hdr, text="0 / min. 4", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold"))
        subj_cnt_lbl.pack(side="right")

        subj_ent = tk.Entry(l_in, textvariable=subj_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold"))
        subj_ent.pack(fill="x", ipady=5, pady=(2, 6))

        cat_r = tk.Frame(l_in, bg=CARD)
        cat_r.pack(fill="x", pady=(0, 6))
        tk.Label(cat_r, text="Kategorie:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 6))
        for cat in ("Allgemein", "Minecraft", "OpenFront", "Minigames", "Bug"):
            tk.Radiobutton(cat_r, text=cat, variable=cat_var, value=cat, bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, font=("Segoe UI", 7, "bold")).pack(side="left", padx=2)

        d_hdr = tk.Frame(l_in, bg=CARD)
        d_hdr.pack(fill="x")
        tk.Label(d_hdr, text="Beschreibung:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(side="left")
        desc_cnt_lbl = tk.Label(d_hdr, text="0 / min. 20 Zeichen", bg=CARD, fg=GOLD, font=("Segoe UI", 8, "bold"))
        desc_cnt_lbl.pack(side="right")

        desc_txt = tk.Text(l_in, height=7, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9), wrap="word")
        desc_txt.pack(fill="both", expand=True, pady=(2, 6))

        def update_char_counters(_e=None):
            cs = self.support.get_settings()
            min_s = int(cs.get("min_subject_chars", 4))
            min_d = int(cs.get("min_desc_chars", 20))
            sl = len(subj_var.get().strip())
            dl = len(desc_txt.get("1.0", "end").strip())
            subj_cnt_lbl.configure(
                text=f"{'✔ ' if sl >= min_s else ''}{sl} / min. {min_s}",
                fg=GREEN if sl >= min_s else GOLD
            )
            desc_cnt_lbl.configure(
                text=f"{'✔ ' if dl >= min_d else ''}{dl} / min. {min_d} Zeichen",
                fg=GREEN if dl >= min_d else GOLD
            )

        subj_ent.bind("<KeyRelease>", update_char_counters)
        desc_txt.bind("<KeyRelease>", update_char_counters)

        lk_r = tk.Frame(l_in, bg=CARD)
        lk_r.pack(fill="x", pady=(0, 4))
        tk.Entry(lk_r, textvariable=link_var, bg=INPUT_BG, fg=CYAN, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8)).pack(side="left", fill="x", expand=True, ipady=4)
        att_lbl = tk.Label(l_in, text="Anhaenge: Keine Bilder / Links", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8), anchor="w", padx=8, pady=4)

        def _upd_att_lbl():
            parts = []
            if pending_images:
                parts.append(f"🖼 {len(pending_images)} Bild(er): " + ", ".join(i["name"] for i in pending_images))
            if pending_links:
                parts.append(f"🔗 {len(pending_links)} Link(s)")
            att_lbl.configure(text="  |  ".join(parts) if parts else "Anhaenge: Keine Bilder / Links", fg=GOLD if parts else MUTED)

        def add_link():
            u = link_var.get().strip()
            if u and not u.startswith(("http://", "https://")):
                u = "https://" + u
            if u and u not in pending_links:
                pending_links.append(u); link_var.set(""); _upd_att_lbl()

        def add_image():
            max_im = int(self.support.get_settings().get("max_images", 2))
            if len(pending_images) >= max_im:
                messagebox.showinfo("Hinweis", f"Maximal {max_im} Bild(er) pro Nachricht erlaubt.")
                return
            fp = filedialog.askopenfilename(title="Bild an Ticket anhaengen", filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp *.gif"), ("Alle Dateien", "*.*")])
            if not fp:
                return
            ok, res = compress_image_file_to_b64(fp)
            if not ok:
                messagebox.showerror("Bild-Fehler", str(res)); return
            pending_images.append(res); _upd_att_lbl()

        self.make_btn(lk_r, "+ Link", add_link, bg=SUB_CARD, fg=CYAN).pack(side="left", padx=(5, 3))
        self.make_btn(lk_r, "🖼 + Bild", add_image, bg=SUB_CARD, fg=GOLD).pack(side="left")
        att_lbl.pack(fill="x", pady=(0, 8))

        def submit_ticket():
            if not self.support.is_network_ready():
                messagebox.showwarning("Netzwerk erforderlich", "Keine Verbindung zum Online-Netzwerk! Warte kurz bis oben 'ONLINE VERBUNDEN' steht.")
                return
            my_name = self.player_name_var.get().strip() or self.client_id_var.get()
            ok, res = self.support.create_ticket(
                author_name=my_name, author_id=self.client_id_var.get(),
                subject=subj_var.get(), category=cat_var.get(),
                text=desc_txt.get("1.0", "end").strip(),
                links=list(pending_links), images=list(pending_images),
            )
            if not ok:
                messagebox.showerror("Ticket konnte nicht gesendet werden", str(res))
                return
            subj_var.set(""); desc_txt.delete("1.0", "end"); pending_images.clear(); pending_links.clear()
            _upd_att_lbl(); update_char_counters()
            selected_tid[0] = res
            refresh_view()
            messagebox.showinfo("Ticket erstellt!", f"Dein Support-Ticket {res} wurde online uebermittelt!")

        submit_btn = tk.Button(l_in, text="📨  TICKET ONLINE ABSENDEN", command=submit_ticket, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=9)
        submit_btn.pack(fill="x")

        # === RECHTE SPALTE: MEINE TICKETS ===
        right = tk.Frame(grid, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        right.grid(row=0, column=1, sticky="nsew", padx=(6, 0))
        tk.Label(right, text="📋 MEINE TICKETS & ANTWORTEN", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")

        r_in = tk.Frame(right, bg=CARD)
        r_in.pack(fill="both", expand=True, padx=10, pady=8)

        t_list = tk.Listbox(r_in, height=5, bg=INPUT_BG, fg=TEXT, selectbackground=ACCENT, selectforeground="#ffffff", relief="flat", font=("Segoe UI", 8, "bold"))
        t_list.pack(fill="x", pady=(0, 6))

        t_meta_lbl = tk.Label(r_in, text="Waehle oben ein Ticket aus...", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), anchor="w", padx=8, pady=4, justify="left")
        t_meta_lbl.pack(fill="x", pady=(0, 5))

        m_wrap = tk.Frame(r_in, bg=BG)
        m_wrap.pack(fill="both", expand=True, pady=(0, 6))
        m_cv = tk.Canvas(m_wrap, bg=BG, highlightthickness=0)
        m_sb = tk.Scrollbar(m_wrap, orient="vertical", command=m_cv.yview)
        m_cv.configure(yscrollcommand=m_sb.set)
        m_sb.pack(side="right", fill="y")
        m_cv.pack(side="left", fill="both", expand=True)
        m_inner = tk.Frame(m_cv, bg=BG)
        m_wid = m_cv.create_window((0, 0), window=m_inner, anchor="nw")
        m_inner.bind("<Configure>", lambda _e: m_cv.configure(scrollregion=m_cv.bbox("all")))
        m_cv.bind("<Configure>", lambda e: m_cv.itemconfigure(m_wid, width=e.width))

        rep_var = tk.StringVar()
        rep_r = tk.Frame(r_in, bg=CARD)
        rep_r.pack(fill="x")
        tk.Entry(rep_r, textvariable=rep_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True, ipady=4)

        def add_rep_img():
            max_im = int(self.support.get_settings().get("max_images", 2))
            if len(reply_images) >= max_im:
                return
            fp = filedialog.askopenfilename(title="Bild fuer Antwort", filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp *.gif"), ("Alle Dateien", "*.*")])
            if fp:
                ok, res = compress_image_file_to_b64(fp)
                if ok:
                    reply_images.append(res); self.set_status(f"Bild an Antwort angehaengt: {res['name']}", ok=True)

        def send_user_reply():
            tid = selected_tid[0]
            if not tid:
                return
            my_name = self.player_name_var.get().strip() or self.client_id_var.get()
            ok, msg = self.support.add_reply(tid, my_name, "Nutzer", rep_var.get(), images=list(reply_images))
            if not ok:
                messagebox.showerror("Fehler", msg); return
            rep_var.set(""); reply_images.clear(); refresh_view()

        self.make_btn(rep_r, "🖼", add_rep_img, bg=SUB_CARD, fg=GOLD).pack(side="left", padx=3)
        self.make_btn(rep_r, "Antworten", send_user_reply, bg=ACCENT, fg="#ffffff").pack(side="left")

        shown_tickets = []

        def refresh_view():
            if not win.winfo_exists():
                return
            online = self.support.is_network_ready()
            cs = self.support.get_settings()
            net_lbl.configure(
                text=f"● ONLINE VERBUNDEN (ID: {self.client_id_var.get()}) — Support-Tickets bereit!" if online else "⏳ Verbinde mit Online-Netzwerk... (erforderlich fuer Tickets)",
                fg=GREEN if online else GOLD
            )
            if not cs.get("tickets_enabled", True):
                maint_lbl.configure(text="⚠ " + (cs.get("maintenance_msg") or "Support aktuell pausiert."))
                maint_lbl.pack(fill="x", pady=(0, 6), before=s_hdr)
                submit_btn.configure(state="disabled", bg=SUB_CARD, fg=MUTED)
            else:
                maint_lbl.pack_forget()
                submit_btn.configure(state="normal", bg=GREEN, fg="#06190f")
            update_char_counters()

            my_t = self.support.list_tickets(author_id_filter=self.client_id_var.get())
            shown_tickets.clear(); shown_tickets.extend(my_t)
            t_list.delete(0, "end")
            for idx, tk_obj in enumerate(my_t):
                p_tag = f" (bis {tk_obj['paused_until']})" if tk_obj.get("status") == "Pausiert" and tk_obj.get("paused_until") else ""
                t_list.insert("end", f"[{tk_obj['status']}{p_tag}] {tk_obj['id']} — {tk_obj['subject']}")
                if tk_obj["id"] == selected_tid[0]:
                    t_list.selection_set(idx)
            cur = next((x for x in my_t if x["id"] == selected_tid[0]), my_t[0] if my_t else None)
            if cur:
                selected_tid[0] = cur["id"]
                p_info = f" (bis {cur['paused_until']})" if cur.get("status") == "Pausiert" and cur.get("paused_until") else ""
                t_meta_lbl.configure(
                    text=f"{cur['id']} • Status: {cur['status']}{p_info} • Kat: {cur['category']} • Bearbeiter: {cur.get('assigned_to') or 'Wartet'}",
                    fg=GOLD if cur.get("status") == "Pausiert" else (GREEN if cur.get("status") == "Beantwortet" else CYAN)
                )
                self._render_ticket_messages(m_inner, cur, msg_img_refs)
            else:
                t_meta_lbl.configure(text="Noch keine eigenen Tickets erstellt.", fg=MUTED)
                for ch in m_inner.winfo_children():
                    ch.destroy()

        t_list.bind("<<ListboxSelect>>", lambda _e: (selected_tid.__setitem__(0, shown_tickets[t_list.curselection()[0]]["id"]), refresh_view()) if t_list.curselection() and t_list.curselection()[0] < len(shown_tickets) else None)
        win._refresh_fn = refresh_view
        refresh_view()

    # --- GEHEIMER OWNER / TEAM LOGIN (1 + 2 + 3 GLEICHZEITIG IN EINSTELLUNGEN!) ---
    def open_owner_login_dialog(self, parent_win=None):
        dlg = tk.Toplevel(parent_win or self.root)
        dlg.title("Pix Client — Owner & Support-Team Anmeldung")
        dlg.geometry("410x265")
        dlg.resizable(False, False)
        dlg.configure(bg=PANEL)
        dlg.transient(parent_win or self.root)
        dlg.grab_set()

        tk.Label(dlg, text="🔐 OWNER / SUPPORT-TEAM ANMELDUNG", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 11, "bold"), pady=10).pack(fill="x")
        body = tk.Frame(dlg, bg=PANEL)
        body.pack(fill="both", expand=True, padx=22, pady=14)

        u_var, p_var = tk.StringVar(), tk.StringVar()
        err_lbl = tk.Label(body, text="", bg=PANEL, fg=RED, font=("Segoe UI", 8, "bold"))

        tk.Label(body, text="Benutzername:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        u_ent = tk.Entry(body, textvariable=u_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10, "bold"))
        u_ent.pack(fill="x", ipady=5, pady=(2, 8))
        tk.Label(body, text="Passwort:", bg=PANEL, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        p_ent = tk.Entry(body, textvariable=p_var, show="●", bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10, "bold"))
        p_ent.pack(fill="x", ipady=5, pady=(2, 6))
        err_lbl.pack(fill="x", pady=(0, 6))

        def do_login(_e=None):
            ok, msg = self.support.login(u_var.get(), p_var.get())
            if not ok:
                err_lbl.configure(text="✖ " + msg); return
            dlg.destroy()
            if parent_win is not None:
                try:
                    parent_win.destroy()
                except Exception:
                    pass
            self.set_status(msg, ok=True)
            self._enforce_network_and_lockdown_gate()
            self.open_owner_admin_dashboard()

        u_ent.bind("<Return>", lambda _e: p_ent.focus_set())
        p_ent.bind("<Return>", do_login)
        btn_r = tk.Frame(body, bg=PANEL)
        btn_r.pack(fill="x")
        self.make_btn(btn_r, "Abbrechen", dlg.destroy, bg=CARD, fg=MUTED).pack(side="left")
        tk.Button(btn_r, text="✔  ANMELDEN", command=do_login, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=16, pady=6).pack(side="right")
        u_ent.focus_set()

    # --- OWNER / TEAM DASHBOARD (SUPPORT-NAME, PAUSIEREN BIS, VORLAGEN, MINDESTZEICHEN & ACCOUNTS!) ---
    def open_owner_admin_dashboard(self):
        acc = self.support.logged_in_account
        if not acc:
            self.open_owner_login_dialog()
            return
        self.ensure_network_permission(silent_if_denied=True)

        win = tk.Toplevel(self.root)
        win.title(f"Pix Client — Support Team Dashboard ({self.support.get_active_support_name()} [{acc['role']}])")
        win.geometry("1120x690")
        win.minsize(980, 600)
        win.configure(bg=PANEL)
        win.transient(self.root)
        self._support_admin_win = win

        # === OBERE LEISTE: AKTIVER SUPPORT-NAME + TABS + SUPPORT-NAME DIREKT AENDERN! ===
        top = tk.Frame(win, bg=SUB_CARD, highlightbackground=GOLD, highlightthickness=1)
        top.pack(fill="x", side="top")

        top_r1 = tk.Frame(top, bg=SUB_CARD)
        top_r1.pack(fill="x", padx=12, pady=(6, 4))
        who_lbl = tk.Label(top_r1, text="", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 10, "bold"))
        who_lbl.pack(side="left")

        mode_btns = {}
        active_view = ["tickets"]

        def switch_adm(vk):
            active_view[0] = vk
            for f in (f_tickets, f_accounts, f_rules, f_lockdown):
                f.pack_forget()
            if vk == "tickets":
                f_tickets.pack(fill="both", expand=True, padx=12, pady=8)
            elif vk == "accounts":
                f_accounts.pack(fill="both", expand=True, padx=12, pady=8)
            elif vk == "rules":
                f_rules.pack(fill="both", expand=True, padx=12, pady=8)
            else:
                f_lockdown.pack(fill="both", expand=True, padx=12, pady=8)
            for k, b in mode_btns.items():
                if k == vk:
                    b.configure(bg=RED if k == "lockdown" else ACCENT, fg="#ffffff")
                else:
                    b.configure(bg=CARD, fg=RED if k == "lockdown" else MUTED)
            refresh_all()

        for vk, vlbl in (
            ("tickets", "🎫 Tickets & Vorlagen"),
            ("accounts", "👥 Team & Accounts"),
            ("rules", "⚙ Regeln & Mindestzeichen"),
            ("lockdown", "🔒 Clients sperren"),
        ):
            b = tk.Button(top_r1, text=vlbl, command=lambda k=vk: switch_adm(k), bg=CARD, fg=MUTED, font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", padx=11, pady=5)
            b.pack(side="left", padx=4)
            mode_btns[vk] = b

        def do_logout():
            self.support.logout(); win.destroy(); self._enforce_network_and_lockdown_gate(); self.set_status("Support-Team abgemeldet.", ok=True)

        tk.Button(top_r1, text="Abmelden", command=do_logout, bg=CARD, fg=RED, font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=10, pady=5).pack(side="right")
        adm_net_lbl = tk.Label(top_r1, text="", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 8, "bold"))
        adm_net_lbl.pack(side="right", padx=10)

        # Zweite Kopfzeile: Eigener Support-Name (Anzeigename) fuer Team-Mitglieder!
        top_r2 = tk.Frame(top, bg=CARD)
        top_r2.pack(fill="x", padx=12, pady=(0, 6))
        tk.Label(top_r2, text="🏷 Dein Support-Name (wird Nutzern im Ticket & als Bearbeiter angezeigt):", bg=CARD, fg=CYAN, font=("Segoe UI", 8, "bold"), padx=8).pack(side="left", pady=4)
        my_sname_var = tk.StringVar(value=self.support.get_active_support_name())
        sn_ent = tk.Entry(top_r2, textvariable=my_sname_var, width=26, bg=INPUT_BG, fg=GOLD, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold"))
        sn_ent.pack(side="left", ipady=3, pady=4, padx=6)

        def save_my_support_name(_e=None):
            ok, msg = self.support.set_support_name(acc["username"], my_sname_var.get())
            if not ok:
                messagebox.showerror("Fehler", msg); return
            self.set_status(msg, ok=True)
            refresh_all()

        sn_ent.bind("<Return>", save_my_support_name)
        self.make_btn(top_r2, "✔ Support-Name speichern", save_my_support_name, bg=GREEN, fg="#06190f").pack(side="left", padx=4, pady=4)

        # ================== ANSICHT 1: TICKETS, PAUSIEREN BIS & VORLAGEN ==================
        f_tickets = tk.Frame(win, bg=PANEL)
        f_tickets.grid_columnconfigure(0, weight=2, uniform="admt")
        f_tickets.grid_columnconfigure(1, weight=3, uniform="admt")
        f_tickets.grid_rowconfigure(0, weight=1)

        tl_col = tk.Frame(f_tickets, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        tl_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        flt_var = tk.StringVar(value="Alle")
        flt_row = tk.Frame(tl_col, bg=SUB_CARD)
        flt_row.pack(fill="x", padx=6, pady=6)
        for st_f in ("Alle", "Offen", "In Bearbeitung", "Beantwortet", "Pausiert", "Geschlossen"):
            tk.Radiobutton(flt_row, text=st_f, variable=flt_var, value=st_f, command=lambda: refresh_all(), bg=SUB_CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=SUB_CARD, font=("Segoe UI", 7, "bold")).pack(side="left", padx=1)

        adm_t_list = tk.Listbox(tl_col, bg=INPUT_BG, fg=TEXT, selectbackground=ACCENT, selectforeground="#ffffff", relief="flat", font=("Segoe UI", 8, "bold"))
        adm_t_list.pack(fill="both", expand=True, padx=8, pady=(0, 8))

        tr_col = tk.Frame(f_tickets, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        tr_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        sel_tid = [None]
        adm_shown, adm_img_refs, adm_rep_imgs = [], [], []

        ed_box = tk.Frame(tr_col, bg=SUB_CARD)
        ed_box.pack(fill="x", padx=8, pady=6)
        ed_subj_var, ed_status_var, ed_note_var = tk.StringVar(), tk.StringVar(value="Offen"), tk.StringVar()
        ed_info_lbl = tk.Label(ed_box, text="Waehle links ein Ticket aus...", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 8, "bold"), anchor="w")
        ed_info_lbl.pack(fill="x", padx=8, pady=(4, 2))

        er1 = tk.Frame(ed_box, bg=SUB_CARD)
        er1.pack(fill="x", padx=8, pady=2)
        tk.Label(er1, text="Betreff:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 4))
        tk.Entry(er1, textvariable=ed_subj_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8, "bold")).pack(side="left", fill="x", expand=True, ipady=2)
        tk.Label(er1, text="Notiz:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(8, 4))
        tk.Entry(er1, textvariable=ed_note_var, width=22, bg=INPUT_BG, fg=GOLD, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8)).pack(side="left", ipady=2)

        er2 = tk.Frame(ed_box, bg=SUB_CARD)
        er2.pack(fill="x", padx=8, pady=2)
        tk.Label(er2, text="Status:", bg=SUB_CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        for sv in ("Offen", "In Bearbeitung", "Beantwortet", "Pausiert", "Geschlossen"):
            tk.Radiobutton(er2, text=sv, variable=ed_status_var, value=sv, bg=SUB_CARD, fg=GREEN, selectcolor=INPUT_BG, activebackground=SUB_CARD, font=("Segoe UI", 7, "bold")).pack(side="left", padx=2)

        def save_ticket_edit(force_status=None):
            tid = sel_tid[0]
            if not tid:
                return
            st_val = force_status if force_status is not None else ed_status_var.get()
            ok, msg = self.support.update_ticket_meta(
                tid, status=st_val, subject=ed_subj_var.get(),
                internal_note=ed_note_var.get(), assigned_to=self.support.get_active_support_name()
            )
            if not ok:
                messagebox.showerror("Fehler", msg)
            refresh_all()

        def del_selected_ticket():
            tid = sel_tid[0]
            if tid and messagebox.askyesno("Ticket loeschen?", f"Ticket {tid} wirklich dauerhaft loeschen?"):
                self.support.delete_ticket(tid); sel_tid[0] = None; refresh_all()

        er4 = tk.Frame(ed_box, bg=SUB_CARD)
        er4.pack(fill="x", padx=8, pady=(2, 4))
        self.make_btn(er4, "✔ Speichern", save_ticket_edit, bg=GREEN, fg="#06190f").pack(side="left", padx=(0, 4))
        self.make_btn(er4, "🔒 Schliessen", lambda: save_ticket_edit("Geschlossen"), bg=GOLD, fg="#120800").pack(side="left", padx=(0, 4))
        self.make_btn(er4, "🔓 Oeffnen", lambda: save_ticket_edit("Offen"), bg=CARD, fg=CYAN).pack(side="left", padx=(0, 4))
        self.make_btn(er4, "🗑 Loeschen", del_selected_ticket, bg=CARD, fg=RED).pack(side="right")

        # --- VORGEFERTIGTE PAUSIERUNG BIS DATUM/UHRZEIT ---
        pause_box = tk.Frame(tr_col, bg="#1d1433", highlightbackground=GOLD, highlightthickness=1)
        pause_box.pack(fill="x", padx=8, pady=(0, 5))
        pr1 = tk.Frame(pause_box, bg="#1d1433")
        pr1.pack(fill="x", padx=8, pady=4)
        tk.Label(pr1, text="⏸ Pausieren bis:", bg="#1d1433", fg=GOLD, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(0, 4))
        pause_until_var = tk.StringVar(value=datetime.fromtimestamp(time.time() + 86400).strftime("%d.%m.%Y %H:%M"))
        pause_reason_var = tk.StringVar(value="")
        tk.Entry(pr1, textvariable=pause_until_var, width=16, bg=INPUT_BG, fg=GOLD, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8, "bold")).pack(side="left", ipady=2)

        def set_pause_offset(hours: int):
            pause_until_var.set(datetime.fromtimestamp(time.time() + hours * 3600).strftime("%d.%m.%Y %H:%M"))

        for lbl_h, hrs in (("+1h", 1), ("+6h", 6), ("+24h", 24), ("+3T", 72)):
            tk.Button(pr1, text=lbl_h, command=lambda h=hrs: set_pause_offset(h), bg=CARD, fg=CYAN, font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", padx=5, pady=2).pack(side="left", padx=2)

        tk.Entry(pr1, textvariable=pause_reason_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8)).pack(side="left", fill="x", expand=True, ipady=2, padx=(6, 4))

        def do_pause_ticket():
            tid = sel_tid[0]
            if not tid:
                return
            ok, msg = self.support.pause_ticket_until(
                tid, pause_until_var.get(), self.support.get_active_support_name(),
                self.support.logged_in_account["role"], pause_reason_var.get()
            )
            if not ok:
                messagebox.showerror("Fehler", msg); return
            pause_reason_var.set("")
            refresh_all()

        tk.Button(pr1, text="⏸ Pausieren", command=do_pause_ticket, bg=GOLD, fg="#120800", font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=8, pady=3).pack(side="right")

        # --- VORGEFERTIGTE 1-KLICK ANTWORT-VORLAGEN ---
        tpl_bar = tk.Frame(tr_col, bg=CARD)
        tpl_bar.pack(fill="x", padx=8, pady=(0, 5))

        # Scrollbare Nachrichten
        am_wrap = tk.Frame(tr_col, bg=BG)
        am_wrap.pack(fill="both", expand=True, padx=8, pady=(0, 6))
        am_cv = tk.Canvas(am_wrap, bg=BG, highlightthickness=0)
        am_sb = tk.Scrollbar(am_wrap, orient="vertical", command=am_cv.yview)
        am_cv.configure(yscrollcommand=am_sb.set)
        am_sb.pack(side="right", fill="y")
        am_cv.pack(side="left", fill="both", expand=True)
        am_inner = tk.Frame(am_cv, bg=BG)
        am_wid = am_cv.create_window((0, 0), window=am_inner, anchor="nw")
        am_inner.bind("<Configure>", lambda _e: am_cv.configure(scrollregion=am_cv.bbox("all")))
        am_cv.bind("<Configure>", lambda e: am_cv.itemconfigure(am_wid, width=e.width))

        adm_rep_var = tk.StringVar()
        ar_bar = tk.Frame(tr_col, bg=CARD)
        ar_bar.pack(fill="x", padx=8, pady=(0, 8))
        tk.Entry(ar_bar, textvariable=adm_rep_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True, ipady=5)

        def adm_pick_img():
            max_im = int(self.support.get_settings().get("max_images", 2))
            if len(adm_rep_imgs) >= max_im:
                return
            fp = filedialog.askopenfilename(title="Bild fuer Support-Antwort", filetypes=[("Bilder", "*.png *.jpg *.jpeg *.webp *.gif"), ("Alle Dateien", "*.*")])
            if fp:
                ok, res = compress_image_file_to_b64(fp)
                if ok:
                    adm_rep_imgs.append(res); self.set_status(f"Antwort-Bild bereit: {res['name']}", ok=True)

        def adm_send_reply(override_status=None):
            tid = sel_tid[0]
            if not tid:
                return
            sname = self.support.get_active_support_name()
            ok, msg = self.support.add_reply(
                tid, sname, self.support.logged_in_account["role"], adm_rep_var.get(),
                images=list(adm_rep_imgs), new_status=override_status or "Beantwortet"
            )
            if not ok:
                messagebox.showerror("Fehler", msg); return
            adm_rep_var.set(""); adm_rep_imgs.clear(); refresh_all()

        def apply_template(tpl: dict, send_now: bool = False):
            sname = self.support.get_active_support_name()
            filled = str(tpl.get("text", "")).replace("{support_name}", sname)
            adm_rep_var.set(filled)
            if send_now and sel_tid[0]:
                adm_send_reply(override_status=tpl.get("status", "Beantwortet"))

        self.make_btn(ar_bar, "🖼 + Bild", adm_pick_img, bg=SUB_CARD, fg=GOLD).pack(side="left", padx=4)
        self.make_btn(ar_bar, "📨 Antworten", lambda: adm_send_reply(), bg=ACCENT, fg="#ffffff").pack(side="left")

        # ================== ANSICHT 2: TEAM & ACCOUNTS ==================
        f_accounts = tk.Frame(win, bg=PANEL)
        f_accounts.grid_columnconfigure(0, weight=1, uniform="acccol")
        f_accounts.grid_columnconfigure(1, weight=1, uniform="acccol")
        f_accounts.grid_rowconfigure(0, weight=1)

        ac_left = tk.Frame(f_accounts, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        ac_left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(ac_left, text="➕ NEUEN TEAM / SUPPORT ACCOUNT ERSTELLEN", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")
        al_in = tk.Frame(ac_left, bg=CARD)
        al_in.pack(fill="both", expand=True, padx=14, pady=12)

        nu_var, nsn_var, np_var, nr_var = tk.StringVar(), tk.StringVar(), tk.StringVar(), tk.StringVar(value="Supporter")
        tk.Label(al_in, text="Login-Benutzername:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Entry(al_in, textvariable=nu_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10, "bold")).pack(fill="x", ipady=5, pady=(2, 8))
        tk.Label(al_in, text="Support-Name (Anzeigename fuer Nutzer, z.B. 'Max | Support'):", bg=CARD, fg=CYAN, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Entry(al_in, textvariable=nsn_var, bg=INPUT_BG, fg=GOLD, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10, "bold")).pack(fill="x", ipady=5, pady=(2, 8))
        tk.Label(al_in, text="Passwort:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        tk.Entry(al_in, textvariable=np_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 10, "bold")).pack(fill="x", ipady=5, pady=(2, 8))
        tk.Label(al_in, text="Rolle:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        rr = tk.Frame(al_in, bg=CARD)
        rr.pack(fill="x", pady=(2, 14))
        for rl in ("Supporter", "Admin", "Owner"):
            tk.Radiobutton(rr, text=rl, variable=nr_var, value=rl, bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, font=("Segoe UI", 9, "bold")).pack(side="left", padx=8)

        def create_new_acc():
            ok, msg = self.support.create_account(nu_var.get(), np_var.get(), nr_var.get(), support_name=nsn_var.get())
            if not ok:
                messagebox.showerror("Fehler", msg); return
            nu_var.set(""); nsn_var.set(""); np_var.set("")
            refresh_all()
            messagebox.showinfo("Account erstellt!", msg)

        tk.Button(al_in, text="✔  ACCOUNT ERSTELLEN & ONLINE SYNCEN", command=create_new_acc, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=10).pack(fill="x")

        ac_right = tk.Frame(f_accounts, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        ac_right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(ac_right, text="👥 BESTEHENDE TEAM-ACCOUNTS", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")
        ar_in = tk.Frame(ac_right, bg=CARD)
        ar_in.pack(fill="both", expand=True, padx=12, pady=10)
        acc_list = tk.Listbox(ar_in, bg=INPUT_BG, fg=TEXT, selectbackground=ACCENT, selectforeground="#ffffff", relief="flat", font=("Segoe UI", 9, "bold"))
        acc_list.pack(fill="both", expand=True, pady=(0, 8))
        shown_accs = []

        def del_acc():
            sel = acc_list.curselection()
            if not sel or sel[0] >= len(shown_accs):
                return
            ok, msg = self.support.delete_account(shown_accs[sel[0]]["username"])
            if not ok:
                messagebox.showwarning("Hinweis", msg)
            else:
                refresh_all()
        self.make_btn(ar_in, "🗑 Ausgewaehlten Account loeschen", del_acc, bg=CARD, fg=RED).pack(fill="x")

        # ================== ANSICHT 3: SUPPORT-REGELN, MINDESTZEICHEN & VORLAGEN ==================
        f_rules = tk.Frame(win, bg=PANEL)
        f_rules.grid_columnconfigure(0, weight=1, uniform="rulcol")
        f_rules.grid_columnconfigure(1, weight=1, uniform="rulcol")
        f_rules.grid_rowconfigure(0, weight=1)

        rl_left = tk.Frame(f_rules, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        rl_left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(rl_left, text="📏 MINDEST-ZEICHENANGABEN, LIMITS & WARTUNGSMODUS", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")
        rli = tk.Frame(rl_left, bg=CARD)
        rli.pack(fill="both", expand=True, padx=14, pady=10)

        cs0 = self.support.get_settings()
        r_min_subj = tk.StringVar(value=str(cs0["min_subject_chars"]))
        r_min_desc = tk.StringVar(value=str(cs0["min_desc_chars"]))
        r_min_rep = tk.StringVar(value=str(cs0["min_reply_chars"]))
        r_max_img = tk.IntVar(value=int(cs0["max_images"]))
        r_enabled = tk.BooleanVar(value=bool(cs0["tickets_enabled"]))
        r_maint = tk.StringVar(value=str(cs0["maintenance_msg"]))
        r_welc_on = tk.BooleanVar(value=bool(cs0["auto_welcome_enabled"]))
        r_welc_txt = tk.StringVar(value=str(cs0["auto_welcome_text"]))

        for lbl_t, var_t in (
            ("Mindest-Zeichen fuer Ticket-Betreff (0-80):", r_min_subj),
            ("Mindest-Zeichen fuer Ticket-Beschreibung (0-500):", r_min_desc),
            ("Mindest-Zeichen fuer Nutzer-Antworten (0-200):", r_min_rep),
        ):
            rr_f = tk.Frame(rli, bg=CARD)
            rr_f.pack(fill="x", pady=4)
            tk.Label(rr_f, text=lbl_t, bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(side="left")
            tk.Entry(rr_f, textvariable=var_t, width=8, bg=INPUT_BG, fg=CYAN, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold"), justify="center").pack(side="right", ipady=3)

        im_r = tk.Frame(rli, bg=CARD)
        im_r.pack(fill="x", pady=4)
        tk.Label(im_r, text="Max. Bilder pro Nachricht:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(side="left")
        for n in (1, 2, 3):
            tk.Radiobutton(im_r, text=str(n), variable=r_max_img, value=n, bg=CARD, fg=GOLD, selectcolor=INPUT_BG, activebackground=CARD, font=("Segoe UI", 8, "bold")).pack(side="right", padx=6)

        tk.Frame(rli, bg=BORDER_DIM, height=1).pack(fill="x", pady=6)
        tk.Checkbutton(rli, text="Neue Support-Tickets erlaubt (aus = Wartungsmodus)", variable=r_enabled, bg=CARD, fg=GREEN, selectcolor=INPUT_BG, activebackground=CARD, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Label(rli, text="Wartungs-Hinweis (wenn Tickets pausiert):", bg=CARD, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w", pady=(3, 1))
        tk.Entry(rli, textvariable=r_maint, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8)).pack(fill="x", ipady=4, pady=(0, 6))

        tk.Checkbutton(rli, text="Automatische Begruessungs-Nachricht bei jedem neuen Ticket", variable=r_welc_on, bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Entry(rli, textvariable=r_welc_txt, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8)).pack(fill="x", ipady=4, pady=(2, 10))

        def save_rules():
            try:
                patch = {
                    "min_subject_chars": int(r_min_subj.get()),
                    "min_desc_chars": int(r_min_desc.get()),
                    "min_reply_chars": int(r_min_rep.get()),
                    "max_images": int(r_max_img.get()),
                    "tickets_enabled": bool(r_enabled.get()),
                    "maintenance_msg": r_maint.get(),
                    "auto_welcome_enabled": bool(r_welc_on.get()),
                    "auto_welcome_text": r_welc_txt.get(),
                }
            except Exception:
                messagebox.showerror("Fehler", "Bitte gueltige Zahlen fuer die Mindest-Zeichenangaben eingeben!"); return
            ok, msg = self.support.update_settings(patch)
            self.set_status(msg, ok=ok)
            messagebox.showinfo("Gespeichert!", msg)
            refresh_all()

        tk.Button(rli, text="✔  REGELN SPEICHERN & AN ALLE CLIENTS SYNCEN", command=save_rules, bg=GREEN, fg="#06190f", font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=9).pack(fill="x")

        # Rechte Seite: Vorgefertigte Textbausteine verwalten!
        rl_right = tk.Frame(f_rules, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        rl_right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(rl_right, text="⚡ VORGEFERTIGTE ANTWORT-VORLAGEN VERWALTEN", bg=SUB_CARD, fg=MAGENTA, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=5).pack(fill="x")
        rri = tk.Frame(rl_right, bg=CARD)
        rri.pack(fill="both", expand=True, padx=14, pady=10)

        nt_title, nt_status = tk.StringVar(), tk.StringVar(value="Beantwortet")
        tk.Label(rri, text="Vorlagen-Name (Button-Text):", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w")
        tk.Entry(rri, textvariable=nt_title, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold")).pack(fill="x", ipady=4, pady=(2, 5))
        tk.Label(rri, text="Vorlagen-Text (Platzhalter {support_name} wird automatisch ersetzt):", bg=CARD, fg=MUTED, font=("Segoe UI", 8)).pack(anchor="w")
        nt_text = tk.Text(rri, height=3, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 8), wrap="word")
        nt_text.pack(fill="x", pady=(2, 5))
        ns_r = tk.Frame(rri, bg=CARD)
        ns_r.pack(fill="x", pady=(0, 6))
        tk.Label(ns_r, text="Status:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left")
        for sv in ("In Bearbeitung", "Beantwortet", "Pausiert", "Geschlossen"):
            tk.Radiobutton(ns_r, text=sv, variable=nt_status, value=sv, bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, font=("Segoe UI", 7, "bold")).pack(side="left", padx=3)

        def add_tpl():
            ok, msg = self.support.add_template(nt_title.get(), nt_text.get("1.0", "end").strip(), nt_status.get())
            if not ok:
                messagebox.showerror("Fehler", msg); return
            nt_title.set(""); nt_text.delete("1.0", "end"); refresh_all()

        self.make_btn(rri, "➕ Neue Vorlage hinzufuegen", add_tpl, bg=ACCENT, fg="#ffffff").pack(fill="x", pady=(0, 8))

        tpl_list = tk.Listbox(rri, bg=INPUT_BG, fg=TEXT, selectbackground=ACCENT, selectforeground="#ffffff", relief="flat", font=("Segoe UI", 8, "bold"))
        tpl_list.pack(fill="both", expand=True, pady=(0, 6))
        shown_tpls = []

        def del_tpl():
            sel = tpl_list.curselection()
            if sel and sel[0] < len(shown_tpls):
                self.support.delete_template(shown_tpls[sel[0]]["id"]); refresh_all()
        self.make_btn(rri, "🗑 Ausgewaehlte Vorlage loeschen", del_tpl, bg=CARD, fg=RED).pack(fill="x")

        # ================== ANSICHT 4: ALLE CLIENTS SPERREN (MIT GRUND & SUPPORT-OPTION!) ==================
        f_lockdown = tk.Frame(win, bg=PANEL)
        f_lockdown.grid_columnconfigure(0, weight=3, uniform="ldcol")
        f_lockdown.grid_columnconfigure(1, weight=2, uniform="ldcol")
        f_lockdown.grid_rowconfigure(0, weight=1)

        ld_left = tk.Frame(f_lockdown, bg=CARD, highlightbackground=RED, highlightthickness=1)
        ld_left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))
        tk.Label(ld_left, text="🔒 GLOBALE CLIENT-SPERRUNG (ALLE PIX CLIENTS WELTWEIT)", bg="#3a0d1c", fg="#ff6b85", font=("Segoe UI", 9, "bold"), anchor="w", padx=12, pady=6).pack(fill="x")

        ldi = tk.Frame(ld_left, bg=CARD)
        ldi.pack(fill="both", expand=True, padx=14, pady=12)

        ld_cur_status_lbl = tk.Label(ldi, text="", bg=SUB_CARD, fg=GREEN, font=("Segoe UI", 10, "bold"), anchor="w", padx=12, pady=9, justify="left")
        ld_cur_status_lbl.pack(fill="x", pady=(0, 10))

        ld0 = self.support.get_lockdown()
        ld_allow_sup_var = tk.BooleanVar(value=bool(ld0.get("allow_support", True)))

        tk.Label(ldi, text="Grund der Sperrung (wird allen gesperrten Clients sofort gross angezeigt):", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w")

        # Schnell-Vorlagen fuer typische Sperr-Gruende
        preset_r = tk.Frame(ldi, bg=CARD)
        preset_r.pack(fill="x", pady=(4, 4))
        tk.Label(preset_r, text="Schnell-Grund:", bg=CARD, fg=MUTED, font=("Segoe UI", 7, "bold")).pack(side="left", padx=(0, 4))
        ld_reason_txt = tk.Text(ldi, height=4, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat", font=("Segoe UI", 9, "bold"), wrap="word")
        if ld0.get("reason"):
            ld_reason_txt.insert("1.0", ld0["reason"])

        def _set_ld_preset(txt):
            ld_reason_txt.delete("1.0", "end")
            ld_reason_txt.insert("1.0", txt)

        for plbl, ptxt in (
            ("Wartung", "Wartungsarbeiten am Pix Client Netzwerk. Wir sind in Kuerze wieder da!"),
            ("Update", "Ein wichtiges Pflicht-Update ist verfuegbar — bitte lade die neueste Version herunter."),
            ("Sicherheit", "Voruebergehende Sicherheits-Sperre durch das Owner-Team. Bitte warte auf Freigabe."),
        ):
            tk.Button(preset_r, text=plbl, command=lambda t=ptxt: _set_ld_preset(t), bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", padx=7, pady=2).pack(side="left", padx=2)

        ld_reason_txt.pack(fill="x", pady=(0, 10))

        tk.Checkbutton(
            ldi,
            text="🎫 Zugriff auf das Support-Panel waehrend einer Sperrung ERLAUBEN (Nutzer koennen weiter Tickets oeffnen)",
            variable=ld_allow_sup_var,
            bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=CYAN,
            font=("Segoe UI", 9, "bold"), cursor="hand2"
        ).pack(anchor="w", pady=(0, 12))

        def do_lock_all():
            reason_val = ld_reason_txt.get("1.0", "end").strip()
            if not reason_val:
                messagebox.showwarning("Grund fehlt", "Bitte gib einen Grund fuer die Sperrung aller Clients ein!")
                return
            if not messagebox.askyesno(
                "Alle Clients sperren?",
                f"Willst du wirklich ALLE verbundenen Pix Clients sofort sperren?\n\n"
                f"• Grund: {reason_val}\n"
                f"• Support-Panel waehrend Sperrung: {'ERLAUBT' if ld_allow_sup_var.get() else 'GESPERRT'}\n\n"
                "(Du selbst bleibst als angemeldeter Owner im Panel und kannst jederzeit wieder entsperren!)"
            ):
                return
            ok, msg = self.support.set_global_lockdown(
                locked=True, reason=reason_val,
                allow_support=bool(ld_allow_sup_var.get()),
                actor=self.support.get_active_support_name()
            )
            if not ok:
                messagebox.showerror("Fehler", msg); return
            self.set_status(msg, ok=True)
            refresh_all()
            messagebox.showinfo("Clients gesperrt!", msg)

        def do_unlock_all():
            ok, msg = self.support.set_global_lockdown(
                locked=False, reason="",
                allow_support=bool(ld_allow_sup_var.get()),
                actor=self.support.get_active_support_name()
            )
            if not ok:
                messagebox.showerror("Fehler", msg); return
            self.set_status(msg, ok=True)
            refresh_all()
            messagebox.showinfo("Clients freigegeben!", msg)

        ld_btns = tk.Frame(ldi, bg=CARD)
        ld_btns.pack(fill="x")
        ld_btns.grid_columnconfigure(0, weight=1)
        ld_btns.grid_columnconfigure(1, weight=1)
        tk.Button(
            ld_btns, text="🔒  ALLE CLIENTS SPERREN / UPDATE", command=do_lock_all,
            bg=RED, fg="#ffffff", activebackground="#ff7b93", activeforeground="#ffffff",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=11
        ).grid(row=0, column=0, sticky="ew", padx=(0, 5))
        tk.Button(
            ld_btns, text="🔓  SPERRE AUFHEBEN (ALLE FREIGEBEN)", command=do_unlock_all,
            bg=GREEN, fg="#06190f", activebackground="#59ffb0", activeforeground="#06190f",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=11
        ).grid(row=0, column=1, sticky="ew", padx=(5, 0))

        # Rechte Info-Karte im Lockdown-Tab
        ld_right = tk.Frame(f_lockdown, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        ld_right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))
        tk.Label(ld_right, text="ℹ SO FUNKTIONIERT DIE SPERRUNG", bg=SUB_CARD, fg=GOLD, font=("Segoe UI", 9, "bold"), anchor="w", padx=12, pady=6).pack(fill="x")
        ld_info_txt = (
            "1. Pflicht-Netzwerk beim Start:\n"
            "Jeder Pix Client verbindet sich automatisch beim Start mit dem PixWeb Online-Netzwerk — ohne Verbindung bleibt der Launcher gesperrt.\n\n"
            "2. Sofort-Sperre & Spaet-Starter:\n"
            "• Alle laufenden Clients werden innerhalb von < 1 Sekunde gesperrt.\n"
            "• Auch Clients, die erst spaeter gestartet werden, empfangen die Sperre automatisch ueber das Netzwerk.\n\n"
            "3. Support waehrend der Sperrung:\n"
            "Du kannst live umschalten, ob gesperrte Nutzer noch das Support-Panel (Tickets) oeffnen duerfen oder komplett ausgesperrt sind.\n\n"
            "4. Owner-Notfallzugang:\n"
            "Auf jedem gesperrten Client kannst du dich jederzeit durch gleichzeitiges Druecken von 1 + 2 + 3 anmelden und die Sperre wieder aufheben!"
        )
        tk.Label(ld_right, text=ld_info_txt, bg=CARD, fg=TEXT, font=("Segoe UI", 8), justify="left", anchor="nw", wraplength=350, padx=14, pady=12).pack(fill="both", expand=True)


        # ================== REFRESH FUNKTION ==================
        def refresh_all():
            if not win.winfo_exists():
                return
            cur_acc = self.support.logged_in_account or acc
            sname = self.support.get_active_support_name()
            who_lbl.configure(text=f"👑 {sname} (@{cur_acc['username']}) [{cur_acc['role']}]")
            win.title(f"Pix Client — Support Team Dashboard ({sname} [{cur_acc['role']}])")
            adm_net_lbl.configure(text="● Online-Sync AKTIV" if self.support.is_network_ready() else "⚠ Offline", fg=GREEN if self.support.is_network_ready() else GOLD)

            # 1. Vorgefertigte Vorlagen-Leiste im Ticket-Tab aktualisieren
            for ch in tpl_bar.winfo_children():
                ch.destroy()
            tk.Label(tpl_bar, text="⚡ Vorlagen:", bg=CARD, fg=MAGENTA, font=("Segoe UI", 7, "bold")).pack(side="left", padx=(0, 4))
            tpls = self.support.get_settings().get("templates", [])
            for tp in tpls[:5]:
                tk.Button(
                    tpl_bar, text=tp["title"][:20], command=lambda t=tp: apply_template(t, send_now=False),
                    bg=SUB_CARD, fg=CYAN, activebackground=CARD_HOVER, activeforeground="#ffffff",
                    font=("Segoe UI", 7, "bold"), relief="flat", cursor="hand2", padx=6, pady=3
                ).pack(side="left", padx=2)

            # 2. Ticket-Liste
            tks = self.support.list_tickets(status_filter=flt_var.get())
            adm_shown.clear(); adm_shown.extend(tks)
            adm_t_list.delete(0, "end")
            for idx, tk_obj in enumerate(tks):
                ptag = f" bis {tk_obj['paused_until']}" if tk_obj.get("status") == "Pausiert" and tk_obj.get("paused_until") else ""
                adm_t_list.insert("end", f"[{tk_obj['status']}{ptag}] {tk_obj['id']} • {tk_obj['author_name']}: {tk_obj['subject']}")
                if tk_obj["id"] == sel_tid[0]:
                    adm_t_list.selection_set(idx)
            cur = next((x for x in tks if x["id"] == sel_tid[0]), tks[0] if tks else None)
            if cur:
                sel_tid[0] = cur["id"]
                pinfo = f" • Pausiert bis: {cur['paused_until']}" if cur.get("paused_until") else ""
                ed_info_lbl.configure(text=f"{cur['id']} • Von: {cur['author_name']} ({cur['author_id']}) • Bearbeiter: {cur.get('assigned_to') or '—'}{pinfo}")
                ed_subj_var.set(cur.get("subject", ""))
                ed_status_var.set(cur.get("status", "Offen"))
                ed_note_var.set(cur.get("internal_note", ""))
                self._render_ticket_messages(am_inner, cur, adm_img_refs)
            else:
                ed_info_lbl.configure(text="Keine Tickets in dieser Ansicht.")
                for ch in am_inner.winfo_children():
                    ch.destroy()

            # 3. Accounts-Liste
            accs = self.support.list_accounts()
            shown_accs.clear(); shown_accs.extend(accs)
            acc_list.delete(0, "end")
            for a in accs:
                prot = " [HAUPT-OWNER]" if a.get("protected") else ""
                acc_list.insert("end", f"{a.get('support_name', a['username'])}  (@{a['username']})  •  {a['role']}{prot}")

            # 4. Vorlagen-Liste im Regeln-Tab
            shown_tpls.clear(); shown_tpls.extend(tpls)
            tpl_list.delete(0, "end")
            for tp in tpls:
                tpl_list.insert("end", f"[{tp.get('status', 'Beantwortet')}] {tp['title']} — {tp['text'][:55]}")

            # 5. Globaler Sperr-Status aktualisieren
            cur_ld = self.support.get_lockdown()
            if cur_ld.get("locked"):
                sup_s = "ERLAUBT" if cur_ld.get("allow_support", True) else "GESPERRT"
                ld_cur_status_lbl.configure(
                    text=f"🔒 STATUS: ALLE CLIENTS GESPERRT (seit {cur_ld.get('locked_at', '—')} von {cur_ld.get('locked_by', '—')})\nSupport-Panel waehrend Sperre: {sup_s}  •  Grund: {cur_ld.get('reason', '')[:85]}",
                    bg="#3d0e1c", fg="#ff8ca1"
                )
            else:
                ld_cur_status_lbl.configure(
                    text="● STATUS: ALLE CLIENTS FREIGEGEBEN (Normalbetrieb aktiv)",
                    bg=SUB_CARD, fg=GREEN
                )

        adm_t_list.bind("<<ListboxSelect>>", lambda _e: (sel_tid.__setitem__(0, adm_shown[adm_t_list.curselection()[0]]["id"]), refresh_all()) if adm_t_list.curselection() and adm_t_list.curselection()[0] < len(adm_shown) else None)
        win._refresh_fn = refresh_all
        switch_adm("tickets")

    def open_shop_url(self):
        try:
            webbrowser.open(SHOP_URL)
            self.set_status("Shop geoeffnet: printo-shop.com/collections/pix-hacks", ok=True)
        except Exception as e:
            self.set_status(f"Konnte Browser nicht oeffnen: {e}", error=True)

    def make_btn(self, parent, text, cmd, bg=CARD, fg=TEXT):
        return tk.Button(
            parent, text=text, command=cmd, bg=bg, fg=fg,
            activebackground=CARD_HOVER, activeforeground=fg,
            font=("Segoe UI", 8, "bold"), relief="flat", cursor="hand2", padx=9, pady=4
        )

    # ------------------------------------------------------------------
    # INTERAKTIVE 3D-KAMERA & HAUPT-ANIMATION
    # ------------------------------------------------------------------
    def _init_particles(self, count: int):
        pts = []
        colors = [ACCENT, MAGENTA, CYAN, "#8c38ff", "#ff80ff"]
        for _ in range(count):
            pts.append({
                "x": random.uniform(14, 280),
                "y": random.uniform(36, 320),
                "vy": random.uniform(15.0, 38.0),
                "vx": random.uniform(-7.0, 7.0),
                "size": random.choice([2, 3, 4, 5]),
                "color": random.choice(colors),
                "is_cube": random.random() < 0.35,
                "phase": random.uniform(0, math.pi * 2),
            })
        return pts

    def _on_drag_start(self, event):
        self.dragging_3d = True
        self.drag_last_x = event.x
        self.drag_last_y = event.y

    def _on_drag_move(self, event):
        if not self.dragging_3d:
            return
        dx = event.x - self.drag_last_x
        dy = event.y - self.drag_last_y
        self.drag_last_x = event.x
        self.drag_last_y = event.y
        self.cam_yaw = (self.cam_yaw + dx * 0.9) % 360.0
        self.cam_pitch = max(-35.0, min(40.0, self.cam_pitch + dy * 0.55))
        self.user_orbited = True
        self.draw_skin_stage()

    def _on_drag_end(self, _event):
        self.dragging_3d = False

    def _on_stage_leave(self, _event):
        self.mouse_in_stage = False
        self.dragging_3d = False

    def _reset_3d_camera(self, _event=None):
        self.cam_yaw = -26.0
        self.cam_pitch = 10.0
        self.user_orbited = False
        self.draw_skin_stage()

    def toggle_animations(self):
        self.anim_enabled_var.set(not self.anim_enabled_var.get())
        self.save_config()
        self.refresh_ui()
        if not self.anim_enabled_var.get():
            self.draw_skin_stage()

    def _animation_loop(self):
        now = time.perf_counter()
        dt = min(0.08, max(0.005, now - self.last_anim_time))
        self.last_anim_time = now

        overlay_busy = (
            (hasattr(self, "intro") and self.intro.active)
            or (hasattr(self, "setup_overlay") and self.setup_overlay is not None and self.setup_overlay.active)
            or (hasattr(self, "close_overlay") and self.close_overlay is not None and self.close_overlay.active)
        )
        if overlay_busy or self.window_hidden_to_tray or self.active_tab != "minecraft" or not self.anim_enabled_var.get() or not self.window_focused:
            self.root.after(200 if overlay_busy else 450, self._animation_loop)
            return

        self.anim_phase = (self.anim_phase + dt * 2.3) % (math.pi * 200.0)
        pose = self.skin_pose_var.get()
        speed = 5.4 if pose == "lunging" else (5.0 if pose == "marching" else 2.2)
        self.pose_phase = (self.pose_phase + dt * speed) % (math.pi * 200.0)

        if not self.dragging_3d and not self.user_orbited and self.auto_rotate_3d_var.get():
            if pose == "head":
                self.cam_yaw = -22.0 + math.sin(self.anim_phase * 0.55) * 32.0
                self.cam_pitch = 10.0 + math.sin(self.anim_phase * 0.7) * 6.0
            else:
                self.cam_yaw = -24.0 + math.sin(self.anim_phase * 0.45) * 18.0
                self.cam_pitch = 9.0 + math.cos(self.anim_phase * 0.35) * 3.0

        for p in self.particles:
            p["y"] -= p["vy"] * dt
            p["x"] += (p["vx"] + math.sin(self.anim_phase + p["phase"]) * 7.0) * dt
            if p["y"] < 24 or p["x"] < 8 or p["x"] > self.stage_w - 8:
                p["y"] = float(self.stage_h - 32)
                p["x"] = random.uniform(14, self.stage_w - 14)

        self.draw_skin_stage()
        self.play_btn.tick(dt)
        self.root.after(38, self._animation_loop)

    def draw_skin_stage(self):
        c = self.stage_canvas
        w, h = self.stage_w, self.stage_h
        cx = w // 2
        c.delete("all")

        pulse = 0.5 + 0.5 * math.sin(self.anim_phase * 1.1)
        aura_outer = hex_lerp("#190734", "#320e68", pulse)
        aura_inner = hex_lerp("#290c54", "#571aa0", pulse)

        c.create_oval(cx - 132, 36, cx + 132, 304, fill="#0e051f", outline="")
        c.create_oval(cx - 98, 64, cx + 98, 270, fill=aura_outer, outline="")
        c.create_oval(cx - 64, 96, cx + 64, 232, fill=aura_inner, outline="")

        for p in self.particles:
            px, py, s = int(p["x"]), int(p["y"]), p["size"]
            if p["is_cube"]:
                c.create_rectangle(px - s, py - s, px + s, py + s, fill=p["color"], outline="#f6dcff", width=1)
            else:
                c.create_oval(px - s // 2, py - s // 2, px + s // 2, py + s // 2, fill=p["color"], outline="")

        ped_y = 300
        ring_col1 = hex_lerp(ACCENT, MAGENTA, pulse)
        ring_col2 = hex_lerp(CYAN, ACCENT, 1.0 - pulse)

        rx1 = 94 + int(3 * math.sin(self.anim_phase * 1.4))
        ry1 = 23 + int(1.5 * math.cos(self.anim_phase * 1.4))
        c.create_oval(cx - rx1, ped_y - ry1, cx + rx1, ped_y + ry1, outline=ring_col1, width=2)

        rx2 = 64 + int(2 * math.cos(self.anim_phase * 1.8))
        c.create_oval(cx - rx2, ped_y - 15, cx + rx2, ped_y + 15, fill="#160830", outline=ring_col2, width=2)

        for offset in (0.0, math.pi):
            ang = self.anim_phase * 1.6 + offset
            ox = cx + math.cos(ang) * rx1
            oy = ped_y + math.sin(ang) * ry1
            c.create_oval(ox - 4, oy - 4, ox + 4, oy + 4, fill="#ffffff", outline=MAGENTA, width=1)

        bob = math.sin(self.anim_phase * 1.3) * 3.0
        shadow_r = int(38 - bob * 0.7)
        c.create_oval(cx - shadow_r, ped_y - 8, cx + shadow_r, ped_y + 8, fill="#070210", outline="")

        pose = self.skin_pose_var.get()
        if HAS_PIL and self.renderer_3d is not None:
            pil_frame = self.renderer_3d.render_frame(
                pose=pose,
                t=self.pose_phase,
                width=264,
                height=274,
                cam_yaw_deg=self.cam_yaw,
                cam_pitch_deg=self.cam_pitch,
            )
            self.current_3d_photo = ImageTk.PhotoImage(pil_frame)
            c.create_image(cx, int(172 + bob), image=self.current_3d_photo)

        pname = self.player_name_var.get().strip() or "Spieler"
        tag_y = 20
        tag_w = max(84, min(244, len(pname) * 8 + 28))
        c.create_rectangle(cx - tag_w // 2, tag_y - 11, cx + tag_w // 2, tag_y + 11, fill="#130726", outline=ACCENT, width=1)
        c.create_text(cx, tag_y, text=pname, fill="#ffffff", font=("Segoe UI", 9, "bold"))

        pose_name = dict(SKIN_POSES).get(pose, "Stehend")
        if self.skin_loading:
            bottom_txt = f"Lade 3D Skin '{pname}'..."
            col = CYAN
        elif self.skin_status_note:
            bottom_txt = f"{self.skin_status_note}  •  3D {pose_name}"
            col = GOLD
        else:
            bottom_txt = f"3D Live: {pose_name}  •  Ziehen = 360°"
            col = GREEN
        c.create_rectangle(8, h - 26, w - 8, h - 5, fill="#110622", outline="#3c1b6e", width=1)
        c.create_text(cx, h - 15, text=bottom_txt, fill=col, font=("Segoe UI", 8, "bold"))

    # ------------------------------------------------------------------
    # RAW 64x64 SKIN LOADER
    # ------------------------------------------------------------------
    def apply_player_name(self):
        name = self.player_name_var.get().strip()
        if not name:
            return
        self.save_config()
        self.load_player_skin(force_refresh=True)

    def set_skin_pose(self, pose: str):
        self.skin_pose_var.set(pose)
        self.pose_phase = 0.0
        self.user_orbited = False
        self.cam_yaw = -32.0 if pose in ("lunging", "crouching") else -26.0
        self.cam_pitch = 11.0
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def load_player_skin(self, force_refresh: bool = False):
        if not HAS_PIL:
            return
        name = self.player_name_var.get().strip()
        if not name:
            return
        safe_key = "".join(ch for ch in name.lower() if ch.isalnum() or ch == "_") or "steve"
        cache_file = self.skin_cache_dir / f"{safe_key}.png"

        self._skin_req_id += 1
        req_id = self._skin_req_id

        if cache_file.exists() and not force_refresh:
            if self._apply_raw_skin_bytes(cache_file.read_bytes()):
                self.skin_loading = False
                self.skin_is_live = True
                self.skin_status_note = ""
                self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
                self.draw_skin_stage()
                return

        self.skin_loading = True
        self.skin_status_note = ""
        self.skin_state_lbl.configure(text="LADE...", fg=GOLD)
        self.draw_skin_stage()

        def worker():
            raw_bytes = self._download_raw_skin_png(name)
            if raw_bytes:
                try:
                    cache_file.write_bytes(raw_bytes)
                except Exception:
                    pass
                self.root.after(0, lambda: self._finish_skin_load(req_id, raw_bytes, name))
            else:
                self.root.after(0, lambda: self._fail_skin_load(req_id, name))

        threading.Thread(target=worker, daemon=True).start()

    def _download_raw_skin_png(self, name: str):
        q_name = urllib.parse.quote(name)
        for url in (f"https://mc-heads.net/skin/{q_name}", f"https://minotar.net/skin/{q_name}"):
            try:
                data = http_get_bytes(url, timeout=10)
                if data and len(data) > 120:
                    im = Image.open(io.BytesIO(data))
                    if im.width == 64 and im.height in (32, 64):
                        return data
            except Exception:
                continue

        try:
            prof = http_get_json(f"https://api.mojang.com/users/profiles/minecraft/{q_name}", timeout=10)
            uuid = prof.get("id")
            if uuid:
                sess = http_get_json(f"https://sessionserver.mojang.com/session/minecraft/profile/{uuid}", timeout=10)
                for prop in sess.get("properties", []):
                    if prop.get("name") == "textures" and prop.get("value"):
                        decoded = json.loads(base64.b64decode(prop["value"]).decode("utf-8"))
                        skin_url = decoded.get("textures", {}).get("SKIN", {}).get("url")
                        if skin_url:
                            data = http_get_bytes(skin_url, timeout=12)
                            if data and len(data) > 120:
                                return data
        except Exception:
            pass
        return None

    def _apply_raw_skin_bytes(self, raw_bytes: bytes) -> bool:
        try:
            img = Image.open(io.BytesIO(raw_bytes)).convert("RGBA")
            if img.width < 32 or img.height < 32:
                return False
            self.skin_pil_image = img
            self.renderer_3d = MinecraftSkin3DRenderer(img)
            return True
        except Exception:
            return False

    def _finish_skin_load(self, req_id: int, raw_bytes: bytes, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        if self._apply_raw_skin_bytes(raw_bytes):
            self.skin_is_live = True
            self.skin_status_note = ""
            self.skin_state_lbl.configure(text="LIVE 3D", fg=GREEN)
            self.set_status(f"Echter 3D-Skin fuer '{name}' geladen! Ziehe mit der Maus zum 360°-Drehen.", ok=True)
        else:
            self.skin_status_note = "Neon-Skin"
            self.skin_state_lbl.configure(text="3D NEON", fg=GOLD)
        self.draw_skin_stage()

    def _fail_skin_load(self, req_id: int, name: str):
        if req_id != self._skin_req_id:
            return
        self.skin_loading = False
        self.skin_is_live = False
        self.skin_pil_image = make_default_neon_skin()
        self.renderer_3d = MinecraftSkin3DRenderer(self.skin_pil_image)
        self.skin_status_note = "Offline"
        self.skin_state_lbl.configure(text="3D NEON", fg=MAGENTA)
        self.draw_skin_stage()

    # ------------------------------------------------------------------
    # FABRIC LOADER + FABRIC API AUTO-INSTALLER (MODRINTH + MAVEN FALLBACK)
    # ------------------------------------------------------------------
    def _load_fabric_manifest(self) -> dict:
        mf = resource_path("assets/fabric/manifest.json")
        if mf.exists():
            try:
                return json.loads(mf.read_text(encoding="utf-8"))
            except Exception:
                pass
        return {}

    def has_bundled_fabric_for(self, mc_ver: str) -> bool:
        return (
            resource_path(f"assets/fabric/profile-{mc_ver}.json").exists()
            and resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar").exists()
        )

    def find_installed_fabric_version(self, mc_ver: str):
        versions_dir = self.get_mc_dir() / "versions"
        if not versions_dir.exists():
            return None
        matches = []
        suffix = f"-{mc_ver}"
        for entry in versions_dir.iterdir():
            if entry.is_dir() and entry.name.startswith("fabric-loader-") and entry.name.endswith(suffix):
                if (entry / f"{entry.name}.json").exists():
                    matches.append(entry.name)
        if not matches:
            return None
        matches.sort(reverse=True)
        return matches[0]

    def ensure_fabric_loader_installed(self, vinfo: dict) -> str:
        mc_ver = vinfo["mc"]
        existing = self.find_installed_fabric_version(mc_ver)
        if existing:
            return existing

        mc_dir = self.get_mc_dir()
        versions_dir = mc_dir / "versions"
        versions_dir.mkdir(parents=True, exist_ok=True)
        profile_data = None

        bundled_json = resource_path(f"assets/fabric/profile-{mc_ver}.json")
        if bundled_json.exists():
            try:
                profile_data = json.loads(bundled_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        cached_json = self.fabric_cache_dir / f"profile-{mc_ver}.json"
        if profile_data is None and cached_json.exists():
            try:
                profile_data = json.loads(cached_json.read_text(encoding="utf-8"))
            except Exception:
                profile_data = None

        if profile_data is None:
            loader_ver = vinfo.get("fallback_loader", "0.19.5")
            try:
                meta_list = http_get_json(f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}?limit=1", timeout=12)
                if isinstance(meta_list, list) and meta_list and meta_list[0].get("loader", {}).get("version"):
                    loader_ver = meta_list[0]["loader"]["version"]
            except Exception:
                pass
            prof_url = f"https://meta.fabricmc.net/v2/versions/loader/{urllib.parse.quote(mc_ver)}/{urllib.parse.quote(loader_ver)}/profile/json"
            raw_json = http_get_bytes(prof_url, timeout=15)
            profile_data = json.loads(raw_json.decode("utf-8"))
            try:
                cached_json.write_bytes(raw_json)
            except Exception:
                pass

        version_id = profile_data.get("id") or f"fabric-loader-{vinfo.get('fallback_loader', '0.19.5')}-{mc_ver}"
        target_dir = versions_dir / version_id
        target_dir.mkdir(parents=True, exist_ok=True)
        (target_dir / f"{version_id}.json").write_text(json.dumps(profile_data, indent=2), encoding="utf-8")
        return version_id

    def ensure_fabric_api_jar(self, mc_ver: str):
        manifest = self._load_fabric_manifest()
        nice_name = manifest.get(mc_ver, {}).get("api_filename", f"fabric-api-{mc_ver}.jar")

        bundled_api = resource_path(f"assets/fabric/fabric-api-{mc_ver}.jar")
        if bundled_api.exists():
            return bundled_api, nice_name

        cached_api = self.fabric_cache_dir / f"fabric-api-{mc_ver}.jar"
        if cached_api.exists() and cached_api.stat().st_size > 10_000:
            return cached_api, nice_name

        # 1. Modrinth API
        try:
            q = urllib.parse.urlencode({"loaders": '["fabric"]', "game_versions": json.dumps([mc_ver])})
            versions = http_get_json(f"https://api.modrinth.com/v2/project/P7dR8mSH/version?{q}", timeout=15)
            if isinstance(versions, list) and versions:
                files = versions[0].get("files") or []
                chosen = next((f for f in files if f.get("primary")), files[0] if files else None)
                if chosen and chosen.get("url"):
                    data = http_get_bytes(chosen["url"], timeout=35)
                    if data and len(data) > 10_000:
                        cached_api.write_bytes(data)
                        return cached_api, chosen.get("filename", f"fabric-api-{mc_ver}.jar")
        except Exception:
            pass

        # 2. Offizielles Fabric Maven Fallback (100% stabil fuer 1.21.11, 26.2 & 26.3!)
        try:
            xml = http_get_bytes("https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/maven-metadata.xml", timeout=15).decode("utf-8", errors="ignore")
            suffix = f"+{mc_ver}</version>"
            matches = []
            for part in xml.split("<version>")[1:]:
                if suffix in part:
                    ver = part.split("</version>", 1)[0].strip()
                    if ver.endswith(f"+{mc_ver}"):
                        matches.append(ver)
            if matches:
                best = matches[-1]
                jar_url = f"https://maven.fabricmc.net/net/fabricmc/fabric-api/fabric-api/{best}/fabric-api-{best}.jar"
                data = http_get_bytes(jar_url, timeout=40)
                if data and len(data) > 10_000:
                    cached_api.write_bytes(data)
                    return cached_api, f"fabric-api-{best}.jar"
        except Exception:
            pass

        return None, nice_name

    # ------------------------------------------------------------------
    # CLIENT-JARS (BUNDLED + DEEP AUTO-SCANNER FUER JARS & GITHUB-ZIPS)
    # ------------------------------------------------------------------
    def get_bundled_mod_jar(self, vid: str):
        p = resource_path(f"assets/bundled_mods/{vid}.jar")
        if p.exists() and p.stat().st_size > 5_000:
            return p
        return None

    def get_stored_mod_jar(self, vid: str):
        p = self.config.get("jars", {}).get(vid)
        if p and Path(p).exists():
            return Path(p)
        return self.get_bundled_mod_jar(vid)

    def _store_jar_bytes_for(self, vid: str, filename: str, raw_bytes: bytes):
        dest_dir = self.vault_dir / vid
        dest_dir.mkdir(parents=True, exist_ok=True)
        for old in dest_dir.glob("*.jar"):
            old.unlink(missing_ok=True)
        dest = dest_dir / filename
        dest.write_bytes(raw_bytes)
        self.config.setdefault("jars", {})[vid] = str(dest)

    def _store_jar_for(self, vid: str, src: Path):
        self._store_jar_bytes_for(vid, src.name, src.read_bytes())

    def _import_local_jars(self, silent: bool = True) -> int:
        """
        Tiefen-Scanner: durchsucht .minecraft/mods, .minecraft/pixclient_instances,
        Downloads (inkl. Unterordner & GitHub-Artefakt-.zip Dateien!) und Desktop.
        Liest fabric.mod.json direkt aus jeder .jar fuer 100% exakte Zuordnung!
        """
        found = 0
        mc_dir = self.get_mc_dir()
        scan_roots = [
            (mc_dir / "mods", 1),
            (mc_dir / "pixclient_instances", 2),
            (Path.home() / "Downloads", 2),
            (Path.home() / "Desktop", 1),
        ]

        jar_candidates = []
        zip_candidates = []

        for base_dir, max_depth in scan_roots:
            if not base_dir.exists():
                continue
            for root_str, dirs, files in os.walk(base_dir):
                rel_depth = len(Path(root_str).relative_to(base_dir).parts)
                if rel_depth >= max_depth:
                    dirs[:] = []
                for fn in files:
                    low = fn.lower()
                    if "sources" in low or "fabric-api" in low:
                        continue
                    fp = Path(root_str) / fn
                    if low.endswith(".jar") and ("pix" in low):
                        jar_candidates.append(fp)
                    elif low.endswith(".zip") and ("pix" in low) and ("jar" in low or "1.21" in low or "v1.8" in low or "v2." in low):
                        if fp.stat().st_size < 15_000_000:
                            zip_candidates.append(fp)

        # 1. Direkte .jar Dateien pruefen (via fabric.mod.json!)
        for jar in jar_candidates:
            try:
                raw = jar.read_bytes()
                vid = inspect_pix_jar_bytes(raw, jar.name)
                if vid and not self.get_stored_mod_jar(vid):
                    self._store_jar_bytes_for(vid, jar.name, raw)
                    found += 1
            except Exception:
                continue

        # 2. GitHub-Artefakt-.zip Dateien in Downloads durchsuchen & .jar automatisch extrahieren!
        for zpath in zip_candidates:
            try:
                with zipfile.ZipFile(zpath, "r") as zf:
                    for name in zf.namelist():
                        low = name.lower()
                        if low.endswith(".jar") and "sources" not in low and "fabric-api" not in low:
                            raw = zf.read(name)
                            inner_name = Path(name).name
                            vid = inspect_pix_jar_bytes(raw, zpath.name + " " + inner_name)
                            if vid and not self.get_stored_mod_jar(vid):
                                self._store_jar_bytes_for(vid, inner_name, raw)
                                found += 1
            except Exception:
                continue

        if found > 0:
            self.save_config()
        if not silent:
            self.refresh_ui()
            if found > 0:
                self.set_status(f"{found} Client-JAR(s) automatisch gefunden & eingebunden!", ok=True)
            else:
                self.set_status("Keine weiteren PixHack/PixClient JARs oder Artefakt-ZIPs gefunden.")
        return found

    def import_mod_jar(self) -> bool:
        vinfo = self.get_version_info(self.selected_id)
        path = filedialog.askopenfilename(
            title=f"Waehle eine .jar (oder GitHub Artefakt-.zip) fuer {vinfo['label']}",
            filetypes=[("Minecraft Mod JAR / ZIP", "*.jar *.zip"), ("Alle Dateien", "*.*")]
        )
        if not path:
            return False
        src = Path(path)
        if src.suffix.lower() == ".zip":
            try:
                with zipfile.ZipFile(src, "r") as zf:
                    jars = [n for n in zf.namelist() if n.lower().endswith(".jar") and "sources" not in n.lower()]
                    if not jars:
                        messagebox.showwarning("Keine JAR im ZIP", "In dieser ZIP-Datei wurde keine kompilierte .jar gefunden.")
                        return False
                    inner = jars[0]
                    self._store_jar_bytes_for(self.selected_id, Path(inner).name, zf.read(inner))
                    self.save_config()
                    self.refresh_ui()
                    self.set_status(f"{Path(inner).name} aus ZIP extrahiert & fuer {vinfo['label']} verknuepft!", ok=True)
                    return True
            except Exception as exc:
                messagebox.showerror("ZIP-Fehler", f"Konnte ZIP nicht oeffnen: {exc}")
                return False

        self._store_jar_for(self.selected_id, src)
        self.save_config()
        self.refresh_ui()
        self.set_status(f"{src.name} fuer {vinfo['label']} verknuepft!", ok=True)
        return True

    # ------------------------------------------------------------------
    # UI REFRESH
    # ------------------------------------------------------------------
    def _hover_version(self, vid: str, entering: bool):
        if vid == self.selected_id:
            return
        card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
        bg_col = "#221140" if entering else CARD
        for w in (card_wrap, inner, top_row, lbl_name, lbl_sub):
            w.configure(bg=bg_col)

    def select_version(self, vid: str):
        self.selected_id = vid
        self.save_config()
        self.refresh_ui()
        self.draw_skin_stage()

    def get_instance_dir(self, vid: str) -> Path:
        return self.get_mc_dir() / "pixclient_instances" / vid

    def on_close_requested(self):
        """Minimiert bei aktivem Hintergrund-Modus ins System-Tray; sonst normales Beenden mit optionaler 3s-Animation."""
        if not self._closing and self.run_in_bg_var.get() and HAS_TRAY and HAS_PIL:
            self.minimize_to_background()
            return
        self.force_quit_app()

    def force_quit_app(self):
        """Beendet Pix Client vollstaendig (stoppt Bridge, Monitor & Tray-Icon) inkl. optionaler 3s-Schliessanimation."""
        if self._closing:
            self._destroy_window_safe()
            return
        self._closing = True
        self.save_config()

        was_hidden = self.window_hidden_to_tray
        self.window_hidden_to_tray = False
        self._stop_tray_icon()

        if not was_hidden and self.close_anim_var.get() and self.anim_enabled_var.get():
            try:
                if hasattr(self, "intro") and self.intro.active:
                    self.intro.finish()
                if hasattr(self, "setup_overlay") and self.setup_overlay is not None and self.setup_overlay.active:
                    self.setup_overlay.close()
                self.close_overlay = CinematicCloseOverlay(self, self._destroy_window_safe)
                self.close_overlay.start()
                return
            except Exception:
                pass
        self._destroy_window_safe()

    def _destroy_window_safe(self):
        try:
            self._monitor_stop.set()
        except Exception:
            pass
        try:
            if hasattr(self, "pixweb") and self.pixweb is not None:
                self.pixweb.stop()
        except Exception:
            pass
        self._stop_tray_icon()
        try:
            self.root.destroy()
        except Exception:
            pass

    def _purge_old_launcher_licenses(self):
        """
        Entfernt automatisch alle Lizenzen, die zuvor ueber den alten Launcher-Button eingegeben wurden.
        Nur echte Lizenzen, die im Spiel per /code eingeloest wurden, bleiben bestehen.
        """
        old_lics = self.config.get("licenses")
        if not isinstance(old_lics, dict) or not old_lics:
            if "licenses" in self.config:
                self.config.pop("licenses", None)
                self.save_config()
            return

        # Sammle alle Tokens, die damals ueber den Launcher gespeichert wurden
        launcher_tokens = set()
        for entry in old_lics.values():
            if isinstance(entry, dict):
                tok = str(entry.get("token", "")).strip()
                if tok:
                    launcher_tokens.add(tok)

        # Loesche alle .dat Dateien in Instanzen, deren Token aus dem Launcher stammt
        for v in VERSIONS:
            cfg_dir = self.get_instance_dir(v["id"]) / "config"
            if not cfg_dir.exists():
                continue
            for fname in v["license_files"]:
                fp = cfg_dir / fname
                if not fp.exists():
                    continue
                try:
                    lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
                    first_tok = lines[0].strip() if lines else ""
                    if first_tok in launcher_tokens:
                        fp.unlink(missing_ok=True)
                except Exception:
                    pass

        self.config.pop("licenses", None)
        self.save_config()

    def _parse_tier_from_token(self, token: str) -> str:
        t = (token or "").strip()
        if ":OWNER2:" in t or ":OWNER:" in t:
            return "OWNER"
        if ":ULTRA:" in t:
            return "ULTRA PASS"
        if ":PREMIUM:" in t or (t.startswith("1.8.0:") and len(t) > 20):
            return "PREMIUM"
        return "FREE"

    def detect_ingame_package(self, vinfo: dict):
        """
        Liest das im Spiel per /code freigeschaltete Paket aus der echten .dat Datei.
        Rueckgabe: (tier_code, display_text) — tier_code ist 'FREE', 'PREMIUM', 'ULTRA PASS' oder 'OWNER'.
        """
        dirs_to_check = [
            self.get_instance_dir(vinfo["id"]) / "config",
            self.get_mc_dir() / "config",
        ]
        for d in dirs_to_check:
            if not d.exists():
                continue
            for fname in vinfo["license_files"]:
                fp = d / fname
                if fp.exists():
                    try:
                        lines = fp.read_text(encoding="utf-8", errors="ignore").splitlines()
                        first_line = lines[0].strip() if lines else ""
                        tier = self._parse_tier_from_token(first_line)
                        if tier != "FREE":
                            act = ""
                            if len(lines) > 1 and lines[1].strip().startswith("ACTIVATED:"):
                                act = " • " + lines[1].strip()[len("ACTIVATED:"):].strip()
                            return tier, f"✔ Dein Paket: {tier} (im Spiel freigeschaltet{act})"
                    except Exception:
                        continue
        return "FREE", "FREE — Im Spiel per /code freischalten"

    def refresh_ui(self):
        if self.anim_enabled_var.get():
            self.anim_btn.configure(text="Animationen: AN", fg=MAGENTA)
        else:
            self.anim_btn.configure(text="Animationen: AUS", fg=MUTED)

        for v in VERSIONS:
            vid = v["id"]
            card_wrap, accent_bar, inner, top_row, lbl_name, _lbl_mc, lbl_sub = self.version_buttons[vid]
            bundled = self.get_bundled_mod_jar(vid)
            jar = self.get_stored_mod_jar(vid)
            is_sel = (vid == self.selected_id)
            bg_col = CARD_HOVER if is_sel else CARD
            border_col = v["accent"] if is_sel else BORDER_DIM
            card_wrap.configure(bg=bg_col, highlightbackground=border_col, highlightthickness=2 if is_sel else 1)
            accent_bar.configure(bg=v["accent"] if is_sel else BORDER_DIM)
            inner.configure(bg=bg_col)
            top_row.configure(bg=bg_col)
            lbl_name.configure(bg=bg_col, fg=TEXT)
            if bundled and jar == bundled:
                lbl_sub.configure(bg=bg_col, text="✔ Direkt integriert", fg=GREEN)
            elif jar:
                lbl_sub.configure(bg=bg_col, text=f"✔ Bereit ({jar.name})", fg=GREEN)
            else:
                lbl_sub.configure(bg=bg_col, text="• JAR / ZIP waehlen", fg=MUTED)

        cur_pose = self.skin_pose_var.get()
        for pk, b in self.pose_buttons.items():
            if pk == cur_pose:
                b.configure(bg=MAGENTA, fg="#ffffff")
            else:
                b.configure(bg=CARD, fg=MUTED)

        vinfo = self.get_version_info(self.selected_id)
        self.det_mc_badge.configure(text=f"MINECRAFT {vinfo['mc']}  •  FABRIC ALL-IN-ONE")
        self.det_title.configure(text=vinfo["label"], fg=vinfo["accent"])
        self.det_desc.configure(text=vinfo["desc"])

        for idx, chip in enumerate(self.highlight_labels):
            txt = vinfo["highlights"][idx] if idx < len(vinfo["highlights"]) else ""
            chip.configure(text=f"✦ {txt}")

        if self.has_bundled_fabric_for(vinfo["mc"]):
            self.fabric_auto_lbl.configure(text=f"✔ Fabric Loader & API fuer MC {vinfo['mc']} fest integriert", fg=GREEN)
        else:
            self.fabric_auto_lbl.configure(text=f"✔ Auto-Setup fuer MC {vinfo['mc']} beim Start", fg=CYAN)

        bundled = self.get_bundled_mod_jar(self.selected_id)
        mod_jar = self.get_stored_mod_jar(self.selected_id)
        if bundled and mod_jar == bundled:
            self.jar_status_lbl.configure(text=f"✔ Fest in der .exe integriert ({mod_jar.name})", fg=GREEN)
        elif mod_jar:
            self.jar_status_lbl.configure(text=f"✔ Bereit ({mod_jar.name})", fg=GREEN)
        else:
            self.jar_status_lbl.configure(text="Fehlt noch — klicke 'JAR / ZIP...'", fg=GOLD)

        # Echtes im Spiel eingeloestes Paket anzeigen!
        active_tier, lic_text = self.detect_ingame_package(vinfo)
        lic_col = (CYAN if active_tier in ("ULTRA PASS", "OWNER") else (GOLD if active_tier == "PREMIUM" else MUTED))
        self.lic_status_lbl.configure(text=lic_text, fg=lic_col)

        # Individualisierte PAKETE fuer genau die ausgewaehlte Version + Markierung des aktiven Pakets!
        self.pkg_title_lbl.configure(text=f"PAKETE — {vinfo['label'].upper()}")
        if active_tier != "FREE":
            self.pkg_sub_lbl.configure(text=f"★ AKTIVES PAKET: {active_tier}", fg=GREEN)
        elif vinfo.get("has_ultra", True):
            self.pkg_sub_lbl.configure(text=f"PixVault-{vinfo['mod_ver']}  •  Free / Premium / Ultra Pass", fg=CYAN)
        else:
            self.pkg_sub_lbl.configure(text=f"PixVault-{vinfo['mod_ver']}  •  Free & Premium (Ultra ab v2.0)", fg=GOLD)

        active_col_key = (
            "ultra" if active_tier in ("ULTRA PASS", "OWNER") and vinfo.get("has_ultra", True)
            else ("premium" if active_tier in ("PREMIUM", "OWNER") else "free")
        )
        pkgs = vinfo.get("packages", {})
        for ckey, (col_frame, top_strip, hdr_lbl, body_lbl, ccol) in self.pkg_col_widgets.items():
            items = pkgs.get(ckey, [])
            is_dim_ultra = (ckey == "ultra" and not vinfo.get("has_ultra", True))
            is_active_pkg = (ckey == active_col_key) and not is_dim_ultra
            bullet = "• " if is_dim_ultra else "✔ "
            body_lbl.configure(
                text="\n".join(f"{bullet}{it}" for it in items),
                fg=MUTED if is_dim_ultra else TEXT
            )
            base_hdr = "ULTRA PASS (ab v2.0)" if is_dim_ultra else ("ULTRA PASS" if ckey == "ultra" else ckey.upper())
            if is_active_pkg:
                tag = f"★ {active_tier}" if (active_tier == "OWNER" and ckey in ("ultra", "premium")) else "★ AKTIV"
                hdr_lbl.configure(text=f"{base_hdr}  [{tag}]", fg=ccol)
                col_frame.configure(highlightbackground=ccol, highlightthickness=2)
            else:
                hdr_lbl.configure(text=base_hdr, fg=MUTED if is_dim_ultra else ccol)
                col_frame.configure(highlightbackground=BORDER_DIM, highlightthickness=1)
            top_strip.configure(bg=BORDER_DIM if is_dim_ultra else ccol)

        if not self._launching:
            self.play_btn.set_text(f"▶  START  —  {vinfo['label'].upper()}")

    # ------------------------------------------------------------------
    # 1-KLICK START
    # ------------------------------------------------------------------
    def launch_selected(self):
        if self._launching:
            return
        vinfo = self.get_version_info(self.selected_id)

        if not self.get_stored_mod_jar(self.selected_id):
            self._import_local_jars(silent=True)
        if not self.get_stored_mod_jar(self.selected_id):
            if not self.import_mod_jar():
                self.set_status("Start abgebrochen: Bitte zuerst deine Client-.jar oder Artefakt-.zip waehlen.", error=True)
                return

        mc_dir = self.get_mc_dir()
        if not mc_dir.exists():
            messagebox.showerror(
                ".minecraft nicht gefunden",
                f"Der Ordner existiert nicht:\n{mc_dir}\n\nDu kannst den Pfad oben unter 'Einstellungen' anpassen."
            )
            return

        self._launching = True
        self.play_btn.set_busy(True, "RICHTE FABRIC LOADER EIN...", 0.25)
        self.set_status(f"Richte Fabric Loader fuer Minecraft {vinfo['mc']} ein...")

        def worker():
            try:
                fabric_id = self.ensure_fabric_loader_installed(vinfo)
                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "KOPIERE FABRIC API & PIX CLIENT...", 0.60),
                    self.set_status(f"Fabric Loader '{fabric_id}' bereit — kopiere Client & Fabric API...")
                ))

                api_path, api_filename = self.ensure_fabric_api_jar(vinfo["mc"])

                inst_dir = self.get_instance_dir(vinfo["id"])
                mods_dir = inst_dir / "mods"
                cfg_dir = inst_dir / "config"
                mods_dir.mkdir(parents=True, exist_ok=True)
                cfg_dir.mkdir(parents=True, exist_ok=True)
                try:
                    (cfg_dir / "pixclient_launcher.dat").write_text(APP_VERSION, encoding="utf-8")
                except Exception:
                    pass

                mod_jar = self.get_stored_mod_jar(vinfo["id"])
                for old in mods_dir.glob("*.jar"):
                    low = old.name.lower()
                    if "pixhack" in low or "pixclient" in low or "fabric-api" in low or low.startswith("v1.") or low.startswith("v2."):
                        old.unlink(missing_ok=True)
                if mod_jar and mod_jar.exists():
                    out_mod_name = f"{vinfo['brand'].lower().replace(' ', '')}-{vinfo['id']}.jar"
                    shutil.copy2(mod_jar, mods_dir / out_mod_name)
                if api_path and api_path.exists():
                    shutil.copy2(api_path, mods_dir / api_filename)

                global_cfg = mc_dir / "config"
                if global_cfg.exists():
                    for lf in vinfo["license_files"]:
                        src_lic = global_cfg / lf
                        dst_lic = cfg_dir / lf
                        if src_lic.exists() and not dst_lic.exists():
                            shutil.copy2(src_lic, dst_lic)
                for shared_file in ("servers.dat", "options.txt"):
                    src_f = mc_dir / shared_file
                    dst_f = inst_dir / shared_file
                    if src_f.exists() and not dst_f.exists():
                        try:
                            shutil.copy2(src_f, dst_f)
                        except Exception:
                            pass

                self.root.after(0, lambda: (
                    self.play_btn.set_busy(True, "OEFFNE MINECRAFT LAUNCHER...", 0.88),
                    self.set_status("Trage Pix Client Profil & Logo im Minecraft Launcher ein...")
                ))
                self.update_all_launcher_profiles(mc_dir, vinfo, fabric_id, inst_dir)

                launched = self.start_minecraft_launcher()
                self.root.after(0, lambda: self._finish_launch(vinfo, fabric_id, api_path is not None, launched))
            except Exception as exc:
                self.root.after(0, lambda: self._fail_launch(str(exc)))

        threading.Thread(target=worker, daemon=True).start()

    def _finish_launch(self, vinfo: dict, fabric_id: str, has_api: bool, launched: bool):
        self._launching = False
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.refresh_ui()
        api_note = "inkl. Fabric API" if has_api else "ohne Fabric API (offline)"
        if launched:
            self.set_status(
                f"Minecraft Launcher gestartet! Waehle '{vinfo['label']} [MC {vinfo['mc']}]' ({api_note}) und klicke auf Spielen.",
                ok=True
            )
            if self.auto_minimize_var.get():
                try:
                    self.root.after(700, self.root.iconify)
                except Exception:
                    pass
        else:
            self.set_status(f"Profil '{vinfo['label']}' fertig ({fabric_id}) — bitte Minecraft Launcher starten.", ok=True)
            messagebox.showinfo(
                "Bereit zum Spielen",
                f"{vinfo['label']} ({fabric_id}) wurde vollstaendig eingerichtet!\n\n"
                f"Oeffne jetzt den Minecraft Launcher und waehle '{vinfo['label']} [MC {vinfo['mc']}]'."
            )

    def _fail_launch(self, err_msg: str):
        self._launching = False
        vinfo = self.get_version_info(self.selected_id)
        self.play_btn.set_busy(False, f"▶  START  —  {vinfo['label'].upper()}", 0.0)
        self.set_status(f"Fehler beim Einrichten: {err_msg}", error=True)
        messagebox.showerror("Start-Fehler", f"Konnte Fabric / Profil nicht einrichten:\n\n{err_msg}")

    def _get_mc_profile_icon_data_uri(self) -> str:
        for rel in ("assets/mc_profile_icon.png", "assets/logo_card.png", "assets/icons/icon_64.png"):
            p = resource_path(rel)
            if p.exists():
                try:
                    b64 = base64.b64encode(p.read_bytes()).decode("ascii")
                    return f"data:image/png;base64,{b64}"
                except Exception:
                    pass
        return "Amethyst_Block"

    def update_all_launcher_profiles(self, mc_dir: Path, vinfo: dict, fabric_id: str, inst_dir: Path):
        candidates = [
            mc_dir / "launcher_profiles.json",
            mc_dir / "launcher_profiles_microsoft_store.json",
        ]
        ram_gb = int(self.ram_var.get())
        profile_key = f"pixclient_{vinfo['id'].replace('.', '_')}"
        now_iso = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        icon_uri = self._get_mc_profile_icon_data_uri()
        jvm_extra = f" {FPS_BOOST_FLAGS}" if self.fps_boost_var.get() else ""

        for pf in candidates:
            if not pf.exists():
                continue
            backup = pf.with_suffix(".pixclient.bak")
            if not backup.exists():
                try:
                    shutil.copy2(pf, backup)
                except Exception:
                    pass
            try:
                data = json.loads(pf.read_text(encoding="utf-8"))
            except Exception:
                continue

            profiles = data.setdefault("profiles", {})
            profiles[profile_key] = {
                "name": f"{vinfo['label']} [MC {vinfo['mc']}]",
                "type": "custom",
                "created": profiles.get(profile_key, {}).get("created", now_iso),
                "lastUsed": now_iso,
                "icon": icon_uri,
                "lastVersionId": fabric_id,
                "gameDir": str(inst_dir),
                "javaArgs": f"-Xmx{ram_gb}G -Xms{min(ram_gb, 2)}G -Dpixclient.launcher.version={APP_VERSION}{jvm_extra}",
            }
            if "selectedProfile" in data:
                data["selectedProfile"] = profile_key
            pf.write_text(json.dumps(data, indent=2), encoding="utf-8")

    def start_minecraft_launcher(self) -> bool:
        custom = self.custom_launcher_var.get().strip()
        if custom and Path(custom).exists():
            try:
                subprocess.Popen([custom], close_fds=True)
                return True
            except Exception:
                pass

        if sys.platform == "win32":
            candidates = [
                Path(r"C:\XboxGames\Minecraft Launcher\Content\Minecraft.exe"),
                Path(r"C:\Program Files (x86)\Minecraft Launcher\MinecraftLauncher.exe"),
                Path(r"C:\Program Files\Minecraft Launcher\MinecraftLauncher.exe"),
            ]
            for c in candidates:
                if c.exists():
                    try:
                        subprocess.Popen([str(c)], close_fds=True)
                        return True
                    except Exception:
                        pass
            try:
                subprocess.Popen(
                    ["explorer.exe", r"shell:AppsFolder\Microsoft.4297127D64EC6_8wekyb3d8bbwe!Minecraft"],
                    close_fds=True
                )
                return True
            except Exception:
                return False
        return False

    # ------------------------------------------------------------------
    # ORDNER & KOMPAKTES 2-SPALTEN EINSTELLUNGSFENSTER (KEIN SCROLLEN NOETIG, SPEICHERN IMMER FIX!)
    # ------------------------------------------------------------------
    def open_current_instance_dir(self):
        d = self.get_instance_dir(self.selected_id)
        d.mkdir(parents=True, exist_ok=True)
        self.open_folder(d)

    def open_folder(self, path: Path):
        path.mkdir(parents=True, exist_ok=True)
        try:
            if sys.platform == "win32":
                os.startfile(str(path))
            elif sys.platform == "darwin":
                subprocess.Popen(["open", str(path)])
            else:
                subprocess.Popen(["xdg-open", str(path)])
        except Exception as e:
            self.set_status(f"Ordner konnte nicht geoeffnet werden: {e}", error=True)

    def open_settings_dialog(self):
        win = tk.Toplevel(self.root)
        win.title(f"Pix Client Launcher {APP_VERSION} — Einstellungen")
        win.geometry("900x545")
        win.minsize(800, 480)
        win.configure(bg=PANEL)
        win.transient(self.root)
        win.grab_set()

        prev_theme = self.theme_var.get()

        # Geheime Owner/Team Tastenkombination: 1 + 2 + 3 gleichzeitig druecken!
        pressed_secret_keys = set()
        secret_triggered = [False]

        def _norm_123(ev):
            ks = (ev.keysym or "").lower()
            ch = (ev.char or "")
            if ks in ("1", "kp_1", "exclam") or ch == "1":
                return "1"
            if ks in ("2", "kp_2", "quotedbl", "at") or ch == "2":
                return "2"
            if ks in ("3", "kp_3", "section", "numbersign") or ch == "3":
                return "3"
            return ""

        def _on_settings_key_down(ev):
            if isinstance(ev.widget, tk.Entry):
                return
            k = _norm_123(ev)
            if k:
                pressed_secret_keys.add(k)
                if {"1", "2", "3"}.issubset(pressed_secret_keys) and not secret_triggered[0]:
                    secret_triggered[0] = True
                    pressed_secret_keys.clear()
                    win.after(10, lambda: self.open_owner_login_dialog(parent_win=win))

        def _on_settings_key_up(ev):
            k = _norm_123(ev)
            if k:
                pressed_secret_keys.discard(k)

        win.bind("<KeyPress>", _on_settings_key_down)
        win.bind("<KeyRelease>", _on_settings_key_up)

        def reset_first_run():
            self.first_run_completed = False
            self.save_config()
            win.destroy()
            self.setup_overlay = FirstRunSetupOverlay(self, self._on_first_run_confirmed)
            self.setup_overlay.start()

        def save_and_close():
            theme_changed = (self.theme_var.get() != prev_theme)
            self.save_config()
            win.destroy()
            if theme_changed:
                self.rebuild_ui()
                t_name = THEMES.get(self.theme_var.get(), {}).get("name", self.theme_var.get())
                self.set_status(f"Einstellungen gespeichert — Design gewechselt zu: {t_name}", ok=True)
            else:
                self.refresh_ui()
                self.set_status("Einstellungen gespeichert.", ok=True)

        footer_sep = tk.Frame(win, bg=BORDER, height=2)
        footer_sep.pack(fill="x", side="bottom")
        footer = tk.Frame(win, bg=SUB_CARD, height=56)
        footer.pack(fill="x", side="bottom")
        footer.pack_propagate(False)

        self.make_btn(footer, "Mod-Tresor", lambda: self.open_folder(self.vault_dir), bg=CARD, fg=CYAN).pack(side="left", padx=(14, 6), pady=11)
        self.make_btn(footer, "Ersteinrichtung neu", reset_first_run, bg=CARD, fg=MAGENTA).pack(side="left", padx=4, pady=11)
        self.make_btn(footer, "✖ App Beenden", lambda: (win.destroy(), self.force_quit_app()), bg=CARD, fg=RED).pack(side="left", padx=4, pady=11)
        self.make_btn(footer, "✔  SPEICHERN", save_and_close, bg=GREEN, fg="#06190f").pack(side="right", padx=(6, 14), pady=11)
        self.make_btn(footer, "Abbrechen", win.destroy, bg=CARD, fg=MUTED).pack(side="right", padx=4, pady=11)

        grid = tk.Frame(win, bg=PANEL)
        grid.pack(fill="both", expand=True, padx=14, pady=10)
        grid.grid_columnconfigure(0, weight=1, uniform="setcol")
        grid.grid_columnconfigure(1, weight=1, uniform="setcol")
        grid.grid_rowconfigure(0, weight=1)

        left_col = tk.Frame(grid, bg=PANEL)
        left_col.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        right_col = tk.Frame(grid, bg=PANEL)
        right_col.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        theme_box = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        theme_box.pack(fill="x", pady=(0, 8))
        tk.Label(theme_box, text="Design & Farbschema (Dark Modus / Hell / Neon):", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(7, 3))
        t_grid = tk.Frame(theme_box, bg=CARD)
        t_grid.pack(fill="x", padx=8, pady=(0, 7))
        for idx, (tkey, tdata) in enumerate(THEMES.items()):
            tk.Radiobutton(
                t_grid, text=tdata["name"], variable=self.theme_var, value=tkey,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=ACCENT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).grid(row=idx // 2, column=idx % 2, sticky="w", padx=6, pady=2)

        intro_box = tk.Frame(left_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        intro_box.pack(fill="x", pady=(0, 8))
        tk.Label(intro_box, text="Start- & Schliess-Animation:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(7, 3))
        for val, label, col in (
            ("default", "Standard: 1. Mal 30s Intro, ab 2. Mal 6s Intro", CYAN),
            ("always_30s", "Immer 30-Sekunden Epic-Intro beim Oeffnen", MAGENTA),
            ("none", "Gar kein Intro beim Oeffnen", MUTED),
        ):
            tk.Radiobutton(
                intro_box, text=label, variable=self.intro_mode_var, value=val,
                bg=CARD, fg=col, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=col,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", padx=12, pady=1)

        tk.Frame(intro_box, bg=BORDER_DIM, height=1).pack(fill="x", padx=12, pady=4)
        tk.Checkbutton(
            intro_box, text="3-Sekunden Cyber Schliess-Animation beim Beenden",
            variable=self.close_anim_var, bg=CARD, fg=GOLD, selectcolor=INPUT_BG,
            activebackground=CARD, activeforeground=GOLD, font=("Segoe UI", 8, "bold"), cursor="hand2"
        ).pack(anchor="w", padx=12, pady=(0, 7))

        # SUPPORT-FELD
        sup_box = tk.Frame(left_col, bg=CARD, highlightbackground=CYAN, highlightthickness=1)
        sup_box.pack(fill="both", expand=True)
        tk.Label(sup_box, text="🎫 SUPPORT & TICKET-SYSTEM", bg=SUB_CARD, fg=CYAN, font=("Segoe UI", 9, "bold"), anchor="w", padx=10, pady=4).pack(fill="x")
        sup_in = tk.Frame(sup_box, bg=CARD)
        sup_in.pack(fill="both", expand=True, padx=12, pady=7)

        is_on = self.support.is_network_ready()
        tk.Label(
            sup_in,
            text="● Netzwerk verbunden — Support-Tickets sofort bereit!" if is_on else "○ Netzwerk erforderlich — wird beim Oeffnen automatisch verbunden.",
            bg=CARD, fg=GREEN if is_on else GOLD, font=("Segoe UI", 8, "bold"), anchor="w"
        ).pack(fill="x", pady=(0, 6))

        def open_support_from_settings():
            win.destroy()
            self.open_support_dialog()

        tk.Button(
            sup_in, text="🎫  SUPPORT-TICKET ERSTELLEN / MEINE TICKETS",
            command=open_support_from_settings,
            bg=CYAN, fg="#041924", activebackground="#67e8f9", activeforeground="#041924",
            font=("Segoe UI", 9, "bold"), relief="flat", cursor="hand2", pady=8
        ).pack(fill="x")

        perf_box = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        perf_box.pack(fill="x", pady=(0, 8))
        tk.Label(perf_box, text="Performance, RAM & Komfort:", bg=CARD, fg=TEXT, font=("Segoe UI", 9, "bold")).pack(anchor="w", padx=12, pady=(7, 3))

        ram_row = tk.Frame(perf_box, bg=CARD)
        ram_row.pack(fill="x", padx=10, pady=(0, 5))
        tk.Label(ram_row, text="RAM:", bg=CARD, fg=MUTED, font=("Segoe UI", 8, "bold")).pack(side="left", padx=(2, 6))
        for gb in (2, 4, 6, 8, 12, 16):
            tk.Radiobutton(
                ram_row, text=f"{gb}G", variable=self.ram_var, value=gb,
                bg=CARD, fg=CYAN, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=CYAN,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(side="left", padx=2)

        for var, txt in (
            (self.fps_boost_var, "FPS-Boost JVM-Flags aktivieren"),
            (self.run_in_bg_var, "Im Hintergrund im System-Tray laufen (X minimiert statt zu beenden)"),
            (self.auto_minimize_var, "Launcher nach Minecraft-Start minimieren"),
            (self.auto_rotate_3d_var, "3D-Skin auf der Buehne automatisch drehen"),
        ):
            tk.Checkbutton(
                perf_box, text=txt, variable=var,
                bg=CARD, fg=TEXT, selectcolor=INPUT_BG, activebackground=CARD, activeforeground=TEXT,
                font=("Segoe UI", 8, "bold"), cursor="hand2"
            ).pack(anchor="w", padx=12, pady=2)
        tk.Frame(perf_box, bg=CARD, height=5).pack()

        path_box = tk.Frame(right_col, bg=CARD, highlightbackground=BORDER_DIM, highlightthickness=1)
        path_box.pack(fill="both", expand=True)
        tk.Label(path_box, text=".minecraft Ordner:", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(8, 2))
        r1 = tk.Frame(path_box, bg=CARD)
        r1.pack(fill="x", padx=12, pady=(0, 8))
        tk.Entry(r1, textvariable=self.mc_dir_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=4)
        self.make_btn(r1, "Waehlen...", lambda: self.pick_dir(self.mc_dir_var), bg=SUB_CARD, fg=TEXT).pack(side="left", padx=(6, 0))

        tk.Label(path_box, text="Eigener Launcher .exe (optional, leer = Offizieller Launcher):", bg=CARD, fg=TEXT, font=("Segoe UI", 8, "bold")).pack(anchor="w", padx=12, pady=(2, 2))
        r2 = tk.Frame(path_box, bg=CARD)
        r2.pack(fill="x", padx=12, pady=(0, 8))
        tk.Entry(r2, textvariable=self.custom_launcher_var, bg=INPUT_BG, fg=TEXT, insertbackground=CYAN, relief="flat").pack(side="left", fill="x", expand=True, ipady=4)
        self.make_btn(r2, "Waehlen...", lambda: self.pick_exe(self.custom_launcher_var), bg=SUB_CARD, fg=TEXT).pack(side="left", padx=(6, 0))

        win.focus_set()

    def pick_dir(self, var: tk.StringVar):
        d = filedialog.askdirectory(initialdir=var.get() or str(Path.home()))
        if d:
            var.set(d)

    def pick_exe(self, var: tk.StringVar):
        f = filedialog.askopenfilename(filetypes=[("Windows Programm", "*.exe"), ("Alle Dateien", "*.*")])
        if f:
            var.set(f)

def main():
    init_windows_hidpi_and_appid()
    root = tk.Tk()
    PixClientLauncherApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
