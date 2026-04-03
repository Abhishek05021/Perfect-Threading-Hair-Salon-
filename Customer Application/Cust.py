from flask import Flask, render_template, request, redirect, url_for, jsonify
from datetime import datetime
import mysql.connector
import pytz  # for timezone handling

app = Flask(__name__)

# ---------- DATABASE CONFIG ----------
db_config = {
    'host': 'localhost',
    'user': 'root',
    'password': 'root',
    'database': 'Hair_Salon'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)


# ---------- ROUTES ----------

@app.route('/')
def home():
    return render_template('home.html')

@app.route('/salon')
def salon():
    return render_template('salon.html')

@app.route('/haircut')
def haircut():
    return render_template('haircut.html')

@app.route('/team')
def team():
    return render_template('team.html')

@app.route('/booking')
def booking():
    return render_template('booking.html')

@app.route('/simpleform')
def simple_form():
    location = request.args.get('location', 'Unknown')
    return render_template('simpleform.html', location=location)


# ---------- BOOKING ROUTES ----------

@app.route('/book', methods=['POST'])
def book():
    name = request.form.get('name')
    phone = request.form.get('phone')
    date = request.form.get('date')
    time = request.form.get('time')
    location = request.form.get('location')
    service_type = request.form.get('service_type')

    if not all([name, phone, date, time, location, service_type]):
        return "All fields are required!", 400

    confirmation_number = datetime.now().strftime("%S%M%H%d%m%Y")[::-1]
    created_at = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    status = 'Booked'

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        insert_query = """
            INSERT INTO CustomerBookings 
            (FullName, PhoneNumber, BookingDate, BookingTime, ConfirmationNumber, CreatedAt, Status, Location, Service_Type)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """
        cursor.execute(insert_query, (
            name, phone, date, time + ":00", confirmation_number,
            created_at, status, location, service_type
        ))
        conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        return f"Database error: {err}", 500

    return redirect(url_for('booking_confirmation', confirmation_number=confirmation_number))


@app.route('/book_simple', methods=['POST'])
def book_simple():
    name = request.form.get('name')
    phone = request.form.get('phone')
    location = request.form.get('location')

    # Use current Eastern Time
    est = pytz.timezone('US/Eastern')
    now_est = datetime.now(est)
    date = now_est.strftime('%Y-%m-%d')
    time = now_est.strftime('%H:%M:%S')

    confirmation_number = now_est.strftime("%S%M%H%d%m%Y")[::-1]
    created_at = now_est.strftime('%Y-%m-%d %H:%M:%S')
    status = 'Booked'

    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO CustomerBookings 
            (FullName, PhoneNumber, BookingDate, BookingTime, ConfirmationNumber, CreatedAt, Status, Location, Service_Type)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s)
        """, (name, phone, date, time, confirmation_number, created_at, status, location, 'Quick Booking'))
        conn.commit()
        cursor.close()
        conn.close()
    except mysql.connector.Error as err:
        return f"Database error: {err}", 500

    return redirect(url_for('booking_confirmation', confirmation_number=confirmation_number))


# ---------- ESTIMATED WAIT TIME ROUTE ----------

@app.route('/wait_time', methods=['POST'])
def wait_time():
    location = request.form.get('location')
    date = request.form.get('date')

    if not location or not date:
        return jsonify({'wait_time': '0'}), 400

    try:
        # Get current time in Eastern US timezone
        est = pytz.timezone('US/Eastern')
        now_est = datetime.now(est)
        current_time_str = now_est.strftime('%H:%M:%S')

        conn = get_db_connection()
        cursor = conn.cursor()

        # Count future bookings after now
        query = """
            SELECT COUNT(*) FROM CustomerBookings
            WHERE Location = %s AND BookingDate = %s 
            AND BookingTime > %s AND Status = 'Booked'
        """
        cursor.execute(query, (location, date, current_time_str))
        count = cursor.fetchone()[0]

        cursor.close()
        conn.close()

        # 3 barbers available simultaneously, each cut ~18 mins
        avg_cut_time = 18
        barbers = 3

        # Calculate number of rounds ahead of the current moment
        rounds_waiting = count / barbers
        estimated_minutes = int(rounds_waiting * avg_cut_time)

        # Ensure salon is open (10 AM - 10 PM)
        open_time = now_est.replace(hour=10, minute=0, second=0, microsecond=0)
        close_time = now_est.replace(hour=22, minute=0, second=0, microsecond=0)
        if now_est < open_time or now_est > close_time:
            return jsonify({'wait_time': 'Salon Closed'}), 200

        return jsonify({'wait_time': f'{estimated_minutes} minutes'}), 200

    except mysql.connector.Error as err:
        return jsonify({'wait_time': 'Error'}), 500


# ---------- CONFIRMATION ROUTE ----------
@app.route('/confirmation/<confirmation_number>')
def booking_confirmation(confirmation_number):
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        query = "SELECT * FROM CustomerBookings WHERE ConfirmationNumber = %s"
        cursor.execute(query, (confirmation_number,))
        booking = cursor.fetchone()
        cursor.close()
        conn.close()

        if not booking:
            return "Booking not found", 404

        return render_template('conf.html', booking=booking)

    except mysql.connector.Error as err:
        return f"Database error: {err}", 500




# ---------- RUN APP ----------
if __name__ == '__main__':
    app.run(debug=True, port=5000)
