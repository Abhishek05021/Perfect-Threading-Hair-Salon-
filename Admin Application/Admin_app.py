from flask import Flask, render_template, request, jsonify
from datetime import datetime, date, time
import mysql.connector

app = Flask(__name__)

# ------------------------
# MySQL Connection Config
# ------------------------
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'Hair_Salon'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)


# ------------------------
# Salon Hours Configuration
# ------------------------
# 💡 You can change these hours anytime to reflect your salon's working time
SALON_OPEN = time(10, 0)   # 10:00 AM
SALON_CLOSE = time(23, 30) # 11:30 PM


# ------------------------
# Fetch Today's Appointments
# ------------------------
def get_todays_appointments(search='', location=''):
    today_date = date.today().strftime('%Y-%m-%d')

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    query = "SELECT * FROM CustomerBookings WHERE DATE(BookingDate) = %s"
    params = [today_date]

    if location:
        query += " AND Location = %s"
        params.append(location)

    if search:
        query += " AND (FullName LIKE %s OR PhoneNumber LIKE %s)"
        params.extend([f"%{search}%", f"%{search}%"])

    query += " ORDER BY BookingTime ASC"
    cursor.execute(query, params)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    now = datetime.now().time()

    # Filter only upcoming appointments during open hours
    appointments = []
    for r in rows:
        booking_time = datetime.strptime(str(r['BookingTime']), '%H:%M:%S').time()
        if SALON_OPEN <= booking_time <= SALON_CLOSE and r['Status'] != 'completed':
            r['BookingTimeStr'] = booking_time.strftime('%I:%M %p')
            appointments.append(r)

    total_booked = len(rows)
    waiting_count = sum(1 for r in rows if r['Status'] == 'waiting')
    avg_wait_minutes = waiting_count * 15  # Example: 15 mins per waiting customer

    return appointments, total_booked, waiting_count, avg_wait_minutes, today_date


# ------------------------
# Owner Dashboard Page
# ------------------------
@app.route('/')
def owner_dashboard():
    search = request.args.get('search', '').strip()
    location = request.args.get('location', '').strip()

    appointments, total_booked, waiting_count, avg_wait_minutes, today_date = get_todays_appointments(search, location)

    return render_template(
        'admin.html',
        appointments=appointments,
        total_booked=total_booked,
        waiting_count=waiting_count,
        avg_wait_minutes=avg_wait_minutes,
        search=search,
        selected_location=location,
        today_date=today_date
    )


# ------------------------
# Live Data API (for JS auto refresh)
# ------------------------
@app.route('/live_data')
def live_data():
    appointments, total_booked, waiting_count, avg_wait_minutes, _ = get_todays_appointments()
    return jsonify({
        'appointments': appointments,
        'total_booked': total_booked,
        'waiting_count': waiting_count,
        'avg_wait_minutes': avg_wait_minutes
    })


# ------------------------
# AJAX Status Update (no reload)
# ------------------------
@app.route('/update_status_ajax/<int:booking_id>', methods=['POST'])
def update_status_ajax(booking_id):
    new_status = request.form.get('status')
    if not new_status:
        return jsonify({'success': False, 'error': 'Missing status'}), 400

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE CustomerBookings SET Status = %s WHERE BookingID = %s", (new_status, booking_id))
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({'success': True})


@app.route('/api/dashboard-data')
def dashboard_data():
    # Fetch today's data from DB
    appointments = get_todays_appointments()  # your DB logic
    total = len(appointments)
    waiting = sum(1 for a in appointments if a['Status'] in ['waiting', 'walkin'])

    # 3 barbers, each takes 15–20 min per customer
    avg_time_per_customer = 17.5  # midpoint
    est_wait_minutes = round((waiting / 3) * avg_time_per_customer)

    # Convert time to readable string
    for a in appointments:
        a['BookingTimeStr'] = a['BookingTime'].strftime("%I:%M %p")

    return jsonify({
        "total_booked": total,
        "waiting_count": waiting,
        "avg_wait_minutes": est_wait_minutes,
        "appointments": appointments
    })
 


if __name__ == '__main__':
    # 💡 You can change the port number if needed (e.g., 8080)
    app.run(debug=True, port=8000)
