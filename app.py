import streamlit as st
import pandas as pd
import sqlite3
import base64
import time
import os
from groq import Groq

# 1. Կայքի կարգավորումներ
st.set_page_config(page_title="PlastIQ", page_icon="♻️", layout="centered")

# Ֆոնային նկարը կարդալու և դիզայնը կարգավորելու ֆունկցիա
def set_bg_image(image_file):
    with open(image_file, "rb") as f:
        encoded = base64.b64encode(f.read()).decode()
    st.markdown(
        f"""
        <style>
        #MainMenu {{visibility: hidden;}}
        footer {{visibility: hidden;}}
        header {{visibility: hidden;}}

        /* Ֆոնային նկարի տեղադրում */
        .stApp {{
            background-image: url("data:image/png;base64,{encoded}");
            background-size: cover;
            background-position: center;
            background-repeat: no-repeat;
            background-attachment: fixed;
            color: #1b4332;
        }}

        /* Տեքստերի և վերնագրերի մուգ կանաչ գույն՝ պարզ ընթեռնելիության համար */
        h1, h2, h3, p, label, .stMarkdown {{
            color: #1b4332 !important;
        }}

        /* Կոճակների սիրուն դիզայն */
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

        /* Մուտքագրման դաշտերի սպիտակ կիսաթափանցիկ ֆոն */
        .stTextInput>div>div>input {{
            background-color: rgba(255, 255, 255, 0.85);
            color: #1b4332;
            border-radius: 10px;
        }}
        </style>
        """,
        unsafe_allow_html=True
    )

# Միացնում ենք ձեր bg.png ֆոնը
try:
    set_bg_image("bg.png")
except FileNotFoundError:
    pass

# 2. Միացում Groq AI-ին
client = Groq(api_key=st.secrets["GROQ_API_KEY"])

# 3. Ներքին տվյալների բազայի (SQLite) ստեղծում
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
conn.commit()

# Հիշողության կարգավորում
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = ""
    st.session_state.fullname = ""
    st.session_state.points = 0

# ==========================================
# ՊԱՐՏԱԴԻՐ ՄՈՒՏՔ ԵՎ ԳՐԱՆՑՈՒՄ
# ==========================================
if not st.session_state.logged_in:
    st.title("♻️ PlastIQ")
    st.write("Շարունակելու համար խնդրում ենք մուտք գործել կամ գրանցվել։")
    
    auth_tab1, auth_tab2 = st.tabs(["🔑 Մուտք (Login)", "📝 Գրանցում (Sign Up)"])
    
    with auth_tab1:
        login_user = st.text_input("Օգտանուն (Username)", key="login_u")
        login_pass = st.text_input("Գաղտնաբառ", type="password", key="login_p")
        
        if st.button("Մուտք գործել", use_container_width=True):
            c.execute("SELECT username, password, fullname, points FROM users WHERE username=? AND password=?", (login_user, login_pass))
            user = c.fetchone()
            if user:
                st.session_state.logged_in = True
                st.session_state.username = user[0]
                st.session_state.fullname = user[2]
                st.session_state.points = user[3]
                st.rerun()
            else:
                st.error("❌ Սխալ օգտանուն կամ գաղտնաբառ։")

    with auth_tab2:
        new_fullname = st.text_input("Անուն Ազգանուն", placeholder="Օրինակ՝ Արամ Սարգսյան")
        new_user = st.text_input("Ընտրեք օգտանուն (Username)", placeholder="aram2026")
        new_pass = st.text_input("Ստեղծեք գաղտնաբառ", type="password")
        
        if st.button("Գրանցվել և ստանալ 50 բոնուս միավոր 🎁", use_container_width=True):
            if new_fullname and new_user and new_pass:
                c.execute("SELECT username FROM users WHERE username=?", (new_user,))
                if c.fetchone():
                    st.warning("⚠️ Այս օգտանունը արդեն զբաղված է։ Ընտրեք մեկ ուրիշը։")
                else:
                    c.execute("INSERT INTO users (username, password, fullname, points) VALUES (?, ?, ?, ?)", (new_user, new_pass, new_fullname, 50))
                    conn.commit()
                    st.session_state.logged_in = True
                    st.session_state.username = new_user
                    st.session_state.fullname = new_fullname
                    st.session_state.points = 50
                    st.success("🎉 Գրանցումը հաջողվեց։")
                    time.sleep(1)
                    st.rerun()
            else:
                st.warning("Խնդրում ենք լրացնել բոլոր դաշտերը։")

# ==========================================
# ՀԻՄՆԱԿԱՆ ՀԱՎԵԼՎԱԾԸ (Միայն գրանցվելուց հետո)
# ==========================================
else:
    col_head1, col_head2 = st.columns([3, 1])
    with col_head1:
        st.title("♻️ PlastIQ")
        st.write(f"Բարի գալուստ, **{st.session_state.fullname}** 👋")
    with col_head2:
        if st.button("Դուրս գալ"):
            st.session_state.logged_in = False
            st.rerun()

    tab1, tab2, tab3, tab4, tab5 = st.tabs([
        "📷 Սկանավորել", 
        "🔑 Բրելոկներ",
        "📍 Քարտեզ", 
        "🏆 Միավորներ", 
        "🤖 AI Օգնական"
    ])

    # --- ԲԱԺԻՆ 1. ՏԵՍԱԽՑԻԿ (ՇՇԵՐ ԵՎ ԿԱՓԱՐԻՉՆԵՐ) ---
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

    # --- ԲԱԺԻՆ 2. ԲՐԵԼՈԿՆԵՐ (ՄԻԱՅՆ PNG ՆԿԱՐՆԵՐՈՎ) ---
    with tab2:
        st.subheader("♻️ Կափարիչներից պատրաստվող բրելոկներ")
        st.write("Հանձնեք շշերի կափարիչները մեր սարքին և ընտրեք, թե որ տեսքի բրելոկ եք ուզում ստանալ.")
        
        base_dir = os.path.dirname(os.path.abspath(__file__))
        png_files = {f.lower(): os.path.join(base_dir, f) for f in os.listdir(base_dir) if f.lower().endswith(".png")}

        def show_png(filename):
            target = filename.lower()
            if target in png_files:
                st.image(png_files[target], use_container_width=True)
            else:
                st.info(f"Չգտնվեց՝ {filename}")

        b_col1, b_col2, b_col3 = st.columns(3)
        
        with b_col1:
            show_png("keychain1.png")
            if st.button("Ընտրել", key="b1", use_container_width=True):
                st.success("✅ Ընտրված է (Տարբերակ 1)")

        with b_col2:
            show_png("keychain2.png")
            if st.button("Ընտրել", key="b2", use_container_width=True):
                st.success("✅ Ընտրված է (Տարբերակ 2)")

        with b_col3:
            show_png("keychain3.png")
            if st.button("Ընտրել", key="b3", use_container_width=True):
                st.success("✅ Ընտրված է (Տարբերակ 3)")

    # --- ԲԱԺԻՆ 3. ՔԱՐՏԵԶ ---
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

    # --- ԲԱԺԻՆ 4. ՄԻԱՎՈՐՆԵՐ ---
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
                else:




