# app.py — FULL Samurai Dark Red & Black Themed Streamlit Frontend (YouTube Background)
# Features:
# - Samurai red-black UI (bright red accent, softened)
# - Wabi-sabi cards, falling petals + burning embers FX
# - Login / Register tabs
# - YouTube fullscreen background video (autoplay, muted, loop)
# - Fully working dashboard, mood analysis, history

import streamlit as st
import requests
from streamlit.components.v1 import html as components_html
import os

# === CONFIG ===
API_BASE = "http://127.0.0.1:8000/api"
# NOTE: we no longer embed a local MP4 as base64; we stream from YouTube
YOUTUBE_VIDEO_ID = "jrbLeQ0pG7Y"
 # Samurai Ambience example
# path kept for possible future use
BG_VIDEO_PATH = "videos/ghost_tsushima.mp4"   # (not used when using YouTube embed)

st.set_page_config(
    page_title="侍",
    layout="wide",
    page_icon="🎎"
)

# ------------------------------------------
# SAMURAI THEME CSS
# ------------------------------------------

st.markdown("""

<style>
:root{
  --bg-ink: #050405;
  --samurai-red: #ff0000;
  --samurai-dark: #4a0000;
  --accent: #d94b3a;
  --muted: #cfc6c2;
  --paper: #1b1716;
  --glass: rgba(255,255,255,0.02);
}

body, .stApp {
  background: transparent !important;
  color: #efe8e4;
  font-family: "Noto Sans JP", "Segoe UI", Roboto, Arial, sans-serif;
  -webkit-font-smoothing: antialiased;
}

/* Background video container (YouTube iframe will be injected) */
#yt-bg {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  z-index: -5;
  pointer-events: none;
  overflow: hidden;
}
#yt-bg iframe {
  position: absolute;
  /* covers slightly more vertically to keep aspect ratio without letterboxing */
  top: -10vh;
  left: 0;
  width: 100vw;
  height: 120vh;
  pointer-events: none;
  filter: saturate(0.70) contrast(0.70) brightness(0.90);
}

/* overlay for readability */
.bg-overlay {
  position: fixed;
  inset: 0;
  background: linear-gradient(180deg, rgba(0,0,0,0.45), rgba(0,0,0,0.62));
  z-index: -4;
}

/* subtle sumi-e stroke */
.ink-stroke {
  position: absolute;
  left: 12px;
  top: 10px;
  width: 260px;
  height: 260px;
  opacity: 0.11;
  transform: rotate(-12deg);
  pointer-events: none;
  background-image: radial-gradient(circle at 10% 10%, rgba(255,255,255,0.02), transparent 20%);
}

/* App title (kanji-accent) */
h1.app-title {
  text-align:center;
  font-weight:900;
  letter-spacing:1px;
  color:#fff8f6;
  margin-bottom:6px;
  text-shadow: 0 8px 28px rgba(0,0,0,0.85);
}

/* Wabi-sabi cards (red aura) */
.card-3d {
  background: linear-gradient(180deg, rgba(255,255,255,0.015), rgba(255,255,255,0.007));
  border-radius: 12px;
  border: 1px solid rgba(255,255,255,0.03);
  box-shadow: 0 22px 48px rgba(0,0,0,0.7), 0 0 26px rgba(255,0,0,0.06);
  padding: 14px;
  margin-bottom: 12px;
}

/* ===========================    SOFTER SAMURAI RED BUTTONS    =========================== */
.stButton button, .download-btn, .kanji-btn {
    background: linear-gradient(135deg, #d82020 0%, #8f0000 45%, #3d0000 100%) !important;
    color: #fff !important;
    border: 1px solid rgba(200,20,20,0.35) !important;
    border-radius: 14px !important;
    padding: 12px 22px !important;
    
    font-weight: 800 !important;
    letter-spacing: 0.8px;
    box-shadow: 0 0 10px rgba(200,50,50,0.45), 0 0 20px rgba(180,0,0,0.25), inset 0 0 8px rgba(255,120,120,0.15);
    text-shadow: 0 1px 3px rgba(0,0,0,0.6);
    transition: all 0.2s ease-in-out;
}
.stButton button:hover, .download-btn:hover, .kanji-btn:hover {
    transform: translateY(-4px) scale(1.02);
    box-shadow: 0 0 14px rgba(255,60,60,0.55), 0 0 28px rgba(255,0,0,0.35), inset 0 0 12px rgba(255,0,0,0.25);
}
.stButton button:active, .download-btn:active, .kanji-btn:active {
    transform: scale(0.97);
    box-shadow: 0 0 10px rgba(255,0,0,0.35), inset 0 0 10px rgba(255,0,0,0.4);
}

/* Kanji-styled variant */
.kanji-btn {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  font-family: "Noto Serif JP", serif;
  padding-left: 14px !important;
}
.kanji-symbol {
  display:inline-block;
  padding:6px 8px;
  border-radius:6px;
  background: linear-gradient(180deg, #e02a2a, #8a0000);
  color:#fff5f5;
  font-weight:900;
  transform: translateZ(6px);
}

/* Inputs */
textarea, .stTextInput input, .stTextArea textarea {
  background: linear-gradient(180deg, rgba(255,255,255,0.01), rgba(0,0,0,0.06)) !important;
  color: #efece8 !important;
  border-radius: 8px !important;
  border: 1px solid rgba(255,255,255,0.03) !important;
  padding: 12px !important;
  box-shadow: inset 0 6px 18px rgba(0,0,0,0.6);
}

/* analysis table */
.analysis-table {
  width: 100%;
  border-collapse: separate;
  border-spacing: 0 10px;
  margin-top: 10px;
}
.analysis-table th {
  padding:10px;
  font-weight:800;
  color:#f6eee9;
  font-size:14px;
}
.analysis-table td {
  background: linear-gradient(180deg, rgba(255,255,255,0.01), rgba(0,0,0,0.06));
  padding:12px;
  border-radius:8px;
  box-shadow: 0 8px 20px rgba(0,0,0,0.6);
  text-align:center;
}

/* history */
.history-card {
  padding:10px;
  border-radius:8px;
  margin-bottom:8px;
  background: linear-gradient(180deg, rgba(0,0,0,0.35), rgba(0,0,0,0.28));
  border-left: 6px solid rgba(255,40,40,0.14);
  box-shadow: 0 10px 26px rgba(0,0,0,0.6);
}

/* now playing label */
.now-playing { color:#f2e9e6; font-weight:700; margin-top:12px; }

/* placeholder for petals and embers (JS injects inside) */
#samurai-effects-placeholder { position: fixed; inset: 0; pointer-events:none; z-index: 9999; }

/* responsive */
@media (max-width:720px){
  .card-3d { padding:10px; }
  #samurai-effects-placeholder { display:none; }
}

/* ====== CENTERING TABS FIX (global) ======*/
.stTabs { display:flex; justify-content:center; }
.stTabs > div[role="tablist"] { justify-content:center !important; }

</style>
""", unsafe_allow_html=True)

# ------------------------------------------
# YOUTUBE BACKGROUND (injected and safe: pointer-events:none so UI remains interactive)
# ------------------------------------------
YOUTUBE_BG = f"""
<div id="yt-bg">
  <iframe
    src="https://www.youtube.com/embed/{YOUTUBE_VIDEO_ID}?autoplay=1&mute=1&controls=0&loop=1&playlist={YOUTUBE_VIDEO_ID}&modestbranding=1&iv_load_policy=3&disablekb=1&rel=0"
    frameborder="0"
    allow="autoplay; encrypted-media"
    allowfullscreen
  ></iframe>
</div>
<div class="bg-overlay"></div>
<div class="ink-stroke" aria-hidden="true"></div>
"""
st.markdown(YOUTUBE_BG, unsafe_allow_html=True)

# =========================
# ===== SAMURAI EFFECTS JS (Mixed: Black Petals + Embers) =====
# =========================
EFFECTS_HTML = r"""
<div id="samurai-effects-placeholder" aria-hidden="true"></div>
<script>
(function(){
  const container = document.getElementById("samurai-effects-placeholder");
  if(!container) return;

  function rand(min,max){ return Math.random()*(max-min)+min; }

  /* Black Petals */
  function makePetal(){
    const el = document.createElement("div");
    const size = rand(18,46);
    el.style.position = "fixed";
    el.style.left = (Math.random()*100) + "%";
    el.style.top = "-8%";
    el.style.width = size + "px";
    el.style.height = size + "px";
    el.style.pointerEvents = "none";
    el.style.zIndex = 9999;
    el.style.opacity = 0;
    el.style.transform = `rotate(${rand(-60,60)}deg)`;
    el.style.transition = `transform ${rand(5000,12000)}ms linear, top ${rand(5000,12000)}ms linear, opacity 1200ms linear`;
    const svg = `<svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg"><path d="M32 2C24 12 6 22 6 34c0 10 8 18 18 18s18-8 30-12C58 28 44 2 32 2z" fill="#0b0b0b" /></svg>`;
    el.innerHTML = svg;
    const hue = Math.random() > 0.72 ? '#2b0a0a' : '#0b0b0b';
    el.querySelector('svg').style.width = '100%';
    el.querySelector('svg').style.height = '100%';
    el.querySelector('path').setAttribute('fill', hue);

    container.appendChild(el);
    requestAnimationFrame(()=> {
      el.style.opacity = 1;
      const endLeft = (parseFloat(el.style.left) + rand(-20,20)) + "%";
      const endTop = (80 + Math.random()*20) + "%";
      const rot = rand(-720,720);
      el.style.left = endLeft;
      el.style.top = endTop;
      el.style.transform = `rotate(${rot}deg) translateZ(${rand(-60,60)}px)`;
      setTimeout(()=> { el.style.opacity = 0.02; }, rand(4800,11000));
      setTimeout(()=> { try{ container.removeChild(el); }catch(e){} }, 13000);
    });
  }

  /* Embers */
  function makeEmber(){
    const el = document.createElement("div");
    const size = rand(4,10);
    el.style.position = "fixed";
    el.style.left = (Math.random()*100) + "%";
    el.style.top = (60 + Math.random()*40) + "%";
    el.style.width = size + "px";
    el.style.height = size + "px";
    el.style.borderRadius = "50%";
    el.style.pointerEvents = "none";
    el.style.zIndex = 9998;
    el.style.opacity = 0;
    el.style.transition = `transform ${rand(1800,3800)}ms ease, opacity ${rand(900,1600)}ms linear`;
    el.style.background = "radial-gradient(circle, rgba(255,160,110,0.98) 0%, rgba(217,75,58,0.8) 40%, rgba(139,0,8,0) 80%)";
    el.style.boxShadow = "0 6px 18px rgba(217,75,58,0.12)";

    container.appendChild(el);
    requestAnimationFrame(()=> {
      el.style.opacity = 1;
      const dy = - (rand(120,380));
      const dx = (rand(-40,40));
      const scale = rand(0.5,1.4);
      el.style.transform = `translate(${dx}px, ${dy}px) scale(${scale})`;
      setTimeout(()=> { el.style.opacity = 0; }, rand(900,2600));
      setTimeout(()=> { try{ container.removeChild(el); }catch(e){} }, 3200);
    });
  }

  /* spawn loops */
  const petalInterval = setInterval(()=> {
    const count = Math.random() > 0.86 ? Math.floor(rand(2,5)) : Math.floor(rand(1,2));
    for(let i=0;i<count;i++){
      setTimeout(makePetal, Math.random()*300);
    }
  }, 900);

  const emberInterval = setInterval(()=> {
    const r = Math.random();
    if(r > 0.7){
      makeEmber();
      if(Math.random() > 0.85) makeEmber();
    } else if(Math.random() > 0.95){
      for(let i=0;i<3;i++){ setTimeout(makeEmber, i*120); }
    }
  }, 500);

  window.addEventListener("beforeunload", ()=> {
    clearInterval(petalInterval);
    clearInterval(emberInterval);
  });

  setTimeout(()=> { for(let i=0;i<6;i++){ setTimeout(makePetal, i*120); setTimeout(makeEmber, i*90); } }, 300);
})();
</script>
<style>
#samurai-effects-placeholder svg { filter: drop-shadow(0 10px 20px rgba(0,0,0,0.6)); }
</style>
"""
components_html(EFFECTS_HTML, height=0, scrolling=False)

# =========================
# ===== SESSION STATE =====
# =========================
for key in ["user_id", "username", "show_history", "last_mood", "last_confidence", "last_music_file", "emotion_scores", "started"]:
    if key not in st.session_state:
        if key == "show_history":
            st.session_state[key] = False
        else:
            st.session_state[key] = None

# =========================
# ===== MOOD DETAILS ======
# =========================
MOOD_DETAILS = {
    "happy": {"emoji": "😊", "desc": "Upbeat and joyful", "tempo": 140, "style": "𝙴𝙽𝙴𝚁𝙶𝙴𝚃𝙸𝙲 ⚡"},
    "sad": {"emoji": "😢", "desc": "Melancholic and emotional", "tempo": 60, "style": "𝚂 𝙾 𝙵 𝚃 ☁️"},
    "angry": {"emoji": "😠", "desc": "Aggressive and intense", "tempo": 180, "style": "𝙿 𝙾 𝚆 𝙴 𝚁 𝙵 𝚄 𝙻 𝙻 🦾"},
    "fear": {"emoji": "😨", "desc": "Suspenseful and mysterious", "tempo": 45, "style": "𝙳 𝙰 𝚁 𝙺 ☠️"},
    "neutral": {"emoji": "😐", "desc": "Calm and balanced", "tempo": 100, "style": "𝚂 𝙼 𝙾 𝙾 𝚃 𝙷 🎵"},
}

# =========================
# ===== AUTH FORMS (render inline for tabs) ======
# =========================

def render_register_form():
    
    username = st.text_input("𝚄 𝚂 𝙴 𝚁 𝙽 𝙰 𝙼 𝙴", key="tab_reg_username")
    email = st.text_input("𝙶 𝙼 𝙰 𝙸 𝙻", key="tab_reg_email")
    password = st.text_input("𝙿 𝙰 𝚂 𝚂 𝚆 𝙾 𝚁 𝙳", type="password", key="tab_reg_password")

    if st.button("𝚁 𝙴 𝙶 𝙸 𝚂 𝚃 𝙴 𝚁", key="tab_register_btn"):
        if not username or not email or not password:
            st.toast("𝙿 𝙻 𝙴 𝙰 𝚂 𝙴　𝙵 𝙸 𝙻 𝙻　𝚃 𝙷 𝙴　𝙵 𝙸 𝙴 𝙻 𝙳 𝚂 !　⚠️")
            return
        try:
            resp = requests.post(f"{API_BASE}/users/register/", data={
                "username": username, "password": password, "email": email
            }, timeout=8)
            if resp.status_code == 201:
                st.toast("𝚁 𝙴 𝙶 𝙸 𝚂 𝚃 𝚁 𝙰 𝚃 𝙸 𝙾 𝙽　𝚂 𝚄 𝙲 𝙲 𝙴 𝚂 𝚂 𝙵 𝙵 𝚄 𝙻　✅")
            else:
                try:
                    st.toast(f"❌ Registration failed: {resp.json().get('detail', resp.text)}")
                except Exception:
                    st.toast("❌ Registration failed. Try again!")
        except Exception as e:
            st.toast(f"❌ Network error: {e}")


def render_login_form():
    
    username = st.text_input("𝚄 𝚂 𝙴 𝚁 𝙽 𝙰 𝙼 𝙴", key="tab_login_username")
    password = st.text_input("𝙿 𝙰 𝚂 𝚂 𝚆 𝙾 𝚁 𝙳", type="password", key="tab_login_password")

    if st.button("𝙻 𝙾 𝙶 𝙸 𝙽", key="tab_login_btn"):
        if not username or not password:
            st.toast("𝚄 𝚂 𝙴 𝚁 𝙽 𝙰 𝙼 𝙴　𝙰 𝙽 𝙳　𝙿 𝙰 𝚂 𝚂 𝚆 𝙾 𝚁 𝙳　𝚁 𝙴 𝚀 𝚄 𝚁 𝙸 𝙴 𝙳　⚠️")
            return
        try:
            resp = requests.post(f"{API_BASE}/users/login/", data={
                "username": username, "password": password
            }, timeout=8)
            if resp.status_code == 200:
                data = resp.json()
                st.session_state["user_id"] = data.get("user_id")
                st.session_state["username"] = username
                st.toast(f"𝚆 𝙴 𝙻 𝙲 𝙾 𝙼 𝙴 𝙱 𝙰 𝙲 𝙺　👋, {username}!")
                st.rerun()
            else:
                try:
                    st.toast(f"❌ {resp.json().get('detail', 'Invalid credentials!')}")
                except Exception:
                    st.toast("𝙸 𝙽 𝚅 𝙰 𝙻 𝙸 𝙳　𝙲 𝚁 𝙴 𝙳 𝙴 𝙽 𝚃 𝙸 𝙰 𝙻 𝚂　❌")
        except Exception as e:
            st.toast(f"𝙽 𝙴 𝚃 𝚆 𝙾 𝚁 𝙺　𝙴 𝚁 𝚁 𝙾 𝚁　❌{e}")

# =========================
# ===== DASHBOARD =========
# =========================

def dashboard():
    # Sidebar: greeting + logout (keep logout in sidebar)
    st.sidebar.markdown(
        f"<h3 style='font-size:18px; color:#efece8; font-weight:700;'>　 𝚆 𝙴 𝙻 𝙲 𝙾 𝙼 𝙴 👋</h3>"
        f"<p style='font-size:15px; color:#d6cfc9; margin-top:-6px; margin-left:78px;'>{st.session_state.get('username') or ''}</p>",
        unsafe_allow_html=True
    )

    if st.sidebar.button("𝙻 𝙾 𝙶 𝙾 𝚄 𝚃 🚪"):
        st.session_state.clear()
        st.toast("👋 Logged out successfully.")
        st.rerun()

    st.markdown("<h1 class='app-title'>𝙰 𝙸　𝙼 𝙾 𝙾 𝙳　𝙼 𝚄 𝚂 𝙸 𝙲　𝙶 𝙴 𝙽 𝙴 𝚁 𝙰 𝚃 𝙾 𝚁　侍</h1>", unsafe_allow_html=True)

    # Input
    st.markdown("### 𝙴 𝙽 𝚃 𝙴 𝚁　𝚈 𝙾 𝚄 𝚁　𝙼 𝙾 𝙾 𝙳 ✍️")
    user_text = st.text_area(
        label="Your input text ✍️",
        placeholder="𝙸　𝙵 𝙴 𝙴 𝙻　𝙷 𝙰 𝙿 𝙿 𝚈　𝚃 𝙾 𝙳 𝙰 𝚈　！",
        label_visibility="collapsed",
        key="user_input_text"
    )

    # Analyze button
    if st.button("𝙶 𝙴 𝙽 𝙴 𝚁 𝙰 𝚃 𝙴"):
        if not user_text or not user_text.strip():
            st.toast("𝙴 𝙽 𝚃 𝙴 𝚁　𝚈 𝙾 𝚄 𝚁　𝙼 𝙾 𝙾 𝙳　⚠️")
        else:
            with st.spinner("Analyzing emotions... 🗡️"):
                try:
                    resp = requests.post(f"{API_BASE}/predict-mood/", data={
                        "text": user_text,
                        "user_id": st.session_state.get("user_id")
                    }, timeout=20)
                    if resp.status_code == 200:
                        result = resp.json()
                        st.session_state["last_mood"] = result.get("mood", "unknown").lower()
                        st.session_state["last_confidence"] = result.get("confidence", 0)
                        st.session_state["last_music_file"] = result.get("music_file")
                        st.session_state["emotion_scores"] = result.get("emotion_scores", {})
                        st.toast("𝙰 𝙽 𝙰 𝙻 𝚈 𝚂 𝙸 𝚂　𝙲 𝙾 𝙼 𝙿 𝙻 𝙴 𝚃 𝙴 𝙳　✅")
                    else:
                        try:
                            st.toast(f"❌ {resp.json().get('detail','Error analyzing mood.')}")
                        except Exception:
                            st.toast("❌ Error analyzing mood. Try again later.")
                except Exception as e:
                    st.toast(f"❌ Network error: {e}")

    # Results
    if st.session_state.get("last_mood"):
        mood = st.session_state.get("last_mood")
        confidence = st.session_state.get("last_confidence") or 0
        music_file = st.session_state.get("last_music_file")
        emotion_scores = st.session_state.get("emotion_scores") or {}
        mood_info = MOOD_DETAILS.get(mood, {"emoji": "🎵", "desc": "Unknown", "tempo": 100, "style": "Neutral"})

        st.markdown(f"""
        <div class="card-3d" style="margin-top:12px;">
          <h3>𝙼 𝙾 𝙾 𝙳　𝙰 𝙽 𝙰 𝙻 𝚈 𝚂 𝙸 𝚂　🎭</h3>
          <table class='analysis-table'>
          <tr><th>𝙼 𝙾 𝙾 𝙳</th><th>𝙲 𝙾 𝙽 𝙵 𝙸 𝙳 𝙴 𝙽 𝙲 𝙴</th><th>𝙼 𝚄 𝚂 𝙸 𝙲　𝚂 𝚃 𝚈 𝙻 𝙴</th><th>𝚃 𝙴 𝙼 𝙿 𝙾　( 𝙱 𝙿 𝙼 )</th></tr>
          <tr>
            <td>{mood_info['emoji']} {mood.upper()}</td>
            <td>{confidence:.1f}%</td>
            <td>{mood_info['style']}</td>
            <td>{mood_info['tempo']}</td>
          </tr>
          </table>
        </div>
        """, unsafe_allow_html=True)

        # Emotional spectrum
        if emotion_scores:
            st.markdown("<h3>📊 Emotional Spectrum</h3>", unsafe_allow_html=True)
            html = "<div class='card-3d spectrum-box'><div style='display:flex; gap:14px; justify-content:space-around;'>"
            for emo, val in emotion_scores.items():
                emoji = MOOD_DETAILS.get(emo, {"emoji": "🎵"})["emoji"]
                is_primary = (emo == mood)
                html += f"<div style='flex:1; text-align:center;'><div style='font-weight:800;'>{emoji} {emo.title()}</div><div style='font-size:20px; font-weight:900;'>{val:.1f}%</div>"
                if is_primary:
                    html += "<div style='color:#ff2b2b; font-weight:800;'>↑ Primary</div>"
                html += "</div>"
            html += "</div></div>"
            st.markdown(html, unsafe_allow_html=True)

        # Audio player + download
        if music_file:
            url = f"http://127.0.0.1:8000{music_file}" if music_file.startswith("/") else music_file

            # in-page audio player
            st.markdown("### 𝚈 𝙾 𝚄 𝚁　𝙼 𝚄 𝚂 𝙸 𝙲 🎧 ")
            try:
                st.audio(url)
            except Exception as e:
                st.toast(f"❌ Unable to load audio player: {e}")

            # download button (optional)
            st.markdown(f"""
            <div style="margin-top:10px;">
              <a href="{url}" download>
                <button class="download-btn kanji-btn">　𝙳 𝙾 𝚆 𝙽 𝙻 𝙾 𝙰 𝙳<span class="kanji-symbol">楽</span><span class="btn-accent"></span></button>
              </a>
            </div>
            """, unsafe_allow_html=True)

    # History
    st.markdown("---")
    st.subheader("𝙷 𝙸 𝚂 𝚃 𝙾 𝚁 𝚈 📜 ")
    btn_label = "𝚂 𝙷 𝙾 𝚆　𝙷 𝙸 𝚂 𝚃 𝙾 𝚁 𝚈 🔍" if not st.session_state.get("show_history") else "𝙷 𝙸 𝙳 𝙴　𝙷 𝙸 𝚂 𝚃 𝙾 𝚁 𝚈 🙈"
    if st.button(btn_label):
        st.session_state["show_history"] = not st.session_state.get("show_history")
        st.rerun()

    if st.session_state.get("show_history"):
        try:
            resp = requests.get(f"{API_BASE}/history/{st.session_state.get('user_id')}/", timeout=10)
            if resp.status_code == 200:
                history = resp.json()
                if not history:
                    st.info("No history yet.")
                else:
                    for item in history:
                        emoji = MOOD_DETAILS.get(item.get('mood','').lower(), {"emoji":"🎵"})["emoji"]
                        created = item.get('created_at', item.get('timestamp','Unknown'))
                        confidence = item.get('confidence', 0)
                        audio_file = item.get('audio_file') or item.get('music_file') or ""
                        st.markdown(
                            f"<div class='history-card'><b>🕓 {created}</b><br>"
                            f"{emoji} <b>{item.get('mood','').capitalize()}</b> ({confidence}%)</div>",
                            unsafe_allow_html=True
                        )
                        if audio_file:
                            url = f"http://127.0.0.1:8000{audio_file}" if audio_file.startswith("/") else audio_file
                            st.audio(url)
            else:
                st.toast("❌ Failed to fetch history.")
        except Exception as e:
            st.toast(f"❌ Error fetching history: {e}")

# =========================
# ===== MAIN ENTRY ========
# =========================

def main():
    # If not logged in -> show tabs (Login | Register) on homepage
    if st.session_state.get("user_id") is None:

        # === CENTER ALIGN FIX ===
        st.markdown("""
        <style>
            /* Center the whole tab container */
            .center-tabs {
                display: flex;
                justify-content: center;
                align-items: center;
                width: 100%;
            }
            /* Force tab headers to center */
            .stTabs [data-baseweb="tab-list"] {
                justify-content: center !important;
            }
        </style>
        """, unsafe_allow_html=True)

        st.markdown("<div style='max-width:750px; margin:0 auto;' class='center-tabs'>", unsafe_allow_html=True)

        st.markdown("<h1 class='app-title'>𝙰 𝙸　𝙼 𝙾 𝙾 𝙳　𝙼 𝚄 𝚂 𝙸 𝙲　𝙶 𝙴 𝙽 𝙴 𝚁 𝙰 𝚃 𝙾 𝚁　侍</h1>", unsafe_allow_html=True)

        tabs = st.tabs(["𝙻 𝙾 𝙶 𝙸 𝙽　🔑", "𝚁 𝙴 𝙶 𝙸 𝚂 𝚃 𝙴 𝚁　🆕"])

        with tabs[0]:
            render_login_form()

        with tabs[1]:
            render_register_form()

        st.markdown("</div>", unsafe_allow_html=True)

        # show a light footer instruction
        st.markdown("<div style='text-align:center; color:#cfc6c2; margin-top:12px;'>𝙻 𝙾 𝙶 𝙸 𝙽　𝙾 𝚁　𝚁 𝙴 𝙶 𝙸 𝚂 𝚃 𝙴 𝚁　𝚃 𝙾　𝙲 𝙾 𝙽 𝚃 𝙸 𝙽 𝚄 𝙴</div>", unsafe_allow_html=True)
    else:
        dashboard()
if __name__ == "__main__":
    main()
