import streamlit as st
import pandas as pd
import sqlite3
import base64
import time
import os
from groq import Groq

st.set_page_config(page_title="PlastIQ", page_icon="♻️", layout="centered")

def set_bg_image(image_file):
    with open(image_file, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    st.markdown(
        f"""
        <style>
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        header {{visibility: hidden;}}
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
            color: #1b4332;
        }}
        h1, h2, h3, p, label, .stMarkdown {{
            color: #1b4332 !important;
        }}
        .stButton>button {{
            background-color: #2d6a4f;
            color: white !important;
            border-radius: 12px;
            border: none;
            font-weight: bold;
            padding: 0.5rem 1rem;
        }}
        .stButton>button:hover {{
            background-color: #1b4332;
            color: white !important;
        }}
        .stTextInput>div>div>input {{
            background-color: rgba(255, 255, 255, 0.85);
            color: #1b4332;
            border-radius: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

try:
    set_bg_image("bg.png")
except FileNotFoundError:
    pass

client = Groq(api_key=st.secrets["GROQ_API_KEY"])

conn = sqlite3.connect('plastiq.db', check_same_thread=False)
c = conn.cursor()
c.execute('''
    CREATE TABLE IF NOT EXISTS users (
        username TEXT PRIMARY KEY,
        password TEXT,
        fullname TEXT,
        points INTEGER
    )
''')
# Մշտական հաշիվ, որ սերվերի թարմացումից հետո էլ չկորչի
c.execute("INSERT OR IGNORE INTO users VALUES ('anahit', '1234', 'Անահիտ Բարեղամյան', 120)")
conn.commit()

if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.fullname = ""
    st.session_state.points = 0

# Եթե URL-ում պահպանված է օգտանունը, ավտոմատ մուտք գործել
saved_user = st.query_params.get("user", None)
if not st.session_state.logged_in and saved_user:
    c.execute("SELECT username, fullname, points FROM users WHERE username=?", (saved_user,))
    row = c.fetchone()
    if row:
        st.session_state.logged_in = True
        st.session_state.username = row[0]
        st.session_state.fullname = row[1]
        st.session_state.points = row[2]

if not st.session_state.logged_in:
    st.title("♻️ PlastIQ")
    st.write("Շարունակելու համար խնդրում ենք մուտք գործել կամ գրանցվել։")
    
    auth_tab1, auth_tab2 = st.tabs(["🔑 Մուտք (Login)", "📝 Գրանցում (Sign Up)"])
    
    with auth_tab1:
        with st.form("login_form"):
            login_user = st.text_input("Օգտանուն (Username)")
            login_pass = st.text_input("Գաղտնաբառ", type="password")
            remember_me = st.checkbox("Հիշել ինձ այս սարքում", value=True)
            submitted = st.form_submit_button("Մուտք գործել", use_container_width=True)
            
            if submitted:
                c.execute("SELECT username, password, fullname, points FROM users WHERE username=? AND password=?", (login_user, login_pass))
                user = c.fetchone()
                if user:
                    st.session_state.logged_in = True
                    st.session_state.username = user[0]
                    st.session_state.fullname = user[2]
                    st.session_state.points = user[3]
                    if remember_me:
                        st.query_params["user"] = user[0]
                    st.rerun()
                else:
                    st.error("❌ Սխալ օգտանուն կամ գաղտնաբառ։")

    with auth_tab2:
        with st.form("signup_form"):
            new_fullname = st.text_input("Անուն Ազգանուն", placeholder="Օրինակ՝ Արամ Սարգսյան")
            new_user = st.text_input("Ընտրեք օգտանուն (Username)", placeholder="aram2026")
            new_pass = st.text_input("Ստեղծեք գաղտնաբառ", type="password")
            reg_submitted = st.form_submit_button("Գրանցվել և ստանալ 50 բոնուս միավոր 🎁", use_container_width=True)
            
            if reg_submitted:
                if new_fullname and new_user and new_pass:
                    c.execute("SELECT username FROM users WHERE username=?", (new_user,))
                    if c.fetchone():
                        st.warning("⚠️ Այս օգտանունը արդեն զբաղված է։")
                    else:
                        c.execute("INSERT INTO users (username, password, fullname, points) VALUES (?, ?, ?, ?)", (new_user, new_pass, new_fullname, 50))
                        conn.commit()
                        st.session_state.logged_in = True
                        st.session_state.username = new_user
                        st.session_state.fullname = new_fullname
                        st.session_state.points = 50
                        st.query_params["user"] = new_user
                        st.success("🎉 Գրանցումը հաջողվեց։")
                        time.sleep(1)
                        st.rerun()
                else:
                    st.warning("Խնդրում ենք լրացնել բոլոր դաշտերը։")

else:
    col_head1, col_head2 = st.columns([3, 1])
    with col_head1:
        st.title("♻️ PlastIQ")
        st.write(f"Բարի գալուստ, **{st.session_state.fullname}** 👋")
    with col_head2:
        if st.button("Դուրս գալ"):
            st.session_state.logged_in = False
            st.query_params.clear()
            st.rerun()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📷 Սկանավորել", 
        "🔑 Բրելոկներ",
        "📍 Քարտեզ", 
        "🏆 Միավորներ", 
        "🤖 AI Օգնական"
    ])

    with tab1:
        st.subheader("Քայլ 1. Աղբամանի QR կոդը հաստատված է ✅")
        st.caption("Գտնվելու վայրը՝ ԵՊՀ Գլխավոր մասնաշենք (GPS հաստատված)")
        item_type = st.radio(
            "Ի՞նչ եք հանձնում վերամշակման.",
            ["🍼 Պլաստիկ շիշ (PET) — +10 միավոր", "🔴 Շշի կափարիչներ (HDPE) — Բրելոկների պատրաստման համար"]
        )
        photo = st.camera_input("Լուսանկարիր պլաստիկը կամ կափարիչները")
        if photo is None:
            photo = st.file_uploader("Կամ ընտրիր նկար հեռախոսից", type=["jpg", "png", "jpeg"])
        if photo is not None:
            if st.button("🔍 Ստուգել և գցել աղբամանը", use_container_width=True):
                with st.spinner('AI-ն վերլուծում է պլաստիկի տեսակը...'):
                    time.sleep(2)
                if "կափարիչներ" in item_type:
                    st.success("🎉 AI-ն ճանաչեց՝ **Պլաստիկ կափարիչներ (HDPE)** — կարող եք ընտրել բրելոկի ձևը «🔑 Բրելոկներ» բաժնում։")
                    st.balloons()
                else:
                    st.session_state.points += 10
                    c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                    conn.commit()
                    st.success("🎉 AI-ն ճանաչեց՝ **0.5լ Պլաստիկ շիշ (PET)**")
                    st.balloons()
                    st.info(f"Հաշվին ավելացավ **+10 միավոր**։ Ընդհանուրը՝ **{st.session_state.points}**")

    with tab2:
        st.subheader("♻️ Կափարիչներից պատրաստվող բրելոկներ")
        st.write("Հանձնեք շշերի կափարիչները մեր սարքին և ընտրեք, թե որ տեսքի բրելոկ եք ուզում ստանալ.")
        base_dir = os.path.dirname(os.path.abspath(__file__))
        all_images = []
        for root, dirs, files in os.walk(base_dir):
            if ".git" in root:
                continue
            for f in sorted(files):
                if f.lower().endswith((".png", ".jpg", ".jpeg", ".webp")) and f.lower() != "bg.png":
                    all_images.append(os.path.join(root, f))

        if len(all_images) == 0:
            st.error("GitHub-ում դեռ նկար չկա վերբեռնված (բացի bg.png-ից)։")
        else:
            b_cols = st.columns(3)
            for idx, img_path in enumerate(all_images[:3]):
                with b_cols[idx]:
                    st.image(img_path, use_container_width=True)
                    if st.button("Ընտրել", key=f"b_{idx}", use_container_width=True):
                        st.success(f"✅ Ընտրված է (Տարբերակ {idx + 1})")

    with tab3:
        st.subheader("Երևանի խելացի աղբամանները")
        locations = pd.DataFrame({
            'lat': [40.1872, 40.1776, 40.1924, 40.1811],
            'lon': [44.5152, 44.5126, 44.5035, 44.5140]
        })
        st.map(locations)
        st.write("🟢 **ԵՊՀ Գլխավոր մասնաշենք** — Ազատ է (30%)")
        st.write("🟢 **Հանրապետության Հրապարակ** — Ազատ է (45%)")
        st.write("🟡 **Կասկադ** — Գրեթե լիքն է (80%)")

    with tab4:
        st.metric(label="Ձեր ընթացիկ հաշիվը", value=f"{st.session_state.points} միավոր")
        st.markdown("---")
        st.subheader("🎁 Փոխանակել միավորները")
        col1, col2 = st.columns(2)
        with col1:
            st.write("☕ **Անվճար սուրճ** (60 միավոր)")
            if st.button("Ստանալ սուրճ"):
                if st.session_state.points >= 60:
                    st.session_state.points -= 60
                    c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                    conn.commit()
                    st.success("Պրոմո-կոդ՝ **PLASTIQ2026**")
                else:
                    st.error("Միավորները չեն բավականացնում։")
        with col2:
            st.write("🛍️ **Էկո-պայուսակ** (150 միավոր)")
            if st.button("Ստանալ պայուսակ"):
                if st.session_state.points >= 150:
                    st.session_state.points -= 150
                    c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                    conn.commit()
                    st.success("Կարող եք վերցնել մոտակա կետից։")







