import streamlit as st

st.title("Sign Up")

st.text_input("First Name")
st.text_input("Last Name")
st.text_input("Email")
st.text_input("Password", type="password")
st.text_input("Social Security Number", type="password")
date_of_birth = st.date_input("Date of Birth")
st.button("Sign Up")
