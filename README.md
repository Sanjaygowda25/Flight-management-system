# ✈️ Flight Management System

A full-featured airline reservation web application built with **Django** and **Bootstrap 5**. Users can search flights, pick their exact seats from a visual seat map with tiered pricing, and manage their bookings. Admins get a complete management suite — add/delete flights from the website and monitor bookings through a visual analytics dashboard.

## Features

### 👤 For Users
- **Register / Login / Logout** with Django authentication
- **Search flights** by origin and destination with city autocomplete
- **Browse flights** from real airlines (IndiGo, Air India, Akasa Air, SpiceJet, Air India Express) with realistic routes and schedules
- **Interactive seat map** — a plane-style layout showing every seat:
  - 🟩 Available seats (clickable)
  - ⬜ Already booked seats (greyed out, not selectable)
  - 🟥 Your current selection (highlighted)
- **Three seat price tiers** — front rows = High, middle = Medium, back rows = Low, each color-coded with prices shown before booking
- **Live booking summary** — selected seats and total price update instantly as you click
- **Booking confirmation** with seat-by-seat price breakdown
- **My Bookings** page showing all past bookings with seats, tiers, and totals

### 🛠 For Admin (staff accounts)
- **➕ Add Flight** — add flights from the website itself; seats are auto-generated with tier assignment (20% High, 30% Medium, 50% Low)
- **🛠 Manage Flights** — table of all flights with seat availability and booking counts, with safe delete (confirmation page warns how many user bookings will be cancelled)
- **📊 Dashboard** — visual analytics with Chart.js:
  - Summary cards: total flights, bookings, seats sold, revenue (₹)
  - Stacked bar chart of booked vs available seats per flight
  - Doughnut chart of bookings by airline
  - Recent bookings table with users, seats, and amounts
- **Django Admin panel** for full control over flights, seats, bookings, and users

### 🔒 Safety & Correctness
- Race-condition-safe booking — two users can never book the same seat (database row locking with `select_for_update`)
- Login-protected booking with proper `?next=` redirect back after login
- Admin pages restricted to staff accounts only
- CSRF-protected forms throughout

## Tech Stack

| Layer      | Technology                          |
|------------|-------------------------------------|
| Backend    | Python, Django 5.x                  |
| Frontend   | HTML, Bootstrap 5, JavaScript       |
| Charts     | Chart.js                            |
| Database   | SQLite                              |
| Auth       | Django built-in authentication      |

## Project Structure

```
flight_mgmt/
├── manage.py
├── db.sqlite3              # Pre-seeded with 12 sample flights
├── flight_mgmt/            # Project settings & root URLs
│   ├── settings.py
│   └── urls.py
├── reservation/            # Main app
│   ├── models.py           # Flight, Seat, Booking models
│   ├── views.py            # All views (user + admin)
│   ├── forms.py            # Flight & registration forms
│   ├── admin.py            # Django admin config
│   └── urls.py
└── templates/
    ├── base.html           # Navbar, messages, seat-map styles
    ├── home.html           # Flight list + search
    ├── book_flight.html    # Interactive seat map
    ├── dashboard.html      # Admin analytics
    ├── manage_flights.html
    ├── add_flight.html
    └── ...
```

## Getting Started

### 1. Clone the repository
```bash
git clone https://github.com/Sanjaygowda25/Flight-management-system.git
cd Flight-management-system
```

### 2. Create and activate a virtual environment
```bash
python -m venv venv
venv\Scripts\activate        # Windows
source venv/bin/activate     # macOS / Linux
```

### 3. Install dependencies
```bash
pip install django
```

### 4. Run the server
```bash
python manage.py runserver
```
The included database is already migrated and seeded with 12 realistic flights — no migration step needed.

### 5. Create an admin account
```bash
python manage.py createsuperuser
```
Log in with this account to see the **Add Flight**, **Manage Flights**, and **Dashboard** links in the navbar.

Open **http://127.0.0.1:8000** and you're flying! 🛫

## Database Models

- **Flight** — airline, flight number, origin, destination, departure/arrival times, total & available seats, and three tier prices (`price_low`, `price_medium`, `price_high`). Auto-generates its seats on creation.
- **Seat** — belongs to a flight; has a seat number (1A, 1B…), a tier (Low/Medium/High), and a booked status. Price is derived from its flight's tier pricing.
- **Booking** — links a user to a flight and the exact seats booked, with the total price and timestamp.

## Screenshots

*(Add screenshots of the home page, seat map, and admin dashboard here)*

## Future Improvements

- Cancel booking (freeing seats back up)
- Date filter in flight search
- Email confirmation on booking
- Payment gateway integration
- PDF ticket download

## License

This project is open source and free to use for learning purposes.
