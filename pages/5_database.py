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
# 🧠 スキルTier加点付き・パイロット総合値計算式
# ==========================================
def get_skill_tier_bonus(skill_text):
    if not skill_text or skill_text == "特になし":
        return 0, "なし"
    text = str(skill_text)
    if any(k in text for k in ["Tier 1", "T1", "狙撃の極意", "絶対零度", "ファントム", "幻影回避", "一撃必殺"]):
        return 12, "Tier 1 (+12)"
    elif any(k in text for k in ["Tier 2", "T2", "精密射撃", "超人的機動", "熱線制御", "エース"]):
        return 8, "Tier 2 (+8)"
    elif any(k in text for k in ["Tier 3", "T3", "幸運児", "Lucky", "鉄の意志", "早撃ち"]):
        return 4, "Tier 3 (+4)"
    else:
        return 2, "Tier 4 (+2)"

def calculate_pilot_ovr(p):
    s_mods = {1: 12, 2: 8, 3: 4, 4: 0, 5: -3, 6: -6}
    m_mods = {1: 18, 2: 12, 3: 6, 4: 0, 5: -5, 6: -10}
    l_mods = {1: 9, 2: 6, 3: 3, 4: 0, 5: -3, 6: -6}
    men_mods = {1: 7, 2: 5, 3: 3, 4: 0, 5: -4, 6: -6}
    tec_mods = {1: 7, 2: 5, 3: 3, 4: 0, 5: -4, 6: -6}
    
    raw_s = min(6, max(1, p.get("stat_s", 4)))
    raw_m = min(6, max(1, p.get("stat_m", 4)))
    raw_l = min(6, max(1, p.get("stat_l", 4)))
    raw_tec = min(6, max(1, p.get("tech", 4)))
    raw_men = min(6, max(1, p.get("mentality", 4)))
    
    base_score = 50
    stat_score = base_score + s_mods[raw_s] + m_mods[raw_m] + l_mods[raw_l] + tec_mods[raw_tec] + men_mods[raw_men]
    skill_bonus, _ = get_skill_tier_bonus(p.get("skills", ""))
    return stat_score + skill_bonus, skill_bonus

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

def render_polygon_radar(scores, labels, color="#4CAF50"):
    n = len(scores)
    cx, cy, r = 120, 120, 80
    angles = [-math.pi / 2 + (2 * math.pi * i / n) for i in range(n)]
    
    bg_polygons = ""
    for level in [0.25, 0.5, 0.75, 1.0]:
        pts = [f"{cx + r * level * math.cos(a):.1f},{cy + r * level * math.sin(a):.1f}" for a in angles]
        bg_polygons += f'<polygon points="{" ".join(pts)}" fill="none" stroke="rgba(128,128,128,0.25)" stroke-width="1"/>'
        
    axes = "".join([f'<line x1="{cx}" y1="{cy}" x2="{cx + r * math.cos(a):.1f}" y2="{cy + r * math.sin(a):.1f}" stroke="rgba(128,128,128,0.3)" stroke-width="1"/>' for a in angles])
    data_pts = [f"{cx + r * max(0.08, min(1.0, s)) * math.cos(a):.1f},{cy + r * max(0.08, min(1.0, s)) * math.sin(a):.1f}" for s, a in zip(scores, angles)]
    data_polygon = f'<polygon points="{" ".join(data_pts)}" fill="{color}" fill-opacity="0.35" stroke="{color}" stroke-width="2.5"/>'
    
    label_svg = ""
    for a, lbl in zip(angles, labels):
        lx = cx + (r + 19) * math.cos(a)
        ly = cy + (r + 19) * math.sin(a)
        label_svg += f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="10.5" fill="currentColor" text-anchor="middle" dominant-baseline="central" font-weight="bold">{lbl}</text>'
        
    return f'''
    <div style="display:flex; justify-content:center; align-items:center;">
        <svg width="250" height="250" viewBox="0 0 240 240">
            {bg_polygons}{axes}{data_polygon}{label_svg}
        </svg>
    </div>
    '''

# =========================================================================
# 【モードA】👨‍✈️ パイロット画面
# =========================================================================
if view_mode == "👨‍✈️ パイロット":
    team_pilots = [k for k, p in pilots.items() if p.get("team") == curr_team_name]
    if not team_pilots:
        team_pilots = list(pilots.keys())

    with col_right:
        st.markdown("#### 📋 所属パイロット一覧")
        selected_p_name = st.radio("パイロット選択", team_pilots, index=0, label_visibility="collapsed")

    with col_left:
        p = pilots[selected_p_name]
        ovr_score, s_bonus = calculate_pilot_ovr(p)
        _, tier_badge_name = get_skill_tier_bonus(p.get("skills", ""))

        st.markdown(f"### 🎖️ **{p.get('name', selected_p_name)}**  *(コールサイン: {p.get('callsign', '-')})*")
        st.caption(f"所属: {p.get('team', '-')} ｜ 🧠 AI: **{p.get('ai', '標準バランス型')}** ｜ 特殊スキル: **{p.get('skills', 'なし')}** `[{tier_badge_name}]`")

        c_img, c_ovr, c_graph = st.columns([1, 0.9, 1.4])
        
        with c_img:
            st.markdown(
                f"""
                <div style="
                    border: 2px dashed #4CAF50; border-radius: 12px; height: 230px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(76, 175, 80, 0.05); text-align: center;
                ">
                    <span style="font-size: 55px;">👨‍✈️</span>
                    <b style="font-size: 15px; margin-top: 5px;">{p.get('name', selected_p_name)}</b>
                    <span style="font-size: 11px; color: gray;">[ 顔画像エリア ]</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_ovr:
            if ovr_score >= 85:
                ovr_color = "#FF1744"
                rank_label = "RANK S (ACE)"
            elif ovr_score >= 75:
                ovr_color = "#FF9100"
                rank_label = "RANK A (MAIN)"
            elif ovr_score >= 65:
                ovr_color = "#00E676"
                rank_label = "RANK B (REGULAR)"
            else:
                ovr_color = "#90A4AE"
                rank_label = "RANK C (ROOKIE)"

            st.markdown(
                f"""
                <div style="
                    border: 2px solid {ovr_color}; border-radius: 12px; height: 230px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(0,0,0,0.15); box-shadow: 0 0 10px {ovr_color}33; text-align: center;
                ">
                    <span style="font-size: 10px; letter-spacing: 1px; color: gray; font-weight: bold;">OVERALL RATING</span>
                    <span style="font-size: 54px; font-weight: 900; color: {ovr_color}; line-height: 1.1;">{ovr_score}</span>
                    <span style="
                        background: {ovr_color}; color: black; font-weight: bold; font-size: 11px;
                        padding: 3px 10px; border-radius: 20px; margin-top: 5px;
                    ">{rank_label}</span>
                    <span style="font-size: 10px; color: gray; margin-top: 4px;">(スキル加点: +{s_bonus}pt)</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_graph:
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
            st.markdown("<p style='text-align: center; font-weight: bold; margin-bottom: 0; font-size: 12px;'>📈 操縦潜在能力レーダー (外側ほど強い！)</p>", unsafe_allow_html=True)
            st.markdown(render_polygon_radar(p_scores, ["近距離", "中距離", "遠距離", "技術", "精神"], color=ovr_color), unsafe_allow_html=True)

        st.write("")
        st.markdown("#### 📊 パイロット各種ステータス (※1が最強)")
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
# 【モードB】🤖 メック画面（🚀 最低40%保証！たくましいドッシリ八角形！）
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

        c_m_img, c_m_graph = st.columns([1, 1.4])
        with c_m_img:
            st.markdown(
                f"""
                <div style="
                    border: 2px dashed #00B0FF; border-radius: 12px; height: 250px;
                    display: flex; flex-direction: column; justify-content: center; align-items: center;
                    background: rgba(0, 176, 255, 0.05); text-align: center;
                ">
                    <span style="font-size: 55px;">🤖</span>
                    <b style="font-size: 16px; margin-top: 5px;">{selected_m_name}</b>
                    <span style="font-size: 11px; color: gray;">[ 機体画像エリア ]</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        with c_m_graph:
            # 🚀 あなたの神アイデア「最低40%保証 ＋ 能力で残り60%が伸びる」新スケーリング！！
            def scale_stat(val, max_val):
                if val <= 0:
                    return 0.15  # ゼロでも少しだけ芯を残す
                # 40% (0.4) をベースにして、能力比率に応じて 0.6 を加算！
                ratio = min(1.0, val / float(max_val))
                return 0.40 + (0.60 * ratio)

            m_scores = [
                scale_stat(m.get("mv", 8), 13),        # 移動
                scale_stat(m.get("tmm", 1), 4),         # 回避
                scale_stat(m.get("dmg_s", 2), 9),       # 近火力
                scale_stat(m.get("dmg_m", 2), 9),       # 中火力
                scale_stat(m.get("dmg_l", 1), 9),       # 遠火力
                scale_stat(m.get("armor", 5), 12),      # 装甲
                scale_stat(m.get("structure", 5), 10),  # 内部
                scale_stat(m.get("hs", 2), 4)           # 排熱
            ]
            m_labels = ["移動", "回避", "近火力", "中火力", "遠火力", "装甲", "内部", "排熱"]
            
            st.markdown("<p style='text-align: center; font-weight: bold; margin-bottom: 0; font-size: 12px;'>📈 マシンスペック・オクタゴン (実戦スケール)</p>", unsafe_allow_html=True)
            st.markdown(render_polygon_radar(m_scores, m_labels, color="#00E5FF"), unsafe_allow_html=True)

        st.write("")
        st.markdown("#### 🛡️ 機体スペック・詳細データ")
        with st.container(border=True):
            s1, s2, s3, s4, s5 = st.columns(5)
            s1.metric("総耐久 (TA)", f"{m.get('armor', 5) + m.get('structure', 5)} pt")
            s2.metric("装甲 (A)", f"{m.get('armor', 5)} / 12")
            s3.metric("内部 (S)", f"{m.get('structure', 5)} / 10")
            s4.metric("回避 (TMM)", f"+{m.get('tmm', 1)} / 4")
            jump_str = f"{m.get('jump', 0)}\"j" if m.get("jump", 0) > 0 else "-"
            s5.metric("ジャンプ", jump_str)

        st.markdown("#### 🎯 装備特殊スキル")
        skills = m.get("skills", [])
        if skills:
            st.write(" ｜ ".join([f"✨ **{s}**" for s in skills]))
        else:
            st.caption("特殊装備なし")
