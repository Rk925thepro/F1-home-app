import base64
import html
import json
from datetime import datetime, timezone
from urllib.parse import urlencode
from urllib.request import urlopen

import streamlit as st
import streamlit.components.v1 as components


st.set_page_config(
    page_title="APEX F1 Home",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# -------------------------
# SESSION STATE
# -------------------------

WIDGETS = [
    "Next race",
    "Upcoming races",
    "Race weekend",
    "Season progress",
    "Local clock",
    "Today's date",
    "Focus timer",
    "Stopwatch",
]

if "page" not in st.session_state:
    st.session_state.page = "home"

if "wallpaper" not in st.session_state:
    st.session_state.wallpaper = None

if "active_widgets" not in st.session_state:
    st.session_state.active_widgets = ["Next race", "Upcoming races"]


def go_to(page):
    st.session_state.page = page
    st.rerun()


# -------------------------
# OPENF1 DATA
# -------------------------

def openf1(endpoint, **params):
    url = f"https://api.openf1.org/v1/{endpoint}?{urlencode(params)}"
    with urlopen(url, timeout=10) as response:
        return json.load(response)


@st.cache_data(ttl=900, show_spinner=False)
def race_data(year):
    races = []
    errors = []

    # Check next year too, so the app can handle the off-season.
    for season in (year, year + 1):
        try:
            rows = openf1("sessions", year=season, session_name="Race")
            for row in rows:
                if row.get("date_start"):
                    races.append({
                        "name": row.get("country_name") or "Grand Prix",
                        "circuit": row.get("circuit_short_name") or "",
                        "start": row["date_start"],
                        "meeting_key": row.get("meeting_key"),
                        "year": season,
                    })
        except Exception:
            errors.append(season)

    races.sort(key=lambda r: datetime.fromisoformat(
        r["start"].replace("Z", "+00:00")
    ))
    return races, errors


@st.cache_data(ttl=900, show_spinner=False)
def weekend_sessions(meeting_key):
    rows = openf1("sessions", meeting_key=meeting_key)
    return sorted(rows, key=lambda r: r.get("date_start") or "")


def race_datetime(race):
    return datetime.fromisoformat(race["start"].replace("Z", "+00:00"))


def get_race_info():
    now = datetime.now(timezone.utc)
    races, errors = race_data(now.year)
    upcoming = [r for r in races if race_datetime(r) > now]
    return races, upcoming, errors


# -------------------------
# WALLPAPER + GLOBAL CSS
# -------------------------

wallpaper = st.session_state.wallpaper
if wallpaper:
    background = (
        f'url("data:{wallpaper["mime"]};base64,'
        f'{wallpaper["data"]}") center / cover no-repeat fixed'
    )
else:
    background = "linear-gradient(160deg, #080d19, #162b4c, #080b12)"

st.markdown(
    f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background: {background};
        min-height: 100vh;
    }}
    [data-testid="stHeader"] {{ background: transparent; }}
    [data-testid="stSidebar"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    footer {{ display: none; }}
    .block-container {{
        padding: 2rem 1rem 2rem !important;
        max-width: 900px;
    }}
    .st-key-app_settings, .st-key-app_widgets {{
        width: 80px;
        gap: 0.2rem;
    }}
    .st-key-app_settings button, .st-key-app_widgets button {{
        width: 72px !important;
        height: 72px !important;
        min-height: 72px !important;
        border-radius: 8% !important;
        border: 1px solid rgba(255,255,255,.25) !important;
        color: white !important;
        padding: 0 !important;
        box-shadow: 0 3px 10px rgba(0,0,0,.25);
    }}
    .st-key-app_settings button {{ background: #41444c !important; }}
    .st-key-app_widgets button {{ background: #2857a5 !important; }}
    .st-key-app_settings button p, .st-key-app_widgets button p {{
        font-size: 36px !important;
        line-height: 1 !important;
    }}
    .app-label {{
        color: white;
        font-size: 13px;
        text-align: center;
        text-shadow: 0 1px 4px black;
    }}
    .page-title {{
        color: white;
        font-size: 30px;
        font-weight: 700;
        text-shadow: 0 2px 6px black;
    }}
    </style>
    """,
    unsafe_allow_html=True,
)


# -------------------------
# LIVE HOME CLOCK
# -------------------------

def home_clock():
    components.html(
        """
        <div id="clock"></div>
        <div id="date"></div>
        <style>
        body {
            margin: 0; color: white; text-align: center;
            font-family: Arial, sans-serif;
            text-shadow: 0 2px 8px rgba(0,0,0,.55);
        }
        #clock { font-size: 64px; font-weight: 600;
                 letter-spacing: -3px; line-height: 1.05; }
        #date { font-size: 16px; margin-top: 5px; }
        </style>
        <script>
        function update() {
            const now = new Date();
            document.getElementById("clock").textContent =
                now.toLocaleTimeString("en-US", {
                    hour: "numeric", minute: "2-digit", hour12: true
                }).replace(/\\s?[AP]M/i, "");
            document.getElementById("date").textContent =
                now.toLocaleDateString("en-US", {
                    weekday: "long", month: "long", day: "numeric"
                });
        }
        update(); setInterval(update, 1000);
        </script>
        """,
        height=100,
    )


# -------------------------
# WIDGET RENDERER
# -------------------------

def render_widgets(selected):
    if not selected:
        return

    race_names = {"Next race", "Upcoming races", "Race weekend", "Season progress"}
    races, upcoming, errors = [], [], []
    if race_names.intersection(selected):
        races, upcoming, errors = get_race_info()

    next_race = upcoming[0] if upcoming else None
    sessions = []
    if "Race weekend" in selected and next_race and next_race["meeting_key"]:
        try:
            sessions = weekend_sessions(next_race["meeting_key"])
        except Exception:
            pass

    now = datetime.now(timezone.utc)
    season_races = [r for r in races if r["year"] == now.year]
    if not season_races or all(race_datetime(r) <= now for r in season_races):
        season_races = [r for r in races if r["year"] == now.year + 1]

    payload = {
        "selected": selected,
        "next": next_race,
        "upcoming": upcoming[:5],
        "sessions": [
            {"name": s.get("session_name", "Session"), "start": s["date_start"]}
            for s in sessions if s.get("date_start")
        ],
        "season": season_races,
    }

    # Escape HTML-sensitive characters before embedding JSON in a script.
    data = json.dumps(payload).replace("<", "\\u003c")
    heights = {
        "Next race": 165, "Upcoming races": 245, "Race weekend": 290,
        "Season progress": 115, "Local clock": 95, "Today's date": 95,
        "Focus timer": 150, "Stopwatch": 150,
    }
    height = sum(heights[w] for w in selected) + 12 * len(selected)

    components.html(
        """
        <div id="widgets"></div>
        <style>
        * { box-sizing: border-box; }
        body { margin: 0; color: white; font-family: Arial, sans-serif; }
        #widgets { display: flex; flex-direction: column; gap: 12px; }
        .card {
            background: rgba(15,23,39,.90);
            border: 1px solid rgba(255,255,255,.17);
            border-radius: 18px; padding: 16px;
            overflow: hidden;
        }
        .eyebrow { color: #a7bce0; font-size: 11px; font-weight: bold;
                   letter-spacing: 1.5px; text-transform: uppercase; }
        .name { font-size: 21px; font-weight: 700; margin: 6px 0; }
        .big { font-size: clamp(22px, 6vw, 38px); font-weight: 700;
               font-variant-numeric: tabular-nums; letter-spacing: -1px; }
        .muted { color: #c3cde0; font-size: 13px; line-height: 1.5; }
        .line { display: flex; justify-content: space-between; gap: 12px;
                padding: 7px 0; border-bottom: 1px solid #ffffff1c;
                font-size: 14px; }
        .line span:last-child { color: #c3cde0; text-align: right; }
        .track { background: #ffffff22; height: 9px; border-radius: 9px;
                 margin: 12px 0; overflow: hidden; }
        .fill { background: #69a1ff; height: 100%; }
        button {
            border: 1px solid #ffffff40; background: #263c60; color: white;
            border-radius: 8px; padding: 7px 13px; cursor: pointer;
            margin: 5px 5px 0 0;
        }
        </style>
        <script>
        const data = __DATA__;
        const root = document.getElementById("widgets");
        const live = [];
        const fmt = d => new Date(d).toLocaleString(undefined, {
            weekday: "short", month: "short", day: "numeric",
            hour: "numeric", minute: "2-digit"
        });
        const pad = n => String(n).padStart(2, "0");
        function add(parent, tag, cls, value) {
            const e = document.createElement(tag);
            if (cls) e.className = cls;
            if (value !== undefined) e.textContent = value;
            parent.appendChild(e);
            return e;
        }
        function countdown(ms) {
            let s = Math.max(0, Math.ceil(ms / 1000));
            const d = Math.floor(s / 86400); s %= 86400;
            const h = Math.floor(s / 3600); s %= 3600;
            const m = Math.floor(s / 60); s %= 60;
            return `${d}d ${pad(h)}:${pad(m)}:${pad(s)}`;
        }
        function line(card, a, b) {
            const row = add(card, "div", "line");
            add(row, "span", "", a); add(row, "span", "", b);
        }
        function button(card, label, action) {
            const b = add(card, "button", "", label);
            b.onclick = action;
            return b;
        }
        function timer(card, focus) {
            const display = add(card, "div", "big", focus ? "25:00" : "00:00");
            let remaining = focus ? 1500000 : 0;
            let started = null;
            let running = false;
            const initial = remaining;
            function current() {
                if (!running) return remaining;
                const elapsed = Date.now() - started;
                return focus ? Math.max(0, remaining - elapsed) : remaining + elapsed;
            }
            function paint() {
                const ms = current();
                const sec = Math.floor(ms / 1000);
                display.textContent = `${pad(Math.floor(sec / 60))}:${pad(sec % 60)}`;
                if (focus && running && ms <= 0) {
                    running = false; remaining = 0;
                    toggle.textContent = "Start";
                    display.textContent = "Done!";
                }
            }
            const toggle = button(card, "Start", () => {
                if (running) {
                    remaining = current(); running = false;
                    toggle.textContent = "Resume";
                } else {
                    if (focus && remaining <= 0) remaining = initial;
                    started = Date.now(); running = true;
                    toggle.textContent = "Pause";
                }
                paint();
            });
            button(card, "Reset", () => {
                running = false; remaining = initial;
                toggle.textContent = "Start"; paint();
            });
            live.push(paint);
        }
        for (const name of data.selected) {
            const card = add(root, "div", "card");
            add(card, "div", "eyebrow", name);
            if (name === "Next race") {
                if (!data.next) {
                    add(card, "div", "name", "No upcoming race listed");
                    add(card, "div", "muted", "Check back when the schedule is available.");
                    continue;
                }
                add(card, "div", "name", `${data.next.name} Grand Prix`);
                const clock = add(card, "div", "big");
                add(card, "div", "muted", fmt(data.next.start));
                live.push(() => {
                    const ms = new Date(data.next.start).getTime() - Date.now();
                    clock.textContent = ms > 0 ? countdown(ms) : "Race started";
                });
            } else if (name === "Upcoming races") {
                if (!data.upcoming.length) add(card, "div", "muted", "No races listed.");
                for (const r of data.upcoming)
                    line(card, r.name, new Date(r.start).toLocaleDateString(
                        undefined, {month: "short", day: "numeric"}));
            } else if (name === "Race weekend") {
                if (data.next) add(card, "div", "name", data.next.name);
                if (!data.sessions.length) add(card, "div", "muted", "Session times unavailable.");
                for (const s of data.sessions) line(card, s.name, fmt(s.start));
            } else if (name === "Season progress") {
                const total = data.season.length;
                const done = data.season.filter(r => new Date(r.start) <= new Date()).length;
                const pct = total ? Math.round(done / total * 100) : 0;
                add(card, "div", "name", total ? `${done} / ${total} races started` : "No schedule");
                const track = add(card, "div", "track");
                add(track, "div", "fill").style.width = pct + "%";
                add(card, "div", "muted", total ? `${pct}% of listed races` : "");
            } else if (name === "Local clock" || name === "Today's date") {
                const value = add(card, "div", "name");
                live.push(() => {
                    const now = new Date();
                    value.textContent = name === "Local clock"
                        ? now.toLocaleTimeString()
                        : now.toLocaleDateString(undefined, {
                            weekday: "long", month: "long", day: "numeric"
                        });
                });
            } else if (name === "Focus timer" || name === "Stopwatch") {
                timer(card, name === "Focus timer");
            }
        }
        function tick() { live.forEach(fn => fn()); }
        tick(); setInterval(tick, 1000);
        </script>
        """.replace("__DATA__", data),
        height=height,
        scrolling=True,
    )
    if errors and race_names.intersection(selected):
        st.caption("Some schedule data could not be loaded. Try again later.")


# -------------------------
# HOME SCREEN
# -------------------------

if st.session_state.page == "home":
    home_clock()

    with st.container(key="app_widgets"):
        if st.button("▦", key="open_widgets", help="Open Widgets"):
            go_to("widgets")
        st.markdown('<div class="app-label">Widgets</div>', unsafe_allow_html=True)

    with st.container(key="app_settings"):
        if st.button("⚙️", key="open_settings", help="Open Settings"):
            go_to("settings")
        st.markdown('<div class="app-label">Settings</div>', unsafe_allow_html=True)

    render_widgets(st.session_state.active_widgets)


# -------------------------
# WIDGETS APP
# -------------------------

elif st.session_state.page == "widgets":
    if st.button("← Home", key="widgets_home"):
        go_to("home")

    st.markdown('<div class="page-title">Widgets</div>', unsafe_allow_html=True)
    st.write("Choose the widgets you want on your home screen.")

    with st.form("widget_settings"):
        selected = st.multiselect(
            "Home screen widgets",
            WIDGETS,
            default=st.session_state.active_widgets,
        )
        if st.form_submit_button("Save widgets", type="primary"):
            st.session_state.active_widgets = selected
            go_to("home")

    st.subheader("Widget preview")
    preview = st.selectbox("Choose a widget to preview", WIDGETS)
    render_widgets([preview])


# -------------------------
# SETTINGS APP
# -------------------------

elif st.session_state.page == "settings":
    if st.button("← Home", key="settings_home"):
        go_to("home")

    st.markdown('<div class="page-title">Settings</div>', unsafe_allow_html=True)
    st.subheader("Wallpaper")

    uploaded = st.file_uploader(
        "Choose a wallpaper",
        type=["jpg", "jpeg", "png", "webp"],
    )

    if uploaded is not None:
        st.image(uploaded, caption="Wallpaper preview", use_container_width=True)
        if st.button("Set Wallpaper", type="primary"):
            st.session_state.wallpaper = {
                "mime": uploaded.type,
                "data": base64.b64encode(uploaded.getvalue()).decode("utf-8"),
            }
            go_to("home")

    if st.button("Reset Wallpaper"):
        st.session_state.wallpaper = None
        go_to("home")
