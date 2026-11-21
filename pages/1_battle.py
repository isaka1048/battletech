import streamlit as st
import random
import time
from data_manager import get_mechs

st.set_page_config(page_title="バトル観戦", page_icon="⚔️", layout="wide")
st.title("⚔️ AIオート対戦シミュレーター")

mechs = get_mechs()

def roll_2d6():
    return random.randint(1, 6) + random.randint(1, 6)

col_a, col_b = st.columns(2)
with col_a:
    p1_name = st.selectbox("【青コーナー】機体選択", list(mechs.keys()), index=0)
with col_b:
    p2_name = st.selectbox("【赤コーナー】機体選択", list(mechs.keys()), index=min(1, len(mechs)-1))

if st.button("🚀 試合開始（オートバトル）！", type="primary", use_container_width=True):
    m1 = dict(mechs[p1_name])
    m2 = dict(mechs[p2_name])
    status_box = st.empty()
    log_box = st.container()
    logs = []
    
    while m1["structure"] > 0 and m2["structure"] > 0:
        with status_box.container():
            c1, c2 = st.columns(2)
            c1.metric(f"🔵 {m1['name']} (PV:{m1.get('pv',35)})", f"装甲:{m1['armor']} / 内部:{m1['structure']}")
            c2.metric(f"🔴 {m2['name']} (PV:{m2.get('pv',35)})", f"装甲:{m2['armor']} / 内部:{m2['structure']}")
        
        d1 = roll_2d6()
        if d1 >= 7:
            dmg = m1["dmg_m"]
            if m2["armor"] >= dmg: m2["armor"] -= dmg
            else:
                m2["structure"] -= (dmg - m2["armor"])
                m2["armor"] = 0
            logs.append(f"🔵 **{m1['name']}** 命中！ {m2['name']}に {dmg} ダメージ！ (出目:{d1})")
        else:
            logs.append(f"🔵 **{m1['name']}** 外れ！ (出目:{d1})")
        if m2["structure"] <= 0: break
            
        d2 = roll_2d6()
        if d2 >= 7:
            dmg2 = m2["dmg_m"]
            if m1["armor"] >= dmg2: m1["armor"] -= dmg2
            else:
                m1["structure"] -= (dmg2 - m1["armor"])
                m1["armor"] = 0
            logs.append(f"🔴 **{m2['name']}** 命中！ {m1['name']}に {dmg2} ダメージ！ (出目:{d2})")
        else:
            logs.append(f"🔴 **{m2['name']}** 外れ！ (出目:{d2})")
        if m1["structure"] <= 0: break
        
        with log_box:
            st.write(logs[-2])
            st.write(logs[-1])
        time.sleep(0.7)
        
    with status_box.container():
        c1, c2 = st.columns(2)
        c1.metric(f"🔵 {m1['name']}", f"装甲:{m1['armor']} / 内部:{max(0, m1['structure'])}")
        c2.metric(f"🔴 {m2['name']}", f"装甲:{m2['armor']} / 内部:{max(0, m2['structure'])}")
        winner = m1['name'] if m1['structure'] > 0 else m2['name']
        st.success(f"🏆 勝者: {winner}！！")