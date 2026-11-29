import streamlit as st
import pandas as pd
from data_manager import get_mechs, get_pilots, get_teams

st.set_page_config(page_title="データ名鑑", page_icon="📖", layout="wide")
st.title("📖 メック＆パイロット公式名鑑（データベース）")

mechs = get_mechs()
pilots = get_pilots()
teams = get_teams()

# 観賞用タブ切り替え
tab_mech, tab_pilot = st.tabs(["🤖 メック・スペック図鑑", "👨‍✈️ パイロット・スカウティング名鑑"])

# ==========================================
# 【図鑑1】メック・スペック図鑑
# ==========================================
with tab_mech:
    mech_keys = list(mechs.keys())
    if len(mech_keys) == 0:
        st.info("登録されている機体がありません。")
    else:
        if "db_mech_idx" not in st.session_state:
            st.session_state.db_mech_idx = 0

        # カルーセル切り替えコントローラー
        c_m_prev, c_m_name, c_m_next = st.columns([1, 4, 1])
        with c_m_prev:
            if st.button("◀ 前の機体", key="m_prev", use_container_width=True):
                st.session_state.db_mech_idx = (st.session_state.db_mech_idx - 1) % len(mech_keys)
                st.rerun()
        with c_m_name:
            curr_m_key = mech_keys[st.session_state.db_mech_idx]
            st.success(f"🤖 **{curr_m_key}** ({st.session_state.db_mech_idx + 1} / {len(mech_keys)})")
        with c_m_next:
            if st.button("次の機体 ▶", key="m_next", use_container_width=True):
                st.session_state.db_mech_idx = (st.session_state.db_mech_idx + 1) % len(mech_keys)
                st.rerun()

        m = mechs[curr_m_key]
        st.divider()

        # 基本プロファイル
        c_info1, c_info2, c_info3, c_info4 = st.columns(4)
        c_info1.metric("型式 (Model)", m.get("model", "-") if m.get("model") else "(標準型)")
        c_info2.metric("戦闘ロール", m.get("role", "Brawler"))
        c_info3.metric("戦力コスト (PV)", f"{m.get('pv', 35)} pt")
        c_info4.metric("重量 / サイズ", f"{m.get('weight', 60)}t (Size {m.get('size', 3)})")

        st.write("")

        # 能力パラメータ（ウイイレ風ゲージ表示！）
        col_stats, col_skills = st.columns([1.5, 1])
        with col_stats:
            st.markdown("#### 📊 マシンスペック・アナリティクス")
            
            # 各種バー表示
            st.write(f"🏃 **通常移動力 (MV)** : {m.get('mv', 8)}\"")
            st.progress(min(1.0, m.get("mv", 8) / 20.0))
            
            jump_val = m.get("jump", 0)
            st.write(f"🚀 **ジャンプ跳躍力 (JJ)** : {jump_val}\"j" if jump_val > 0 else "🚀 **ジャンプ跳躍力 (JJ)** : なし")
            st.progress(min(1.0, jump_val / 20.0))

            st.write(f"💥 **短距離火力 (SL)** : {m.get('dmg_s', 2)}")
            st.progress(min(1.0, m.get("dmg_s", 2) / 10.0))

            st.write(f"💥 **中距離火力 (ML)** : {m.get('dmg_m', 2)}")
            st.progress(min(1.0, m.get("dmg_m", 2) / 10.0))

            st.write(f"💥 **長距離火力 (LL)** : {m.get('dmg_l', 1)}")
            st.progress(min(1.0, m.get("dmg_l", 1) / 10.0))

            st.write(f"🔥 **排熱性能 (HS / 放熱器)** : {m.get('hs', 2)}")
            st.progress(min(1.0, m.get("hs", 2) / 10.0))

        with col_skills:
            st.markdown("#### 🛡️ 装甲・防護データ")
            with st.container(border=True):
                st.metric("トータル耐久値 (TA)", f"{m.get('armor', 5) + m.get('structure', 5)} pt")
                c_a, c_s, c_tmm = st.columns(3)
                c_a.metric("装甲 (A)", m.get("armor", 5))
                c_s.metric("内部 (S)", m.get("structure", 5))
                c_tmm.metric("回避 (TMM)", f"+{m.get('tmm', 1)}")

            st.markdown("#### 🎯 特殊アビリティ・装備")
            skills = m.get("skills", [])
            if skills:
                for s in skills:
                    st.info(f"✨ **{s}**")
            else:
                st.caption("特殊装備なし (通常仕様)")

# ==========================================
# 【図鑑2】パイロット・スカウティング名鑑
# ==========================================
with tab_pilot:
    pilot_keys = list(pilots.keys())
    if len(pilot_keys) == 0:
        st.info("登録されているパイロットがいません。")
    else:
        if "db_pilot_idx" not in st.session_state:
            st.session_state.db_pilot_idx = 0

        # カルーセル切り替えコントローラー
        c_p_prev, c_p_name, c_p_next = st.columns([1, 4, 1])
        with c_p_prev:
            if st.button("◀ 前の戦士", key="p_prev", use_container_width=True):
                st.session_state.db_pilot_idx = (st.session_state.db_pilot_idx - 1) % len(pilot_keys)
                st.rerun()
        with c_p_name:
            curr_p_key = pilot_keys[st.session_state.db_pilot_idx]
            st.success(f"👨‍✈️ **{curr_p_key}** ({st.session_state.db_pilot_idx + 1} / {len(pilot_keys)})")
        with c_p_next:
            if st.button("次の戦士 ▶", key="p_next", use_container_width=True):
                st.session_state.db_pilot_idx = (st.session_state.db_pilot_idx + 1) % len(pilot_keys)
                st.rerun()

        p = pilots[curr_p_key]
        st.divider()

        # プロフィール概要
        p_c1, p_c2, p_c3 = st.columns([1.5, 1.5, 2])
        p_c1.metric("所属部隊", p.get("team", "(無所属)"))
        p_c2.metric("🧠 思考AIタイプ", p.get("ai", "標準バランス型"))
        p_c3.info(f"🎖️ **特殊スキル**: {p.get('skills', '特になし')}")

        st.write("")

        col_p_stats, col_records = st.columns([1.5, 1])
        with col_p_stats:
            st.markdown("#### 🧠 操縦・戦闘潜在能力 (ウイイレ風パラメータ)")
            
            # 1〜10のパラメータを美しいゲージで表示！
            st.write(f"🎯 **近距離適性** : {p.get('stat_s', 5)} / 10")
            st.progress(p.get("stat_s", 5) / 10.0)

            st.write(f"🎯 **中距離適性** : {p.get('stat_m', 5)} / 10")
            st.progress(p.get("stat_m", 5) / 10.0)

            st.write(f"🎯 **遠距離適性** : {p.get('stat_l', 5)} / 10")
            st.progress(p.get("stat_l", 5) / 10.0)

            st.write(f"🕹️ **テクニック (操縦技量)** : {p.get('tech', 5)} / 10")
            st.progress(p.get("tech", 5) / 10.0)

            st.write(f"🔥 **メンタリティ (精神力・熱耐性)** : {p.get('mentality', 5)} / 10")
            st.progress(p.get("mentality", 5) / 10.0)

        with col_records:
            st.markdown("#### 🏆 公式戦績・キルレコード")
            with st.container(border=True):
                r1, r2 = st.columns(2)
                r1.metric("通算撃破数 (Kills)", f"{p.get('kills', 0)} 機", delta="撃破スコア" if p.get('kills', 0) > 5 else None)
                r2.metric("通算被撃墜 (Losses)", f"{p.get('losses', 0)} 回")
                
                st.divider()
                st.write("🎯 **レンジ別 実績命中率**")
                st.write(f"・近距離: **{p.get('acc_s', 0.0)}%**")
                st.write(f"・中距離: **{p.get('acc_m', 0.0)}%**")
                st.write(f"・遠距離: **{p.get('acc_l', 0.0)}%**")
