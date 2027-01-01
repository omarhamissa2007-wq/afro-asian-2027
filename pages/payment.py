from datetime import date

import streamlit as st
from database.booking_schema import (
    ensure_booking_schema,
    get_connection,
)


ensure_booking_schema()

st.set_page_config(
    page_title="AirHost | Payment",
    page_icon="💳",
    layout="wide",
)

st.title("Complete your booking")
selected_hotel = st.session_state.get("selected_hotel")
selected_flight = st.session_state.get("selected_flight")

if not selected_hotel and not selected_flight:
    st.warning("Select a flight or hotel before opening payment.")
    hotel_column, flight_column = st.columns(2)
    with hotel_column:
        if st.button("Find a hotel", type="primary"):
            st.switch_page("pages/hotals_booking.py")
    with flight_column:
        if st.button("Find a flight"):
            st.switch_page("pages/flight_booking.py")
    st.stop()

user_id = st.session_state.get("user_id")
if not user_id:
    st.warning("Sign in to complete this booking.")
    if st.button("Sign in", type="primary"):
        st.switch_page("pages/sign_in.py")
    st.stop()

if selected_flight:
    conn = get_connection()
    booking = conn.execute(
        """
        SELECT booking.id, flights.flight_number, flights.airline,
               flights.departure_city, flights.arrival_city,
               booking.departure_date, booking.return_date,
               flights.departure_time, flights.arrival_time, flights.duration,
               flights.price, booking.number_of_passengers,
               booking.travel_class
        FROM flight_booking AS booking
        JOIN flights
          ON flights.id = ?
         AND lower(trim(flights.departure_city)) =
             lower(trim(booking.daparture_city))
         AND lower(trim(flights.arrival_city)) =
             lower(trim(booking.arrival_city))
         AND flights.departure_date = booking.departure_date
         AND flights.return_date = booking.return_date
        WHERE booking.id = ? AND booking.user_id = ?
          AND booking.status = 'Pending'
        """,
        (
            selected_flight.get("flight_id"),
            selected_flight.get("flight_booking_id"),
            user_id,
        ),
    ).fetchone()
    conn.close()

    if not booking:
        st.error("This flight booking is no longer pending or could not be found.")
        st.stop()

    (
        booking_id,
        flight_number,
        airline,
        departure_city,
        arrival_city,
        departure_value,
        return_value,
        departure_time,
        arrival_time,
        duration,
        price_per_passenger,
        passengers,
        travel_class,
    ) = booking
    amount = price_per_passenger * passengers
    selected_flight = {
        "flight_id": selected_flight["flight_id"],
        "flight_booking_id": booking_id,
        "flight_number": flight_number,
        "airline": airline,
        "departure_city": departure_city,
        "arrival_city": arrival_city,
        "departure_date": departure_value,
        "return_date": return_value,
        "departure_time": departure_time,
        "arrival_time": arrival_time,
        "duration": duration,
        "passengers": passengers,
        "travel_class": travel_class,
        "price_per_passenger": price_per_passenger,
    }
    st.session_state["selected_flight"] = selected_flight
else:
    conn = get_connection()
    booking = conn.execute(
        """
        SELECT booking.id, hotels.hotel_name, hotels.city, hotels.address,
               hotels.price_per_night, booking.Check_in_Date,
               booking.Check_out_Date, booking.Number_of_Guests,
               booking.Number_of_Rooms, booking.Room_Type,
               booking.Special_Requests
        FROM hotal_booking AS booking
        JOIN hotels ON hotels.id = booking.hotel_id
        WHERE booking.id = ? AND booking.user_id = ? AND booking.Status = 'Pending'
        """,
        (selected_hotel.get("hotel_booking_id"), user_id),
    ).fetchone()
    conn.close()

    if not booking:
        st.error("This booking is no longer pending or could not be found.")
        st.stop()

    (
        booking_id,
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
    ) = booking
    if price_per_night is None:
        st.error("This hotel does not have a nightly price set.")
        st.stop()

    selected_hotel = {
        "hotel_booking_id": booking_id,
        "hotel_name": hotel_name,
        "city": city,
        "address": address,
        "price_per_night": price_per_night,
        "check_in": date.fromisoformat(str(check_in_value)),
        "check_out": date.fromisoformat(str(check_out_value)),
        "nights": (
            date.fromisoformat(str(check_out_value))
            - date.fromisoformat(str(check_in_value))
        ).days,
        "guests": guests,
        "rooms": rooms,
        "room_type": room_type,
        "special_requests": special_requests or "",
    }
    st.session_state["selected_hotel"] = selected_hotel

summary, payment = st.columns([1, 1])

with summary:
    st.subheader("Booking summary")
    with st.container(border=True):
        if selected_flight:
            st.markdown(
                f"### ✈️ {selected_flight['airline']} "
                f"({selected_flight['flight_number']})"
            )
            st.write(
                f"{selected_flight['departure_city']} → "
                f"{selected_flight['arrival_city']}"
            )
            st.write(
                f"{selected_flight['departure_date']} – "
                f"{selected_flight['return_date']}"
            )
            st.write(
                f"{selected_flight['departure_time']} → "
                f"{selected_flight['arrival_time']} · "
                f"{selected_flight['duration']}"
            )
            st.write(
                f"{selected_flight['passengers']} passenger(s) · "
                f"{selected_flight['travel_class']}"
            )
            st.caption(
                f"${selected_flight['price_per_passenger']:.2f} per passenger"
            )
            st.divider()
            st.markdown(f"## Total  ${amount:.2f}")
        else:
            amount = (
                selected_hotel["price_per_night"]
                * selected_hotel["nights"]
                * selected_hotel["rooms"]
            )
            st.markdown(f"### {selected_hotel['hotel_name']}")
            st.write(f"{selected_hotel['city']} • {selected_hotel['address']}")
            st.write(
                f"{selected_hotel['check_in']:%d %b %Y} – "
                f"{selected_hotel['check_out']:%d %b %Y}"
            )
            st.write(
                f"{selected_hotel['nights']} nights • "
                f"{selected_hotel['rooms']} room(s) • "
                f"{selected_hotel['guests']} guest(s)"
            )
            st.write(selected_hotel["room_type"])
            st.divider()
            st.markdown(f"## Total  ${amount:.2f}")

with payment:
    st.subheader("Payment details")
    with st.form("payment_form"):
        name_on_card = st.text_input("Name on card")
        card_number = st.text_input("Card number", max_chars=19)
        card_details = st.columns(2)
        with card_details[0]:
            cvv = st.text_input("CVV", type="password", max_chars=3)
        with card_details[1]:
            end_date = st.date_input(
                "Card expiry",
                value=date.today().replace(year=date.today().year + 3),
            )

        submitted = st.form_submit_button(
            "Confirm booking",
            type="primary",
            width="stretch",
        )

    if submitted:
        if not name_on_card.strip():
            st.error("Enter the name on the card.")
        elif len(card_number.replace(" ", "")) < 12:
            st.error("Enter a valid card number.")
        elif len(cvv) < 3:
            st.error("Enter a valid CVV.")
        else:
            conn = get_connection()
            user_details = conn.execute(
                """
                SELECT first_name, last_name, email
                FROM users
                WHERE id = ?
                """,
                (user_id,),
            ).fetchone()
            if not user_details:
                conn.close()
                st.error("Your account could not be found; please sign in again.")
                st.stop()

            if selected_flight:
                booking_id = selected_flight["flight_booking_id"]
                booking_update = conn.execute(
                    """
                    UPDATE flight_booking
                    SET status = 'Confirmed'
                    WHERE id = ? AND user_id = ? AND status = 'Pending'
                    """,
                    (booking_id, user_id),
                )
                flight_booking_id = booking_id
                hotel_booking_id = None
                success_message = "Flight booking confirmed!"
            else:
                booking_id = selected_hotel["hotel_booking_id"]
                booking_update = conn.execute(
                    """
                    UPDATE hotal_booking
                    SET Status = 'Confirmed'
                    WHERE id = ? AND user_id = ? AND Status = 'Pending'
                    """,
                    (booking_id, user_id),
                )
                flight_booking_id = None
                hotel_booking_id = booking_id
                success_message = "Hotel booking confirmed!"

            if not booking_update.rowcount:
                conn.rollback()
                conn.close()
                st.error("This booking is no longer pending; payment was not recorded.")
            else:
                conn.execute(
                    """
                    INSERT INTO payment (
                        user_id, frist_name, last_name, email, name_on_card,
                        card_number, cvv, end_date, flight_booking_id,
                        hotel_booking_id, amount, status, payment_date
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
                    """,
                    (
                        user_id,
                        user_details[0],
                        user_details[1],
                        user_details[2],
                        name_on_card.strip(),
                        card_number.replace(" ", ""),
                        cvv,
                        end_date.isoformat(),
                        flight_booking_id,
                        hotel_booking_id,
                        amount,
                        "Confirmed",
                    ),
                )
                conn.commit()
                conn.close()
                st.success(success_message)
                st.session_state.pop("selected_hotel", None)
                st.session_state.pop("selected_flight", None)
                st.switch_page("pages/home.py")