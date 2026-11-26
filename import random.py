import random
import time

# --- 機体データ ---
p1 = {
    "name": "カタパルト",
    "armor": 5,
    "structure": 5,
    "damage": 3,
    "skill": 4  # 射撃スキル（出目4以上ベース）
}

p2 = {
    "name": "ヴィクター",
    "armor": 7,
    "structure": 4,
    "damage": 4,
    "skill": 4  # 射撃スキル
}

def roll_2d6():
    return random.randint(1, 6) + random.randint(1, 6)

def attack(attacker, defender):
    """攻撃処理：サイコロを振ってダメージ計算をする"""
    target_num = attacker["skill"] + 4  # スキル4 + 距離修正など(仮で+4) = 目標値8
    dice = roll_2d6()
    
    print(f"  🔫 {attacker['name']} の射撃！ (目標値: {target_num} / 出目: {dice})")
    
    if dice >= target_num:
        dmg = attacker["damage"]
        print(f"  💥 命中！ {defender['name']} に {dmg} ダメージ！")
        
        # アルファストライク準拠の装甲・構造力ダメージ処理
        if defender["armor"] >= dmg:
            defender["armor"] -= dmg
        else:
            overflow = dmg - defender["armor"]
            defender["armor"] = 0
            defender["structure"] -= overflow
            print(f"  ⚠️ 装甲突破！内部構造に {overflow} ダメージ！")
    else:
        print("  💨 外れ！")
        
    # 残り状態の表示
    print(f"     [{defender['name']}] 装甲:{defender['armor']} | 構造力:{defender['structure']}")

# ====================
# バトル開始！
# ====================
print("========================================")
print(f"   戦闘開始: {p1['name']} VS {p2['name']}")
print("========================================\n")

round_count = 1

# どちらかの構造力が0以下になるまで繰り返す（バトルループ）
while p1["structure"] > 0 and p2["structure"] > 0:
    print(f"--- ラウンド {round_count} ---")
    
    # 1. カタパルトの攻撃
    attack(p1, p2)
    if p2["structure"] <= 0:
        print(f"\n☠️☠️☠️ {p2['name']} は大破・沈黙した！ ☠️☠️☠️")
        print(f"🏆 勝者: {p1['name']}！！")
        break
        
    print()
    
    # 2. ヴィクターの攻撃
    attack(p2, p1)
    if p1["structure"] <= 0:
        print(f"\n☠️☠️☠️ {p1['name']} は大破・沈黙した！ ☠️☠️☠️")
        print(f"🏆 勝者: {p2['name']}！！")
        break
        
    round_count += 1
    print("\n" + "="*30 + "\n")
    time.sleep(1)  # 1秒待って観戦しやすくする

print("\n=== バトル終了 ===")