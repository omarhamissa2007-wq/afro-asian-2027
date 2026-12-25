import streamlit as st
import sqlite3
st.title("Add Hotel")

with st.form(key="Add_hotel_form"):
    hotel_name = st.text_input("Hotel Name", required=True)
    city = st.text_input("City", required=True)
    address = st.text_input("Address", required=True)
    rating = st.number_input("Rating", min_value=1, max_value=5, required=True)
    description = st.text_area("Description", required=True)
    submitted = st.form_submit_button("Add", use_container_width=True)


if submitted:


    conn = sqlite3.connect("database/database.db")
    conn.execute("""
                    insert into hotels(hotel_name, city,address,rating,description) values(?,?,?,?,?)
    """, (hotel_name, city,address,rating,description))
    conn.commit()
    conn.close()
        