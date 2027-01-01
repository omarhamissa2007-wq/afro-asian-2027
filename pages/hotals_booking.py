from datetime import time

import streamlit as st
from database.booking_schema import ensure_booking_schema, get_connection


def get_hotels(destination):
    ensure_booking_schema()
    conn = get_connection()
    rows = conn.execute(
        """
        SELECT id, hotel_name, city, address, rating, description,
               photo_url, price_per_night
        FROM hotels
        """
    ).fetchall()
    conn.close()

    destination = destination.strip().lower()
    if not destination:
        return rows

    return [
        row
        for row in rows
        if destination in " ".join(str(value).lower() for value in row[1:5])
    ]


ensure_booking_schema()

st.set_page_config(
    page_title="AirHost | Hotel Booking",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="collapsed",
)

top = st.columns([1, 5, 1], vertical_alignment="center")
with top[0]:
    if st.button("← Back", width="stretch"):
        st.switch_page("pages/home.py")
with top[1]:
    st.title("Find your stay")
with top[2]:
    if st.button("Sign out", width="stretch"):
        st.session_state.pop("user_id", None)
        st.switch_page("pages/home.py")

search = st.session_state.get("hotel_search")
if not search:
    st.warning("Choose a destination and travel dates from the home page.")
    if st.button("Search hotels", type="primary"):
        st.switch_page("pages/home.py")
    st.stop()

destination = search["destination"]
check_in = search["check_in"]
check_out = search["check_out"]
guests = search["guests"]
rooms = search["rooms"]
nights = max((check_out - check_in).days, 1)

st.caption(f"{destination}  •  {check_in:%d %b %Y} – {check_out:%d %b %Y}")

if st.session_state.get("hotel_search_dirty"):
    st.session_state.pop("hotel_search_dirty", None)

controls = st.columns([2, 1, 1, 1])
with controls[0]:
    destination_filter = st.text_input("Destination", value=destination)
with controls[1]:
    new_check_in = st.date_input("Check-in", value=check_in)
with controls[2]:
    new_check_out = st.date_input("Check-out", value=check_out)
with controls[3]:
    room_count = st.number_input("Rooms", min_value=1, max_value=8, value=rooms)

if new_check_out <= new_check_in:
    st.warning("Check-out must be after check-in.")
    st.stop()

filtered_hotels = get_hotels(destination_filter)
st.subheader(f"{len(filtered_hotels)} stays available")

if not filtered_hotels:
    st.info("No hotels match this destination.")
    st.stop()

room_type = st.selectbox(
    "Room type",
    ["Standard room", "Deluxe room", "Suite", "Family room"],
)
guest_count = st.number_input(
    "Guests",
    min_value=1,
    max_value=12,
    value=guests,
)
arrival_time = st.time_input("Expected arrival time", value=time(15, 0))
special_requests = st.text_area(
    "Special requests",
    placeholder="Example: high floor, late arrival, or nearby elevator",
)

for hotel in filtered_hotels:
    hotel_id, name, city, address, rating, description, photo_url, price = hotel

    card = st.container(border=True)
    with card:
        image, details, action = st.columns([1, 3, 1], vertical_alignment="center")
        with image:
            if photo_url:
                st.image(photo_url, use_container_width=True)
            else:
                st.markdown(
                    "<div style='height:150px;border-radius:12px;background:"
                    "linear-gradient(135deg,#d8e8f7,#90b4d7);display:flex;"
                    "align-items:center;justify-content:center;font-size:48px;'>🏨</div>",
                    unsafe_allow_html=True,
                )
        with details:
            st.subheader(name)
            st.caption(f"{city} • {address}")
            st.write(f"{'★' * int(rating)} {rating:.1f}/5")
            st.write(description or "Comfortable stay in a convenient location.")
            st.caption(f"{nights} night{'s' if nights != 1 else ''}")
        with action:
            if price is None:
                st.warning("Price not set")
                st.caption("Contact the administrator to add a nightly rate.")
            else:
                st.markdown(
                    f"<div style='text-align:right;'><small>from</small>"
                    f"<h3>${price:.2f}</h3><small>per night</small></div>",
                    unsafe_allow_html=True,
                )
            if price is not None and st.button(
                "Choose hotel",
                key=f"choose_hotel_{hotel_id}",
                type="primary",
                width="stretch",
            ):
                user_id = st.session_state.get("user_id")
                if not user_id:
                    st.warning("Please sign in before booking a hotel.")
                    st.switch_page("pages/sign_in.py")

                conn = get_connection()
                cursor = conn.execute(
                    """
                    INSERT INTO hotal_booking (
                        user_id, Check_in_Date, Check_out_Date,
                        Expected_Arrival_Time, Number_of_Guests,
                        Room_Type, Special_Requests, hotel_id,
                        Number_of_Rooms, Status
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
                    """,
                    (
                        user_id,
                        new_check_in.isoformat(),
                        new_check_out.isoformat(),
                        arrival_time.strftime("%H:%M"),
                        guest_count,
                        room_type,
                        special_requests.strip(),
                        hotel_id,
                        room_count,
                    ),
                )
                hotel_booking_id = cursor.lastrowid
                conn.commit()
                conn.close()

                st.session_state.pop("selected_flight", None)
                st.session_state["selected_hotel"] = {
                    "hotel_id": hotel_id,
                    "hotel_name": name,
                    "city": city,
                    "address": address,
                    "check_in": new_check_in,
                    "check_out": new_check_out,
                    "nights": (new_check_out - new_check_in).days,
                    "guests": guest_count,
                    "rooms": room_count,
                    "room_type": room_type,
                    "special_requests": special_requests.strip(),
                    "price_per_night": price,
                    "hotel_booking_id": hotel_booking_id,
                }
                st.switch_page("pages/payment.py")