import datetime
import random
from flask import Flask, render_template, request, jsonify, session, redirect
import mysql.connector
from mysql.connector import DataError

app = Flask(__name__)
app.secret_key = 'railwave_secret_key_2026'

# Pricing multipliers
sleeper_charge = 1.5
third_ac_charge = 2.0
second_ac_charge = 3.0
first_ac_charge = 4.0

def get_db_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="1234",
        database="railway"
    )

@app.route("/")
def index():
    if not session.get('logged_in'):
        return render_template("login.html")
    return render_template("index.html", mobile=session.get('user_mobile', ''))

@app.route("/api/send-otp", methods=["POST"])
def send_otp():
    data = request.json
    mobile = data.get("mobile", "").strip()
    if not mobile or len(mobile) != 10 or not mobile.isdigit():
        return jsonify({"error": "Please enter a valid 10-digit mobile number"}), 400
    otp = str(random.randint(100000, 999999))
    session['otp'] = otp
    session['otp_mobile'] = mobile
    # OTP returned in response for demo purposes (replace with SMS gateway in production)
    return jsonify({"message": "OTP sent successfully", "otp": otp})

@app.route("/api/verify-otp", methods=["POST"])
def verify_otp():
    data = request.json
    mobile = data.get("mobile", "").strip()
    otp = data.get("otp", "").strip()
    if session.get('otp') == otp and session.get('otp_mobile') == mobile:
        session['logged_in'] = True
        session['user_mobile'] = mobile
        session.pop('otp', None)
        session.pop('otp_mobile', None)
        return jsonify({"message": "Verified successfully"})
    return jsonify({"error": "Invalid OTP. Please try again."}), 400

@app.route("/api/logout")
def logout():
    session.clear()
    return redirect("/")

@app.route("/api/track", methods=["GET"])
def track_train():
    train_no = request.args.get("train_no", "").strip()
    if not train_no:
        return jsonify({"error": "Please enter a train number"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        'SELECT Train_No, Train_Name, Source_Station_Name, Destination_Station_Name '
        'FROM train_info WHERE Train_No=%s LIMIT 1', (train_no,)
    )
    train = cur.fetchone()
    cur.close()
    conn.close()

    if not train:
        return jsonify({"error": f"No train found with number {train_no}"}), 404

    # Simulated station stops along the route
    sample_stations = [
        train["Source_Station_Name"],
        "Mathura Jn", "Agra Cantt", "Gwalior", "Jhansi", "Bhopal Jn",
        "Itarsi Jn", "Nagpur", "Wardha", "Balharshah",
        train["Destination_Station_Name"]
    ]
    # Pick 5-8 stations including source and destination
    num_stops = random.randint(5, min(8, len(sample_stations)))
    stations = [sample_stations[0]]
    middle = sample_stations[1:-1]
    random.shuffle(middle)
    stations += sorted(middle[:num_stops - 2], key=lambda x: sample_stations.index(x) if x in sample_stations else 999)
    stations.append(sample_stations[-1])

    # Simulate times and delays
    current_stop = random.randint(1, len(stations) - 2)  # train is mid-journey
    base_hour = random.randint(5, 10)
    stops = []
    for i, stn in enumerate(stations):
        scheduled_arr = f"{(base_hour + i * 2) % 24:02d}:{random.choice(['00','15','30','45'])}"
        scheduled_dep = f"{(base_hour + i * 2) % 24:02d}:{random.choice(['05','20','35','50'])}"
        delay = random.choice([0, 0, 0, 5, 10, 15, 20, 30]) if i <= current_stop else 0

        if i < current_stop:
            status = "departed"
        elif i == current_stop:
            status = "current"
        else:
            status = "upcoming"

        stops.append({
            "station": stn,
            "scheduled_arrival": scheduled_arr,
            "scheduled_departure": scheduled_dep,
            "delay_minutes": delay,
            "status": status,
            "platform": random.randint(1, 8) if i <= current_stop else None
        })

    return jsonify({
        "train_no": train["Train_No"],
        "train_name": train["Train_Name"],
        "source": train["Source_Station_Name"],
        "destination": train["Destination_Station_Name"],
        "current_station": stations[current_stop],
        "running_status": "Running Late" if any(s["delay_minutes"] > 0 for s in stops) else "On Time",
        "last_updated": datetime.datetime.now().strftime("%H:%M:%S"),
        "stops": stops
    })
@app.route("/api/trains", methods=["GET"])
def available_trains():
    start_opt = request.args.get("from")
    final_opt = request.args.get("to")
    
    if not start_opt or not final_opt:
        return jsonify({"error": "Missing 'from' or 'to' parameters"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        'SELECT Train_No, Train_Name, Source_Station_Name, Destination_Station_Name, '
        'MIN(Arrival_Time) AS Arrival_Time, MIN(Departure_Time) AS Departure_Time '
        'FROM train_info WHERE (Source_Station_Code=%s OR Source_Station_Name LIKE %s) '
        'AND (Destination_Station_Code=%s OR Destination_Station_Name LIKE %s) '
        'GROUP BY Train_No, Train_Name, Source_Station_Name, Destination_Station_Name;', 
        (start_opt, f"%{start_opt}%", final_opt, f"%{final_opt}%")
    )
    result = cur.fetchall()
    cur.close()
    conn.close()
    
    return jsonify({"trains": result})

@app.route("/api/fares", methods=["GET"])
def check_fares():
    start_opt = request.args.get("from")
    final_opt = request.args.get("to")
    
    if not start_opt or not final_opt:
        return jsonify({"error": "Missing 'from' or 'to' parameters"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        'SELECT Train_No, Train_Name, MAX(Distance) AS Distance FROM train_info '
        'WHERE (Source_Station_Code=%s OR Source_Station_Name LIKE %s) '
        'AND (Destination_Station_Code=%s OR Destination_Station_Name LIKE %s) '
        'GROUP BY Train_No, Train_Name;',
        (start_opt, f"%{start_opt}%", final_opt, f"%{final_opt}%")
    )
    result_fare = cur.fetchall()
    cur.close()
    conn.close()

    formatted_fares = []
    for row in result_fare:
        distance = int(row["Distance"])
        formatted_fares.append({
            "Train_No": row["Train_No"],
            "Train_Name": row["Train_Name"],
            "Distance": distance,
            "Sleeper": distance * sleeper_charge,
            "Third_AC": distance * third_ac_charge,
            "Second_AC": distance * second_ac_charge,
            "First_AC": distance * first_ac_charge
        })
        
    return jsonify({"fares": formatted_fares})

@app.route("/api/bookings", methods=["GET"])
def show_bookings():
    mobile_no = request.args.get("mobile")
    if not mobile_no:
        return jsonify({"error": "Missing 'mobile' parameter"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute('SELECT * FROM bookings WHERE Mobile_No=%s', (mobile_no,))
    result = cur.fetchall()
    cur.close()
    conn.close()

    return jsonify({"bookings": result})

@app.route("/api/book", methods=["POST"])
def book_train():
    data = request.json
    try:
        train_no = int(data.get("train_no"))
        name = data.get("name")
        mobile = data.get("mobile")
        adhaar = data.get("adhaar")
        train_class = data.get("train_class")
    except (TypeError, ValueError):
        return jsonify({"error": "Invalid data format"}), 400

    date_str = datetime.datetime.now().strftime("%d-%m-%y")

    conn = get_db_connection()
    cur = conn.cursor()

    # Create Unique ID
    booking_id = random.randint(1, 10000)
    cur.execute("SELECT Booking_ID FROM bookings")
    used_ids = [row[0] for row in cur.fetchall()]
    while booking_id in used_ids:
        booking_id = random.randint(1, 10000)

    try:
        query = ("INSERT INTO bookings "
                 "(Train_No, Passenger_Name, Mobile_No, Passenger_Adhaar, Date_Of_Booking, Booking_ID, Class) "
                 "VALUES (%s, %s, %s, %s, %s, %s, %s)")
        cur.execute(query, (train_no, name, mobile, adhaar, date_str, booking_id, train_class))

        # Calculate fare amount for payment record
        fare_multipliers = {"Sleeper": 1.5, "AC-3": 2.0, "AC-2": 3.0, "AC-1": 4.0}
        multiplier = fare_multipliers.get(train_class, 1.5)
        amount = round(500 * multiplier, 2)  # Base fare * multiplier

        # Insert payment record
        txn_id = f"TXN{random.randint(100000, 999999)}"
        cur.execute(
            "INSERT INTO payments (Booking_ID, Amount, Payment_Method, Payment_Status, Payment_Date, Transaction_ID) "
            "VALUES (%s, %s, %s, %s, %s, %s)",
            (booking_id, amount, "UPI", "Success", datetime.datetime.now(), txn_id)
        )

        # Update seat availability
        cur.execute(
            "UPDATE seat_availability SET Available_Seats = Available_Seats - 1 "
            "WHERE Train_No = %s AND Class = %s AND Travel_Date = CURDATE() AND Available_Seats > 0",
            (train_no, train_class)
        )

        conn.commit()
        success = True
    except Exception as e:
        success = False
        error_msg = str(e)
    finally:
        cur.close()
        conn.close()

    if success:
        return jsonify({"message": "Successfully Booked!", "booking_id": booking_id})
    else:
        return jsonify({"error": error_msg}), 500

@app.route("/api/cancel", methods=["POST"])
def cancel_booking():
    data = request.json
    booking_id = data.get("booking_id")
    reason = data.get("reason", "User requested cancellation")
    
    if not booking_id:
        return jsonify({"error": "Missing booking_id parameter"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute("SELECT * FROM bookings WHERE Booking_ID=%s", (booking_id,))
    result = cur.fetchall()
    
    if len(result) == 0:
        cur.close()
        conn.close()
        return jsonify({"error": "No booking found with that ID."}), 404

    booking = result[0]

    # Get payment amount for refund calculation
    cur.execute("SELECT Amount FROM payments WHERE Booking_ID=%s AND Payment_Status='Success'", (booking_id,))
    payment = cur.fetchone()
    refund_amount = round(float(payment["Amount"]) * 0.85, 2) if payment else 0  # 85% refund

    # Insert cancellation record
    cur.execute(
        "INSERT INTO cancellations (Booking_ID, Cancellation_Date, Refund_Amount, Refund_Status, Reason) "
        "VALUES (%s, %s, %s, %s, %s)",
        (booking_id, datetime.datetime.now(), refund_amount, "Processed", reason)
    )

    # Update seat availability (add seat back)
    cur.execute(
        "UPDATE seat_availability SET Available_Seats = Available_Seats + 1 "
        "WHERE Train_No = %s AND Class = %s AND Travel_Date = CURDATE()",
        (booking["Train_No"], booking["Class"])
    )

    cur.execute("DELETE FROM bookings WHERE Booking_ID=%s", (booking_id,))
    conn.commit()
    cur.close()
    conn.close()
    
    return jsonify({
        "message": "Booking Cancelled!",
        "refund_amount": refund_amount,
        "refund_status": "Processed"
    })


# ===== NEW API ENDPOINTS =====

@app.route("/api/passengers", methods=["GET"])
def get_passengers():
    search = request.args.get("search", "").strip()
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    if search:
        cur.execute(
            "SELECT * FROM passengers WHERE Name LIKE %s OR Mobile_No LIKE %s OR Aadhaar_No LIKE %s",
            (f"%{search}%", f"%{search}%", f"%{search}%")
        )
    else:
        cur.execute("SELECT * FROM passengers")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify({"passengers": result})

@app.route("/api/stations", methods=["GET"])
def get_stations():
    search = request.args.get("search", "").strip()
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    if search:
        cur.execute(
            "SELECT * FROM stations WHERE Station_Code LIKE %s OR Station_Name LIKE %s OR City LIKE %s OR State LIKE %s",
            (f"%{search}%", f"%{search}%", f"%{search}%", f"%{search}%")
        )
    else:
        cur.execute("SELECT * FROM stations")
    result = cur.fetchall()
    cur.close()
    conn.close()
    return jsonify({"stations": result})

@app.route("/api/seat-availability", methods=["GET"])
def get_seat_availability():
    train_no = request.args.get("train_no", "").strip()
    travel_date = request.args.get("date", "").strip()
    
    if not train_no:
        return jsonify({"error": "Missing 'train_no' parameter"}), 400

    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    
    if travel_date:
        cur.execute(
            "SELECT sa.*, t.Train_Name FROM seat_availability sa "
            "LEFT JOIN trains t ON sa.Train_No = t.Train_No "
            "WHERE sa.Train_No = %s AND sa.Travel_Date = %s",
            (train_no, travel_date)
        )
    else:
        cur.execute(
            "SELECT sa.*, t.Train_Name FROM seat_availability sa "
            "LEFT JOIN trains t ON sa.Train_No = t.Train_No "
            "WHERE sa.Train_No = %s ORDER BY sa.Travel_Date",
            (train_no,)
        )
    
    result = cur.fetchall()
    # Convert date objects to strings for JSON serialization
    for row in result:
        if row.get("Travel_Date"):
            row["Travel_Date"] = str(row["Travel_Date"])
    
    cur.close()
    conn.close()
    return jsonify({"availability": result})

@app.route("/api/payments", methods=["GET"])
def get_payments():
    booking_id = request.args.get("booking_id", "").strip()
    mobile = request.args.get("mobile", "").strip()
    
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    
    if booking_id:
        cur.execute(
            "SELECT p.*, b.Passenger_Name, b.Train_No FROM payments p "
            "LEFT JOIN bookings b ON p.Booking_ID = b.Booking_ID "
            "WHERE p.Booking_ID = %s", (booking_id,)
        )
    elif mobile:
        cur.execute(
            "SELECT p.*, b.Passenger_Name, b.Train_No FROM payments p "
            "LEFT JOIN bookings b ON p.Booking_ID = b.Booking_ID "
            "WHERE b.Mobile_No = %s", (mobile,)
        )
    else:
        cur.execute(
            "SELECT p.*, b.Passenger_Name, b.Train_No FROM payments p "
            "LEFT JOIN bookings b ON p.Booking_ID = b.Booking_ID "
            "ORDER BY p.Payment_Date DESC LIMIT 50"
        )
    
    result = cur.fetchall()
    for row in result:
        if row.get("Payment_Date"):
            row["Payment_Date"] = str(row["Payment_Date"])
        if row.get("Amount"):
            row["Amount"] = float(row["Amount"])
    
    cur.close()
    conn.close()
    return jsonify({"payments": result})

@app.route("/api/cancellations", methods=["GET"])
def get_cancellations():
    conn = get_db_connection()
    cur = conn.cursor(dictionary=True)
    cur.execute(
        "SELECT c.*, b.Passenger_Name, b.Train_No FROM cancellations c "
        "LEFT JOIN bookings b ON c.Booking_ID = b.Booking_ID "
        "ORDER BY c.Cancellation_Date DESC LIMIT 50"
    )
    result = cur.fetchall()
    for row in result:
        if row.get("Cancellation_Date"):
            row["Cancellation_Date"] = str(row["Cancellation_Date"])
        if row.get("Refund_Amount"):
            row["Refund_Amount"] = float(row["Refund_Amount"])
    cur.close()
    conn.close()
    return jsonify({"cancellations": result})

@app.errorhandler(Exception)
def handle_exception(e):
    if request.path.startswith('/api/'):
        return jsonify({"error": str(e)}), 500
    return f"An error occurred: {str(e)}", 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
