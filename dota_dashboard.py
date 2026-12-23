import json
import queue
import threading
import time
import urllib.request
from http.server import BaseHTTPRequestHandler, HTTPServer
from tkinter import Tk, Toplevel, Frame, Label, Button, StringVar, Text, END
from tkinter import ttk

ACCOUNT_ID = 168688922  # Steam64 76561198128954650 converted to Steam32
STEAM64 = "76561198128954650"
GSI_PORT = 3001
GSI_TOKEN = "hafiz-dota-dashboard-local"
API = "https://api.opendota.com/api"

COLORS = {
    "bg": "#101319", "panel": "#191f29", "panel2": "#222a36",
    "text": "#edf1f7", "muted": "#929eae", "accent": "#d94b4b",
    "green": "#55c99a", "red": "#ed6a6a", "line": "#303a49"
}

events = queue.Queue()
live_state = {}
hero_names = {}

def get_json(url, timeout=15):
    req = urllib.request.Request(url, headers={"User-Agent": "Dota2PersonalDashboard/1.0"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.loads(r.read().decode("utf-8"))

def fmt_duration(seconds):
    try:
        return f"{int(seconds)//60}:{int(seconds)%60:02d}"
    except Exception:
        return "—"

def rank_name(tier):
    if not tier:
        return "Not available"
    medals = ["Unranked", "Herald", "Guardian", "Crusader", "Archon",
              "Legend", "Ancient", "Divine", "Immortal"]
    medal = int(tier) // 10
    stars = int(tier) % 10
    if medal >= 8:
        return "Immortal"
    if 1 <= medal <= 7:
        return f"{medals[medal]} {stars}"
    return "Not available"

class GSIHandler(BaseHTTPRequestHandler):
    def do_POST(self):
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length)
        try:
            payload = json.loads(raw.decode("utf-8"))
            auth = payload.get("auth", {}).get("token")
            if auth == GSI_TOKEN:
                events.put(("gsi", payload))
            self.send_response(200)
            self.end_headers()
            self.wfile.write(b"ok")
        except Exception:
            self.send_response(400)
            self.end_headers()

    def log_message(self, *_):
        pass

def start_gsi():
    try:
        server = HTTPServer(("127.0.0.1", GSI_PORT), GSIHandler)
        threading.Thread(target=server.serve_forever, daemon=True).start()
        events.put(("status", f"GSI listener aktif di 127.0.0.1:{GSI_PORT}"))
    except OSError as e:
        events.put(("status", f"Port {GSI_PORT} gagal dibuka: {e}"))

class Dashboard:
    def __init__(self):
        self.root = Tk()
        self.root.title("DOTA 2 // PLAYER INTEL")
        self.root.geometry("390x690+1450+120")
        self.root.minsize(350, 560)
        self.root.configure(bg=COLORS["bg"])
        self.root.attributes("-topmost", True)
        self.root.overrideredirect(False)
        self.root.attributes("-alpha", 0.97)
        self.profile = {}
        self.matches = []
        self.heroes = []
        self.wl = {}
        self.status = StringVar(value="Connecting to OpenDota…")
        self.live = StringVar(value="No live game data")
        self.tab = StringVar(value="OVERVIEW")
        self._build()
        threading.Thread(target=self._load_data, daemon=True).start()
        start_gsi()
        self.root.after(250, self._poll_events)
        self.root.mainloop()

    def _label(self, parent, text, size=10, color=None, bold=False):
        return Label(parent, text=text, bg=parent.cget("bg"),
                     fg=color or COLORS["text"],
                     font=("Segoe UI", size, "bold" if bold else "normal"),
                     anchor="w", justify="left")

    def _build(self):
        top = Frame(self.root, bg=COLORS["bg"], padx=16, pady=14)
        top.pack(fill="x")
        self._label(top, "DOTA 2  /  PLAYER INTEL", 13, COLORS["text"], True).pack(anchor="w")
        self._label(top, "PERSONAL DASHBOARD  •  STEAM PROFILE", 8, COLORS["muted"]).pack(anchor="w", pady=(3,0))
        nav = Frame(self.root, bg=COLORS["bg"], padx=12)
        nav.pack(fill="x")
        for name in ("OVERVIEW", "MATCHES", "HEROES", "LIVE"):
            Button(nav, text=name, command=lambda n=name: self.show_tab(n),
                   bg=COLORS["panel2"] if name == self.tab.get() else COLORS["panel"],
                   fg=COLORS["text"], activebackground=COLORS["accent"],
                   activeforeground="white", relief="flat", bd=0,
                   font=("Segoe UI", 8, "bold"), padx=8, pady=8).pack(side="left", expand=True, fill="x", padx=2)
        self.content = Frame(self.root, bg=COLORS["bg"], padx=16, pady=12)
        self.content.pack(fill="both", expand=True)
        footer = Frame(self.root, bg=COLORS["panel"], padx=12, pady=9)
        footer.pack(fill="x", side="bottom")
        self._label(footer, "●  LOCAL GSI  •  OPEN DOTA PUBLIC API", 8, COLORS["muted"]).pack(anchor="w")
        self._label(footer, "Refresh: 5 min  |  Drag window from title bar", 8, COLORS["muted"]).pack(anchor="w", pady=(3,0))
        self.show_tab("OVERVIEW")

    def card(self, parent, title, value, sub=""):
        box = Frame(parent, bg=COLORS["panel"], padx=12, pady=10)
        self._label(box, title, 8, COLORS["muted"], True).pack(anchor="w")
        self._label(box, value, 18, COLORS["text"], True).pack(anchor="w", pady=(5,0))
        if sub:
            self._label(box, sub, 8, COLORS["muted"]).pack(anchor="w", pady=(2,0))
        return box

    def show_tab(self, name):
        self.tab.set(name)
        for w in self.content.winfo_children():
            w.destroy()
        if name == "OVERVIEW":
            p = self.profile.get("profile") or {}
            self._label(self.content, p.get("personaname", "HAFIZ / DOTA PLAYER"), 15, COLORS["text"], True).pack(anchor="w")
            self._label(self.content, f"Steam account • {ACCOUNT_ID}", 8, COLORS["muted"]).pack(anchor="w", pady=(2,12))
            grid = Frame(self.content, bg=COLORS["bg"])
            grid.pack(fill="x")
            total = self.wl.get("win", 0) + self.wl.get("lose", 0)
            wr = (self.wl.get("win",0) / total * 100) if total else 0
            vals = [
                ("RANK", rank_name(self.profile.get("rank_tier")), "OpenDota medal"),
                ("EST. MMR", str(self.profile.get("computed_mmr") or "—"), "OpenDota estimate, if available"),
                ("WIN RATE", f"{wr:.1f}%" if total else "—", f'{self.wl.get("win",0)}W / {self.wl.get("lose",0)}L'),
                ("MATCHES", str(total) if total else "—", "Recorded public matches"),
            ]
            for i,(a,b,c) in enumerate(vals):
                card = self.card(grid, a, b, c)
                card.grid(row=i//2, column=i%2, sticky="nsew", padx=4, pady=4)
                grid.grid_columnconfigure(i%2, weight=1)
            self._label(self.content, "RECENT PERFORMANCE", 9, COLORS["muted"], True).pack(anchor="w", pady=(16,6))
            self._label(self.content, self._recent_summary(), 10, COLORS["text"]).pack(anchor="w")
            self._label(self.content, self.status.get(), 8, COLORS["muted"]).pack(anchor="w", pady=(16,0))
        elif name == "MATCHES":
            self._label(self.content, "RECENT MATCHES", 12, COLORS["text"], True).pack(anchor="w", pady=(0,8))
            t = Text(self.content, bg=COLORS["panel"], fg=COLORS["text"], insertbackground="white",
                     relief="flat", font=("Consolas", 9), wrap="word", height=30)
            t.pack(fill="both", expand=True)
            for m in self.matches[:20]:
                hero = hero_names.get(m.get("hero_id"), f"Hero {m.get('hero_id','?')}")
                win = bool(m.get("radiant_win")) == (int(m.get("player_slot",0)) < 5)
                result = "WIN " if win else "LOSS"
                t.insert(END, f"{result}  {hero}\n")
                t.insert(END, f"      {m.get('kills',0)}/{m.get('deaths',0)}/{m.get('assists',0)}  •  {fmt_duration(m.get('duration'))}\n\n")
            t.configure(state="disabled")
        elif name == "HEROES":
            self._label(self.content, "MOST PLAYED HEROES", 12, COLORS["text"], True).pack(anchor="w", pady=(0,8))
            for h in self.heroes[:12]:
                name = hero_names.get(h.get("hero_id"), f"Hero {h.get('hero_id')}")
                games = h.get("games",0); wins = h.get("win",0)
                rate = wins/games*100 if games else 0
                self._label(self.content, f"{name}     {games} games     {rate:.0f}% win", 10).pack(anchor="w", pady=5)
        else:
            self._label(self.content, "LIVE MATCH", 12, COLORS["text"], True).pack(anchor="w", pady=(0,8))
            self._label(self.content, self.live.get(), 10, COLORS["green"]).pack(anchor="w")
            self._label(self.content, "Live details appear when Dota 2 sends GSI data to this dashboard.", 9, COLORS["muted"]).pack(anchor="w", pady=(12,0))
            self._label(self.content, f"Listener: 127.0.0.1:{GSI_PORT}", 9, COLORS["muted"]).pack(anchor="w", pady=(8,0))

    def _recent_summary(self):
        if not self.matches:
            return "No match data returned yet. Check that match data is public on Steam."
        recent = self.matches[:10]
        wins = sum(1 for m in recent if bool(m.get("radiant_win")) == (int(m.get("player_slot",0)) < 5))
        return f"Last {len(recent)} matches: {wins} wins / {len(recent)-wins} losses"

    def _load_data(self):
        try:
            p = get_json(f"{API}/players/{ACCOUNT_ID}")
            wl = get_json(f"{API}/players/{ACCOUNT_ID}/wl")
            matches = get_json(f"{API}/players/{ACCOUNT_ID}/recentMatches")
            heroes = get_json(f"{API}/players/{ACCOUNT_ID}/heroes?limit=20")
            names = get_json(f"{API}/heroes")
            self.profile, self.wl, self.matches, self.heroes = p, wl, matches, heroes
            self.profile_loaded = True
            self.hero_names = {h["id"]: h["localized_name"] for h in names}
            hero_names.update(self.hero_names)
            events.put(("refresh", "OpenDota data loaded"))
        except Exception as e:
            events.put(("status", f"API unavailable: {e}"))

    def _poll_events(self):
        changed = False
        while True:
            try:
                typ, data = events.get_nowait()
            except queue.Empty:
                break
            if typ == "gsi":
                live_state.clear()
                live_state.update(data)
                mapdata = data.get("map", {})
                player = data.get("player", {})
                hero = data.get("hero", {})
                state = mapdata.get("game_state", "Game data received")
                hname = hero.get("name", "Hero not selected")
                live_txt = f"{state.replace('_',' ').upper()}  •  {hname}\nMatch: {mapdata.get('matchid','—')}  •  Game time: {fmt_duration(mapdata.get('game_time',0))}\nLevel {hero.get('level','—')}  •  K/D/A {player.get('kills','—')}/{player.get('deaths','—')}/{player.get('assists','—')}"
                self.live.set(live_txt)
                changed = True
            elif typ == "status":
                self.status.set(data)
            elif typ == "refresh":
                self.status.set(data)
                changed = True
        if changed:
            self.show_tab(self.tab.get())
        self.root.after(250, self._poll_events)

if __name__ == "__main__":
    Dashboard()
