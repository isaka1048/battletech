import json
import os
import base64
import requests
import streamlit as st

MECH_FILE = "mechs.json"
TEAM_FILE = "teams.json"
PILOT_FILE = "pilots.json"

GITHUB_REPO = "isaka1048/battletech"
BRANCH = "main"

# 初期データ
default_mechs = {
    "カタパルト CPLT-C1": {
        "name": "カタパルト", "model": "CPLT-C1", "role": "Missile Boat",
        "pv": 34, "size": 3, "weight": 65, "tmm": 1, "mv": 8, "jump": 4,
        "dmg_s": 2, "dmg_m": 3, "dmg_l": 3, "armor": 5, "structure": 5,
        "skills": ["IF1 (間接射撃)", "LRM1/1/1"], "ai": "遠距離支援型"
    },
    "ヴィクター VTR-9B": {
        "name": "ヴィクター", "model": "VTR-9B", "role": "Juggernaut",
        "pv": 41, "size": 4, "weight": 80, "tmm": 1, "mv": 8, "jump": 8,
        "dmg_s": 4, "dmg_m": 4, "dmg_l": 0, "armor": 7, "structure": 4,
        "skills": ["AC/20", "JUMP (跳躍格闘)"], "ai": "近接突撃型"
    },
    "ダイアウルフ Prime": {
        "name": "ダイアウルフ", "model": "Prime", "role": "Sniper",
        "pv": 58, "size": 4, "weight": 100, "tmm": 1, "mv": 6, "jump": 0,
        "dmg_s": 5, "dmg_m": 5, "dmg_l": 4, "armor": 10, "structure": 8,
        "skills": ["CASE (誘爆防止)", "AMS (対空防衛)"], "ai": "標準バランス型"
    },
    "フラッシュマン FLS-8K": {
        "name": "フラッシュマン", "model": "FLS-8K", "role": "Brawler",
        "pv": 39, "size": 3, "weight": 75, "tmm": 2, "mv": 10, "jump": 0,
        "dmg_s": 4, "dmg_m": 4, "dmg_l": 2, "armor": 7, "structure": 6,
        "skills": ["ENE (エネルギー兵器)"], "ai": "中距離射撃型"
    }
}

default_teams = {
    "ウルフ竜騎兵団": {"name": "ウルフ竜騎兵団", "roster": ["ヴィクター VTR-9B", "ダイアウルフ Prime"], "points": 0, "wins": 0, "losses": 0},
    "ダヴィオン親衛隊": {"name": "ダヴィオン親衛隊", "roster": ["カタパルト CPLT-C1", "フラッシュマン FLS-8K"], "points": 0, "wins": 0, "losses": 0}
}

default_pilots = {
    "ナターシャ・ケレンスキー": {
        "team": "ウルフ竜騎兵団", "name": "ナターシャ・ケレンスキー",
        "stat_s": 8, "stat_m": 9, "stat_l": 10, "tech": 9, "mentality": 10,
        "acc_s": 85.0, "acc_m": 88.5, "acc_l": 92.0,
        "kills": 12, "losses": 0, "skills": "絶対零度 / 狙撃の極意"
    },
    "モーガン・ケル": {
        "team": "ダヴィオン親衛隊", "name": "モーガン・ケル",
        "stat_s": 9, "stat_m": 8, "stat_l": 7, "tech": 10, "mentality": 9,
        "acc_s": 88.0, "acc_m": 82.0, "acc_l": 74.0,
        "kills": 9, "losses": 1, "skills": "ファントム・エコー / 幻影回避"
    }
}

# --- GitHubへの自動コミット関数（原因診断つき！） ---
def sync_to_github(filename, data):
    try:
        if "GITHUB_TOKEN" not in st.secrets:
            st.warning("⚠️ ローカル環境のためGitHub同期はスキップされました")
            return
            
        token = st.secrets["GITHUB_TOKEN"]
        url = f"https://api.github.com/repos/{GITHUB_REPO}/contents/{filename}"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json"
        }
        
        res = requests.get(url, headers=headers)
        sha = res.json().get("sha") if res.status_code == 200 else None
        
        json_str = json.dumps(data, ensure_ascii=False, indent=2)
        content_b64 = base64.b64encode(json_str.encode("utf-8")).decode("utf-8")
        
        payload = {
            "message": f"🤖 Auto-save {filename} from BattleTech App",
            "content": content_b64,
            "branch": BRANCH
        }
        if sha:
            payload["sha"] = sha
            
        put_res = requests.put(url, headers=headers, json=payload)
        
        if put_res.status_code in [200, 201]:
            st.toast("☁️ GitHub金庫への自動保存に成功しました！", icon="✅")
        else:
            st.error(f"❌ GitHub送信エラー ({put_res.status_code}): {put_res.text}")
            
    except Exception as e:
        st.error(f"❌ システムエラー: {e}")

# --- ローカル ＆ クラウド共通の読み書き ---
def load_data(file, defaults):
    if not os.path.exists(file):
        with open(file, "w", encoding="utf-8") as f:
            json.dump(defaults, f, ensure_ascii=False, indent=2)
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)
    sync_to_github(file, data)

def get_mechs(): return load_data(MECH_FILE, default_mechs)
def save_mechs(mechs): save_data(MECH_FILE, mechs)

def get_teams(): return load_data(TEAM_FILE, default_teams)
def save_teams(teams): save_data(TEAM_FILE, teams)

def get_pilots(): return load_data(PILOT_FILE, default_pilots)
def save_pilots(pilots): save_data(PILOT_FILE, pilots)