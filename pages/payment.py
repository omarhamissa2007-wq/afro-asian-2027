import streamlit as st

st.title("Payment")

st.text_input("name on card")
st.text_input("card number")
cvv = st.text_input("cvv", type="password")
end_date_of_card = st.date_input("end date of card")
st.button("booking confirmation")