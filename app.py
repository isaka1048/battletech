import streamlit as st
import pandas as pd
from data_manager import get_teams, get_mechs

st.set_page_config(page_title="BattleTech AI League", page_icon="🤖", layout="wide")

# ==========================================
# 🔑 暗証番号（パスワード）ロック機能
# ==========================================
SECRET_PASSWORD = "1234"  # 👈 好きなパスワードに変更できます！

if "authenticated" not in st.session_state:
    st.session_state.authenticated = False

# パスワードが合っていない場合の画面
if not st.session_state.authenticated:
    st.title("🔒 BattleTech AI League - 認証")
    st.info("機密アクセス：暗証番号を入力してください。")
    
    col_lock, _ = st.columns([1, 2])
    with col_lock:
        pwd_input = st.text_input("暗証番号 (Password)", type="password")
        if st.button("🔓 ロック解除", type="primary", use_container_width=True):
            if pwd_input == SECRET_PASSWORD:
                st.session_state.authenticated = True
                st.success("認証成功！アクセスを許可します。")
                st.rerun()
            else:
                st.error("暗証番号が間違っています！")
    st.stop()  # ここでプログラムを止めて、下のゲーム画面を見せない！

# ==========================================
# 🔓 ロック解除後に表示されるゲーム画面
# ==========================================
st.title("🤖 バトルテック AI オートリーグ")
st.markdown("### ようこそ、メックコマンダー！")
st.write("認証完了。左側のメニューから各ページ（バトル観戦、チーム編成、機体・パイロット名鑑）へ移動できます。")

# ログアウトボタン（職場でパッと画面を隠したい時用！）
with st.sidebar:
    if st.button("🔒 画面をロックして閉じる", use_container_width=True):
        st.session_state.authenticated = False
        st.rerun()

st.divider()

st.subheader("🏆 現在のリーグ参加チーム")
teams = get_teams()
mechs = get_mechs()

team_summary = []
for t_name, t_data in teams.items():
    total_pv = sum([mechs[m]["pv"] for m in t_data["roster"] if m in mechs])
    team_summary.append({
        "チーム名": t_name,
        "所属機体数": f"{len(t_data['roster'])} 機",
        "総戦力(PV)": f"{total_pv} pt",
        "勝": t_data["wins"],
        "敗": t_data["losses"],
        "勝ち点": t_data["points"]
    })

df = pd.DataFrame(team_summary)
st.dataframe(df, use_container_width=True, hide_index=True)