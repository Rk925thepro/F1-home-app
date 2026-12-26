import streamlit as st
import streamlit.components.v1 as components
import base64

st.set_page_config(
    page_title="APEX F1 Home",
    page_icon="🏎️",
    layout="wide",
    initial_sidebar_state="collapsed"
)

# -------------------------
# SESSION STATE
# -------------------------

if "page" not in st.session_state:
    st.session_state.page = "home"

if "wallpaper" not in st.session_state:
    st.session_state.wallpaper = None


def go_to(page):
    st.session_state.page = page
    st.rerun()


# -------------------------
# WALLPAPER
# -------------------------

wallpaper = st.session_state.wallpaper

if wallpaper:
    background = (
        f'url("data:{wallpaper["mime"]};base64,'
        f'{wallpaper["data"]}") center / cover no-repeat fixed'
    )
else:
    background = "linear-gradient(160deg, #080d19, #162b4c, #080b12)"


# -------------------------
# GLOBAL CSS
# -------------------------

st.markdown(
    f"""
    <style>
    [data-testid="stAppViewContainer"] {{
        background: {background};
        min-height: 100vh;
    }}

    [data-testid="stHeader"] {{
        background: transparent;
    }}

    [data-testid="stSidebar"],
    [data-testid="stToolbar"],
    [data-testid="stDecoration"],
    footer {{
        display: none;
    }}

    .block-container {{
        padding: 2.5rem 1rem 1rem !important;
        max-width: 900px;
    }}

    .st-key-settings_icon {{
        width: 80px;
        gap: 0.25rem;
    }}

    .st-key-settings_icon button {{
        width: 72px !important;
        height: 72px !important;
        min-height: 72px !important;
        border-radius: 8% !important;
        background: rgba(65, 68, 76, 0.95) !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        color: white !important;
        padding: 0 !important;
        box-shadow: 0 3px 10px rgba(0, 0, 0, 0.25);
    }}

    .st-key-settings_icon button p {{
        font-size: 38px !important;
        line-height: 1 !important;
    }}

    .app-label {{
        color: white;
        font-size: 13px;
        text-align: center;
        text-shadow: 0 1px 4px black;
        margin-top: 3px;
    }}

    .settings-title {{
        color: white;
        font-size: 30px;
        font-weight: 700;
        margin-bottom: 12px;
        text-shadow: 0 2px 6px black;
    }}
    </style>
    """,
    unsafe_allow_html=True
)


# -------------------------
# HOME SCREEN
# -------------------------

if st.session_state.page == "home":

    components.html(
        """
        <div id="clock"></div>
        <div id="date"></div>

        <style>
            body {
                margin: 0;
                color: white;
                font-family: Arial, sans-serif;
                text-align: center;
                text-shadow: 0 2px 8px rgba(0,0,0,0.55);
            }

            #clock {
                font-size: 64px;
                font-weight: 600;
                letter-spacing: -3px;
                line-height: 1.05;
                transform: translateY(-4px);
            }

            #date {
                font-size: 16px;
                font-weight: 400;
                margin-top: 5px;
            }
        </style>

        <script>
            function updateClock() {
                const now = new Date();

                document.getElementById("clock").textContent =
                    now.toLocaleTimeString("en-US", {
                        hour: "numeric",
                        minute: "2-digit",
                        hour12: true
                    }).replace(/\\s?[AP]M/i, "");

                document.getElementById("date").textContent =
                    now.toLocaleDateString("en-US", {
                        weekday: "long",
                        month: "long",
                        day: "numeric"
                    });
            }

            updateClock();
            setInterval(updateClock, 1000);
        </script>
        """,
        height=110
    )

    # Space between clock and app icons
    st.markdown(
        '<div style="height: 24px;"></div>',
        unsafe_allow_html=True
    )

    # Settings app icon
    with st.container(key="settings_icon"):

        if st.button(
            "⚙️",
            key="open_settings",
            help="Open Settings"
        ):
            go_to("settings")

        st.markdown(
            '<div class="app-label">Settings</div>',
            unsafe_allow_html=True
        )


# -------------------------
# SETTINGS SCREEN
# -------------------------

elif st.session_state.page == "settings":

    if st.button("← Home"):
        go_to("home")

    st.markdown(
        '<div class="settings-title">Settings</div>',
        unsafe_allow_html=True
    )

    st.subheader("Wallpaper")

    uploaded = st.file_uploader(
        "Choose a wallpaper",
        type=["jpg", "jpeg", "png", "webp"]
    )

    if uploaded is not None:

        st.image(
            uploaded,
            caption="Wallpaper preview",
            use_container_width=True
        )

        if st.button("Set Wallpaper", type="primary"):

            encoded = base64.b64encode(
                uploaded.getvalue()
            ).decode("utf-8")

            st.session_state.wallpaper = {
                "mime": uploaded.type,
                "data": encoded
            }

            go_to("home")

    if st.button("Reset Wallpaper"):
        st.session_state.wallpaper = None
        go_to("home")
