from datetime import date, time

import streamlit as st

from database.booking_schema import ensure_booking_schema, get_connection


TRAVEL_CLASSES = [
    "Economy",
    "Premium economy",
    "Business",
    "First class",
]


st.set_page_config(
    page_title="AirHost | حجز الطيران",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

ensure_booking_schema()

top = st.columns([1, 5, 1], vertical_alignment="center")
with top[0]:
    if st.button("← الرئيسية", width="stretch"):
        st.switch_page("pages/home.py")
with top[1]:
    st.title("حجز تذاكر الطيران")
with top[2]:
    if st.session_state.get("user_id"):
        if st.button("تسجيل الخروج", width="stretch"):
            st.session_state.pop("user_id", None)
            st.switch_page("pages/home.py")
    elif st.button("تسجيل الدخول", width="stretch"):
        st.switch_page("pages/sign_in.py")

st.write("اختر رحلتك وغيّر تفاصيل السفر حسب خططك.")

search = st.session_state.get("flight_search_data")
if search is None:
    search = st.session_state.get("flight_search_form")
    if search is not None:
        st.session_state["flight_search_data"] = search
st.session_state.pop("flight_search_form", None)

if not search:
    st.info("ابدأ بالبحث عن رحلتك من الصفحة الرئيسية.")
    if st.button("العودة للبحث", type="primary"):
        st.switch_page("pages/home.py")
    st.stop()

today = date.today()
departure = max(search["departure"], today)
return_date = max(search["return_date"], departure)
travel_class = search["travel_class"]
if travel_class not in TRAVEL_CLASSES:
    travel_class = TRAVEL_CLASSES[0]

st.subheader("تفاصيل البحث عن الرحلة")
locations = st.columns(2)
with locations[0]:
    origin = st.text_input(
        "مدينة المغادرة",
        value=search["origin"],
        key="flight_origin_filter",
    )
with locations[1]:
    destination = st.text_input(
        "مدينة الوصول",
        value=search["destination"],
        key="flight_destination_filter",
    )

flight_dates = st.columns(2)
with flight_dates[0]:
    departure_date = st.date_input(
        "تاريخ الذهاب",
        value=departure,
        min_value=today,
        format="DD/MM/YYYY",
        key="flight_departure_filter",
    )
with flight_dates[1]:
    return_date = st.date_input(
        "تاريخ العودة",
        value=return_date,
        min_value=today,
        format="DD/MM/YYYY",
        key="flight_return_filter",
    )

preferences = st.columns(2)
with preferences[0]:
    passengers = st.number_input(
        "عدد المسافرين",
        min_value=1,
        max_value=9,
        value=min(max(int(search["passengers"]), 1), 9),
        key="flight_passengers_filter",
    )
with preferences[1]:
    travel_class = st.selectbox(
        "درجة السفر",
        TRAVEL_CLASSES,
        index=TRAVEL_CLASSES.index(travel_class),
        key="flight_class_filter",
    )

origin = origin.strip()
destination = destination.strip()
if not origin or not destination:
    st.warning("أدخل مدينة المغادرة ومدينة الوصول.")
    st.stop()
if origin.casefold() == destination.casefold():
    st.warning("اختر مدينة وصول مختلفة عن مدينة المغادرة.")
    st.stop()
if return_date < departure_date:
    st.warning("يجب أن يكون تاريخ العودة في يوم الذهاب أو بعده.")
    st.stop()

st.caption(
    f"{origin} → {destination}  •  "
    f"{departure_date:%d %b %Y} – {return_date:%d %b %Y}"
)

conn = get_connection()
try:
    flights = conn.execute(
        """
        SELECT id, flight_number, airline, departure_city, arrival_city,
               departure_date, return_date, departure_time, arrival_time,
               duration, price
        FROM flights
        WHERE lower(trim(departure_city)) = lower(trim(?))
          AND lower(trim(arrival_city)) = lower(trim(?))
          AND departure_date = ?
          AND return_date = ?
        ORDER BY departure_time
        """,
        (
            origin,
            destination,
            departure_date.isoformat(),
            return_date.isoformat(),
        ),
    ).fetchall()
finally:
    conn.close()

st.subheader(f"{len(flights)} رحلة متاحة")
if not flights:
    st.info("لا توجد رحلات مطابقة لهذه المدن والتواريخ.")
    st.stop()

for flight in flights:
    (
        flight_id,
        flight_number,
        airline_name,
        flight_origin,
        flight_destination,
        flight_departure,
        flight_return,
        time_departure,
        time_arrival,
        flight_duration,
        flight_price,
    ) = flight
    duration_time = time.fromisoformat(str(flight_duration))
    duration_hours = (
        duration_time.hour
        + duration_time.minute / 60
        + duration_time.second / 3600
    )
    total_price = flight_price * passengers

    with st.container(border=True):
        flight_info, travel_info, price_column = st.columns(
            [3, 2, 1],
            vertical_alignment="center",
        )
        with flight_info:
            st.subheader(f"✈️ {airline_name}")
            st.caption(f"رقم الرحلة: {flight_number}")
            st.markdown(f"### {time_departure}  →  {time_arrival}")
            st.write(f"{flight_origin} → {flight_destination}")
            st.caption(f"مدة الرحلة: {duration_hours:.1f} ساعة")
        with travel_info:
            st.write(
                f"**الذهاب:** {flight_departure} · "
                f"**العودة:** {flight_return}"
            )
            st.write(f"**درجة السفر:** {travel_class}")
            st.write(f"**المسافرون:** {passengers}")
            st.caption(f"${flight_price:.2f} لكل مسافر")
        with price_column:
            st.markdown(f"### ${total_price:.2f}")
            st.caption("الإجمالي")
            if st.button(
                "اختيار الرحلة",
                key=f"choose_flight_{flight_id}",
                type="primary",
                width="stretch",
            ):
                user_id = st.session_state.get("user_id")
                if not user_id:
                    st.warning("سجّل الدخول أولاً لإتمام حجز الرحلة.")
                    st.switch_page("pages/sign_in.py")
                    st.stop()

                conn = get_connection()
                try:
                    cursor = conn.execute(
                        """
                        INSERT INTO flight_booking (
                            user_id, daparture_city, arrival_city,
                            departure_date, return_date,
                            number_of_passengers, time_of_travel,
                            travel_class, status
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Pending')
                        """,
                        (
                            user_id,
                            flight_origin,
                            flight_destination,
                            flight_departure,
                            flight_return,
                            passengers,
                            duration_hours,
                            travel_class,
                        ),
                    )
                    conn.commit()
                    booking_id = cursor.lastrowid
                finally:
                    conn.close()

                st.session_state.pop("selected_hotel", None)
                st.session_state["selected_flight"] = {
                    "flight_id": flight_id,
                    "flight_booking_id": booking_id,
                }
                st.switch_page("pages/payment.py")
