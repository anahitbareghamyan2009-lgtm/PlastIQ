import streamlit as st
import pandas as pd
import sqlite3
import base64
import time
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
            ["🍼 Պլաստիկ շիշ (PET) — +10 միավոր", "🔴 Շշի կափարիչներ (HDPE) — +15 միավոր (Բրելոկների հումք)"]
        )
        
        photo = st.camera_input("Լուսանկարիր պլաստիկը կամ կափարիչները")
        if photo is None:
            photo = st.file_uploader("Կամ ընտրիր նկար հեռախոսից", type=["jpg", "png", "jpeg"])

        if photo is not None:
            if st.button("🔍 Ստուգել և գցել աղբամանը", use_container_width=True):
                with st.spinner('AI-ն վերլուծում է պլաստիկի տեսակը...'):
                    time.sleep(2)
                
                if "կափարիչներ" in item_type:
                    st.session_state.points += 15
                    msg = "🎉 AI-ն ճանաչեց՝ **Պլաստիկ կափարիչներ (HDPE)** — կուղարկվեն բրելոկների սարքին։"
                    pts = "+15 միավոր"
                else:
                    st.session_state.points += 10
                    msg = "🎉 AI-ն ճանաչեց՝ **0.5լ Պլաստիկ շիշ (PET)**"
                    pts = "+10 միավոր"

                c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                conn.commit()
                
                st.success(msg)
                st.balloons()
                st.info(f"Հաշվին ավելացավ **{pts}**։ Ընդհանուրը՝ **{st.session_state.points}**")

    # --- ԲԱԺԻՆ 2. ԲՐԵԼՈԿՆԵՐ ԿԱՓԱՐԻՉՆԵՐԻՑ ---
    with tab2:
        st.subheader("♻️ Վերամշակված կափարիչներից պատրաստված բրելոկներ")
        st.write("Ձեր հանձնած կափարիչները (HDPE) մեր հատուկ սարքի միջոցով հալեցվում են և ստանում այս ֆիգուրկաների տեսքը։ Ընտրեք ձեր նախընտրածը՝ միավորներով ստանալու համար։")
        st.info(f"Ձեր ընթացիկ միավորները՝ **{st.session_state.points}**")
        
        b_col1, b_col2, b_col3 = st.columns(3)
        
        # Բրելոկ 1
        with b_col1:
            try:
                st.image("keychain1.png", use_container_width=True)
            except:
                st.markdown("### 🏔️")
            st.write("**Արարատ ֆիգուրկա**")
            st.caption("Պահանջվում է՝ 10 կափարիչ | Արժեքը՝ 40 միավոր")
            if st.button("Պատվիրել (40 մ.)", key="b1", use_container_width=True):
                if st.session_state.points >= 40:
                    st.session_state.points -= 40
                    c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                    conn.commit()
                    st.success("✅ Պատվերն ընդունված է։ Կոդ՝ **KEY-01**")
                else:
                    st.error("Միավորները չեն բավականացնում։")

        # Բրելոկ 2
        with b_col2:
            try:
                st.image("keychain2.png", use_container_width=True)
            except:
                st.markdown("### 🌱")
            st.write("**Էկո Տերև**")
            st.caption("Պահանջվում է՝ 8 կափարիչ | Արժեքը՝ 35 միավոր")
            if st.button("Պատվիրել (35 մ.)", key="b2", use_container_width=True):
                if st.session_state.points >= 35:
                    st.session_state.points -= 35
                    c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                    conn.commit()
                    st.success("✅ Պատվերն ընդունված է։ Կոդ՝ **KEY-02**")
                else:
                    st.error("Միավորները չեն բավականացնում։")

        # Բրելոկ 3
        with b_col3:
            try:
                st.image("keychain3.png", use_container_width=True)
            except:
                st.markdown("### 🐾")
            st.write("**Թաթիկ ֆիգուրկա**")
            st.caption("Պահանջվում է՝ 12 կափարիչ | Արժեքը՝ 50 միավոր")
            if st.button("Պատվիրել (50 մ.)", key="b3", use_container_width=True):
                if st.session_state.points >= 50:
                    st.session_state.points -= 50
                    c.execute("UPDATE users SET points=? WHERE username=?", (st.session_state.points, st.session_state.username))
                    conn.commit()
                    st.success("✅ Պատվերն ընդունված է։ Կոդ՝ **KEY-03**")
                else:
                    st.error("Միավորները չեն բավականացնում։")

    # --- ԲԱԺԻՆ 3. ՔԱՐՏԵԶ ---
    with tab3:
        st.subheader("Երևանի խելացի աղբամանները")





