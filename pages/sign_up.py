import streamlit as st
import sqlite3
import time
st.title("Sign Up")


with st.form(key="sign_up_form"):

    first_name= st.text_input("First Name", required=True)
    last_name= st.text_input("Last Name", required=True)
    ssn= st.text_input("Social Security Number", type="password", required=True)
    passport_number = st.text_input("passport number",required=True)
    email= st.text_input("Email", required=True)
    password= st.text_input("Password", type="password", required=True)
    date_of_birth = st.date_input("Date of Birth", required=True)

    if st.form_submit_button("Sign Up", use_container_width=True):

        
        if len(password) < 8 :
            st.error("please fill 8 letters")
            if len (passport_number) < 9:
                st.error("please fill 9 letters")
            if len(ssn) < 14:
                st.error("please fill 14 letters")   
        else:
      
            conn = sqlite3.connect("database/database.db")
existing_user = conn.execute(
    "SELECT email FROM users WHERE email = ?",
    (email,)
).fetchone()

if existing_user:
    st.error("This email is already registered. Please use another email.")
else:
    conn.execute("""
        INSERT INTO users(
            first_name, last_name, ssn, passport_number,
            email, password, date_of_birth)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        first_name, last_name, ssn, passport_number,
        email, password, date_of_birth
    ))

    conn.commit()
    conn.close()
st.success("Sign Up Successful!")
time.sleep(2)
st.switch_page("pages/sign_in.py")




