import streamlit as st
import pandas as pd
from data_manager import get_mechs, get_teams, save_teams

st.set_page_config(page_title="チーム編成", page_icon="🏆", layout="wide")
st.title("🏆 所属チーム管理・ロースター編成")

mechs = get_mechs()
teams = get_teams()
team_keys = list(teams.keys())

if "team_idx" not in st.session_state:
    st.session_state.team_idx = 0
if "is_new_team" not in st.session_state:
    st.session_state.is_new_team = False

col_t1, col_t2 = st.columns([1, 1.8])

# 【左側：チーム切り替え・編集】
with col_t1:
    st.markdown("#### 🚩 チーム選択・編集")
    c_prev, c_display, c_next = st.columns([1, 4, 1])
    with c_prev:
        if st.button("◀ 前", use_container_width=True):
            st.session_state.is_new_team = False
            st.session_state.team_idx = (st.session_state.team_idx - 1) % len(team_keys)
            st.rerun()
    with c_display:
        if st.session_state.is_new_team:
            st.info("✨ **【新規チーム作成中】**")
        else:
            current_team_name = team_keys[st.session_state.team_idx]
            st.success(f"🚩 **{current_team_name}** ({st.session_state.team_idx + 1} / {len(team_keys)})")
    with c_next:
        if st.button("次 ▶", use_container_width=True):
            st.session_state.is_new_team = False
            st.session_state.team_idx = (st.session_state.team_idx + 1) % len(team_keys)
            st.rerun()

    if st.button("➕ 新しいチームを新規追加する", use_container_width=True):
        st.session_state.is_new_team = True
        st.rerun()

    st.divider()

    if st.session_state.is_new_team:
        t_name = st.text_input("チーム名を入力:", "")
        t_roster = []
    else:
        current_team_name = team_keys[st.session_state.team_idx]
        t_name = st.text_input("チーム名:", value=teams[current_team_name]["name"])
        t_roster = teams[current_team_name]["roster"]

    selected_mechs = st.multiselect(
        "所属メック（配属する機体をチェック）:",
        options=list(mechs.keys()),
        default=[m for m in t_roster if m in mechs]
    )
    
    if st.button("💾 このチーム内容を保存する", type="primary", use_container_width=True):
        if t_name.strip() != "":
            teams[t_name] = {
                "name": t_name, "roster": selected_mechs,
                "points": teams.get(t_name, {}).get("points", 0),
                "wins": teams.get(t_name, {}).get("wins", 0),
                "losses": teams.get(t_name, {}).get("losses", 0)
            }
            save_teams(teams)
            st.session_state.is_new_team = False
            st.session_state.team_idx = list(teams.keys()).index(t_name)
            st.success(f"チーム『{t_name}』を保存しました！")
            st.rerun()

# 【右側：全ステータス網羅のエクセル風ロースター表！】
with col_t2:
    if not st.session_state.is_new_team:
        curr_team = teams[team_keys[st.session_state.team_idx]]
        st.markdown(f"#### 📊 『{curr_team['name']}』 ロースター戦力一覧")
        
        roster_data = []
        for m_name in curr_team["roster"]:
            if m_name in mechs:
                m = mechs[m_name]
                roster_data.append({
                    "名称": m.get("name", m_name),
                    "型式": m.get("model", "-"),
                    "ロール": m.get("role", "-"),
                    "PV": m.get("pv", 35),
                    "サイズ": m.get("size", "-"),
                    "重量": f"{m.get('weight', '-')}t",
                    "TMM": m.get("tmm", 1),
                    "MV": m.get("mv", "-"),
                    "SL": m.get("dmg_s", "-"),
                    "ML": m.get("dmg_m", "-"),
                    "LL": m.get("dmg_l", "-"),
                    "A": m.get("armor", "-"),
                    "S": m.get("structure", "-"),
                    "TA": m.get("armor", 0) + m.get("structure", 0),
                    "AI": m.get("ai", "標準")
                })
        
        if len(roster_data) == 0:
            st.info("機体がまだ登録されていません。左側で配属してください。")
        else:
            df = pd.DataFrame(roster_data)
            
            s1, s2, s3 = st.columns(3)
            s1.metric("登録機体数", f"{len(df)} 機")
            s2.metric("総戦力 (総PV)", f"{df['PV'].sum()} pt")
            s3.metric("総耐久値 (総TA)", f"{df['TA'].sum()} pt")
            
            st.caption("💡 表の見出しをクリックすると、好きな項目（PV順、LL火力順など）でソートできます！")
            st.dataframe(df, use_container_width=True, hide_index=True)
    else:
        st.info("チームを保存すると、ここにロースター表が表示されます。")
