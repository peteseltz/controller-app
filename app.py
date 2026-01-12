import streamlit as st
import pandas as pd
from datetime import date
import os

# --- CONFIGURATION ---
st.set_page_config(page_title="The Controller v2", page_icon="⏱️")

# --- DATABASE FUNCTION ---
CSV_FILE = 'habit_history.csv'

def load_data():
    if not os.path.exists(CSV_FILE):
        return pd.DataFrame(columns=["Date", "Morning_Score", "Bricked", "No_Alcohol", "Run_Miles"])
    return pd.read_csv(CSV_FILE)

def save_data(date_val, morning_score, brick, alcohol, miles):
    df = load_data()
    df = df[df["Date"] != str(date_val)] 
    
    new_entry = pd.DataFrame([{
        "Date": str(date_val),
        "Morning_Score": morning_score,
        "Bricked": brick,
        "No_Alcohol": alcohol,
        "Run_Miles": miles
    }])
    
    df = pd.concat([df, new_entry], ignore_index=True)
    df.to_csv(CSV_FILE, index=False)
    return df

# --- SIDEBAR ---
st.sidebar.title("Navigation")
page = st.sidebar.radio("Go to", ["Dashboard", "Data Trends"])

# --- SHARED LOGIC ---
today = date.today()
day_of_year = today.timetuple().tm_yday
is_run_day = (day_of_year % 2 != 0) 

# --- PAGE 1: DASHBOARD ---
if page == "Dashboard":
    st.title(f"The Controller v2 🎮")
    st.write(f"**{today.strftime('%A, %B %d')}**")
    
    tab1, tab2 = st.tabs(["☀️ MORNING ROUTINE", "🌙 NIGHTLY SHUTDOWN"])
    
    # --- TAB 1: MORNING ---
    with tab1:
        if is_run_day:
            st.info("🏃 **RUN DAY (Sarah has Hadley)**")
            st.markdown("### 🎯 Target: Out by 7:30 AM")
            wake_time = "06:00 AM"
        else:
            st.success("👨‍👧 **DAD DAY (You have Hadley)**")
            st.markdown("### 🎯 Target: Out by 7:15 AM")
            wake_time = "06:15 AM"
            
        st.divider()
        st.subheader(f"Protocol (Wake: {wake_time})")
        
        m1 = st.checkbox("🚫 Alarm Off (No Snooze)")
        m2 = st.checkbox("💧 Drink Water")
        
        if is_run_day:
            m3 = st.checkbox("👟 Gear On (Laid out last night)")
            m4 = st.checkbox("🏃 Run Completed")
            m5 = st.checkbox("🚿 Shower & Dress")
            m6 = st.checkbox("🚪 Out Door by 7:30")
        else:
            m3 = st.checkbox("🚿 Shower & Dress (Before Hadley wakes)")
            m4 = st.checkbox("👶 Wake & Change Hadley")
            m5 = st.checkbox("🍳 Breakfast (Dairy-Free for Sarah)")
            m6 = st.checkbox("🚪 Out Door by 7:15")

        m_score = sum([m1, m2, m3, m4, m5, m6]) / 6
        st.progress(m_score)
        
        if m_score == 1.0:
            st.success("Morning Won. Switch to Night Tab later.")

    # --- TAB 2: NIGHT ---
    with tab2:
        st.header("Close The Books 📒")
        st.info("Do this at **8:30 PM**")
        
        st.write("### 1. Preparation")
        n1 = st.checkbox("🎒 **Launchpad:** Pack Work Bag + Hadley Bag")
        n2 = st.checkbox("👕 **Outfit:** Lay out clothes for tomorrow")
        n3 = st.checkbox("🥣 **Kitchen:** Dishwasher Loaded")
        
        st.write("### 2. The Brick")
        brick_now = st.checkbox("🧱 **Phone Locked Away NOW**")
        
        st.divider()
        
        st.write("### 3. Save Data")
        with st.form("night_log"):
            st.write("End of Day Stats:")
            c1, c2 = st.columns(2)
            with c1:
                brick_stat = st.checkbox("Did you stick to the Brick today?")
                alc_stat = st.checkbox("Alcohol Free today?")
            with c2:
                miles_stat = st.number_input("Miles Run", min_value=0.0)
            
            if st.form_submit_button("SAVE DAY"):
                save_data(today, m_score, brick_stat, alc_stat, miles_stat)
                st.balloons()
                st.success("Data Saved. Go to sleep!")

# --- PAGE 2: TRENDS ---
elif page == "Data Trends":
    st.title("Performance 📊")
    df = load_data()
    if not df.empty:
        col1, col2 = st.columns(2)
        col1.metric("Total Miles", f"{df['Run_Miles'].sum()}")
        streak = df['No_Alcohol'].sum()
        col2.metric("Alcohol Free Days", f"{streak}")
        st.bar_chart(df.set_index("Date")["Morning_Score"])
    else:
        st.info("No data found.")