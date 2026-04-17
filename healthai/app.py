"""
HealthAI — Smart Health Monitoring Assistant
Production-quality Streamlit app with Groq AI integration
"""

import streamlit as st
import plotly.graph_objects as go
import plotly.express as px
import pandas as pd
from datetime import datetime, date, timedelta
import os, sys, time

# ── Path setup ────────────────────────────────────────────────────────────────
sys.path.insert(0, os.path.dirname(__file__))

from backend.database import (
    init_db, verify_user, create_user,
    add_medication, get_medications, delete_medication,
    upsert_health_data, get_health_data,
    save_chat_message, get_chat_history, clear_chat_history
)
from backend.services import (
    get_activity_insight, get_calorie_insight,
    get_weekly_summary, check_medication_reminders
)
from utils.chatbot import get_ai_response
from utils.reminders import format_time_12h

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="HealthAI",
    page_icon="💙",
    layout="wide",
    initial_sidebar_state="expanded"
)

init_db()

# ── Load CSS ──────────────────────────────────────────────────────────────────
def load_css():
    css_path = os.path.join(os.path.dirname(__file__), "assets", "styles.css")
    if os.path.exists(css_path):
        with open(css_path) as f:
            st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()

# ── Inline custom component styles ────────────────────────────────────────────
st.markdown("""
<style>
/* ── Login page ── */
.login-wrapper {
  min-height: 100vh;
  background: linear-gradient(-45deg, #1565C0, #1976D2, #0288D1, #00ACC1, #26C6DA);
  background-size: 400% 400%;
  animation: gradientShift 12s ease infinite;
  display: flex; align-items: center; justify-content: center;
  position: fixed; inset: 0; z-index: 9999;
}
@keyframes gradientShift {
  0%   { background-position: 0% 50%; }
  50%  { background-position: 100% 50%; }
  100% { background-position: 0% 50%; }
}
.login-card {
  background: rgba(255,255,255,.97);
  backdrop-filter: blur(20px);
  border-radius: 24px;
  padding: 2.5rem 2.75rem;
  width: 420px;
  box-shadow: 0 20px 80px rgba(0,0,0,.25), 0 8px 24px rgba(0,0,0,.15);
  animation: slideUp .6s cubic-bezier(.16,1,.3,1) both;
}
@keyframes slideUp {
  from { opacity:0; transform: translateY(32px); }
  to   { opacity:1; transform: translateY(0);    }
}
.login-logo {
  font-size: 2.4rem; font-weight: 900;
  background: linear-gradient(135deg, #1565C0, #00ACC1);
  -webkit-background-clip: text; -webkit-text-fill-color: transparent;
  margin-bottom: .25rem;
}
.login-subtitle {
  color: #718096; font-size: .875rem; font-weight: 500; margin-bottom: 2rem;
}
/* Floating shapes */
.blob { position: fixed; border-radius: 50%; filter: blur(60px); opacity: .18; animation: float 6s ease-in-out infinite; pointer-events: none; z-index: 9998; }
.blob-1 { width:300px; height:300px; background:#fff; top:5%; left:5%; animation-delay: 0s; }
.blob-2 { width:200px; height:200px; background:#B3E5FC; top:70%; left:80%; animation-delay: 2s; }
.blob-3 { width:150px; height:150px; background:#E1F5FE; top:40%; left:50%; animation-delay: 4s; }
@keyframes float {
  0%,100% { transform: translateY(0) scale(1); }
  50%      { transform: translateY(-24px) scale(1.05); }
}

/* ── Sidebar nav ── */
.nav-section { font-size:.65rem; font-weight:700; text-transform:uppercase; letter-spacing:.1em; color:#A0AEC0; margin: 1.2rem 0 .4rem .25rem; }
.nav-item {
  display:flex; align-items:center; gap:.65rem;
  padding:.65rem 1rem; border-radius:12px;
  font-weight:600; font-size:.9rem; color:#4A5568;
  cursor:pointer; transition:all .18s ease; margin-bottom:.2rem;
  border: 1.5px solid transparent;
}
.nav-item:hover { background:#EBF8FF; color:#2196F3; border-color:#BBDEFB; }
.nav-item.active { background:linear-gradient(135deg,#2196F3,#1565C0); color:#fff; box-shadow: 0 4px 14px rgba(33,150,243,.35); }

/* ── Page header ── */
.page-header {
  background: linear-gradient(135deg, #1565C0 0%, #0288D1 50%, #00ACC1 100%);
  border-radius: 20px; padding: 1.75rem 2rem;
  color: #fff; margin-bottom: 1.5rem;
  box-shadow: 0 8px 32px rgba(33,150,243,.3);
  position: relative; overflow: hidden;
}
.page-header::before {
  content:''; position:absolute; inset:0;
  background: url("data:image/svg+xml,%3Csvg width='60' height='60' viewBox='0 0 60 60' xmlns='http://www.w3.org/2000/svg'%3E%3Cg fill='none' fill-rule='evenodd'%3E%3Cg fill='%23ffffff' fill-opacity='0.05'%3E%3Ccircle cx='30' cy='30' r='20'/%3E%3C/g%3E%3C/g%3E%3C/svg%3E");
}
.page-header h1 { font-size:1.6rem; font-weight:800; margin:0 0 .25rem; color:#fff !important; }
.page-header p  { margin:0; opacity:.85; font-size:.9rem; font-weight:400; }

/* ── Cards ── */
.card {
  background:#fff; border-radius:16px; padding:1.5rem;
  box-shadow:0 4px 16px rgba(33,150,243,.08),0 2px 6px rgba(0,0,0,.06);
  border:1px solid #E2E8F0;
  transition: transform .2s ease, box-shadow .2s ease;
}
.card:hover { transform:translateY(-2px); box-shadow:0 10px 40px rgba(33,150,243,.15),0 4px 12px rgba(0,0,0,.08); }

/* ── Stat chips ── */
.stat-chip {
  display:inline-flex; align-items:center; gap:.4rem;
  background:#EBF8FF; color:#2196F3; border-radius:99px;
  padding:.3rem .85rem; font-size:.78rem; font-weight:700;
  border:1px solid #BBDEFB;
}

/* ── Medication card ── */
.med-card {
  background:#fff; border-radius:14px; padding:1.1rem 1.25rem;
  border:1px solid #E2E8F0; margin-bottom:.75rem;
  box-shadow:0 2px 8px rgba(0,0,0,.06);
  display:flex; align-items:center; gap:1rem;
  transition:all .2s ease;
  animation: fadeInUp .4s ease both;
}
.med-card:hover { transform:translateX(4px); border-color:#BBDEFB; box-shadow:0 4px 16px rgba(33,150,243,.12); }
@keyframes fadeInUp {
  from { opacity:0; transform:translateY(12px); }
  to   { opacity:1; transform:translateY(0); }
}
.med-icon { width:44px; height:44px; border-radius:12px; background:linear-gradient(135deg,#E3F2FD,#BBDEFB); display:flex; align-items:center; justify-content:center; font-size:1.3rem; flex-shrink:0; }
.med-name { font-weight:700; font-size:.95rem; color:#1A202C; margin:0 0 .15rem; }
.med-detail { font-size:.8rem; color:#718096; font-weight:500; }
.med-time { margin-left:auto; text-align:right; }
.med-time-val { font-weight:700; font-size:.9rem; color:#2196F3; }

/* ── Chat bubbles ── */
.chat-container { max-height:460px; overflow-y:auto; padding:.5rem 0; display:flex; flex-direction:column; gap:.75rem; }
.bubble-wrap { display:flex; gap:.6rem; animation: bubbleIn .3s ease both; }
@keyframes bubbleIn { from{opacity:0;transform:scale(.95)} to{opacity:1;transform:scale(1)} }
.bubble-wrap.user { flex-direction:row-reverse; }
.avatar { width:32px; height:32px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:.85rem; flex-shrink:0; font-weight:700; }
.avatar.ai  { background:linear-gradient(135deg,#2196F3,#00ACC1); color:#fff; }
.avatar.usr { background:linear-gradient(135deg,#667eea,#764ba2); color:#fff; }
.bubble {
  max-width:72%; padding:.75rem 1rem; border-radius:16px;
  font-size:.875rem; line-height:1.55; font-family:'DM Sans',sans-serif;
}
.bubble.ai  { background:#F0F7FF; border:1px solid #BBDEFB; border-bottom-left-radius:4px; color:#1A202C; }
.bubble.usr { background:linear-gradient(135deg,#2196F3,#1565C0); color:#fff; border-bottom-right-radius:4px; }
.bubble-time { font-size:.7rem; color:#A0AEC0; margin-top:.35rem; }
.bubble.usr .bubble-time { color:rgba(255,255,255,.6); }
.disclaimer { font-size:.72rem; color:#A0AEC0; text-align:center; padding:.5rem; margin-top:.5rem; font-style:italic; }
.chat-typing { display:flex; gap:.3rem; align-items:center; padding:.75rem 1rem; background:#F0F7FF; border:1px solid #BBDEFB; border-radius:16px; border-bottom-left-radius:4px; width:fit-content; }
.dot { width:8px; height:8px; border-radius:50%; background:#2196F3; animation:typing 1.2s infinite; }
.dot:nth-child(2){animation-delay:.2s;} .dot:nth-child(3){animation-delay:.4s;}
@keyframes typing { 0%,80%,100%{opacity:.3;transform:scale(.8)} 40%{opacity:1;transform:scale(1)} }

/* ── Empty state ── */
.empty-state { text-align:center; padding:3rem 1rem; }
.empty-icon { font-size:3.5rem; margin-bottom:1rem; opacity:.4; }
.empty-title { font-weight:700; font-size:1.1rem; color:#718096; margin:0 0 .5rem; }
.empty-desc  { font-size:.875rem; color:#A0AEC0; }

/* ── Reminder banner ── */
.reminder-banner {
  background: linear-gradient(135deg, #FF6F00, #FF9800);
  color: #fff; border-radius: 14px; padding: 1rem 1.25rem;
  box-shadow: 0 4px 16px rgba(255,152,0,.35);
  animation: pulse 2s infinite;
  margin-bottom: 1rem;
}
@keyframes pulse { 0%,100%{box-shadow:0 4px 16px rgba(255,152,0,.35)} 50%{box-shadow:0 4px 24px rgba(255,152,0,.55)} }

/* ── Insight badge ── */
.insight-box { border-radius:12px; padding:1rem 1.25rem; margin-bottom:.75rem; border-left:4px solid; }

/* ── Progress bars ── */
.progress-wrap { margin-bottom:1rem; }
.progress-label { display:flex; justify-content:space-between; font-size:.8rem; font-weight:600; color:#4A5568; margin-bottom:.4rem; }
.progress-bg { background:#EDF2F7; border-radius:99px; height:8px; overflow:hidden; }
.progress-fill { height:100%; border-radius:99px; transition:width .8s cubic-bezier(.16,1,.3,1); }

/* ── Loading spinner ── */
.spinner { display:inline-block; width:20px; height:20px; border:3px solid rgba(33,150,243,.2); border-top-color:#2196F3; border-radius:50%; animation:spin .7s linear infinite; }
@keyframes spin{to{transform:rotate(360deg)}}

/* ── User pill ── */
.user-pill { display:flex; align-items:center; gap:.6rem; background:#EBF8FF; border-radius:99px; padding:.4rem .9rem .4rem .5rem; border:1px solid #BBDEFB; }
.user-avatar { width:32px; height:32px; border-radius:50%; background:linear-gradient(135deg,#2196F3,#00ACC1); display:flex; align-items:center; justify-content:center; color:#fff; font-weight:700; font-size:.85rem; }
</style>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# SESSION STATE
# ══════════════════════════════════════════════════════════════════════════════
def init_session():
    defaults = {
        "logged_in": False, "user": None,
        "active_tab": "Dashboard",
        "chat_input": "",
        "chat_messages": [],  # in-memory for current session
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

init_session()

# ══════════════════════════════════════════════════════════════════════════════
# LOGIN PAGE
# ══════════════════════════════════════════════════════════════════════════════
def login_page():
    st.markdown("""
    <div class="blob blob-1"></div>
    <div class="blob blob-2"></div>
    <div class="blob blob-3"></div>
    """, unsafe_allow_html=True)

    # Hide sidebar on login
    st.markdown("<style>[data-testid='stSidebar']{display:none!important}[data-testid='stMain']>div{padding:0!important}</style>", unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 1.4, 1])
    with col2:
        st.markdown("<br><br><br>", unsafe_allow_html=True)
        st.markdown("""
        <div style='background:rgba(255,255,255,0.97);backdrop-filter:blur(20px);border-radius:24px;
                    padding:2.5rem 2.75rem;box-shadow:0 20px 80px rgba(0,0,0,.25);
                    animation:slideUp .6s cubic-bezier(.16,1,.3,1) both;'>
          <div class='login-logo'>💙 HealthAI</div>
          <p class='login-subtitle'>Your personal health intelligence platform</p>
        </div>
        """, unsafe_allow_html=True)

        with st.container():
            tab_login, tab_signup = st.tabs(["Sign In", "Create Account"])

            with tab_login:
                st.markdown("<div style='height:.75rem'></div>", unsafe_allow_html=True)
                username = st.text_input("Username", placeholder="Enter your username", key="login_user")
                password = st.text_input("Password", type="password", placeholder="Enter your password", key="login_pass")
                st.markdown("<div style='height:.25rem'></div>", unsafe_allow_html=True)

                if st.button("Sign In →", use_container_width=True, key="btn_login"):
                    if username and password:
                        with st.spinner(""):
                            time.sleep(0.4)
                            user = verify_user(username.strip(), password)
                            if user:
                                st.session_state.logged_in = True
                                st.session_state.user = user
                                st.rerun()
                            else:
                                st.error("Invalid credentials. Try **demo / demo123**")
                    else:
                        st.warning("Please fill in all fields.")

                st.markdown("""
                <div style='text-align:center;margin-top:1rem;padding:.75rem;background:#F7FAFC;
                            border-radius:10px;border:1px solid #E2E8F0'>
                  <span style='font-size:.8rem;color:#718096;font-weight:500'>
                    🔑 Demo: <strong>demo</strong> / <strong>demo123</strong>
                  </span>
                </div>""", unsafe_allow_html=True)

            with tab_signup:
                st.markdown("<div style='height:.75rem'></div>", unsafe_allow_html=True)
                new_user = st.text_input("Choose username", placeholder="e.g. john_doe", key="signup_user")
                new_pass = st.text_input("Choose password", type="password", placeholder="Min 6 characters", key="signup_pass")
                new_pass2 = st.text_input("Confirm password", type="password", placeholder="Repeat password", key="signup_pass2")

                if st.button("Create Account →", use_container_width=True, key="btn_signup"):
                    if not (new_user and new_pass and new_pass2):
                        st.warning("Please fill all fields.")
                    elif len(new_pass) < 6:
                        st.error("Password must be at least 6 characters.")
                    elif new_pass != new_pass2:
                        st.error("Passwords do not match.")
                    else:
                        if create_user(new_user.strip(), new_pass):
                            st.success("Account created! Please sign in.")
                        else:
                            st.error("Username already exists.")


# ══════════════════════════════════════════════════════════════════════════════
# SIDEBAR
# ══════════════════════════════════════════════════════════════════════════════
def render_sidebar():
    user = st.session_state.user
    with st.sidebar:
        # Logo
        st.markdown("""
        <div style='display:flex;align-items:center;gap:.6rem;padding:.5rem 0 1.25rem'>
          <div style='width:36px;height:36px;border-radius:10px;background:linear-gradient(135deg,#2196F3,#00ACC1);display:flex;align-items:center;justify-content:center;font-size:1.1rem'>💙</div>
          <div>
            <div style='font-weight:800;font-size:1.05rem;color:#1A202C'>HealthAI</div>
            <div style='font-size:.7rem;color:#A0AEC0;font-weight:500'>Smart Health Monitor</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # User pill
        initials = user['username'][:2].upper()
        st.markdown(f"""
        <div class='user-pill' style='margin-bottom:1.25rem'>
          <div class='user-avatar'>{initials}</div>
          <div>
            <div style='font-weight:700;font-size:.85rem;color:#1A202C'>{user['username'].title()}</div>
            <div style='font-size:.7rem;color:#A0AEC0'>Active</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div class='nav-section'>Main Menu</div>", unsafe_allow_html=True)

        nav_items = [
            ("Dashboard", "📊"),
            ("Medications", "💊"),
            ("Health Tracker", "🏃"),
            ("Analytics", "📈"),
            ("AI Assistant", "🤖"),
        ]

        for label, icon in nav_items:
            active = "active" if st.session_state.active_tab == label else ""
            if st.button(f"{icon}  {label}", key=f"nav_{label}", use_container_width=True):
                st.session_state.active_tab = label
                st.rerun()

        st.markdown("<br>", unsafe_allow_html=True)
        st.divider()

        # Reminders
        reminders = check_medication_reminders(user['id'])
        if reminders:
            st.markdown(f"""
            <div class='reminder-banner'>
              <div style='font-weight:700;font-size:.85rem'>⏰ Medication Due</div>
              {''.join(f"<div style='font-size:.8rem;opacity:.9;margin-top:.2rem'>• {r['name']} — {r['dosage']}</div>" for r in reminders)}
            </div>
            """, unsafe_allow_html=True)

        if st.button("🚪  Sign Out", use_container_width=True, key="signout"):
            for k in list(st.session_state.keys()):
                del st.session_state[k]
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
def page_dashboard():
    user = st.session_state.user
    st.markdown("""
    <div class='page-header'>
      <h1>📊 Dashboard</h1>
      <p>Your health overview at a glance</p>
    </div>
    """, unsafe_allow_html=True)

    # Summary
    summary = get_weekly_summary(user['id'])
    health_data = get_health_data(user['id'], limit=1)
    today_data = health_data[0] if health_data and health_data[0]['date'] == str(date.today()) else None

    today_steps = today_data['steps'] if today_data else 0
    today_cals  = today_data['calories'] if today_data else 0
    today_water = today_data['water_ml'] if today_data else 0
    today_sleep = today_data['sleep_hours'] if today_data else 0

    insight = get_activity_insight(today_steps)

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("👟 Today's Steps",  f"{today_steps:,}", f"{today_steps - summary['avg_steps']:+,} vs avg")
    c2.metric("🔥 Calories",       f"{today_cals:,}",  f"{today_cals - summary['avg_calories']:+,} vs avg")
    c3.metric("💧 Water (ml)",     f"{today_water:,}", "Daily target: 2500 ml")
    c4.metric("😴 Sleep (hrs)",    f"{today_sleep}",   "Target: 7–9 hrs")

    st.markdown("<br>", unsafe_allow_html=True)

    # Activity insight
    st.markdown(f"""
    <div style='background:linear-gradient(135deg,{insight["color"]}15,{insight["color"]}08);
                border:1px solid {insight["color"]}30;border-left:4px solid {insight["color"]};
                border-radius:14px;padding:1rem 1.25rem;margin-bottom:1.25rem'>
      <div style='font-weight:700;font-size:1rem'>{insight["icon"]} Activity: {insight["level"]}</div>
      <div style='font-size:.875rem;color:#4A5568;margin-top:.25rem'>{insight["message"]}</div>
    </div>
    """, unsafe_allow_html=True)

    col_l, col_r = st.columns([3, 2])

    with col_l:
        # Steps chart (last 7 days)
        all_data = get_health_data(user['id'], limit=7)
        if all_data:
            df = pd.DataFrame(all_data)
            df = df.sort_values('date')
            fig = go.Figure()
            fig.add_trace(go.Scatter(
                x=df['date'], y=df['steps'],
                mode='lines+markers',
                line=dict(color='#2196F3', width=3, shape='spline'),
                marker=dict(size=8, color='#2196F3',
                            line=dict(color='#fff', width=2)),
                fill='tozeroy',
                fillcolor='rgba(33,150,243,0.08)',
                name='Steps'
            ))
            fig.add_hline(y=10000, line_dash='dot', line_color='#4CAF50', opacity=.5,
                          annotation_text='Goal: 10k', annotation_font_size=11)
            fig.update_layout(
                title=dict(text='Daily Steps (Last 7 Days)', font=dict(size=15, family='Plus Jakarta Sans', weight=700)),
                plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                margin=dict(l=0, r=0, t=40, b=0),
                xaxis=dict(showgrid=False, tickfont=dict(size=11)),
                yaxis=dict(gridcolor='#EDF2F7', tickfont=dict(size=11)),
                height=280
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown("""
            <div class='empty-state'>
              <div class='empty-icon'>📈</div>
              <div class='empty-title'>No data yet</div>
              <div class='empty-desc'>Start logging your health data to see trends</div>
            </div>
            """, unsafe_allow_html=True)

    with col_r:
        # Weekly averages
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight:700;font-size:.95rem;margin-bottom:1rem'>📋 Weekly Averages</div>", unsafe_allow_html=True)

        goals = {"Steps": (summary['avg_steps'], 10000, "#2196F3"),
                 "Calories": (summary['avg_calories'], 2000, "#FF9800"),
                 "Water (ml)": (summary['avg_water'], 2500, "#00BCD4"),
                 "Sleep (hrs)": (int(summary['avg_sleep']*10), 90, "#9C27B0")}

        for label, (val, goal, color) in goals.items():
            pct = min(int(val / max(goal, 1) * 100), 100)
            display = summary['avg_sleep'] if label == 'Sleep (hrs)' else val
            st.markdown(f"""
            <div class='progress-wrap'>
              <div class='progress-label'><span>{label}</span><span style='color:{color}'>{display}</span></div>
              <div class='progress-bg'><div class='progress-fill' style='width:{pct}%;background:linear-gradient(90deg,{color},{color}cc)'></div></div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown(f"<div class='stat-chip' style='margin-top:.75rem'>📅 {summary['days_logged']} days logged</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Upcoming medications
    st.markdown("<br>", unsafe_allow_html=True)
    meds = get_medications(user['id'])
    if meds:
        st.markdown("<div style='font-weight:700;font-size:1rem;margin-bottom:.75rem'>💊 Today's Medications</div>", unsafe_allow_html=True)
        cols = st.columns(min(len(meds), 4))
        for i, med in enumerate(meds[:4]):
            with cols[i]:
                st.markdown(f"""
                <div class='card' style='padding:1rem;text-align:center'>
                  <div style='font-size:1.6rem'>💊</div>
                  <div style='font-weight:700;font-size:.9rem;margin:.4rem 0 .2rem'>{med['name']}</div>
                  <div style='font-size:.78rem;color:#718096'>{med['dosage']}</div>
                  <div style='font-size:.8rem;font-weight:700;color:#2196F3;margin-top:.4rem'>{format_time_12h(med['time'])}</div>
                </div>
                """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# MEDICATIONS
# ══════════════════════════════════════════════════════════════════════════════
def page_medications():
    user = st.session_state.user
    st.markdown("""
    <div class='page-header'>
      <h1>💊 Medications</h1>
      <p>Track and manage your medication schedule</p>
    </div>
    """, unsafe_allow_html=True)

    col_form, col_list = st.columns([1, 1.6])

    with col_form:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight:700;font-size:.95rem;margin-bottom:1.1rem'>➕ Add Medication</div>", unsafe_allow_html=True)

        med_name  = st.text_input("Medication Name *", placeholder="e.g. Metformin")
        med_dose  = st.text_input("Dosage *", placeholder="e.g. 500mg")
        med_time  = st.time_input("Time", value=datetime.now().time())
        med_notes = st.text_area("Notes (optional)", placeholder="With food, before bed…", height=80)

        if st.button("Add Medication", use_container_width=True):
            if med_name.strip() and med_dose.strip():
                add_medication(user['id'], med_name.strip(), med_dose.strip(), str(med_time), med_notes.strip())
                st.success(f"✅ {med_name} added!")
                st.rerun()
            else:
                st.error("Name and dosage are required.")
        st.markdown("</div>", unsafe_allow_html=True)

    with col_list:
        meds = get_medications(user['id'])
        if not meds:
            st.markdown("""
            <div class='empty-state'>
              <div class='empty-icon'>💊</div>
              <div class='empty-title'>No medications yet</div>
              <div class='empty-desc'>Add your first medication using the form</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"<div style='font-weight:700;font-size:.95rem;margin-bottom:.75rem'>Your Medications <span class='stat-chip'>{len(meds)} total</span></div>", unsafe_allow_html=True)
            for med in meds:
                time_fmt = format_time_12h(med['time'])
                now_h = datetime.now().hour * 60 + datetime.now().minute
                try:
                    mh, mm = map(int, med['time'].split(':'))
                    is_due = abs(now_h - (mh * 60 + mm)) <= 15
                except:
                    is_due = False

                border = "#FF9800" if is_due else "#E2E8F0"
                badge  = "<span style='font-size:.7rem;background:#FF9800;color:#fff;border-radius:99px;padding:.15rem .5rem;font-weight:700;margin-left:.5rem'>Due Soon</span>" if is_due else ""

                st.markdown(f"""
                <div class='med-card' style='border-color:{border}'>
                  <div class='med-icon'>💊</div>
                  <div style='flex:1'>
                    <div class='med-name'>{med['name']}{badge}</div>
                    <div class='med-detail'>{med['dosage']} · {med.get('notes','') or '—'}</div>
                  </div>
                  <div class='med-time'>
                    <div class='med-time-val'>{time_fmt}</div>
                    <div style='font-size:.7rem;color:#A0AEC0'>daily</div>
                  </div>
                </div>
                """, unsafe_allow_html=True)

                if st.button("🗑 Remove", key=f"del_{med['id']}"):
                    delete_medication(med['id'])
                    st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# HEALTH TRACKER
# ══════════════════════════════════════════════════════════════════════════════
def page_health_tracker():
    user = st.session_state.user
    st.markdown("""
    <div class='page-header'>
      <h1>🏃 Health Tracker</h1>
      <p>Log your daily health metrics</p>
    </div>
    """, unsafe_allow_html=True)

    col_log, col_history = st.columns([1, 1.6])

    with col_log:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight:700;font-size:.95rem;margin-bottom:1rem'>📝 Log Today's Data</div>", unsafe_allow_html=True)

        log_date   = st.date_input("Date", value=date.today())
        steps      = st.number_input("👟 Steps", min_value=0, max_value=100000, value=0, step=100)
        calories   = st.number_input("🔥 Calories", min_value=0, max_value=10000, value=0, step=50)
        water_ml   = st.number_input("💧 Water (ml)", min_value=0, max_value=10000, value=0, step=100)
        sleep_hrs  = st.number_input("😴 Sleep (hours)", min_value=0.0, max_value=24.0, value=0.0, step=0.5)

        if st.button("Save Health Data", use_container_width=True):
            upsert_health_data(user['id'], str(log_date), steps, calories, water_ml, sleep_hrs)
            st.success("✅ Health data saved!")
            st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)

        # Today's insight
        if steps > 0:
            ins = get_activity_insight(steps)
            cal_ins = get_calorie_insight(calories)
            st.markdown(f"""
            <div style='background:{ins["color"]}12;border:1px solid {ins["color"]}30;
                        border-left:4px solid {ins["color"]};border-radius:12px;padding:.9rem 1rem;margin-top:.75rem'>
              <div style='font-weight:700;font-size:.88rem'>{ins["icon"]} {ins["level"]}</div>
              <div style='font-size:.8rem;color:#4A5568;margin-top:.2rem'>{ins["message"]}</div>
            </div>
            <div style='background:{cal_ins["color"]}12;border:1px solid {cal_ins["color"]}30;
                        border-left:4px solid {cal_ins["color"]};border-radius:12px;padding:.9rem 1rem;margin-top:.5rem'>
              <div style='font-weight:700;font-size:.88rem'>🔥 Calories: {cal_ins["level"]}</div>
              <div style='font-size:.8rem;color:#4A5568;margin-top:.2rem'>{cal_ins["message"]}</div>
            </div>
            """, unsafe_allow_html=True)

    with col_history:
        records = get_health_data(user['id'], limit=14)
        if not records:
            st.markdown("""
            <div class='empty-state'>
              <div class='empty-icon'>🏃</div>
              <div class='empty-title'>No records yet</div>
              <div class='empty-desc'>Start logging your health data</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            df = pd.DataFrame(records)
            df = df[['date','steps','calories','water_ml','sleep_hours']].rename(columns={
                'water_ml': 'water (ml)', 'sleep_hours': 'sleep (hrs)'
            })
            st.markdown("<div style='font-weight:700;font-size:.95rem;margin-bottom:.75rem'>Recent Records</div>", unsafe_allow_html=True)
            st.dataframe(df, use_container_width=True, hide_index=True, height=340)


# ══════════════════════════════════════════════════════════════════════════════
# ANALYTICS
# ══════════════════════════════════════════════════════════════════════════════
def page_analytics():
    user = st.session_state.user
    st.markdown("""
    <div class='page-header'>
      <h1>📈 Analytics</h1>
      <p>Deep insights into your health trends</p>
    </div>
    """, unsafe_allow_html=True)

    data = get_health_data(user['id'], limit=30)
    if not data:
        st.markdown("""
        <div class='empty-state' style='padding:4rem'>
          <div class='empty-icon'>📈</div>
          <div class='empty-title'>No data available yet</div>
          <div class='empty-desc'>Log at least a few days of health data to see analytics</div>
        </div>
        """, unsafe_allow_html=True)
        return

    df = pd.DataFrame(data).sort_values('date')

    # Summary cards
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Avg Steps/day",    f"{int(df['steps'].mean()):,}")
    col2.metric("Avg Calories/day", f"{int(df['calories'].mean()):,}")
    col3.metric("Avg Water (ml)",   f"{int(df['water_ml'].mean()):,}")
    col4.metric("Avg Sleep (hrs)",  f"{df['sleep_hours'].mean():.1f}")

    st.markdown("<br>", unsafe_allow_html=True)

    # Steps + Calories dual chart
    tab1, tab2, tab3 = st.tabs(["Steps & Calories", "Water & Sleep", "Distribution"])

    with tab1:
        fig = go.Figure()
        fig.add_trace(go.Bar(x=df['date'], y=df['steps'], name='Steps',
                             marker_color='rgba(33,150,243,0.8)', yaxis='y'))
        fig.add_trace(go.Scatter(x=df['date'], y=df['calories'], name='Calories',
                                  line=dict(color='#FF9800', width=2.5, shape='spline'),
                                  marker=dict(size=6), yaxis='y2'))
        fig.update_layout(
            title='Steps & Calories Over Time',
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            yaxis=dict(title='Steps', gridcolor='#EDF2F7'),
            yaxis2=dict(title='Calories', overlaying='y', side='right', showgrid=False),
            legend=dict(orientation='h', y=1.1),
            margin=dict(l=0,r=0,t=50,b=0), height=320
        )
        st.plotly_chart(fig, use_container_width=True)

    with tab2:
        fig2 = go.Figure()
        fig2.add_trace(go.Bar(x=df['date'], y=df['water_ml'], name='Water (ml)',
                               marker_color='rgba(0,188,212,0.75)', yaxis='y'))
        fig2.add_trace(go.Scatter(x=df['date'], y=df['sleep_hours'], name='Sleep (hrs)',
                                   line=dict(color='#9C27B0', width=2.5, shape='spline'),
                                   marker=dict(size=6), yaxis='y2'))
        fig2.update_layout(
            title='Water Intake & Sleep Duration',
            plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
            yaxis=dict(title='Water (ml)', gridcolor='#EDF2F7'),
            yaxis2=dict(title='Sleep (hrs)', overlaying='y', side='right', showgrid=False),
            legend=dict(orientation='h', y=1.1),
            margin=dict(l=0,r=0,t=50,b=0), height=320
        )
        st.plotly_chart(fig2, use_container_width=True)

    with tab3:
        c1, c2 = st.columns(2)
        with c1:
            fig3 = px.histogram(df, x='steps', nbins=10, title='Steps Distribution',
                                color_discrete_sequence=['#2196F3'])
            fig3.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                               margin=dict(l=0,r=0,t=40,b=0), height=260)
            st.plotly_chart(fig3, use_container_width=True)
        with c2:
            fig4 = px.histogram(df, x='sleep_hours', nbins=8, title='Sleep Distribution',
                                color_discrete_sequence=['#9C27B0'])
            fig4.update_layout(plot_bgcolor='rgba(0,0,0,0)', paper_bgcolor='rgba(0,0,0,0)',
                               margin=dict(l=0,r=0,t=40,b=0), height=260)
            st.plotly_chart(fig4, use_container_width=True)

    # Insights
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("<div style='font-weight:700;font-size:1rem;margin-bottom:.75rem'>🧠 AI-Generated Insights</div>", unsafe_allow_html=True)

    avg_steps = int(df['steps'].mean())
    avg_sleep = df['sleep_hours'].mean()
    days = len(df)

    ins_steps = get_activity_insight(avg_steps)
    col_a, col_b, col_c = st.columns(3)
    with col_a:
        st.markdown(f"""
        <div style='background:{ins_steps["color"]}10;border:1px solid {ins_steps["color"]}30;
                    border-radius:14px;padding:1rem'>
          <div style='font-weight:700;font-size:.85rem'>{ins_steps["icon"]} Activity Level</div>
          <div style='font-size:.8rem;color:#4A5568;margin-top:.3rem'>{ins_steps["message"]}</div>
          <div style='font-size:.75rem;color:{ins_steps["color"]};font-weight:700;margin-top:.5rem'>Avg: {avg_steps:,} steps/day</div>
        </div>
        """, unsafe_allow_html=True)
    with col_b:
        sleep_color = "#4CAF50" if 7 <= avg_sleep <= 9 else "#F44336"
        sleep_msg = "Excellent sleep routine! 🌟" if 7 <= avg_sleep <= 9 else ("Too little sleep. Aim for 7-9 hrs." if avg_sleep < 7 else "Too much sleep may affect energy.")
        st.markdown(f"""
        <div style='background:{sleep_color}10;border:1px solid {sleep_color}30;
                    border-radius:14px;padding:1rem'>
          <div style='font-weight:700;font-size:.85rem'>😴 Sleep Quality</div>
          <div style='font-size:.8rem;color:#4A5568;margin-top:.3rem'>{sleep_msg}</div>
          <div style='font-size:.75rem;color:{sleep_color};font-weight:700;margin-top:.5rem'>Avg: {avg_sleep:.1f} hrs/night</div>
        </div>
        """, unsafe_allow_html=True)
    with col_c:
        st.markdown(f"""
        <div style='background:#2196F310;border:1px solid #2196F330;
                    border-radius:14px;padding:1rem'>
          <div style='font-weight:700;font-size:.85rem'>📅 Consistency</div>
          <div style='font-size:.8rem;color:#4A5568;margin-top:.3rem'>
            You've tracked health data for {days} days. {"Great consistency!" if days >= 7 else "Keep logging daily!"}
          </div>
          <div style='font-size:.75rem;color:#2196F3;font-weight:700;margin-top:.5rem'>{days} days logged</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# AI CHATBOT
# ══════════════════════════════════════════════════════════════════════════════
def page_ai_assistant():
    user = st.session_state.user
    st.markdown("""
    <div class='page-header'>
      <h1>🤖 AI Health Assistant</h1>
      <p>Ask anything about health, nutrition, fitness & wellness</p>
    </div>
    """, unsafe_allow_html=True)

    col_chat, col_info = st.columns([2.2, 1])

    with col_chat:
        # Load history from DB
        history = get_chat_history(user['id'], limit=40)

        # Chat container
        chat_html = "<div class='chat-container' id='chatbox'>"
        if not history:
            chat_html += """
            <div style='text-align:center;padding:2rem'>
              <div style='font-size:2.5rem;margin-bottom:.75rem'>💙</div>
              <div style='font-weight:700;font-size:1rem;color:#4A5568'>Hi, I'm HealthAI</div>
              <div style='font-size:.875rem;color:#A0AEC0;margin-top:.4rem'>
                Ask me about nutrition, fitness, sleep, medications, or any health topic.
              </div>
            </div>"""
        else:
            for msg in history:
                role_class = "usr" if msg['role'] == 'user' else "ai"
                direction  = "user" if msg['role'] == 'user' else ""
                avatar     = user['username'][:2].upper() if msg['role'] == 'user' else "AI"
                ts = msg.get('created_at', '')[:16] if msg.get('created_at') else ''

                chat_html += f"""
                <div class='bubble-wrap {direction}'>
                  <div class='avatar {role_class}'>{avatar}</div>
                  <div>
                    <div class='bubble {role_class}'>{msg['message']}</div>
                    <div class='bubble-time'>{ts}</div>
                  </div>
                </div>"""

        chat_html += "</div>"
        st.markdown(chat_html, unsafe_allow_html=True)

        # Disclaimer
        st.markdown("<div class='disclaimer'>⚕️ HealthAI provides general wellness information only — not medical advice. Always consult a qualified healthcare professional.</div>", unsafe_allow_html=True)

        # Input
        col_inp, col_btn = st.columns([5, 1])
        with col_inp:
            user_input = st.text_input("", placeholder="Ask about your health, medications, diet…", label_visibility="collapsed", key="chat_input_field")
        with col_btn:
            send = st.button("Send ➤", use_container_width=True)

        if send and user_input.strip():
            save_chat_message(user['id'], "user", user_input.strip())

            with st.spinner(""):
                response = get_ai_response(user_input.strip(), history)

            save_chat_message(user['id'], "assistant", response)
            st.rerun()

        # Suggestions
        st.markdown("<div style='margin-top:.75rem;font-size:.78rem;color:#A0AEC0;font-weight:600'>Try asking:</div>", unsafe_allow_html=True)
        suggestions = ["What's a healthy breakfast?", "How to improve sleep quality?", "Best exercises for beginners", "How much water should I drink?"]
        scols = st.columns(len(suggestions))
        for i, sug in enumerate(suggestions):
            with scols[i]:
                if st.button(sug, key=f"sug_{i}"):
                    save_chat_message(user['id'], "user", sug)
                    with st.spinner("Thinking…"):
                        resp = get_ai_response(sug, history)
                    save_chat_message(user['id'], "assistant", resp)
                    st.rerun()

    with col_info:
        st.markdown("<div class='card'>", unsafe_allow_html=True)
        st.markdown("<div style='font-weight:700;font-size:.9rem;margin-bottom:.75rem'>🎯 What I can help with</div>", unsafe_allow_html=True)
        topics = [("🥗", "Nutrition & Diet"), ("🏋️", "Fitness & Exercise"), ("😴", "Sleep Hygiene"),
                  ("💊", "Medication Info"), ("🧘", "Mental Wellness"), ("💧", "Hydration Tips"),
                  ("❤️", "Heart Health"), ("🩺", "Symptom Info")]
        for icon, topic in topics:
            st.markdown(f"<div style='font-size:.82rem;padding:.3rem 0;color:#4A5568'>{icon} {topic}</div>", unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)
        if st.button("🗑 Clear Chat History", use_container_width=True):
            clear_chat_history(user['id'])
            st.rerun()


# ══════════════════════════════════════════════════════════════════════════════
# ROUTER
# ══════════════════════════════════════════════════════════════════════════════
def main():
    if not st.session_state.logged_in:
        login_page()
        return

    render_sidebar()

    tab = st.session_state.active_tab
    if tab == "Dashboard":
        page_dashboard()
    elif tab == "Medications":
        page_medications()
    elif tab == "Health Tracker":
        page_health_tracker()
    elif tab == "Analytics":
        page_analytics()
    elif tab == "AI Assistant":
        page_ai_assistant()


if __name__ == "__main__":
    main()
