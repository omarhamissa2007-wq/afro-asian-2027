import streamlit as st
from datetime import date

from database.booking_schema import ensure_booking_schema, get_connection


st.set_page_config(
    page_title="AirHost | My profile",
    page_icon="👤",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ensure_booking_schema()

user_id = st.session_state.get("user_id")
if not user_id:
    st.title("My profile")
    st.warning("Sign in to view your profile and bookings.")
    if st.button("Sign in", type="primary"):
        st.switch_page("pages/sign_in.py")
    st.stop()

conn = get_connection()
user = conn.execute(
    "SELECT first_name, last_name, email FROM users WHERE id = ?",
    (user_id,),
).fetchone()

if not user:
    conn.close()
    st.session_state.pop("user_id", None)
    st.error("This account could not be found. Please sign in again.")
    if st.button("Go to sign in"):
        st.switch_page("pages/sign_in.py")
    st.stop()

hotel_bookings = conn.execute(
    """
    SELECT booking.id, hotels.id, hotels.hotel_name, hotels.city,
           hotels.address, hotels.price_per_night,
           booking.Check_in_Date, booking.Check_out_Date,
           booking.Number_of_Guests, booking.Number_of_Rooms,
           booking.Room_Type, booking.Special_Requests, booking.Status,
           (
               SELECT payment.amount
               FROM payment
               WHERE payment.hotel_booking_id = booking.id
               ORDER BY payment.id DESC
               LIMIT 1
           )
    FROM hotal_booking AS booking
    LEFT JOIN hotels ON hotels.id = booking.hotel_id
    WHERE booking.user_id = ?
    ORDER BY booking.id DESC
    """,
    (user_id,),
).fetchall()
flight_bookings = conn.execute(
    """
    SELECT id, daparture_city, arrival_city, departure_date, return_date,
           number_of_passengers, travel_class, time_of_travel, status
    FROM flight_booking
    WHERE user_id = ?
    ORDER BY id DESC
    """,
    (user_id,),
).fetchall()
conn.close()

heading, sign_out = st.columns([5, 1], vertical_alignment="center")
with heading:
    st.title("My profile")
    st.caption(f"{user[0]} {user[1]}  •  {user[2]}")
with sign_out:
    if st.button("Sign out", width="stretch"):
        st.session_state.pop("user_id", None)
        st.switch_page("pages/home.py")

st.divider()
hotel_tab, flight_tab = st.tabs(
    [f"🏨 Hotels ({len(hotel_bookings)})", f"✈️ Flights ({len(flight_bookings)})"]
)

with hotel_tab:
    if not hotel_bookings:
        st.info("You do not have any hotel bookings yet.")
    for booking in hotel_bookings:
        (
            booking_id,
            hotel_id,
            hotel_name,
            city,
            address,
            price_per_night,
            check_in_value,
            check_out_value,
            guests,
            rooms,
            room_type,
            special_requests,
            status,
            amount,
        ) = booking
        hotel_name = hotel_name or "Hotel not linked"
        status = status or "Pending"
        with st.expander(f"{hotel_name} · {check_in_value} – {check_out_value}"):
            details, state = st.columns([3, 1])
            with details:
                st.write(f"**Location:** {city or 'Not available'}")
                st.write(f"**Room:** {room_type} · {rooms} room(s)")
                st.write(f"**Guests:** {guests}")
                if address:
                    st.write(f"**Address:** {address}")
                if special_requests:
                    st.write(f"**Requests:** {special_requests}")
                if amount is not None:
                    st.write(f"**Paid amount:** ${amount:.2f}")
            with state:
                st.metric("Status", status)

            if status.lower() == "pending":
                with st.form(f"edit_hotel_booking_{booking_id}"):
                    st.caption("Pending bookings can be changed before payment.")
                    edit_dates = st.columns(2)
                    with edit_dates[0]:
                        edited_check_in = st.date_input(
                            "Check-in",
                            value=date.fromisoformat(str(check_in_value)),
                            key=f"edit_hotel_check_in_{booking_id}",
                        )
                    with edit_dates[1]:
                        edited_check_out = st.date_input(
                            "Check-out",
                            value=date.fromisoformat(str(check_out_value)),
                            key=f"edit_hotel_check_out_{booking_id}",
                        )
                    edit_guests_rooms = st.columns(2)
                    with edit_guests_rooms[0]:
                        edited_guests = st.number_input(
                            "Guests",
                            min_value=1,
                            max_value=12,
                            value=min(max(int(guests), 1), 12),
                            key=f"edit_hotel_guests_{booking_id}",
                        )
                    with edit_guests_rooms[1]:
                        edited_rooms = st.number_input(
                            "Rooms",
                            min_value=1,
                            max_value=8,
                            value=min(max(int(rooms), 1), 8),
                            key=f"edit_hotel_rooms_{booking_id}",
                        )
                    edited_room_type = st.selectbox(
                        "Room type",
                        ["Standard room", "Deluxe room", "Suite", "Family room"],
                        index=(
                            ["Standard room", "Deluxe room", "Suite", "Family room"]
                            .index(room_type)
                            if room_type
                            in [
                                "Standard room",
                                "Deluxe room",
                                "Suite",
                                "Family room",
                            ]
                            else 0
                        ),
                        key=f"edit_hotel_type_{booking_id}",
                    )
                    edited_requests = st.text_area(
                        "Special requests",
                        value=special_requests or "",
                        key=f"edit_hotel_requests_{booking_id}",
                    )
                    save_hotel = st.form_submit_button("Save changes")

                if save_hotel:
                    if edited_check_out <= edited_check_in:
                        st.error("Check-out must be after check-in.")
                    else:
                        conn = get_connection()
                        cursor = conn.execute(
                            """
                            UPDATE hotal_booking
                            SET Check_in_Date = ?, Check_out_Date = ?,
                                Number_of_Guests = ?, Number_of_Rooms = ?,
                                Room_Type = ?, Special_Requests = ?
                            WHERE id = ? AND user_id = ? AND Status = 'Pending'
                            """,
                            (
                                edited_check_in.isoformat(),
                                edited_check_out.isoformat(),
                                edited_guests,
                                edited_rooms,
                                edited_room_type,
                                edited_requests.strip(),
                                booking_id,
                                user_id,
                            ),
                        )
                        conn.commit()
                        conn.close()
                        if cursor.rowcount:
                            st.success("Booking updated.")
                            st.rerun()
                        else:
                            st.error("This booking is no longer pending.")

            if (
                status.lower() == "pending"
                and hotel_id is not None
                and price_per_night is not None
                and st.button(
                    "Continue to payment",
                    key=f"pay_hotel_booking_{booking_id}",
                    type="primary",
                )
            ):
                check_in = date.fromisoformat(str(check_in_value))
                check_out = date.fromisoformat(str(check_out_value))
                st.session_state["selected_hotel"] = {
                    "hotel_id": hotel_id,
                    "hotel_name": hotel_name,
                    "city": city,
                    "address": address,
                    "check_in": check_in,
                    "check_out": check_out,
                    "nights": (check_out - check_in).days,
                    "guests": guests,
                    "rooms": rooms,
                    "room_type": room_type,
                    "special_requests": special_requests or "",
                    "price_per_night": price_per_night,
                    "hotel_booking_id": booking_id,
                }
                st.switch_page("pages/payment.py")

            if status.lower() != "cancelled" and st.button(
                "Cancel hotel booking",
                key=f"cancel_hotel_booking_{booking_id}",
            ):
                conn = get_connection()
                cursor = conn.execute(
                    """
                    UPDATE hotal_booking
                    SET Status = 'Cancelled'
                    WHERE id = ? AND user_id = ? AND Status != 'Cancelled'
                    """,
                    (booking_id, user_id),
                )
                conn.commit()
                conn.close()
                if cursor.rowcount:
                    st.success(
                        "Booking cancelled. No automatic payment refund was issued."
                    )
                    st.rerun()
                else:
                    st.error("This booking could not be cancelled.")

with flight_tab:
    if not flight_bookings:
        st.info("You do not have any saved flight bookings yet.")
    for booking in flight_bookings:
        (
            booking_id,
            departure_city,
            arrival_city,
            departure_value,
            return_value,
            passengers,
            travel_class,
            duration,
            status,
        ) = booking
        status = status or "Pending"
        with st.expander(
            f"{departure_city} → {arrival_city} · {departure_value}"
        ):
            details, state = st.columns([3, 1])
            with details:
                st.write(f"**Return:** {return_value}")
                st.write(f"**Passengers:** {passengers}")
                st.write(f"**Class:** {travel_class}")
                st.write(f"**Duration:** {duration}")
            with state:
                st.metric("Status", status)

            if status.lower() == "pending":
                with st.form(f"edit_flight_booking_{booking_id}"):
                    st.caption("Pending bookings can be changed before payment.")
                    edited_departure_city = st.text_input(
                        "From",
                        value=departure_city,
                        key=f"edit_flight_from_{booking_id}",
                    )
                    edited_arrival_city = st.text_input(
                        "To",
                        value=arrival_city,
                        key=f"edit_flight_to_{booking_id}",
                    )
                    flight_dates = st.columns(2)
                    with flight_dates[0]:
                        edited_departure = st.date_input(
                            "Departure",
                            value=date.fromisoformat(str(departure_value)),
                            key=f"edit_flight_departure_{booking_id}",
                        )
                    with flight_dates[1]:
                        edited_return = st.date_input(
                            "Return",
                            value=date.fromisoformat(str(return_value)),
                            key=f"edit_flight_return_{booking_id}",
                        )
                    edited_passengers = st.number_input(
                        "Passengers",
                        min_value=1,
                        max_value=9,
                        value=min(max(int(passengers), 1), 9),
                        key=f"edit_flight_passengers_{booking_id}",
                    )
                    classes = [
                        "Economy",
                        "Premium economy",
                        "Business",
                        "First class",
                    ]
                    edited_class = st.selectbox(
                        "Travel class",
                        classes,
                        index=classes.index(travel_class)
                        if travel_class in classes
                        else 0,
                        key=f"edit_flight_class_{booking_id}",
                    )
                    save_flight = st.form_submit_button("Save changes")

                if save_flight:
                    if not edited_departure_city.strip() or not edited_arrival_city.strip():
                        st.error("Enter both departure and arrival cities.")
                    elif edited_return < edited_departure:
                        st.error("Return date cannot be before departure.")
                    else:
                        conn = get_connection()
                        cursor = conn.execute(
                            """
                            UPDATE flight_booking
                            SET daparture_city = ?, arrival_city = ?,
                                departure_date = ?, return_date = ?,
                                number_of_passengers = ?, travel_class = ?
                            WHERE id = ? AND user_id = ? AND status = 'Pending'
                            """,
                            (
                                edited_departure_city.strip(),
                                edited_arrival_city.strip(),
                                edited_departure.isoformat(),
                                edited_return.isoformat(),
                                edited_passengers,
                                edited_class,
                                booking_id,
                                user_id,
                            ),
                        )
                        conn.commit()
                        conn.close()
                        if cursor.rowcount:
                            st.success("Booking updated.")
                            st.rerun()
                        else:
                            st.error("This booking is no longer pending.")

            if status.lower() != "cancelled" and st.button(
                "Cancel flight booking",
                key=f"cancel_flight_booking_{booking_id}",
            ):
                conn = get_connection()
                cursor = conn.execute(
                    """
                    UPDATE flight_booking
                    SET status = 'Cancelled'
                    WHERE id = ? AND user_id = ? AND status != 'Cancelled'
                    """,
                    (booking_id, user_id),
                )
                conn.commit()
                conn.close()
                if cursor.rowcount:
                    st.success(
                        "Booking cancelled. No automatic payment refund was issued."
                    )
                    st.rerun()
                else:
                    st.error("This booking could not be cancelled.")
