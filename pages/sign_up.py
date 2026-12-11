import streamlit as st
import time
st.title("Sign Up")


with st.form(key="sign_up_form"):

    st.text_input("First Name", required=True)
    st.text_input("Last Name", required=True)
    st.text_input("Email", required=True)
    st.text_input("Password", type="password", required=True)
    st.text_input("Social Security Number", type="password", required=True)
    date_of_birth = st.date_input("Date of Birth", required=True)
    if st.form_submit_button("Sign Up", use_container_width=True):
        st.success("Sign Up Successful!")
        time.sleep(2)
        st.switch_page("pages/sign_in.py")

