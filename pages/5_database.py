import streamlit as st
import pandas as pd
from data_manager import get_mechs, get_pilots, get_teams

st.set_page_config(page_title="データ名鑑", page_icon="📖", layout="wide")

mechs = get_mechs()
pilots = get_pilots()
teams = get_teams()
team_keys = list(teams.keys())

# ==========================================
# 1. 最上部：チーム選択 (◀ チーム名 ▶)
# ==========================================
if "db_t_idx" not in st.session_state:
    st.session_state.db_t_idx = 0

c_t_prev, c_t_name, c_t_next = st.columns([1, 6, 1])
with c_t_prev:
    if st.button("◀ 前のチーム", use_container_width=True):
        st.session_state.db_t_idx = (st.session_state.db_t_idx - 1) % len(team_keys)
        st.rerun()
with c_t_name:
    curr_team_name = team_keys[st.session_state.db_t_idx]
    st.markdown(f"<h2 style='text-align: center; margin: 0;'>🚩 {curr_team_name}</h2>", unsafe_allow_html=True)
with c_t_next:
    if st.button("次のチーム ▶", use_container_width=True):
        st.session_state.db_t_idx = (st.session_state.db_t_idx + 1) % len(team_keys)
        st.rerun()

st.divider()

# ==========================================
# 2. 右上：メック / パイロット 切り替えボタン
# ==========================================
_, col_mode = st.columns([3, 1])
with col_mode:
    view_mode = st.radio("表示カテゴリ", ["👨‍✈️ パイロット", "🤖 メック"], horizontal=True, label_visibility="collapsed")

# 左右2分割レイアウト（左：詳細カード / 右：一覧リスト）
col_left, col_right = st.columns([2.2, 1.0])

# =========================================================================
# 【モードA】👨‍✈️ パイロット画面（ご提示のワイヤーフレームそのまま！）
# =========================================================================
if view_mode == "👨‍✈️ パイロット":
    # 選択中チームに所属するパイロットを抽出
    team_pilots = [k for k, p in pilots.items() if p.get("team") == curr_team_name]
    if not team_pilots:
        team_pilots = list(pilots.keys())  # 所属がいない場合は全パイロット表示

    # 【右側：パイロット名一覧】
    with col_right:
        st.markdown("#### 📋 所属パイロット一覧")
        selected_p_name = st.radio(
            "パイロット選択",
            team_pilots,
            index=0,
            label_visibility="collapsed"
        )

    # 【左側：詳細表示エリア】
    with col_left:
        p = pilots[selected_p_name]
        
        # ◀ パイロット名 ▶ ヘッダー
        st.markdown(f"### 🎖️ **{p.get('name', selected_p_name)}**  *(コールサイン: {p.get('callsign', '-')})*")
        st.caption(f"所属: {p.get('team', '-')} ｜ 🧠 AIタイプ: **{p.get('ai', '標準バランス型')}** ｜ 特殊スキル: **{p.get('skills', 'なし')}**")

        # 中段：【顔画像】 と 【折れ線グラフ】 を横並び！
        c_img, c_graph = st.columns([1, 1.2])
        
        with c_img:
            # 選手顔画像枠（スタイリッシュなプレースホルダー）
            st.markdown(
                f"""
                <div style="
                    border: 2px dashed #4CAF50; border-radius: 12px; height: 220px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(76, 175, 80, 0.05); text-align: center;
                ">
                    <span style="font-size: 55px;">👨‍✈️</span>
                    <b style="font-size: 16px; margin-top: 5px;">{p.get('name', selected_p_name)}</b>
                    <span style="font-size: 12px; color: gray;">[ 選手顔画像エリア ]</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_graph:
            # ステータスの折れ線グラフ！
            st.markdown("**📈 潜在能力チャート (1〜10)**")
            radar_df = pd.DataFrame({
                "能力値": [
                    p.get("stat_s", 5),
                    p.get("stat_m", 5),
                    p.get("stat_l", 5),
                    p.get("tech", 5),
                    p.get("mentality", 5)
                ]
            }, index=["近距離", "中距離", "遠距離", "テクニック", "メンタル"])
            st.line_chart(radar_df, height=190)

        st.write("")
        st.markdown("#### 📊 各種ステータス詳細")
        
        # 能力バー
        cs1, cs2 = st.columns(2)
        with cs1:
            st.write(f"🎯 **近距離適性**: {p.get('stat_s', 5)} / 10")
            st.progress(p.get("stat_s", 5) / 10.0)
            st.write(f"🎯 **中距離適性**: {p.get('stat_m', 5)} / 10")
            st.progress(p.get("stat_m", 5) / 10.0)
            st.write(f"🎯 **遠距離適性**: {p.get('stat_l', 5)} / 10")
            st.progress(p.get("stat_l", 5) / 10.0)
        with cs2:
            st.write(f"🕹️ **テクニック (操縦)**: {p.get('tech', 5)} / 10")
            st.progress(p.get("tech", 5) / 10.0)
            st.write(f"🔥 **メンタリティ (精神)**: {p.get('mentality', 5)} / 10")
            st.progress(p.get("mentality", 5) / 10.0)

        # 公式戦績ブロック
        with st.container(border=True):
            r1, r2, r3, r4 = st.columns(4)
            r1.metric("通算撃破数", f"{p.get('kills', 0)} 機")
            r2.metric("近命中率", f"{p.get('acc_s', 0.0)}%")
            r3.metric("中命中率", f"{p.get('acc_m', 0.0)}%")
            r4.metric("遠命中率", f"{p.get('acc_l', 0.0)}%")

# =========================================================================
# 【モードB】🤖 メック画面（同じ黄金レイアウト！）
# =========================================================================
else:
    # 選択中チームのロースターメックを抽出
    curr_t_data = teams.get(curr_team_name, {})
    team_mech_names = curr_t_data.get("roster", [])
    if not team_mech_names:
        team_mech_names = list(mechs.keys())

    # 【右側：メック名一覧】
    with col_right:
        st.markdown("#### 📋 所属メック一覧")
        selected_m_name = st.radio(
            "メック選択",
            team_mech_names,
            index=0,
            label_visibility="collapsed"
        )

    # 【左側：詳細表示エリア】
    with col_left:
        m = mechs.get(selected_m_name, {})
        
        st.markdown(f"### 🤖 **{selected_m_name}**  *(ロール: {m.get('role', 'Brawler')})*")
        st.caption(f"型式: {m.get('model', '-')} ｜ 戦力コスト: **{m.get('pv', 35)} pt** ｜ 重量: **{m.get('weight', 60)}t**")

        c_m_img, c_m_graph = st.columns([1, 1.2])
        
        with c_m_img:
            # メック写真枠
            st.markdown(
                f"""
                <div style="
                    border: 2px dashed #2196F3; border-radius: 12px; height: 220px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(33, 150, 243, 0.05); text-align: center;
                ">
                    <span style="font-size: 55px;">🤖</span>
                    <b style="font-size: 16px; margin-top: 5px;">{selected_m_name}</b>
                    <span style="font-size: 12px; color: gray;">[ 機体画像エリア ]</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_m_graph:
            # 火力・スペックの折れ線グラフ！
            st.markdown("**📈 マシンスペック・チャート**")
            mech_chart_df = pd.DataFrame({
                "スペック": [
                    m.get("dmg_s", 2),
                    m.get("dmg_m", 2),
                    m.get("dmg_l", 1),
                    m.get("armor", 5),
                    m.get("hs", 2),
                    m.get("mv", 8)
                ]
            }, index=["近火力", "中火力", "遠火力", "装甲値", "排熱HS", "移動力"])
            st.line_chart(mech_chart_df, height=190)

        st.write("")
        st.markdown("#### 🛡️ 機体スペック・耐久データ")
        
        with st.container(border=True):
            s1, s2, s3, s4, s5 = st.columns(5)
            s1.metric("総耐久 (TA)", f"{m.get('armor', 5) + m.get('structure', 5)} pt")
            s2.metric("装甲 (A)", m.get("armor", 5))
            s3.metric("内部 (S)", m.get("structure", 5))
            s4.metric("回避 (TMM)", f"+{m.get('tmm', 1)}")
            jump_str = f"{m.get('jump', 0)}\"j" if m.get("jump", 0) > 0 else "-"
            s5.metric("ジャンプ", jump_str)

        st.markdown("#### 🎯 装備特殊スキル")
        skills = m.get("skills", [])
        if skills:
            st.write(" ｜ ".join([f"✨ **{s}**" for s in skills]))
        else:
            st.caption("特殊装備なし")