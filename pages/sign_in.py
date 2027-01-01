import streamlit as st
import sqlite3
st.title("Sign In")

with st.form(key="sign_in_form"):
    email = st.text_input("Email", required=True)
    password = st.text_input("Password", type="password", required=True)

    if st.form_submit_button("Sign In", use_container_width=True):
        conn = sqlite3.connect("database/database.db")
        user = conn.execute("""
        select * from users where email=? and password=?""", (email, password)).fetchone()
        conn.commit()
        conn.close()

        if user:
            st.session_state["user_id"] = user[0]
            st.success("Sign In Successful!")
            st.switch_page("pages/home.py")
        else:
            st.error("Invalid email or password.")
