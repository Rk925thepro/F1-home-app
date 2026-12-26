import base64
import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(
    page_title="APEX F1 Home",
    layout="wide",
    initial_sidebar_state="collapsed",
)

if "page" not in st.session_state:
    st.session_state.page = "home"
if "wallpaper" not in st.session_state:
    st.session_state.wallpaper = None

def go_to(page):
    st.session_state.page = page

wallpaper = st.session_state.wallpaper
background = "#101014"
if wallpaper:
    mime, data = wallpaper
    background = f'url("data:{mime};base64,{data}") center / cover no-repeat fixed'

st.markdown(f"""
<style>
    [data-testid="stAppViewContainer"] {{
        background: {background};
    }}
    [data-testid="stHeader"] {{
        background: transparent;
    }}
    .block-container {{
        padding: 3.5rem 1.25rem 1rem;
        max-width: 100%;
    }}
</style>
""", unsafe_allow_html=True)

# Device-local clock, updated every second.
components.html("""
<div id="clock"></div>
<style>
    body { margin: 0; }
    #clock {
        font: 600 16px Arial, sans-serif;
        color: white;
        text-shadow: 0 1px 5px #000, 0 0 3px #000;
    }
</style>
<script>
    function tick() {
        document.getElementById("clock").textContent =
            new Date().toLocaleTimeString([], {
                hour: "numeric", minute: "2-digit"
            });
    }
    tick();
    setInterval(tick, 1000);
</script>
""", height=26, scrolling=False)

if st.session_state.page == "home":
    if st.button("⚙️ Settings"):
        go_to("settings")
        st.rerun()

else:
    if st.button("← Home"):
        go_to("home")
        st.rerun()

    st.subheader("Settings")
    st.markdown("**Wallpaper**")
    photo = st.file_uploader(
        "Choose a photo",
        type=["jpg", "jpeg", "png", "webp"],
    )

    if st.button("Set wallpaper", disabled=photo is None):
        encoded = base64.b64encode(photo.getvalue()).decode("utf-8")
        st.session_state.wallpaper = (photo.type, encoded)
        go_to("home")
        st.rerun()

    if st.session_state.wallpaper and st.button("Reset wallpaper"):
        st.session_state.wallpaper = None
        go_to("home")
        st.rerun()
