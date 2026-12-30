import io
import tkinter as tk
import urllib.request
from espn_api.basketball import League
from PIL import Image, ImageTk


PLAYER_AMOUNT = 10
YEAR = 2027


def get_player_headshot(player_id, size=(75, 55)):
    url = (
        f"https://a.espncdn.com/combiner/i?img=/i/headshots/nba/players/full/"
        f"{player_id}.png&w=350&h=254"
    )

    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        raw_data = urllib.request.urlopen(req, timeout=8).read()

        img = Image.open(io.BytesIO(raw_data))
        img = img.resize(size, Image.Resampling.LANCZOS)

        return ImageTk.PhotoImage(img)
    except Exception:
        return None


class Player:
    def __init__(
        self,
        name,
        position,
        team,
        player_id=0,
        points=0.0,
        rebounds=0.0,
        assists=0.0,
        steals=0.0,
        blocks=0.0,
        turnovers=0.0,
        threes=0.0,
        minutes=0.0,
        fg_pct=0.0,
        ft_pct=0.0,
        games=3,
        injury_status="ACTIVE",
    ):
        self.player_id = player_id
        self.name = name
        self.position = position
        self.team = team
        self.injury_status = injury_status
        self.games = games
        self.points = points
        self.rebounds = rebounds
        self.assists = assists
        self.steals = steals
        self.blocks = blocks
        self.turnovers = turnovers
        self.threes = threes
        self.minutes = minutes
        self.fg_pct = fg_pct
        self.ft_pct = ft_pct

    def calculate_score(self):
        if self.injury_status in ["OUT", "SUSPENDED"]:
            return 0.0
        score = self.points + (1.2 * self.rebounds) + (1.5 * self.assists)
        return round(score, 1)


def fetch_sorted_players(league_id, swid="", espn_s2=""):
    if swid and espn_s2:
        league = League(league_id=league_id, year=YEAR, espn_s2=espn_s2, swid=swid)
    else:
        league = League(league_id=league_id, year=YEAR)

    free_agents = league.free_agents(size=PLAYER_AMOUNT)

    live_players = []
    for raw in free_agents:
        stats = raw.stats.get(f"{YEAR}_projected", {}).get("avg", {})
        is_out = getattr(raw, "injured", False) or getattr(
            raw, "injuryStatus", ""
        ) in ["OUT", "SUSPENDED"]
        status = "OUT" if is_out else "ACTIVE"

        live_players.append(
            Player(
                name=raw.name,
                position=raw.position,
                team=raw.proTeam,
                player_id=raw.playerId,
                points=round(stats.get("PTS", 0.0), 1),
                rebounds=round(stats.get("REB", 0.0), 1),
                assists=round(stats.get("AST", 0.0), 1),
                steals=round(stats.get("STL", 0.0), 1),
                blocks=round(stats.get("BLK", 0.0), 1),
                turnovers=round(stats.get("TO", 0.0), 1),
                threes=round(stats.get("3PM", 0.0), 1),
                minutes=round(stats.get("MIN", 0.0), 1),
                injury_status=status,
            )
        )

    live_players.sort(key=lambda p: p.calculate_score(), reverse=True)
    return live_players


root = tk.Tk()
root.title("ESPN Waiver Analyzer")
root.geometry("760x640")

sorted_players = []
start_index = 0

intro_frame = tk.Frame(root, bg="#0F172A", bd=2, relief="solid", padx=28, pady=24)
intro_frame.pack(expand=True)

tk.Label(
    intro_frame,
    text="ESPN WAIVER ANALYZER",
    font=("Segoe UI", 18, "bold"),
    fg="#FFFFFF",
    bg="#0F172A",
).pack(pady=(0, 6))

tk.Label(
    intro_frame,
    text="Enter your League ID (add cookies only for private leagues).",
    font=("Segoe UI", 10),
    fg="#94A3B8",
    bg="#0F172A",
).pack(pady=(0, 14))

tk.Label(
    intro_frame,
    text="League ID",
    font=("Segoe UI", 9, "bold"),
    fg="#CBD5E1",
    bg="#0F172A",
).pack(anchor="w")
league_entry = tk.Entry(intro_frame, font=("Segoe UI", 11), width=32)
league_entry.pack(pady=(2, 8))

tk.Label(
    intro_frame,
    text="SWID (optional - private leagues only)",
    font=("Segoe UI", 9, "bold"),
    fg="#CBD5E1",
    bg="#0F172A",
).pack(anchor="w")
swid_entry = tk.Entry(intro_frame, font=("Segoe UI", 11), width=32)
swid_entry.pack(pady=(2, 8))

tk.Label(
    intro_frame,
    text="ESPN_S2 (optional - private leagues only)",
    font=("Segoe UI", 9, "bold"),
    fg="#CBD5E1",
    bg="#0F172A",
).pack(anchor="w")
espn_s2_entry = tk.Entry(intro_frame, font=("Segoe UI", 11), width=32, show="*")
espn_s2_entry.pack(pady=(2, 10))

status_lbl = tk.Label(
    intro_frame, text="", font=("Segoe UI", 9), fg="#EF4444", bg="#0F172A"
)
status_lbl.pack(pady=(0, 10))

app_frame = tk.Frame(root)

header = tk.Label(
    app_frame, text="LIVE ESPN WAIVER TARGETS", font=("Segoe UI", 16, "bold")
)
header.pack(pady=(12, 6))

hero_holder = tk.Frame(app_frame)
hero_holder.pack(pady=6)

runners_label = tk.Label(
    app_frame,
    text="NEXT 2 RUNNERS-UP",
    font=("Segoe UI", 10, "bold"),
    fg="#64748B",
)
runners_label.pack(pady=(8, 2))

runners_holder = tk.Frame(app_frame)
runners_holder.pack(pady=4)


def build_card(parent, player, rank_num, is_hero=False):
    w, h = (420, 220) if is_hero else (330, 120)
    bg = "#1E293B" if is_hero else "#334155"
    card = tk.Frame(parent, bg=bg, width=w, height=h, bd=2, relief="solid")
    card.pack(side="left" if not is_hero else "top", padx=8, pady=4)
    card.pack_propagate(False)

    top_row = tk.Frame(card, bg=bg)
    top_row.pack(fill="x", padx=12, pady=(10, 4))

    photo_size = (75, 55) if is_hero else (52, 38)
    photo = get_player_headshot(player.player_id, size=photo_size)
    if photo:
        img_label = tk.Label(top_row, image=photo, bg="#0F172A", bd=1, relief="ridge")
        img_label.image = photo
        img_label.pack(side="left")

    title_box = tk.Frame(top_row, bg=bg)
    title_box.pack(side="left", padx=10, fill="both", expand=True)

    badge = "TOP PICK" if is_hero else f"#{rank_num}"
    tk.Label(
        title_box,
        text=f"{badge}  •  {player.name}",
        font=("Segoe UI", 12 if is_hero else 10, "bold"),
        fg="#FFFFFF",
        bg=bg,
        anchor="w",
    ).pack(fill="x")

    tk.Label(
        title_box,
        text=f"{player.position}  •  {player.team}",
        font=("Segoe UI", 9),
        fg="#38BDF8",
        bg=bg,
        anchor="w",
    ).pack(fill="x")

    details = tk.Frame(card, bg=bg)
    details.pack(fill="both", expand=True, padx=12, pady=(0, 8))

    stats_text = (
        f"PTS: {player.points}  REB: {player.rebounds}  AST: {player.assists}  "
        f"STL: {player.steals}  BLK: {player.blocks}  MIN: {player.minutes}"
    )
    tk.Label(
        details,
        text=stats_text,
        font=("Segoe UI", 8 if not is_hero else 9),
        fg="#CBD5E1",
        bg=bg,
        anchor="w",
    ).pack(fill="x")

    status_color = (
        "#EF4444" if player.injury_status in ["OUT", "SUSPENDED"] else "#10B981"
    )
    tk.Label(
        details,
        text=f"Proj Score: {player.calculate_score()} pts   |   Status: {player.injury_status}",
        font=("Segoe UI", 9, "bold"),
        fg=status_color,
        bg=bg,
        anchor="w",
    ).pack(fill="x", pady=(2, 0))


def render_board():
    for holder in (hero_holder, runners_holder):
        for widget in holder.winfo_children():
            widget.destroy()

    if not sorted_players:
        return

    n = len(sorted_players)
    hero_player = sorted_players[start_index % n]
    build_card(hero_holder, hero_player, (start_index % n) + 1, is_hero=True)

    runners_count = min(2, max(0, n - 1))
    for offset in range(1, runners_count + 1):
        idx = (start_index + offset) % n
        build_card(runners_holder, sorted_players[idx], idx + 1, is_hero=False)


def go_top():
    global start_index
    start_index = 0
    render_board()


def go_next():
    global start_index
    if sorted_players:
        start_index = (start_index + 1) % len(sorted_players)
        render_board()


def go_prev():
    global start_index
    if sorted_players:
        start_index = (start_index - 1) % len(sorted_players)
        render_board()


def load_league():
    global sorted_players, start_index
    raw_id = league_entry.get().strip()
    swid = swid_entry.get().strip()
    espn_s2 = espn_s2_entry.get().strip()

    if not raw_id.isdigit():
        status_lbl.config(text="League ID must be numbers.")
        return

    status_lbl.config(text="Loading league...")
    root.update_idletasks()

    try:
        sorted_players = fetch_sorted_players(int(raw_id), swid, espn_s2)
    except Exception as exc:
        status_lbl.config(text=f"Failed to load: {exc}")
        return

    start_index = 0
    intro_frame.pack_forget()
    app_frame.pack(fill="both", expand=True)
    render_board()


tk.Button(
    intro_frame,
    text="Load League",
    font=("Segoe UI", 11, "bold"),
    command=load_league,
).pack(pady=(4, 0))

nav = tk.Frame(app_frame)
nav.pack(pady=10)

tk.Button(nav, text="Top player", command=go_top).pack(side="left", padx=6)
tk.Button(nav, text="Previous player", command=go_prev).pack(side="left", padx=6)
tk.Button(nav, text="Next player", command=go_next).pack(side="left", padx=6)

root.mainloop()