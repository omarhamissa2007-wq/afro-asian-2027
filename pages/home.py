import streamlit as st
from datetime import date, timedelta




st.set_page_config(
    page_title="AirHost | Flights & Hotels",
    page_icon="✈️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

header = st.columns([1, 3.8, 1, 1], vertical_alignment="center")
with header[0]:
    st.image("logo/logo.jpeg", width=100)
with header[1]:
    st.title("AirHost")
    st.caption("FLIGHTS  •  HOTELS  •  YOUR NEXT ADVENTURE")
with header[2]:
    if st.session_state.get("user_id"):
        if st.button("My profile", width="stretch"):
            st.switch_page("pages/profile.py")
    elif st.button("Sign in", width="stretch"):
        st.switch_page("pages/sign_in.py")
with header[3]:
    if st.session_state.get("user_id"):
        if st.button("Sign out", width="stretch"):
            st.session_state.pop("user_id", None)
            st.rerun()
    elif st.button("Create account", type="primary", width="stretch"):
        st.switch_page("pages/sign_up.py")

st.divider()

intro, intro_image = st.columns([1.25, 1], vertical_alignment="center")
with intro:
    st.caption("✦  TRAVEL WITH AIRHOST")
    st.title("Your journey, all in one place.")
    st.write(
        "احجز رحلتك وإقامتك بسهولة، واكتشف وجهتك القادمة مع AirHost."
    )
    st.write(
        "Find the right flight, choose a welcoming stay, and plan your trip "
        "with everything together."
    )
with intro_image:
    st.image("logo/logo.jpeg", width="stretch")

st.divider()
st.subheader("Plan your next trip")
st.write("Search flights or find a hotel in just a few steps.")

flight_tab, hotel_tab = st.tabs(["✈️  Flights", "🏨  Hotels"])

with flight_tab:
    with st.form("flight_search"):
        flight_locations = st.columns(2)
        with flight_locations[0]:
            origin = st.text_input("From", placeholder="City or airport")
        with flight_locations[1]:
            destination = st.text_input("To", placeholder="Where do you want to go?")

        flight_dates = st.columns(2)
        with flight_dates[0]:
            departure_date = st.date_input("Departure", value=date.today())
        with flight_dates[1]:
            return_date = st.date_input(
                "Return", value=date.today() + timedelta(days=7)
            )

        flight_details = st.columns(2)
        with flight_details[0]:
            passengers = st.number_input(
                "Travelers", min_value=1, max_value=9, value=1
            )
        with flight_details[1]:
            travel_class = st.selectbox(
                "Travel class", ["Economy", "Premium economy", "Business", "First class"]
            )

        search_flights = st.form_submit_button(
            "Search flights", type="primary", width="stretch"
        )

    if search_flights:
        if not origin.strip() or not destination.strip():
            st.warning("Enter both your departure city and destination.")
        elif return_date < departure_date:
            st.warning("Your return date cannot be before your departure date.")
        else:
            st.session_state["flight_search_data"] = {
                "origin": origin.strip(),
                "destination": destination.strip(),
                "departure": departure_date,
                "return_date": return_date,
                "passengers": passengers,
                "travel_class": travel_class,
            }
            st.switch_page("pages/flight_booking.py")

with hotel_tab:
    with st.form("hotel_search_form"):
        hotel_destination = st.text_input(
            "Where are you staying?", placeholder="City, region, or hotel"
        )

        hotel_dates = st.columns(2)
        with hotel_dates[0]:
            check_in = st.date_input(
                "Check-in", value=date.today(), key="hotel_check_in"
            )
        with hotel_dates[1]:
            check_out = st.date_input(
                "Check-out",
                value=date.today() + timedelta(days=2),
                key="hotel_check_out",
            )

        guest_options = st.columns(2)
        with guest_options[0]:
            guests = st.number_input(
                "Guests", min_value=1, max_value=12, value=2, key="hotel_guests"
            )
        with guest_options[1]:
            rooms = st.number_input(
                "Rooms", min_value=1, max_value=8, value=1, key="hotel_rooms"
            )

        search_hotels = st.form_submit_button(
            "Find a hotel", type="primary", width="stretch"
        )

    if search_hotels:
        if not hotel_destination.strip():
            st.warning("Enter a destination to search for hotels.")
        elif check_out <= check_in:
            st.warning("Check-out must be after check-in.")
        else:
            st.session_state["hotel_search"] = {
                "destination": hotel_destination.strip(),
                "check_in": check_in,
                "check_out": check_out,
                "guests": guests,
                "rooms": rooms,
            }
            st.switch_page("pages/hotals_booking.py")

st.divider()
st.subheader("A better way to get away")
st.write("The details that make planning your trip easier.")

benefits = st.columns(3)
with benefits[0]:
    with st.container(border=True):
        st.subheader("✈️ Flights made simple")
        st.write("Compare your travel options and find a flight that fits your plans.")
with benefits[1]:
    with st.container(border=True):
        st.subheader("🏨 Stays for every trip")
        st.write("Find a comfortable hotel for a quick getaway or a longer adventure.")
with benefits[2]:
    with st.container(border=True):
        st.subheader("🧳 Plan it all together")
        st.write("Keep your flight and accommodation details in one convenient place.")

st.divider()
st.subheader("A little inspiration")
st.write("Where will AirHost take you next?")

destinations = st.columns(4)
destination_cards = [
    ("🏙️", "Dubai", "City lights and desert skies"),
    ("🌊", "Santorini", "Blue views and slower days"),
    ("🕌", "Marrakech", "Color around every corner"),
    ("🌴", "Bali", "Find your island rhythm"),
]
for column, (icon, city, description) in zip(destinations, destination_cards):
    with column:
        with st.container(border=True):
            st.subheader(f"{icon} {city}")
            st.caption(description)

st.divider()
st.caption("© 2027 AirHost · Flights and hotel bookings, made simple.")
