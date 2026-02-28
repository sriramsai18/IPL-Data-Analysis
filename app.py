import streamlit as st
import pandas as pd
import numpy as np
import plotly.express as px
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import random

st.set_page_config(
    page_title="IPL Data Analysis",
    page_icon="🏏",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── CSS ──────────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@700;900&family=Rajdhani:wght@400;600;700&family=Share+Tech+Mono&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #0d1117 !important;
    color: #c9d1d9 !important;
    font-family: 'Rajdhani', sans-serif !important;
}
[data-testid="stSidebar"] {
    background: #161b22 !important;
    border-right: 1px solid #30363d !important;
}
[data-testid="stSidebar"] * { color: #c9d1d9 !important; }
footer, #MainMenu { visibility: hidden; }

.app-header {
    text-align: center;
    padding: 24px 0 16px;
    border-bottom: 1px solid #21262d;
    margin-bottom: 24px;
    animation: fadeInDown 0.6s ease both;
}
.app-title {
    font-family: 'Orbitron', monospace;
    font-size: 2rem; font-weight: 900;
    color: #fff; letter-spacing: 3px;
}
.app-title span { color: #f97316; }
.app-sub {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.72rem; color: #8b949e;
    letter-spacing: 4px; margin-top: 6px;
}

.kpi-grid { display: flex; gap: 12px; flex-wrap: wrap; margin-bottom: 20px; }
.kpi-box {
    flex: 1; min-width: 120px;
    background: #161b22;
    border: 1px solid #21262d;
    border-top: 3px solid #f97316;
    border-radius: 8px;
    padding: 14px 16px; text-align: center;
    animation: fadeInUp 0.5s ease both;
    transition: transform 0.2s, box-shadow 0.2s;
}
.kpi-box:hover {
    transform: translateY(-4px);
    box-shadow: 0 8px 24px rgba(249,115,22,0.15);
}
.kpi-num {
    font-family: 'Orbitron', monospace;
    font-size: 1.6rem; font-weight: 900;
    color: #f97316; line-height: 1;
    text-shadow: 0 0 20px rgba(249,115,22,0.3);
}
.kpi-lbl {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.62rem; color: #8b949e;
    letter-spacing: 2px; margin-top: 5px;
    text-transform: uppercase;
}

.sec-tag {
    font-family: 'Share Tech Mono', monospace;
    font-size: 0.68rem; color: #f97316;
    letter-spacing: 3px; margin-bottom: 4px;
}
.sec-head {
    font-family: 'Orbitron', monospace;
    font-size: 1.1rem; font-weight: 900;
    color: #fff; margin-bottom: 14px;
    letter-spacing: 2px;
}
.glow-div {
    border: none; height: 1px;
    background: linear-gradient(90deg,transparent,#f97316,transparent);
    margin: 20px 0;
    box-shadow: 0 0 8px rgba(249,115,22,0.3);
}

[data-testid="stSelectbox"] > div > div,
[data-testid="stMultiSelect"] > div > div {
    background: #0d1117 !important;
    border: 1px solid #30363d !important;
    color: #c9d1d9 !important;
}
.stSlider > div > div { color: #f97316 !important; }
input[type="range"] { accent-color: #f97316 !important; }

@keyframes fadeInDown { from{opacity:0;transform:translateY(-16px)} to{opacity:1;transform:translateY(0)} }
@keyframes fadeInUp   { from{opacity:0;transform:translateY(16px)}  to{opacity:1;transform:translateY(0)} }
::-webkit-scrollbar { width: 5px; }
::-webkit-scrollbar-track { background: #0d1117; }
::-webkit-scrollbar-thumb { background: #30363d; border-radius: 3px; }
::-webkit-scrollbar-thumb:hover { background: #f97316; }
</style>
""", unsafe_allow_html=True)

# ─── PLOTLY THEME ─────────────────────────────────────────────────────────────
PLOT_THEME = dict(
    paper_bgcolor="#0d1117",
    plot_bgcolor="#161b22",
    font=dict(color="#c9d1d9", family="Rajdhani"),
    xaxis=dict(gridcolor="#21262d", zerolinecolor="#30363d"),
    yaxis=dict(gridcolor="#21262d", zerolinecolor="#30363d"),
    margin=dict(l=20, r=20, t=40, b=20),
)
COLORS = ["#f97316","#fb923c","#fdba74","#fcd34d","#34d399","#60a5fa","#a78bfa","#f472b6","#94a3b8","#38bdf8"]

# ─── SYNTHETIC DATA ───────────────────────────────────────────────────────────
@st.cache_data
def generate_data():
    random.seed(42)
    np.random.seed(42)

    teams = [
        "Mumbai Indians","Chennai Super Kings","Royal Challengers Bangalore",
        "Kolkata Knight Riders","Delhi Capitals","Sunrisers Hyderabad",
        "Rajasthan Royals","Punjab Kings","Gujarat Titans","Lucknow Super Giants"
    ]
    venues = [
        "Wankhede Stadium, Mumbai","M. A. Chidambaram Stadium, Chennai",
        "Eden Gardens, Kolkata","Feroz Shah Kotla, Delhi",
        "M. Chinnaswamy Stadium, Bangalore","Rajiv Gandhi Stadium, Hyderabad",
        "Sawai Mansingh Stadium, Jaipur","Punjab Cricket Association, Mohali",
        "Narendra Modi Stadium, Ahmedabad","BRSABV Ekana Stadium, Lucknow"
    ]
    batsmen = [
        "V. Kohli","R. Sharma","S. Dhawan","D. Warner","K. Pollard",
        "A. Russell","S. Yadav","H. Pandya","K.L. Rahul","A. de Villiers",
        "G. Maxwell","J. Buttler","S. Iyer","R. Pant","F. du Plessis",
        "D. Padikkal","W. Saha","Q. de Kock","M. Stoinis","N. Pooran"
    ]
    bowlers = [
        "J. Bumrah","D. Chahar","Y. Chahal","R. Ashwin","B. Kumar",
        "M. Shami","K. Rabada","T. Boult","P. Chawla","S. Thakur",
        "H. Natarajan","A. Nortje","M. Siraj","W. Sundar","R. Bishnoi",
        "A. Mishra","D. Kulkarni","S. Mavi","U. Yadav","V. Chakravarthy"
    ]
    seasons = list(range(2010, 2024))

    # ── Matches ──
    matches = []
    match_id = 1
    for season in seasons:
        n_matches = random.randint(56, 74)
        for _ in range(n_matches):
            t1, t2 = random.sample(teams, 2)
            toss_winner = random.choice([t1, t2])
            toss_decision = random.choice(["bat", "field"])
            venue = random.choice(venues)
            winner = random.choices([t1, t2], weights=[55, 45])[0]
            win_by_runs = random.randint(0, 80) if random.random() > 0.4 else 0
            win_by_wickets = random.randint(1, 10) if win_by_runs == 0 else 0
            pom = random.choice(batsmen + bowlers)
            matches.append({
                "match_id": match_id, "season": season,
                "team1": t1, "team2": t2,
                "toss_winner": toss_winner, "toss_decision": toss_decision,
                "venue": venue, "winner": winner,
                "win_by_runs": win_by_runs, "win_by_wickets": win_by_wickets,
                "player_of_match": pom
            })
            match_id += 1

    matches_df = pd.DataFrame(matches)

    # ── Deliveries ──
    deliveries = []
    for _, match in matches_df.iterrows():
        teams_in_match = [match["team1"], match["team2"]]
        for inning in [1, 2]:
            batting_team = teams_in_match[inning - 1]
            bowling_team = teams_in_match[2 - inning]
            bat_players = random.sample(batsmen, 11)
            bowl_players = random.sample(bowlers, 7)
            over_count = random.randint(15, 20)
            for over in range(over_count):
                bowler = bowl_players[over % len(bowl_players)]
                balls = random.randint(4, 8)
                for ball in range(1, balls + 1):
                    batter = bat_players[min(over // 2, 10)]
                    runs = random.choices([0,1,2,3,4,6], weights=[35,30,12,3,12,8])[0]
                    extra = random.choices([0,1], weights=[90,10])[0]
                    is_wicket = 1 if random.random() < 0.045 else 0
                    deliveries.append({
                        "match_id": match["match_id"],
                        "season": match["season"],
                        "inning": inning,
                        "batting_team": batting_team,
                        "bowling_team": bowling_team,
                        "batter": batter,
                        "bowler": bowler,
                        "batsman_runs": runs,
                        "extra_runs": extra,
                        "total_runs": runs + extra,
                        "is_wicket": is_wicket,
                        "over": over + 1,
                        "ball": ball,
                    })

    deliveries_df = pd.DataFrame(deliveries)
    return matches_df, deliveries_df

matches_df, deliveries_df = generate_data()

# ─── SIDEBAR ──────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="text-align:center;padding:16px 0 20px;">
        <div style="font-size:2rem;">🏏</div>
        <div style="font-family:'Orbitron',monospace;font-size:0.95rem;color:#fff;letter-spacing:2px;margin-top:6px;">IPL <span style="color:#f97316;">ANALYTICS</span></div>
        <div style="font-family:'Share Tech Mono',monospace;font-size:0.62rem;color:#8b949e;letter-spacing:3px;margin-top:4px;">// 2010 – 2023</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("**📅 FILTER BY SEASON**")
    seasons_all = sorted(matches_df["season"].unique())
    selected_seasons = st.multiselect("", seasons_all, default=seasons_all, label_visibility="collapsed")

    st.markdown("**🏟️ FILTER BY TEAM**")
    teams_all = sorted(set(matches_df["team1"].tolist() + matches_df["team2"].tolist()))
    selected_teams = st.multiselect("", teams_all, default=teams_all, label_visibility="collapsed")

    st.markdown("---")
    st.markdown("""
    <div style="font-family:'Share Tech Mono',monospace;font-size:0.65rem;color:#8b949e;text-align:center;letter-spacing:2px;">
        Built by<br>
        <a href="https://github.com/sriramsai18" style="color:#f97316;text-decoration:none;">Sriram Sai Laggisetti</a>
    </div>
    """, unsafe_allow_html=True)

# ─── FILTER DATA ──────────────────────────────────────────────────────────────
mdf = matches_df[
    (matches_df["season"].isin(selected_seasons)) &
    (matches_df["team1"].isin(selected_teams) | matches_df["team2"].isin(selected_teams))
].copy()

ddf = deliveries_df[deliveries_df["match_id"].isin(mdf["match_id"])].copy()

# ─── HEADER ───────────────────────────────────────────────────────────────────
st.markdown("""
<div class="app-header">
    <div class="app-title">🏏 IPL <span>DATA ANALYSIS</span></div>
    <div class="app-sub">// INDIAN PREMIER LEAGUE · COMPREHENSIVE CRICKET INSIGHTS · 2010–2023</div>
</div>
""", unsafe_allow_html=True)

# ─── KPI ROW ──────────────────────────────────────────────────────────────────
total_matches  = len(mdf)
total_runs     = ddf["batsman_runs"].sum()
total_wickets  = ddf["is_wicket"].sum()
total_sixes    = (ddf["batsman_runs"] == 6).sum()
total_fours    = (ddf["batsman_runs"] == 4).sum()
avg_match_runs = round(ddf.groupby("match_id")["total_runs"].sum().mean(), 1)

st.markdown(f"""
<div class="kpi-grid">
    <div class="kpi-box"><div class="kpi-num">{total_matches:,}</div><div class="kpi-lbl">Matches</div></div>
    <div class="kpi-box"><div class="kpi-num">{total_runs:,}</div><div class="kpi-lbl">Total Runs</div></div>
    <div class="kpi-box"><div class="kpi-num">{total_wickets:,}</div><div class="kpi-lbl">Wickets</div></div>
    <div class="kpi-box"><div class="kpi-num">{total_sixes:,}</div><div class="kpi-lbl">Sixes</div></div>
    <div class="kpi-box"><div class="kpi-num">{total_fours:,}</div><div class="kpi-lbl">Fours</div></div>
    <div class="kpi-box"><div class="kpi-num">{avg_match_runs}</div><div class="kpi-lbl">Avg Match Runs</div></div>
</div>
""", unsafe_allow_html=True)

st.markdown('<hr class="glow-div">', unsafe_allow_html=True)

# ─── TABS ─────────────────────────────────────────────────────────────────────
tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
    "🏆 Teams", "🏏 Batsmen", "🎯 Bowlers",
    "🪙 Toss", "🏟️ Venues", "📈 Seasons", "⭐ Player of Match"
])

# ══════════════════════════════════════════════════════════
# TAB 1 — TEAM PERFORMANCE
# ══════════════════════════════════════════════════════════
with tab1:
    st.markdown('<div class="sec-tag">// TEAM STATS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">TEAM PERFORMANCE & WIN RATES</div>', unsafe_allow_html=True)

    wins = mdf["winner"].value_counts().reset_index()
    wins.columns = ["Team", "Wins"]

    played = pd.concat([mdf["team1"], mdf["team2"]]).value_counts().reset_index()
    played.columns = ["Team", "Played"]

    team_stats = wins.merge(played, on="Team")
    team_stats["Win Rate (%)"] = (team_stats["Wins"] / team_stats["Played"] * 100).round(1)
    team_stats["Losses"] = team_stats["Played"] - team_stats["Wins"]
    team_stats = team_stats.sort_values("Win Rate (%)", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(team_stats, x="Win Rate (%)", y="Team", orientation="h",
                     color="Win Rate (%)", color_continuous_scale=["#1e3a2f","#f97316"],
                     title="Win Rate by Team (%)")
        fig.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=400)
        fig.update_traces(marker_line_width=0)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.bar(team_stats.head(8), x="Team", y=["Wins","Losses"],
                      barmode="stack", title="Wins vs Losses",
                      color_discrete_map={"Wins":"#f97316","Losses":"#374151"})
        fig2.update_layout(**PLOT_THEME, height=400)
        st.plotly_chart(fig2, use_container_width=True)

    # team runs scored
    team_runs = ddf.groupby("batting_team")["batsman_runs"].sum().reset_index()
    team_runs.columns = ["Team","Total Runs"]
    team_runs = team_runs.sort_values("Total Runs", ascending=False)

    fig3 = px.bar(team_runs, x="Team", y="Total Runs",
                  color="Total Runs", color_continuous_scale=["#1e3a2f","#f97316"],
                  title="Total Runs Scored by Each Team")
    fig3.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=350)
    st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(
        team_stats[["Team","Played","Wins","Losses","Win Rate (%)"]].reset_index(drop=True),
        use_container_width=True, hide_index=True
    )

# ══════════════════════════════════════════════════════════
# TAB 2 — BATSMEN
# ══════════════════════════════════════════════════════════
with tab2:
    st.markdown('<div class="sec-tag">// BATTING STATS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">TOP BATSMEN</div>', unsafe_allow_html=True)

    bat_stats = ddf.groupby("batter").agg(
        Runs=("batsman_runs","sum"),
        Balls=("batsman_runs","count"),
        Fours=("batsman_runs", lambda x: (x==4).sum()),
        Sixes=("batsman_runs", lambda x: (x==6).sum()),
        Innings=("match_id","nunique"),
    ).reset_index()
    bat_stats["Strike Rate"] = (bat_stats["Runs"] / bat_stats["Balls"] * 100).round(1)
    bat_stats["Avg"] = (bat_stats["Runs"] / bat_stats["Innings"]).round(1)
    bat_stats = bat_stats.sort_values("Runs", ascending=False)

    top_n = st.slider("Show Top N Batsmen", 5, 20, 10)
    top_bat = bat_stats.head(top_n)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(top_bat, x="Runs", y="batter", orientation="h",
                     color="Strike Rate", color_continuous_scale=["#1e3a2f","#f97316"],
                     title=f"Top {top_n} Batsmen by Runs")
        fig.update_layout(**PLOT_THEME, coloraxis_showscale=True, height=420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.scatter(top_bat, x="Strike Rate", y="Avg", size="Runs",
                          color="Runs", text="batter",
                          color_continuous_scale=["#1e3a2f","#f97316"],
                          title="Strike Rate vs Average")
        fig2.update_traces(textposition="top center", textfont_size=9)
        fig2.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=420)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig3 = px.bar(top_bat, x="batter", y="Sixes",
                      color="Sixes", color_continuous_scale=["#1e3a2f","#f97316"],
                      title=f"Top {top_n} Six Hitters")
        fig3.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=320)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        fig4 = px.bar(top_bat, x="batter", y="Fours",
                      color="Fours", color_continuous_scale=["#1e3a2f","#f97316"],
                      title=f"Top {top_n} Four Hitters")
        fig4.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=320)
        st.plotly_chart(fig4, use_container_width=True)

    st.dataframe(
        bat_stats.head(20).rename(columns={"batter":"Batsman"}).reset_index(drop=True),
        use_container_width=True, hide_index=True
    )

# ══════════════════════════════════════════════════════════
# TAB 3 — BOWLERS
# ══════════════════════════════════════════════════════════
with tab3:
    st.markdown('<div class="sec-tag">// BOWLING STATS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">TOP BOWLERS</div>', unsafe_allow_html=True)

    bowl_stats = ddf.groupby("bowler").agg(
        Wickets=("is_wicket","sum"),
        Runs_Given=("total_runs","sum"),
        Balls=("total_runs","count"),
        Matches=("match_id","nunique"),
    ).reset_index()
    bowl_stats["Economy"] = (bowl_stats["Runs_Given"] / (bowl_stats["Balls"]/6)).round(2)
    bowl_stats["Avg"] = (bowl_stats["Runs_Given"] / bowl_stats["Wickets"].replace(0,1)).round(1)
    bowl_stats = bowl_stats[bowl_stats["Wickets"] > 0].sort_values("Wickets", ascending=False)

    top_n_b = st.slider("Show Top N Bowlers", 5, 20, 10)
    top_bowl = bowl_stats.head(top_n_b)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(top_bowl, x="Wickets", y="bowler", orientation="h",
                     color="Economy", color_continuous_scale=["#f97316","#1e3a2f"],
                     title=f"Top {top_n_b} Bowlers by Wickets")
        fig.update_layout(**PLOT_THEME, coloraxis_showscale=True, height=420)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.scatter(top_bowl, x="Economy", y="Wickets", size="Matches",
                          color="Wickets", text="bowler",
                          color_continuous_scale=["#1e3a2f","#f97316"],
                          title="Economy vs Wickets")
        fig2.update_traces(textposition="top center", textfont_size=9)
        fig2.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=420)
        st.plotly_chart(fig2, use_container_width=True)

    fig3 = px.bar(top_bowl, x="bowler", y=["Wickets","Economy"],
                  barmode="group", title="Wickets vs Economy Rate",
                  color_discrete_map={"Wickets":"#f97316","Economy":"#60a5fa"})
    fig3.update_layout(**PLOT_THEME, height=340)
    st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(
        bowl_stats.head(20).rename(columns={"bowler":"Bowler","Runs_Given":"Runs Given"}).reset_index(drop=True),
        use_container_width=True, hide_index=True
    )

# ══════════════════════════════════════════════════════════
# TAB 4 — TOSS ANALYSIS
# ══════════════════════════════════════════════════════════
with tab4:
    st.markdown('<div class="sec-tag">// TOSS IMPACT</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">TOSS ANALYSIS</div>', unsafe_allow_html=True)

    mdf["toss_match_winner"] = mdf["toss_winner"] == mdf["winner"]
    toss_win_pct = mdf["toss_match_winner"].mean() * 100

    col1, col2, col3 = st.columns(3)
    with col1:
        fig = px.pie(mdf["toss_decision"].value_counts().reset_index(),
                     values="count", names="toss_decision",
                     title="Toss Decision — Bat vs Field",
                     color_discrete_sequence=["#f97316","#60a5fa"])
        fig.update_layout(**PLOT_THEME, height=320)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        toss_outcome = pd.DataFrame({
            "Outcome": ["Won Toss & Match","Won Toss, Lost Match"],
            "Count": [mdf["toss_match_winner"].sum(),
                      (~mdf["toss_match_winner"]).sum()]
        })
        fig2 = px.pie(toss_outcome, values="Count", names="Outcome",
                      title=f"Toss Win → Match Win? ({toss_win_pct:.1f}%)",
                      color_discrete_sequence=["#f97316","#374151"])
        fig2.update_layout(**PLOT_THEME, height=320)
        st.plotly_chart(fig2, use_container_width=True)

    with col3:
        dec_win = mdf.groupby(["toss_decision","toss_match_winner"]).size().reset_index(name="Count")
        fig3 = px.bar(dec_win, x="toss_decision", y="Count",
                      color="toss_match_winner", barmode="group",
                      title="Decision vs Match Outcome",
                      color_discrete_map={True:"#f97316", False:"#374151"},
                      labels={"toss_match_winner":"Won Match"})
        fig3.update_layout(**PLOT_THEME, height=320)
        st.plotly_chart(fig3, use_container_width=True)

    toss_by_team = mdf.groupby("toss_winner").apply(
        lambda x: pd.Series({
            "Toss Wins": len(x),
            "Match Wins after Toss": x["toss_match_winner"].sum(),
            "Win Rate (%)": round(x["toss_match_winner"].mean()*100, 1)
        })
    ).reset_index().sort_values("Win Rate (%)", ascending=False)

    fig4 = px.bar(toss_by_team, x="toss_winner", y="Win Rate (%)",
                  color="Win Rate (%)", color_continuous_scale=["#1e3a2f","#f97316"],
                  title="Toss Win → Match Win Rate by Team")
    fig4.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=350)
    st.plotly_chart(fig4, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 5 — VENUES
# ══════════════════════════════════════════════════════════
with tab5:
    st.markdown('<div class="sec-tag">// VENUE STATS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">VENUE / STADIUM ANALYSIS</div>', unsafe_allow_html=True)

    venue_matches = mdf["venue"].value_counts().reset_index()
    venue_matches.columns = ["Venue","Matches"]

    venue_runs = ddf.merge(mdf[["match_id","venue"]], on="match_id")
    venue_avg  = venue_runs.groupby("venue")["total_runs"].sum().reset_index()
    venue_avg.columns = ["Venue","Total Runs"]
    venue_avg  = venue_avg.merge(venue_matches, on="Venue")
    venue_avg["Avg Runs/Match"] = (venue_avg["Total Runs"] / venue_avg["Matches"]).round(1)
    venue_avg  = venue_avg.sort_values("Avg Runs/Match", ascending=False)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(venue_matches.head(10), x="Matches", y="Venue", orientation="h",
                     color="Matches", color_continuous_scale=["#1e3a2f","#f97316"],
                     title="Most Matches Hosted")
        fig.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=400)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.bar(venue_avg.head(10), x="Avg Runs/Match", y="Venue", orientation="h",
                      color="Avg Runs/Match", color_continuous_scale=["#1e3a2f","#f97316"],
                      title="Highest Scoring Venues")
        fig2.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=400)
        st.plotly_chart(fig2, use_container_width=True)

    # Venue win by bat/field
    venue_toss = mdf.groupby(["venue","toss_decision"]).size().reset_index(name="Count")
    fig3 = px.bar(venue_toss, x="venue", y="Count", color="toss_decision",
                  barmode="stack", title="Toss Decision by Venue",
                  color_discrete_map={"bat":"#f97316","field":"#60a5fa"})
    fig3.update_layout(**PLOT_THEME, height=350)
    fig3.update_xaxes(tickangle=30)
    st.plotly_chart(fig3, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 6 — SEASONS
# ══════════════════════════════════════════════════════════
with tab6:
    st.markdown('<div class="sec-tag">// SEASON TRENDS</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">SEASON-WISE ANALYSIS</div>', unsafe_allow_html=True)

    season_matches = mdf.groupby("season").size().reset_index(name="Matches")
    season_runs    = ddf.groupby("season")["batsman_runs"].sum().reset_index(name="Runs")
    season_sixes   = ddf[ddf["batsman_runs"]==6].groupby("season").size().reset_index(name="Sixes")
    season_wkts    = ddf.groupby("season")["is_wicket"].sum().reset_index(name="Wickets")

    season_all = season_matches.merge(season_runs,"left","season")\
                               .merge(season_sixes,"left","season")\
                               .merge(season_wkts,"left","season")
    season_all["Avg Runs/Match"] = (season_all["Runs"] / season_all["Matches"]).round(1)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.line(season_all, x="season", y="Matches", markers=True,
                      title="Matches Per Season",
                      color_discrete_sequence=["#f97316"])
        fig.update_layout(**PLOT_THEME, height=320)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.line(season_all, x="season", y="Avg Runs/Match", markers=True,
                       title="Average Runs Per Match by Season",
                       color_discrete_sequence=["#60a5fa"])
        fig2.update_layout(**PLOT_THEME, height=320)
        st.plotly_chart(fig2, use_container_width=True)

    col3, col4 = st.columns(2)
    with col3:
        fig3 = px.bar(season_all, x="season", y="Sixes",
                      color="Sixes", color_continuous_scale=["#1e3a2f","#f97316"],
                      title="Sixes Hit Per Season")
        fig3.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=320)
        st.plotly_chart(fig3, use_container_width=True)

    with col4:
        fig4 = px.line(season_all, x="season", y="Wickets", markers=True,
                       title="Wickets Per Season",
                       color_discrete_sequence=["#34d399"])
        fig4.update_layout(**PLOT_THEME, height=320)
        st.plotly_chart(fig4, use_container_width=True)

    # Team wins per season heatmap
    season_team_wins = mdf.groupby(["season","winner"]).size().reset_index(name="Wins")
    pivot = season_team_wins.pivot(index="winner", columns="season", values="Wins").fillna(0)
    fig5 = px.imshow(pivot, color_continuous_scale=["#0d1117","#f97316"],
                     title="Team Wins Heatmap by Season",
                     labels=dict(x="Season", y="Team", color="Wins"))
    fig5.update_layout(**PLOT_THEME, height=400)
    st.plotly_chart(fig5, use_container_width=True)

# ══════════════════════════════════════════════════════════
# TAB 7 — PLAYER OF THE MATCH
# ══════════════════════════════════════════════════════════
with tab7:
    st.markdown('<div class="sec-tag">// PLAYER OF MATCH</div>', unsafe_allow_html=True)
    st.markdown('<div class="sec-head">PLAYER OF THE MATCH AWARDS</div>', unsafe_allow_html=True)

    pom = mdf["player_of_match"].value_counts().reset_index()
    pom.columns = ["Player","Awards"]

    top_pom = st.slider("Show Top N Players", 5, 20, 15)

    col1, col2 = st.columns(2)
    with col1:
        fig = px.bar(pom.head(top_pom), x="Awards", y="Player", orientation="h",
                     color="Awards", color_continuous_scale=["#1e3a2f","#f97316"],
                     title=f"Top {top_pom} Player of the Match Winners")
        fig.update_layout(**PLOT_THEME, coloraxis_showscale=False, height=460)
        st.plotly_chart(fig, use_container_width=True)

    with col2:
        fig2 = px.pie(pom.head(10), values="Awards", names="Player",
                      title="Top 10 POM Share",
                      color_discrete_sequence=COLORS)
        fig2.update_layout(**PLOT_THEME, height=460)
        st.plotly_chart(fig2, use_container_width=True)

    # POM awards per season
    pom_season = mdf.groupby(["season","player_of_match"]).size().reset_index(name="Awards")
    top_players = pom.head(6)["Player"].tolist()
    pom_top = pom_season[pom_season["player_of_match"].isin(top_players)]

    fig3 = px.line(pom_top, x="season", y="Awards", color="player_of_match",
                   markers=True, title="POM Awards Per Season — Top 6 Players",
                   color_discrete_sequence=COLORS)
    fig3.update_layout(**PLOT_THEME, height=360)
    st.plotly_chart(fig3, use_container_width=True)

    st.dataframe(pom.head(20).reset_index(drop=True),
                 use_container_width=True, hide_index=True)
