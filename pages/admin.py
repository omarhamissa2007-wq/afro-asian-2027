from datetime import date, time

import streamlit as st

from database.booking_schema import ensure_booking_schema, get_connection


st.set_page_config(page_title="AirHost | Admin", page_icon="⚙️", layout="wide")
ensure_booking_schema()

st.title("لوحة الإدارة")
hotel_tab, flight_tab, report_tab = st.tabs(
    ["🏨 الفنادق", "✈️ الرحلات", "📊 التقارير"]
)

with hotel_tab:
    st.subheader("إضافة فندق")
    with st.form(key="Add_hotel_form"):
        hotel_name = st.text_input("Hotel Name")
        city = st.text_input("City")
        address = st.text_input("Address")
        rating = st.number_input("Rating", min_value=1, max_value=5, value=3)
        description = st.text_area("Description")
        price_per_night = st.number_input(
            "Price per Night ($)", min_value=0.01, step=1.0, format="%.2f"
        )
        photo_url = st.text_input("Photo URL")
        add_hotel = st.form_submit_button("Add hotel", use_container_width=True)

    if add_hotel:
        if not hotel_name.strip() or not city.strip() or not address.strip():
            st.error("Enter the hotel name, city, and address.")
        else:
            conn = get_connection()
            try:
                conn.execute(
                    """
                    INSERT INTO hotels (
                        hotel_name, city, address, rating, description, photo_url,
                        price_per_night
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        hotel_name.strip(),
                        city.strip(),
                        address.strip(),
                        rating,
                        description.strip(),
                        photo_url.strip(),
                        price_per_night,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
            st.success("Hotel added.")

    conn = get_connection()
    try:
        hotels = conn.execute(
            """
            SELECT id, hotel_name, city, price_per_night
            FROM hotels
            ORDER BY hotel_name
            """
        ).fetchall()
    finally:
        conn.close()

    if hotels:
        st.subheader("Update hotel price")
        selected_hotel = st.selectbox(
            "Hotel",
            hotels,
            format_func=lambda hotel: f"{hotel[1]} — {hotel[2]} (#{hotel[0]})",
        )
        with st.form("update_hotel_price"):
            price_entry = st.text_input(
                "Price per Night ($)",
                value=(
                    ""
                    if selected_hotel[3] is None
                    else str(selected_hotel[3])
                ),
            )
            update_price = st.form_submit_button("Save price")

        if update_price:
            try:
                updated_price = float(price_entry)
                if updated_price <= 0:
                    raise ValueError
            except ValueError:
                st.error("Enter a price greater than zero.")
            else:
                conn = get_connection()
                try:
                    conn.execute(
                        "UPDATE hotels SET price_per_night = ? WHERE id = ?",
                        (updated_price, selected_hotel[0]),
                    )
                    conn.commit()
                finally:
                    conn.close()
                st.success("Hotel price updated.")
with flight_tab:
    st.subheader("إضافة رحلة طيران")
    today = date.today()

    with st.form("add_flight_form"):
        flight_identity = st.columns(2)
        with flight_identity[0]:
            flight_number = st.text_input("رقم الرحلة", placeholder="مثال: AH204")
        with flight_identity[1]:
            airline = st.text_input("شركة الطيران", placeholder="اسم الشركة")

        flight_route = st.columns(2)
        with flight_route[0]:
            departure_city = st.text_input("مدينة المغادرة")
        with flight_route[1]:
            arrival_city = st.text_input("مدينة الوصول")

        flight_dates = st.columns(2)
        with flight_dates[0]:
            departure_date = st.date_input(
                "تاريخ المغادرة",
                value=today,
                min_value=today,
                format="DD/MM/YYYY",
            )
        with flight_dates[1]:
            return_date = st.date_input(
                "تاريخ العودة",
                value=max(today, departure_date),
                min_value=today,
                format="DD/MM/YYYY",
            )

        flight_times = st.columns(2)
        with flight_times[0]:
            departure_time = st.time_input("وقت المغادرة", value=time(8, 0))
        with flight_times[1]:
            arrival_time = st.time_input("وقت الوصول", value=time(12, 0))

        flight_details = st.columns(2)
        with flight_details[0]:
            duration = st.time_input("مدة الرحلة", value=time(4, 0))
        with flight_details[1]:
            price = st.number_input(
                "السعر لكل مسافر ($)",
                min_value=0.01,
                value=100.0,
                step=10.0,
                format="%.2f",
            )

        add_flight = st.form_submit_button(
            "إضافة الرحلة",
            type="primary",
            use_container_width=True,
        )

    if add_flight:
        required_fields = (
            flight_number.strip(),
            airline.strip(),
            departure_city.strip(),
            arrival_city.strip(),
        )
        if not all(required_fields):
            st.error("أكمل رقم الرحلة وشركة الطيران ومدينتي المغادرة والوصول.")
        elif departure_city.strip().casefold() == arrival_city.strip().casefold():
            st.error("يجب أن تختلف مدينة الوصول عن مدينة المغادرة.")
        elif return_date < departure_date:
            st.error("تاريخ العودة يجب أن يكون في يوم المغادرة أو بعده.")
        elif duration == time(0, 0):
            st.error("أدخل مدة رحلة أكبر من صفر.")
        else:
            conn = get_connection()
            try:
                conn.execute(
                    """
                    INSERT INTO flights (
                        flight_number, airline, departure_city, arrival_city,
                        departure_date, return_date, departure_time,
                        arrival_time, duration, price
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """,
                    (
                        flight_number.strip(),
                        airline.strip(),
                        departure_city.strip(),
                        arrival_city.strip(),
                        departure_date.isoformat(),
                        return_date.isoformat(),
                        departure_time.strftime("%H:%M:%S"),
                        arrival_time.strftime("%H:%M:%S"),
                        duration.strftime("%H:%M:%S"),
                        price,
                    ),
                )
                conn.commit()
            finally:
                conn.close()
            st.success("تمت إضافة الرحلة بنجاح.")

    conn = get_connection()
    try:
        flights = conn.execute(
            """
            SELECT flight_number, airline, departure_city, arrival_city,
                   departure_date, return_date, departure_time, arrival_time,
                   duration, price
            FROM flights
            ORDER BY departure_date, departure_time
            """
        ).fetchall()
    finally:
        conn.close()

    st.subheader("الرحلات المسجلة")
    if not flights:
        st.info("لم تتم إضافة رحلات حتى الآن.")
    else:
        for flight in flights:
            (
                number,
                airline_name,
                from_city,
                to_city,
                flight_departure,
                flight_return,
                time_departure,
                time_arrival,
                flight_duration,
                flight_price,
            ) = flight
            with st.container(border=True):
                flight_columns = st.columns([1, 2, 2, 2, 1])
                flight_columns[0].markdown(f"**{number}**")
                flight_columns[1].write(airline_name)
                flight_columns[2].write(f"{from_city} → {to_city}")
                flight_columns[3].write(
                    f"{flight_departure} · {time_departure} – {time_arrival}"
                )
                flight_columns[4].write(f"${flight_price:.2f}")

with report_tab:
    st.subheader("تقرير الحجوزات")

    hotel_report_tab, flight_report_tab = st.tabs(
        ["🏨 حجوزات الفنادق", "✈️ حجوزات الرحلات"]
    )

    with hotel_report_tab:
        conn = get_connection()
        try:
            hotel_bookings = conn.execute(
                """
                SELECT
                    booking.id,
                    users.first_name || ' ' || users.last_name,
                    users.email,
                    hotels.hotel_name,
                    hotels.city,
                    booking.Check_in_Date,
                    booking.Check_out_Date,
                    booking.Number_of_Guests,
                    booking.Number_of_Rooms,
                    booking.Room_Type,
                    booking.Status,
                    (
                        SELECT payment.amount
                        FROM payment
                        WHERE payment.hotel_booking_id = booking.id
                        ORDER BY payment.id DESC
                        LIMIT 1
                    )
                FROM hotal_booking AS booking
                LEFT JOIN users ON users.id = booking.user_id
                LEFT JOIN hotels ON hotels.id = booking.hotel_id
                ORDER BY booking.id DESC
                """
            ).fetchall()
        finally:
            conn.close()

        if not hotel_bookings:
            st.info("لا توجد حجوزات فنادق حتى الآن.")
        else:
            st.dataframe(
                [
                    {
                        "رقم الحجز": booking[0],
                        "اسم العميل": booking[1] or "—",
                        "البريد الإلكتروني": booking[2] or "—",
                        "الفندق": booking[3] or "—",
                        "المدينة": booking[4] or "—",
                        "تاريخ الوصول": booking[5],
                        "تاريخ المغادرة": booking[6],
                        "عدد الضيوف": booking[7],
                        "عدد الغرف": booking[8],
                        "نوع الغرفة": booking[9] or "—",
                        "الحالة": booking[10] or "Pending",
                        "المبلغ المدفوع": booking[11],
                    }
                    for booking in hotel_bookings
                ],
                use_container_width=True,
                hide_index=True,
            )

    with flight_report_tab:
        conn = get_connection()
        try:
            flight_bookings = conn.execute(
                """
                SELECT
                    booking.id,
                    users.first_name || ' ' || users.last_name,
                    users.email,
                    booking.daparture_city,
                    booking.arrival_city,
                    booking.departure_date,
                    booking.return_date,
                    booking.number_of_passengers,
                    booking.time_of_travel,
                    booking.travel_class,
                    booking.status,
                    (
                        SELECT payment.amount
                        FROM payment
                        WHERE payment.flight_booking_id = booking.id
                        ORDER BY payment.id DESC
                        LIMIT 1
                    )
                FROM flight_booking AS booking
                LEFT JOIN users ON users.id = booking.user_id
                ORDER BY booking.id DESC
                """
            ).fetchall()
        finally:
            conn.close()

        if not flight_bookings:
            st.info("لا توجد حجوزات رحلات حتى الآن.")
        else:
            st.dataframe(
                [
                    {
                        "رقم الحجز": booking[0],
                        "اسم العميل": booking[1] or "—",
                        "البريد الإلكتروني": booking[2] or "—",
                        "مدينة المغادرة": booking[3],
                        "مدينة الوصول": booking[4],
                        "تاريخ المغادرة": booking[5],
                        "تاريخ العودة": booking[6],
                        "عدد المسافرين": booking[7],
                        "مدة الرحلة": booking[8],
                        "درجة السفر": booking[9] or "—",
                        "الحالة": booking[10] or "Pending",
                        "المبلغ المدفوع": booking[11],
                    }
                    for booking in flight_bookings
                ],
                use_container_width=True,
                hide_index=True,
            )
        