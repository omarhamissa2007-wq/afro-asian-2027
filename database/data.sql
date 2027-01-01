create table users(
    id integer primary key autoincrement,
    first_name text not null,
    last_name text not null,
    ssn number,
    passport_number text,
    email text not null unique,
    password text not null,
    date_of_birth date not null,
    created_at timestamp default current_timestamp
);
create table  flight_booking(
    id integer primary key autoincrement,
    user_id integer not null,
    daparture_city text not null,
    arrival_city text not null,
    departure_date date not null,
    return_date date not null,
    number_of_passengers integer not null,
    time_of_travel number not null,
    travel_class text not null,
    status text not null default 'Pending',
    created_at timestamp default current_timestamp
);



create table hotal_booking(
    id integer primary key autoincrement,
    user_id integer not null,
    Check_in_Date date not null,
    Check_out_Date date not null,
    Expected_Arrival_Time timestamp,
    Number_of_Guests integer not null,
    Room_Type text not null,
    Special_Requests text,
    hotel_id integer,
    Number_of_Rooms integer not null default 1,
    Status text not null default 'Pending',
    created_at timestamp default current_timestamp
);

create table payment(
    id integer primary key autoincrement,
    user_id integer not null,
    frist_name text not null,
    last_name text not null,
    email text not null,
    name_on_card text not null,
    card_number text not null,
    cvv text not null,
    end_date date not null,
    flight_booking_id integer,
    hotel_booking_id integer,
    amount number not null,
    status text not null,
    payment_date timestamp not null,
    created_at timestamp default current_timestamp
);

create table hotels(
    id integer primary key autoincrement,
    hotel_name text not null,
    city text not null,
    address text not null,
    rating number not null,
    description text,
    price_per_night real not null,
    photo_url text,
    created_at timestamp default current_timestamp
);
create table flights(
    id integer primary key autoincrement,
    flight_number text not null,
    airline text not null,
    departure_city text not null,
    arrival_city text not null,
    departure_date date not null,
    return_date date not null,
    departure_time time not null,
    arrival_time time not null,
    duration time not null,
    price real not null,
    created_at timestamp default current_timestamp
);


delete from hotels where id = 2;



