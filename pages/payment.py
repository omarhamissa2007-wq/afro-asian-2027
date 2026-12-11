import streamlit as st
import time
st.title("Payment")
with st.form(key="payment_form"):
    st.text_input("Name on Card", required=True)
    st.text_input("Card Number", required=True)
    cvv = st.text_input("CVV", type="password", required=True)
    end_date_of_card = st.date_input("End Date of Card", required=True)

    if st.form_submit_button("Booking Confirmation", use_container_width=True):
        st.success("Booking Confirmation Successful!")
        time.sleep(2)
        st.switch_page("pages/home.py")