# tables


### users
- id
- first_name
- last_name
- ssn
- email
- password
- date_of_birth



###  flight_booking
- id
- user_id
- Departure_city
- Arrival_city
- Departure_date
- Return_date 
- Number_of_passengers 
- time_of_travel
- Travel_class



### hotals_booking
- id
- user_id
- Check_in_Date 
- Check_out_Date
- Expected_Arrival_Time
- Number_of_Guests 
- Room_Type
- Special_Requests 


### payment
- id 
- user_id
- name_on_card
- card_number
- cvv
- end_date
- flight_booking_id
- hotel_booking_id
- amount
- status
- payment_date

### hotels
- id
- name
- city
- adress
- rating
- description

