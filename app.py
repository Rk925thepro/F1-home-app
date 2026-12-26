import streamlit as st

st.set_page_config(
    page_title="APEX F1 Home",
    layout="wide",
    initial_sidebar_state="collapsed"
)

st.markdown("""
<style>
    [data-testid="stAppViewContainer"] {
        background: #101014;
    }
    [data-testid="stHeader"] {
        background: transparent;
    }
    .block-container {
        padding: 0 !important;
        max-width: 100% !important;
    }
</style>
""", unsafe_allow_html=True)

st.components.v1.html("""
<!DOCTYPE html>
<html>
<head>
<style>
    body {
        margin: 0;
        background: #101014;
        color: white;
        font-family: Arial, sans-serif;
    }
    .home {
        height: 95vh;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
    }
    #clock {
        font-size: clamp(64px, 18vw, 180px);
        font-weight: 700;
        letter-spacing: -0.06em;
        font-variant-numeric: tabular-nums;
    }
    .accent {
        width: 64px;
        height: 5px;
        background: #e10600;
        border-radius: 4px;
        margin-top: 16px;
    }
</style>
</head>
<body>
    <div class="home">
        <div id="clock"></div>
        <div class="accent"></div>
    </div>
    <script>
        function updateClock() {
            const now = new Date();
            document.getElementById("clock").textContent =
                now.toLocaleTimeString([], {
                    hour: "2-digit",
                    minute: "2-digit",
                    hour12: true
                });
        }
        updateClock();
        setInterval(updateClock, 1000);
    </script>
</body>
</html>
""", height=700, scrolling=False)
