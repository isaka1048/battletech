import streamlit as st
import pandas as pd
import json
from data_manager import get_mechs, save_mechs

st.set_page_config(page_title="機体エディット", page_icon="🛠️", layout="wide")
st.title("🛠️ メック・エディット（公式スペック準拠）")

mechs = get_mechs()

mech_keys = list(mechs.keys())
selected_key = st.selectbox("編集する機体を選択:", mech_keys + ["【新規機体を作成】"])

if selected_key == "【新規機体を作成】":
    target = {
        "name": "", "model": "", "role": "Brawler", "pv": 35, "size": 3, "weight": 60,
        "tmm": 1, "mv": 8, "jump": 0, "dmg_s": 2, "dmg_m": 2, "dmg_l": 1, "hs": 2,
        "armor": 5, "structure": 5, "skills": []
    }
else:
    target = mechs[selected_key]

st.divider()

# --- 基本スペック ---
st.markdown("#### 📋 基本スペック")
col_b1, col_b2, col_b3, col_b4 = st.columns(4)
with col_b1: new_name = st.text_input("名称 (Name)", value=target.get("name", ""))
with col_b2: new_model = st.text_input("型式 (Model)", value=target.get("model", ""))
with col_b3:
    role_options = ["Brawler", "Sniper", "Missile Boat", "Skirmisher", "Juggernaut", "Scout", "Striker"]
    curr_role = target.get("role", "Brawler")
    new_role = st.selectbox("ロール (Role)", role_options, index=role_options.index(curr_role) if curr_role in role_options else 0)
with col_b4: new_pv = st.number_input("コスト (PV)", min_value=5, max_value=200, value=target.get("pv", 35))

col_b5, col_b6, col_b7, col_b8, col_b9 = st.columns([1, 1, 1, 1.2, 1.2])
with col_b5: new_size = st.selectbox("サイズ", [1, 2, 3, 4], index=target.get("size", 3) - 1)
with col_b6: new_weight = st.number_input("重量 (t)", 20, 100, step=5, value=target.get("weight", 65))
with col_b7: new_tmm = st.number_input("TMM", 0, 5, target.get("tmm", 1))
with col_b8: new_mv = st.number_input("MV (移動力)", 2, 30, int(target.get("mv", 8)))
with col_b9: new_jump = st.number_input("ジャンプ (JJ)", 0, 30, int(target.get("jump", 0)))

# --- 火力 ＆ 放熱器 (HS) ---
st.markdown("#### 💥 火力 ＆ 放熱器 (HS)")
col_a1, col_a2, col_a3, col_a4 = st.columns(4)
with col_a1: new_sl = st.number_input("SL (近)", 0, 15, target.get("dmg_s", 2))
with col_a2: new_ml = st.number_input("ML (中)", 0, 15, target.get("dmg_m", 2))
with col_a3: new_ll = st.number_input("LL (遠)", 0, 15, target.get("dmg_l", 2))
# 🚀 LLの横（Aの前）に「HS」を新設！
with col_a4: new_hs = st.number_input("HS (ヒートシンク/排熱)", 0, 10, int(target.get("hs", 2)), help="機体の排熱・放熱能力")

# --- 防御・耐久 ---
st.markdown("#### 🛡️ 装甲・耐久")
col_d1, col_d2, col_d3 = st.columns(3)
with col_d1: new_armor = st.slider("A: 装甲値", 1, 20, target.get("armor", 5))
with col_d2: new_structure = st.slider("S: 構造力", 1, 15, target.get("structure", 5))
with col_d3: st.metric("TA (トータル耐久)", f"{new_armor + new_structure}")

# --- 特殊スキル（AIが消えてスッキリ横幅アップ！） ---
st.markdown("#### 🎯 特殊スキル・装備")
skill_preset = ["ECM (電子戦)", "AMS (対空防衛)", "CASE (弾薬誘爆防止)", "IF1 (間接射撃)", "LRM1/1/1", "AC/20", "ENE (エネルギー兵器)", "MEL (格闘強化)", "PRB (索敵プローブ)", "TSM (筋繊維強化)"]
curr_skills = target.get("skills", [])
new_skills = st.multiselect("🎯 機体スキル・アビリティ (最大4つまで)", list(set(skill_preset + curr_skills)), default=curr_skills, max_selections=4)

# --- 保存処理 ---
if st.button("💾 この内容で機体データを一時保存する", type="primary", use_container_width=True):
    if new_name.strip() == "":
        st.error("機体名を入力してください！")
    else:
        mech_key = f"{new_name} {new_model}".strip() if new_model else new_name
        mechs[mech_key] = {
            "name": new_name, "model": new_model, "role": new_role, "pv": new_pv,
            "size": new_size, "weight": new_weight, "tmm": new_tmm,
            "mv": new_mv, "jump": new_jump,
            "dmg_s": new_sl, "dmg_m": new_ml, "dmg_l": new_ll,
            "hs": new_hs,  # 👈 HSを保存！
            "armor": new_armor, "structure": new_structure,
            "skills": new_skills
        }
        save_mechs(mechs)
        st.success(f"機体『{mech_key}』をリストに登録しました！")

# --- 持ち帰り・復元機能 ---
st.divider()
c_dl, c_up = st.columns(2)
with c_dl:
    json_data = json.dumps(mechs, ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 編集したデータをファイルで持ち帰る (mechs.json)",
        data=json_data,
        file_name="mechs.json",
        mime="application/json",
        use_container_width=True
    )

with c_up:
    uploaded_file = st.file_uploader("📂 持ち帰ったデータを読み込む", type=["json"], label_visibility="collapsed")
    if uploaded_file is not None:
        try:
            loaded_data = json.load(uploaded_file)
            save_mechs(loaded_data)
            st.success("持ち帰ったデータを完全に反映しました！")
            st.rerun()
        except Exception:
            st.error("ファイルの読み込みに失敗しました")

# --- 機体スペック一覧表（新並び順！） ---
st.divider()
st.markdown("#### 📋 登録済みメック・スペック一覧")
table_data = []
for k, m in mechs.items():
    mv_str = f"{m.get('mv', 8)}\""
    jump_val = m.get('jump', 0)
    jump_str = f"{jump_val}\"j" if jump_val > 0 else "-"
    skills_list = m.get("skills", [])
    skills_str = ", ".join(skills_list) if skills_list else "-"

    table_data.append({
        "名称": m.get("name", k),
        "型式": m.get("model", "-"),
        "ロール": m.get("role", "-"),
        "コスト": m.get("pv", "-"),
        "サイズ": m.get("size", "-"),
        "重量": f"{m.get('weight', '-')}t",
        "TMM": m.get("tmm", "-"),
        "MV": mv_str,
        "ジャンプ": jump_str,
        "SL": m.get("dmg_s", "-"),
        "ML": m.get("dmg_m", "-"),
        "LL": m.get("dmg_l", "-"),
        "HS": m.get("hs", 2),           # 👈 LLの横！
        "A": m.get("armor", "-"),
        "S": m.get("structure", "-"),
        "TA": m.get("armor", 0) + m.get("structure", 0),
        "スキル": skills_str             # 👈 一番右端！
    })

st.dataframe(pd.DataFrame(table_data), use_container_width=True, hide_index=True)