import json
import os

MECH_FILE = "mechs.json"
TEAM_FILE = "teams.json"
PILOT_FILE = "pilots.json"

default_mechs = {
    "カタパルト CPLT-C1": {
        "name": "カタパルト", "model": "CPLT-C1", "role": "Missile Boat",
        "pv": 34, "size": 3, "weight": 65, "tmm": 1, "mv": "8\"",
        "dmg_s": 2, "dmg_m": 3, "dmg_l": 3, "armor": 5, "structure": 5, "ai": "遠距離支援型"
    },
    "ヴィクター VTR-9B": {
        "name": "ヴィクター", "model": "VTR-9B", "role": "Juggernaut",
        "pv": 41, "size": 4, "weight": 80, "tmm": 1, "mv": "8\"j",
        "dmg_s": 4, "dmg_m": 4, "dmg_l": 0, "armor": 7, "structure": 4, "ai": "近接突撃型"
    },
    "ダイアウルフ Prime": {
        "name": "ダイアウルフ", "model": "Prime", "role": "Sniper",
        "pv": 58, "size": 4, "weight": 100, "tmm": 1, "mv": "6\"",
        "dmg_s": 5, "dmg_m": 5, "dmg_l": 4, "armor": 10, "structure": 8, "ai": "標準バランス型"
    },
    "フラッシュマン FLS-8K": {
        "name": "フラッシュマン", "model": "FLS-8K", "role": "Brawler",
        "pv": 39, "size": 3, "weight": 75, "tmm": 2, "mv": "10\"",
        "dmg_s": 4, "dmg_m": 4, "dmg_l": 2, "armor": 7, "structure": 6, "ai": "中距離射撃型"
    }
}

default_teams = {
    "ウルフ竜騎兵団": {"name": "ウルフ竜騎兵団", "roster": ["ヴィクター VTR-9B", "ダイアウルフ Prime"], "points": 0, "wins": 0, "losses": 0},
    "ダヴィオン親衛隊": {"name": "ダヴィオン親衛隊", "roster": ["カタパルト CPLT-C1", "フラッシュマン FLS-8K"], "points": 0, "wins": 0, "losses": 0}
}

default_pilots = {
    "ナターシャ・ケレンスキー": {
        "name": "ナターシャ・ケレンスキー", "callsign": "黒衣の未亡人", "skill": 2,
        "ability": "狙撃の達人 (Sniper)", "assigned_mech": "ダイアウルフ Prime", "kills": 5, "status": "現役"
    },
    "モーガン・ケル": {
        "name": "モーガン・ケル", "callsign": "ファントム", "skill": 2,
        "ability": "幻影回避 (Dodge)", "assigned_mech": "ヴィクター VTR-9B", "kills": 3, "status": "現役"
    }
}

def load_data(file, defaults):
    if not os.path.exists(file):
        with open(file, "w", encoding="utf-8") as f:
            json.dump(defaults, f, ensure_ascii=False, indent=2)
    with open(file, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(file, data):
    with open(file, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

def get_mechs(): return load_data(MECH_FILE, default_mechs)
def save_mechs(mechs): save_data(MECH_FILE, mechs)

def get_teams(): return load_data(TEAM_FILE, default_teams)
def save_teams(teams): save_data(TEAM_FILE, teams)

def get_pilots(): return load_data(PILOT_FILE, default_pilots)
def save_pilots(pilots): save_data(PILOT_FILE, pilots)