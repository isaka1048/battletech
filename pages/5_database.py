import streamlit as st
import pandas as pd
import math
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

col_left, col_right = st.columns([2.2, 1.0])

# --- 五角形レーダーチャートを描く関数（SVG描画・追加ライブラリ不要！） ---
def render_pentagon_radar(scores, labels, color="#4CAF50"):
    """
    scores: 5つのスコア（0.0 〜 1.0 に正規化された値）
    labels: 5つの項目名
    """
    cx, cy, r = 110, 110, 80
    angles = [-math.pi / 2 + (2 * math.pi * i / 5) for i in range(5)]
    
    # 背景の五角形（グリッド線）
    bg_polygons = ""
    for level in [0.2, 0.4, 0.6, 0.8, 1.0]:
        pts = [f"{cx + r * level * math.cos(a):.1f},{cy + r * level * math.sin(a):.1f}" for a in angles]
        bg_polygons += f'<polygon points="{" ".join(pts)}" fill="none" stroke="rgba(128,128,128,0.25)" stroke-width="1"/>'
        
    # 軸の線
    axes = "".join([f'<line x1="{cx}" y1="{cy}" x2="{cx + r * math.cos(a):.1f}" y2="{cy + r * math.sin(a):.1f}" stroke="rgba(128,128,128,0.3)" stroke-width="1"/>' for a in angles])
    
    # データの五角形
    data_pts = [f"{cx + r * max(0.1, min(1.0, s)) * math.cos(a):.1f},{cy + r * max(0.1, min(1.0, s)) * math.sin(a):.1f}" for s, a in zip(scores, angles)]
    data_polygon = f'<polygon points="{" ".join(data_pts)}" fill="{color}" fill-opacity="0.35" stroke="{color}" stroke-width="2.5"/>'
    
    # ラベル文字
    label_svg = ""
    for a, lbl in zip(angles, labels):
        lx = cx + (r + 18) * math.cos(a)
        ly = cy + (r + 18) * math.sin(a)
        label_svg += f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="11" fill="currentColor" text-anchor="middle" dominant-baseline="central" font-weight="bold">{lbl}</text>'
        
    svg_code = f'''
    <div style="display:flex; justify-content:center; align-items:center;">
        <svg width="230" height="230" viewBox="0 0 220 220">
            {bg_polygons}
            {axes}
            {data_polygon}
            {label_svg}
        </svg>
    </div>
    '''
    return svg_code


# =========================================================================
# 【モードA】👨‍✈️ パイロット画面（反転レーダーチャート搭載！）
# =========================================================================
if view_mode == "👨‍✈️ パイロット":
    team_pilots = [k for k, p in pilots.items() if p.get("team") == curr_team_name]
    if not team_pilots:
        team_pilots = list(pilots.keys())

    # 【右側：パイロット名一覧】
    with col_right:
        st.markdown("#### 📋 所属パイロット一覧")
        selected_p_name = st.radio("パイロット選択", team_pilots, index=0, label_visibility="collapsed")

    # 【左側：詳細表示エリア】
    with col_left:
        p = pilots[selected_p_name]
        st.markdown(f"### 🎖️ **{p.get('name', selected_p_name)}**  *(コールサイン: {p.get('callsign', '-')})*")
        st.caption(f"所属: {p.get('team', '-')} ｜ 🧠 AIタイプ: **{p.get('ai', '標準バランス型')}** ｜ 特殊スキル: **{p.get('skills', 'なし')}**")

        c_img, c_graph = st.columns([1, 1.3])
        
        with c_img:
            st.markdown(
                f"""
                <div style="
                    border: 2px dashed #4CAF50; border-radius: 12px; height: 230px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(76, 175, 80, 0.05); text-align: center;
                ">
                    <span style="font-size: 55px;">👨‍✈️</span>
                    <b style="font-size: 16px; margin-top: 5px;">{p.get('name', selected_p_name)}</b>
                    <span style="font-size: 11px; color: gray;">[ 選手顔画像エリア ]</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_graph:
            # 🚀 ここが神技！「1(最強) 〜 6(最低)」を反転させて五角形レーダーに変換！
            # 計算式: (7 - 値) / 6.0 ➡️ 1のときは 6/6 で MAX(1.0)、6のときは 1/6 で MIN(0.16)！
            raw_s = min(6, p.get("stat_s", 4))
            raw_m = min(6, p.get("stat_m", 4))
            raw_l = min(6, p.get("stat_l", 4))
            raw_tec = min(6, p.get("tech", 4))
            raw_men = min(6, p.get("mentality", 4))
            
            p_scores = [
                (7 - raw_s) / 6.0,
                (7 - raw_m) / 6.0,
                (7 - raw_l) / 6.0,
                (7 - raw_tec) / 6.0,
                (7 - raw_men) / 6.0
            ]
            st.markdown("<p style='text-align: center; font-weight: bold; margin-bottom: 0;'>📈 操縦潜在能力レーダー (外側ほど強い！)</p>", unsafe_allow_html=True)
            st.markdown(render_pentagon_radar(p_scores, ["近距離", "中距離", "遠距離", "技術", "精神"], color="#00E676"), unsafe_allow_html=True)

        st.write("")
        st.markdown("#### 📊 パイロット各種ステータス (※1が最強)")
        
        # 能力バー（ここもバーの長さを反転！数値はそのまま 1〜6 を表示！）
        cs1, cs2 = st.columns(2)
        with cs1:
            st.write(f"🎯 **近距離適性**: **{raw_s}** (1最強-6最低)")
            st.progress((7 - raw_s) / 6.0)
            st.write(f"🎯 **中距離適性**: **{raw_m}** (1最強-6最低)")
            st.progress((7 - raw_m) / 6.0)
            st.write(f"🎯 **遠距離適性**: **{raw_l}** (1最強-6最低)")
            st.progress((7 - raw_l) / 6.0)
        with cs2:
            st.write(f"🕹️ **テクニック (技量)**: **{raw_tec}** (1最強-6最低)")
            st.progress((7 - raw_tec) / 6.0)
            st.write(f"🔥 **メンタリティ (精神)**: **{raw_men}** (1最強-6最低)")
            st.progress((7 - raw_men) / 6.0)

        with st.container(border=True):
            r1, r2, r3, r4 = st.columns(4)
            r1.metric("通算撃破数", f"{p.get('kills', 0)} 機")
            r2.metric("近命中率", f"{p.get('acc_s', 0.0)}%")
            r3.metric("中命中率", f"{p.get('acc_m', 0.0)}%")
            r4.metric("遠命中率", f"{p.get('acc_l', 0.0)}%")

# =========================================================================
# 【モードB】🤖 メック画面
# =========================================================================
else:
    curr_t_data = teams.get(curr_team_name, {})
    team_mech_names = curr_t_data.get("roster", [])
    if not team_mech_names:
        team_mech_names = list(mechs.keys())

    with col_right:
        st.markdown("#### 📋 所属メック一覧")
        selected_m_name = st.radio("メック選択", team_mech_names, index=0, label_visibility="collapsed")

    with col_left:
        m = mechs.get(selected_m_name, {})
        st.markdown(f"### 🤖 **{selected_m_name}**  *(ロール: {m.get('role', 'Brawler')})*")
        st.caption(f"型式: {m.get('model', '-')} ｜ 戦力コスト: **{m.get('pv', 35)} pt** ｜ 重量: **{m.get('weight', 60)}t**")

        c_m_img, c_m_graph = st.columns([1, 1.3])
        with c_m_img:
            st.markdown(
                f"""
                <div style="
                    border: 2px dashed #2196F3; border-radius: 12px; height: 230px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(33, 150, 243, 0.05); text-align: center;
                ">
                    <span style="font-size: 55px;">🤖</span>
                    <b style="font-size: 16px; margin-top: 5px;">{selected_m_name}</b>
                    <span style="font-size: 11px; color: gray;">[ 機体画像エリア ]</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_m_graph:
            # メック用レーダーチャート（近火力、中火力、遠火力、装甲、排熱HS）
            m_scores = [
                m.get("dmg_s", 2) / 6.0,
                m.get("dmg_m", 2) / 6.0,
                m.get("dmg_l", 1) / 6.0,
                m.get("armor", 5) / 10.0,
                m.get("hs", 2) / 6.0
            ]
            st.markdown("<p style='text-align: center; font-weight: bold; margin-bottom: 0;'>📈 マシンスペック・レーダー</p>", unsafe_allow_html=True)
            st.markdown(render_pentagon_radar(m_scores, ["近火力", "中火力", "遠火力", "装甲", "排熱"], color="#00B0FF"), unsafe_allow_html=True)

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