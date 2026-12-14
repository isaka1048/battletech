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
        # チーム変更時は選択をクリアして先頭にする
        if "curr_p_name" in st.session_state: del st.session_state.curr_p_name
        if "curr_m_name" in st.session_state: del st.session_state.curr_m_name
        st.rerun()
with c_t_name:
    curr_team_name = team_keys[st.session_state.db_t_idx]
    st.markdown(f"<h2 style='text-align: center; margin: 0;'>🚩 {curr_team_name}</h2>", unsafe_allow_html=True)
with c_t_next:
    if st.button("次のチーム ▶", use_container_width=True):
        st.session_state.db_t_idx = (st.session_state.db_t_idx + 1) % len(team_keys)
        if "curr_p_name" in st.session_state: del st.session_state.curr_p_name
        if "curr_m_name" in st.session_state: del st.session_state.curr_m_name
        st.rerun()

st.divider()

# ==========================================
# 2. 右上：メック / パイロット 切り替えボタン
# ==========================================
_, col_mode = st.columns([3, 1])
with col_mode:
    view_mode = st.radio("表示カテゴリ", ["👨‍✈️ パイロット", "🤖 メック"], horizontal=True, label_visibility="collapsed")

col_left, col_right = st.columns([2.4, 0.9])

def render_polygon_radar(scores, labels, color="#4CAF50"):
    n = len(scores)
    cx, cy, r = 100, 100, 68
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
        lx = cx + (r + 16) * math.cos(a)
        ly = cy + (r + 16) * math.sin(a)
        label_svg += f'<text x="{lx:.1f}" y="{ly:.1f}" font-size="9" fill="currentColor" text-anchor="middle" dominant-baseline="central" font-weight="bold">{lbl}</text>'
        
    return f'''
    <div style="display:flex; justify-content:center; align-items:center;">
        <svg width="200" height="200" viewBox="0 0 200 200">
            {bg_polygons}{axes}{data_polygon}{label_svg}
        </svg>
    </div>
    '''

# =========================================================================
# 【モードA】👨‍✈️ パイロット画面（1発即反応・完全同期！）
# =========================================================================
if view_mode == "👨‍✈️ パイロット":
    team_pilots = [k for k, p in pilots.items() if p.get("team") == curr_team_name]
    if not team_pilots:
        team_pilots = list(pilots.keys())

    # 選択パイロットの初期化
    if "curr_p_name" not in st.session_state or st.session_state.curr_p_name not in team_pilots:
        st.session_state.curr_p_name = team_pilots[0]

    # 【右側：パイロット一覧】
    with col_right:
        st.markdown("#### 📋 所属パイロット")
        # 🚀 keyを直接バインドして、1クリックで即反応させる！
        selected_p_name = st.radio(
            "パイロット選択",
            team_pilots,
            index=team_pilots.index(st.session_state.curr_p_name),
            key="radio_p_select",
            label_visibility="collapsed"
        )
        st.session_state.curr_p_name = selected_p_name

    # 【左側：詳細表示エリア】
    with col_left:
        p = pilots[selected_p_name]
        ovr_score, s_bonus = calculate_pilot_ovr(p)
        _, tier_badge_name = get_skill_tier_bonus(p.get("skills", ""))

        c_h_prev, c_h_name, c_h_next = st.columns([1, 6, 1])
        with c_h_prev:
            if st.button("◀", key="btn_p_prev", use_container_width=True):
                curr_idx = team_pilots.index(st.session_state.curr_p_name)
                st.session_state.curr_p_name = team_pilots[(curr_idx - 1) % len(team_pilots)]
                st.rerun()
        with c_h_name:
            callsign_str = f" ({p.get('callsign')})" if p.get('callsign') else ""
            st.markdown(f"<h3 style='text-align: center; margin: 0;'>🎖️ {p.get('name', selected_p_name)}{callsign_str}</h3>", unsafe_allow_html=True)
        with c_h_next:
            if st.button("▶", key="btn_p_next", use_container_width=True):
                curr_idx = team_pilots.index(st.session_state.curr_p_name)
                st.session_state.curr_p_name = team_pilots[(curr_idx + 1) % len(team_pilots)]
                st.rerun()

        st.write("")

        if ovr_score >= 85: ovr_color, rank_label = "#FF1744", "RANK S"
        elif ovr_score >= 75: ovr_color, rank_label = "#FF9100", "RANK A"
        elif ovr_score >= 65: ovr_color, rank_label = "#00E676", "RANK B"
        else: ovr_color, rank_label = "#90A4AE", "RANK C"

        c_box_img, c_box_radar, c_box_bars = st.columns([1.0, 1.4, 1.2])
        
        with c_box_img:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="height: 240px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;">
                        <span style="font-size: 65px;">👨‍✈️</span>
                        <b style="font-size: 16px; margin-top: 10px;">{p.get('name', selected_p_name)}</b>
                        <span style="font-size: 11px; color: gray;">[ キャラ画像枠 ]</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        with c_box_radar:
            with st.container(border=True):
                c_ovr_num, c_ai_info = st.columns([1, 1.8])
                with c_ovr_num:
                    st.markdown(f"<div style='text-align: center;'><span style='font-size: 44px; font-weight: 900; color: {ovr_color}; line-height: 1;'>{ovr_score}</span><div style='font-size: 9px; font-weight: bold; color: {ovr_color};'>{rank_label}</div></div>", unsafe_allow_html=True)
                with c_ai_info:
                    st.markdown(f"**AI:** `{p.get('ai', '標準型')}`")
                    st.markdown(f"**スキル:** `{p.get('skills', 'なし')}`")

                st.divider()

                raw_s = min(6, p.get("stat_s", 4))
                raw_m = min(6, p.get("stat_m", 4))
                raw_l = min(6, p.get("stat_l", 4))
                raw_tec = min(6, p.get("tech", 4))
                raw_men = min(6, p.get("mentality", 4))
                p_scores = [(7 - raw_s) / 6.0, (7 - raw_m) / 6.0, (7 - raw_l) / 6.0, (7 - raw_tec) / 6.0, (7 - raw_men) / 6.0]
                st.markdown(render_polygon_radar(p_scores, ["近距離", "中距離", "遠距離", "技術", "精神"], color=ovr_color), unsafe_allow_html=True)

        with c_box_bars:
            with st.container(border=True):
                st.markdown("<p style='font-weight: bold; font-size: 11px; margin-bottom: 4px;'>📊 パラメータ詳細 (1最強-6最低)</p>", unsafe_allow_html=True)
                st.write(f"🎯 **近距離適性**: **{raw_s}**")
                st.progress((7 - raw_s) / 6.0)
                st.write(f"🎯 **中距離適性**: **{raw_m}**")
                st.progress((7 - raw_m) / 6.0)
                st.write(f"🎯 **遠距離適性**: **{raw_l}**")
                st.progress((7 - raw_l) / 6.0)
                st.write(f"🕹️ **テクニック**: **{raw_tec}**")
                st.progress((7 - raw_tec) / 6.0)
                st.write(f"🔥 **メンタリティ**: **{raw_men}**")
                st.progress((7 - raw_men) / 6.0)

        st.write("")
        st.markdown("#### 🏆 シーズン公式戦績")
        with st.container(border=True):
            r1, r2, r3, r4, r5 = st.columns(5)
            r1.metric("通算撃破数", f"{p.get('kills', 0)} 機", delta="主力" if p.get('kills', 0) >= 5 else None)
            r2.metric("通算被撃墜", f"{p.get('losses', 0)} 回")
            r3.metric("近命中率", f"{p.get('acc_s', 0.0)}%")
            r4.metric("中命中率", f"{p.get('acc_m', 0.0)}%")
            r5.metric("遠命中率", f"{p.get('acc_l', 0.0)}%")

# =========================================================================
# 【モードB】🤖 メック画面（1発即反応・完全同期！）
# =========================================================================
else:
    curr_t_data = teams.get(curr_team_name, {})
    team_mech_names = curr_t_data.get("roster", [])
    if not team_mech_names:
        team_mech_names = list(mechs.keys())

    # 選択メックの初期化
    if "curr_m_name" not in st.session_state or st.session_state.curr_m_name not in team_mech_names:
        st.session_state.curr_m_name = team_mech_names[0]

    # 【右側：所属メック一覧】
    with col_right:
        st.markdown("#### 📋 所属メック")
        # 🚀 ここもkeyを直接バインドして、1クリックで即座に切り替わるように修正！
        selected_m_name = st.radio(
            "メック選択",
            team_mech_names,
            index=team_mech_names.index(st.session_state.curr_m_name),
            key="radio_m_select",
            label_visibility="collapsed"
        )
        st.session_state.curr_m_name = selected_m_name

    # 【左側：詳細表示エリア】
    with col_left:
        m = mechs.get(selected_m_name, {})

        c_mh_prev, c_mh_name, c_mh_next = st.columns([1, 6, 1])
        with c_mh_prev:
            if st.button("◀", key="btn_m_prev", use_container_width=True):
                curr_idx = team_mech_names.index(st.session_state.curr_m_name)
                st.session_state.curr_m_name = team_mech_names[(curr_idx - 1) % len(team_mech_names)]
                st.rerun()
        with c_mh_name:
            st.markdown(f"<h3 style='text-align: center; margin: 0;'>🤖 {selected_m_name}</h3>", unsafe_allow_html=True)
            model_str = m.get('model', '-') if m.get('model') else '-'
            weight_str = f"{m.get('weight', 60)}t"
            st.markdown(f"<p style='text-align: center; color: gray; margin: 0; font-size: 13px;'>型式: <b>{model_str}</b> ｜ 重量: <b>{weight_str}</b></p>", unsafe_allow_html=True)
        with c_mh_next:
            if st.button("▶", key="btn_m_next", use_container_width=True):
                curr_idx = team_mech_names.index(st.session_state.curr_m_name)
                st.session_state.curr_m_name = team_mech_names[(curr_idx + 1) % len(team_mech_names)]
                st.rerun()

        st.write("")

        c_mbox_img, c_mbox_radar, c_mbox_bars = st.columns([1.0, 1.4, 1.4])

        with c_mbox_img:
            with st.container(border=True):
                st.markdown(
                    f"""
                    <div style="height: 250px; display: flex; flex-direction: column; justify-content: center; align-items: center; text-align: center;">
                        <span style="font-size: 65px;">🤖</span>
                        <b style="font-size: 15px; margin-top: 10px;">{selected_m_name}</b>
                        <span style="font-size: 11px; color: gray;">[ 機体画像枠 ]</span>
                    </div>
                    """,
                    unsafe_allow_html=True
                )

        with c_mbox_radar:
            with st.container(border=True):
                c_pv, c_role = st.columns(2)
                c_pv.markdown(f"**PV:** `{m.get('pv', 35)} pt`")
                c_role.markdown(f"**ロール:** `{m.get('role', 'Brawler')}`")

                st.divider()

                def scale_stat(val, max_val):
                    if val <= 0: return 0.15
                    ratio = min(1.0, val / float(max_val))
                    return 0.40 + (0.60 * ratio)

                m_scores = [
                    scale_stat(m.get("mv", 8), 13),
                    scale_stat(m.get("tmm", 1), 4),
                    scale_stat(m.get("dmg_s", 2), 9),
                    scale_stat(m.get("dmg_m", 2), 9),
                    scale_stat(m.get("dmg_l", 1), 9),
                    scale_stat(m.get("armor", 5), 12),
                    scale_stat(m.get("structure", 5), 10),
                    scale_stat(m.get("hs", 2), 4)
                ]
                m_labels = ["移動", "回避", "近火力", "中火力", "遠火力", "装甲", "内部", "排熱"]
                st.markdown(render_polygon_radar(m_scores, m_labels, color="#00E5FF"), unsafe_allow_html=True)

        with c_mbox_bars:
            with st.container(border=True):
                st.markdown("<p style='font-weight: bold; font-size: 11px; margin-bottom: 2px;'>📊 スペック・ゲージ詳細</p>", unsafe_allow_html=True)
                
                cb1, cb2 = st.columns(2)
                with cb1:
                    st.write(f"📐 **サイズ**: **{m.get('size', 3)}** / 4")
                    st.progress(min(1.0, m.get("size", 3) / 4.0))
                    st.write(f"🏃 **移動 (MV)**: **{m.get('mv', 8)}\"**")
                    st.progress(min(1.0, m.get("mv", 8) / 13.0))
                    st.write(f"🔥 **排熱 (HS)**: **{m.get('hs', 2)}** / 4")
                    st.progress(min(1.0, m.get("hs", 2) / 4.0))

                with cb2:
                    st.write(f"💥 **近 (SL)**: **{m.get('dmg_s', 2)}** / 9")
                    st.progress(min(1.0, m.get("dmg_s", 2) / 9.0))
                    st.write(f"💥 **中 (ML)**: **{m.get('dmg_m', 2)}** / 9")
                    st.progress(min(1.0, m.get("dmg_m", 2) / 9.0))
                    st.write(f"💥 **遠 (LL)**: **{m.get('dmg_l', 1)}** / 9")
                    st.progress(min(1.0, m.get("dmg_l", 1) / 9.0))

                st.divider()

                st.markdown("**🎯 特殊スキル・装備**")
                skills = m.get("skills", [])
                if skills:
                    st.write(" ｜ ".join([f"`{s}`" for s in skills]))
                else:
                    st.caption("特殊装備なし")

        st.write("")
        with st.container(border=True):
            s1, s2, s3, s4, s5 = st.columns(5)
            s1.metric("総耐久 (TA)", f"{m.get('armor', 5) + m.get('structure', 5)} pt")
            s2.metric("装甲 (A)", f"{m.get('armor', 5)} / 12")
            s3.metric("内部 (S)", f"{m.get('structure', 5)} / 10")
            s4.metric("回避 (TMM)", f"+{m.get('tmm', 1)} / 4")
            jump_str = f"{m.get('jump', 0)}\"j" if m.get("jump", 0) > 0 else "-"
            s5.metric("ジャンプ", jump_str)