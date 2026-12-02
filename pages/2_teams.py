import streamlit as st
import pandas as pd
import json
import os
from data_manager import get_mechs, get_teams, save_teams

st.set_page_config(page_title="チーム編成", page_icon="🏆", layout="wide")
st.title("🏆 所属チーム管理・ロースター編成")

mechs = get_mechs()
teams = get_teams()
team_keys = list(teams.keys())
TEAM_FILE = "teams.json"

if "team_idx" not in st.session_state:
    st.session_state.team_idx = 0
if "is_new_team" not in st.session_state:
    st.session_state.is_new_team = False

col_t1, col_t2 = st.columns([1, 1.4])

# 【左側：チーム切り替え・編集】
with col_t1:
    st.markdown("#### 🚩 チーム選択・編集")
    
    # ◀ 前 ｜ 次 ▶ コントローラー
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
    
    # 保存処理
    if st.button("💾 このチーム内容を一時保存する", type="primary", use_container_width=True):
        if t_name.strip() == "":
            st.error("チーム名を入力してください！")
        else:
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

# 【右側：ロースター戦力一覧表】
with col_t2:
    if not st.session_state.is_new_team:
        curr_team = teams[team_keys[st.session_state.team_idx]]
        st.markdown(f"#### 📊 『{curr_team['name']}』 所属メック一覧")
        
        roster_data = []
        for m_name in curr_team["roster"]:
            if m_name in mechs:
                m = mechs[m_name]
                roster_data.append({
                    "名称": m.get("name", m_name),
                    "型式": m.get("model", "-"),
                    "ロール": m.get("role", "-"),
                    "PV": m.get("pv", 35),
                    "重量": f"{m.get('weight', '-')}t",
                    "TMM": m.get("tmm", 1),
                    "MV": f"{m.get('mv', 8)}\"",
                    "SL": m.get("dmg_s", "-"),
                    "ML": m.get("dmg_m", "-"),
                    "LL": m.get("dmg_l", "-"),
                    "HS": m.get("hs", 2),
                    "A": m.get("armor", "-"),
                    "S": m.get("structure", "-"),
                    "TA": m.get("armor", 0) + m.get("structure", 0)
                })
        
        if len(roster_data) == 0:
            st.info("機体がまだ登録されていません。左側で配属してください。")
        else:
            df = pd.DataFrame(roster_data)
            s1, s2, s3 = st.columns(3)
            s1.metric("総機体数", f"{len(df)} 機")
            s2.metric("総戦力 (総PV)", f"{df['PV'].sum()} pt")
            s3.metric("総耐久 (総TA)", f"{df['TA'].sum()} pt")
            st.caption("💡 表の見出しをクリックすると好きな順にソートできます！")
            st.dataframe(df, use_container_width=True, hide_index=True)

# ==========================================
# 🚀 持ち帰り・復元機能（新設！）
# ==========================================
st.divider()
c_dl, c_up = st.columns(2)
with c_dl:
    # チームデータのダウンロード！
    json_teams = json.dumps(teams, ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 編集したチームデータを持ち帰る (teams.json)",
        data=json_teams,
        file_name="teams.json",
        mime="application/json",
        use_container_width=True,
        help="出先で編集したチーム内容をファイルとして保存し、自宅のPCに持ち帰ることができます"
    )

with c_up:
    # 持ち帰ったチームデータの読み込み！
    up_team = st.file_uploader("📂 持ち帰ったチームデータを読み込む", type=["json"], label_visibility="collapsed")
    if up_team is not None:
        try:
            loaded_t = json.load(up_team)
            save_teams(loaded_t)
            st.success("チームデータを完全に反映しました！")
            st.rerun()
        except Exception:
            st.error("ファイルの読み込みに失敗しました")