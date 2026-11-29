import streamlit as st
import pandas as pd
import json
import os

st.set_page_config(page_title="パイロット管理", page_icon="👨‍✈️", layout="wide")
st.title("👨‍✈️ パイロット能力名鑑（ステータス＆戦績）")

PILOT_FILE = "pilots.json"
TEAM_FILE = "teams.json"

# 初期データ
default_pilots = {
    "ナターシャ・ケレンスキー": {
        "team": "ウルフ竜騎兵団", "name": "ナターシャ・ケレンスキー", "ai": "遠距離支援型",
        "stat_s": 2, "stat_m": 1, "stat_l": 1, "tech": 1, "mentality": 1,
        "acc_s": 85.0, "acc_m": 88.5, "acc_l": 92.0,
        "kills": 12, "losses": 0, "skills": "[Tier 1] 絶対零度 / 狙撃の極意 (+12pt)"
    },
    "モーガン・ケル": {
        "team": "ダヴィオン親衛隊", "name": "モーガン・ケル", "ai": "中距離射撃型",
        "stat_s": 1, "stat_m": 2, "stat_l": 3, "tech": 1, "mentality": 2,
        "acc_s": 88.0, "acc_m": 82.0, "acc_l": 74.0,
        "kills": 9, "losses": 1, "skills": "[Tier 1] ファントム・エコー / 幻影回避 (+12pt)"
    }
}

def load_json(file, defaults):
    if not os.path.exists(file):
        with open(file, "w", encoding="utf-8") as f:
            json.dump(defaults, f, ensure_ascii=False, indent=2)
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

def save_json(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

pilots = load_json(PILOT_FILE, default_pilots)
teams = load_json(TEAM_FILE, {})
team_list = ["(フリー / 無所属)"] + list(teams.keys())

# パイロット選択
pilot_keys = list(pilots.keys())
selected_key = st.selectbox("編集するパイロットを選択:", ["✨【新規パイロットを登録】"] + pilot_keys)

if selected_key == "✨【新規パイロットを登録】":
    target = {
        "team": "(フリー / 無所属)", "name": "", "ai": "標準バランス型",
        "stat_s": 4, "stat_m": 4, "stat_l": 4, "tech": 4, "mentality": 4,
        "acc_s": 0.0, "acc_m": 0.0, "acc_l": 0.0,
        "kills": 0, "losses": 0, "skills": "特になし (+0pt)"
    }
else:
    target = pilots[selected_key]

st.divider()

# --- 1. 基本プロフィール ---
st.markdown("#### 📋 基本プロフィール")
col_b1, col_b2 = st.columns([1.5, 2])
with col_b1:
    curr_team = target.get("team", "(フリー / 無所属)")
    team_idx = team_list.index(curr_team) if curr_team in team_list else 0
    new_team = st.selectbox("所属チーム", team_list, index=team_idx)
with col_b2:
    new_name = st.text_input("パイロット名", value=target.get("name", ""))

col_b3, col_b4 = st.columns([1.5, 2])
with col_b3:
    ai_options = ["近接突撃型", "中距離射撃型", "遠距離支援型", "標準バランス型", "ヒット＆アウェイ型", "狙撃特化型"]
    curr_ai = target.get("ai", "標準バランス型")
    new_ai = st.selectbox("🧠 AIタイプ (行動方針)", ai_options, index=ai_options.index(curr_ai) if curr_ai in ai_options else 3)
with col_b4:
    # 🚀 ここが神進化！Tier付きスキルリストから選べる！
    skill_preset = [
        "特になし (+0pt)",
        "[Tier 1] 絶対零度 / 狙撃の極意 (+12pt)",
        "[Tier 1] ファントム・エコー / 幻影回避 (+12pt)",
        "[Tier 1] デス・ストライク / 一撃必殺 (+12pt)",
        "[Tier 2] 精密射撃 / シャープシューター (+8pt)",
        "[Tier 2] 超人的機動 / マスタータクティシャン (+8pt)",
        "[Tier 2] 熱線制御 / ヒートマスター (+8pt)",
        "[Tier 3] 幸運児 / ラッキー (+4pt)",
        "[Tier 3] 鉄の意志 / アイアンウィル (+4pt)",
        "[Tier 3] 早撃ち / クイックドロー (+4pt)",
        "[Tier 4] タフネス / 強靭 (+2pt)",
        "[Tier 4] 警戒心 / アラート (+2pt)",
        "[Tier 4] 格闘心得 / メリーブローラー (+2pt)"
    ]
    curr_s = target.get("skills", "特になし (+0pt)")
    s_idx = skill_preset.index(curr_s) if curr_s in skill_preset else 0
    new_skills = st.selectbox("🎯 特殊スキル (Tier別加点つき！)", skill_preset, index=s_idx)

# --- 2. パイロット能力値 (1が最強〜6が最低) ---
st.markdown("#### 🧠 パイロット能力値（※1が最強・4が標準・6が最低）")
c_s1, c_s2, c_s3, c_s4, c_s5 = st.columns(5)
with c_s1: new_stat_s = st.slider("近距離適性", 1, 6, min(6, target.get("stat_s", 4)))
with c_s2: new_stat_m = st.slider("中距離適性", 1, 6, min(6, target.get("stat_m", 4)))
with c_s3: new_stat_l = st.slider("遠距離適性", 1, 6, min(6, target.get("stat_l", 4)))
with c_s4: new_tech = st.slider("テクニック", 1, 6, min(6, target.get("tech", 4)))
with c_s5: new_mentality = st.slider("メンタリティ", 1, 6, min(6, target.get("mentality", 4)))

# --- 3. 個人戦績・スタッツ ---
st.markdown("#### 📊 個人戦績・命中率データ")
c_st1, c_st2, c_st3, c_st4, c_st5 = st.columns(5)
with c_st1: new_acc_s = st.number_input("近距離命中率 (%)", 0.0, 100.0, float(target.get("acc_s", 0.0)), step=0.1)
with c_st2: new_acc_m = st.number_input("中距離命中率 (%)", 0.0, 100.0, float(target.get("acc_m", 0.0)), step=0.1)
with c_st3: new_acc_l = st.number_input("遠距離命中率 (%)", 0.0, 100.0, float(target.get("acc_l", 0.0)), step=0.1)
with c_st4: new_kills = st.number_input("撃破数 (Kills)", 0, 999, int(target.get("kills", 0)))
with c_st5: new_losses = st.number_input("損失数 (被撃墜)", 0, 999, int(target.get("losses", 0)))

# --- 保存処理 ---
if st.button("💾 この内容でパイロット情報を一時保存する", type="primary", use_container_width=True):
    if new_name.strip() == "":
        st.error("パイロット名を入力してください！")
    else:
        pilots[new_name] = {
            "team": new_team,
            "name": new_name,
            "ai": new_ai,
            "stat_s": new_stat_s,
            "stat_m": new_stat_m,
            "stat_l": new_stat_l,
            "tech": new_tech,
            "mentality": new_mentality,
            "acc_s": new_acc_s,
            "acc_m": new_acc_m,
            "acc_l": new_acc_l,
            "kills": new_kills,
            "losses": new_losses,
            "skills": new_skills
        }
        save_json(PILOT_FILE, pilots)
        st.success(f"パイロット『{new_name}』のデータを更新しました！")

# --- 持ち帰り・復元機能 ---
st.divider()
c_dl, c_up = st.columns(2)
with c_dl:
    json_pilots = json.dumps(pilots, ensure_ascii=False, indent=2)
    st.download_button(
        label="📥 編集したパイロットデータを持ち帰る (pilots.json)",
        data=json_pilots,
        file_name="pilots.json",
        mime="application/json",
        use_container_width=True
    )
with c_up:
    up_pilot = st.file_uploader("📂 持ち帰ったパイロットデータを読み込む", type=["json"], label_visibility="collapsed")
    if up_pilot is not None:
        try:
            loaded_p = json.load(up_pilot)
            save_json(PILOT_FILE, loaded_p)
            st.success("パイロットデータを完全に反映しました！")
            st.rerun()
        except Exception:
            st.error("ファイルの読み込みに失敗しました")

# --- パイロット一覧表 ---
st.divider()
st.markdown("#### 📋 登録済みパイロット・総合名鑑")
pilot_table = []
for k, p in pilots.items():
    pilot_table.append({
        "所属": p.get("team", "-"),
        "名前": p.get("name", k),
        "AIタイプ": p.get("ai", "標準バランス型"),
        "近距離": p.get("stat_s", 4),
        "中距離": p.get("stat_m", 4),
        "遠距離": p.get("stat_l", 4),
        "テクニック": p.get("tech", 4),
        "メンタリティ": p.get("mentality", 4),
        "近命中率": f"{p.get('acc_s', 0.0)}%",
        "中命中率": f"{p.get('acc_m', 0.0)}%",
        "遠命中率": f"{p.get('acc_l', 0.0)}%",
        "撃破数": p.get("kills", 0),
        "損失数": p.get("losses", 0),
        "スキル": p.get("skills", "-")
    })

df_pilots = pd.DataFrame(pilot_table)
st.dataframe(df_pilots, use_container_width=True, hide_index=True)