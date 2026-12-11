import streamlit as st

st.title("Sign In")

with st.form(key="sign_in_form"):
    st.text_input("Email", required=True)
    st.text_input("Password", type="password", required=True)

    if st.form_submit_button("Sign In", use_container_width=True):
        st.success("Sign In Successful!")
        st.switch_page("pages/home.py")
