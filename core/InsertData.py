import os
import csv
import mysql.connector as con

# Functions


def InsertDataTrain():
    """
    InsertDataTrain() -> Inserts all the Train details in the train_info Table

    Parameters -> None
    """

    mn = con.connect(host="localhost",
                     user='root',
                     password='1234',
                     database="railway")

    cur = mn.cursor()

    # Iterating through all the values and insert's them in the table
    try:
        # Get absolute path relative to this script's directory
        script_dir = os.path.dirname(os.path.abspath(__file__))
        base_dir = os.path.dirname(script_dir)
        
        # Try finding the correct 12-column CSV file first, otherwise fallback to the broken 10-column one
        csv_path_full = os.path.join(base_dir, 'Assets', 'TrainData.csv')
        csv_path_fallback = os.path.join(base_dir, 'Assets', 'Train_details.csv')
        
        csv_path = csv_path_full if os.path.exists(csv_path_full) else csv_path_fallback

        with open(csv_path, encoding='utf-8', errors='ignore') as csv_data:
            csv_reader = csv.reader(csv_data, delimiter=",")
            
            rows = []
            seq_map = {}
            is_first_row = True
            
            for row in csv_reader:
                # skip header if present
                if is_first_row:
                    is_first_row = False
                    if 'train no' in str(row[0]).lower():
                        continue

                # Parse the 12-column robust CSV layout
                if len(row) >= 12:
                    rows.append(tuple(row[:12]))
                
                # Parse the truncated 10-column layout and fill in blanks
                elif len(row) == 10:
                    train_no = row[0]
                    if train_no not in seq_map:
                        seq_map[train_no] = 1
                    else:
                        seq_map[train_no] += 1
                    seq = str(seq_map[train_no])
                    
                    train_name = f"{train_no} Express"
                    new_row = (row[0], train_name, seq, row[1], row[2], row[3], row[4], row[5], row[6], row[7], row[8], row[9])
                    rows.append(new_row)
            
            # Clear old train info before importing to prevent duplicates if re-run
            cur.execute("TRUNCATE TABLE train_info;")
            
            chunk_size = 50000
            for i in range(0, len(rows), chunk_size):
                cur.executemany('INSERT INTO train_info VALUES(%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)', rows[i:i+chunk_size])
                
    except FileNotFoundError:
        print("Please check whether the TrainData.csv file is in the Assets Folder or not.")
    except Exception as e:
        print(f"Error inserting train data: {e}")
    finally:
        mn.commit()  # Important: Committing the Changes
        cur.close()
        mn.close()


def InsertSampleData():
    """
    InsertSampleData() -> Inserts sample data into the new tables
    (passengers, stations, trains, coaches, seat_availability)

    Parameters -> None
    """

    mn = con.connect(host="localhost",
                     user='root',
                     password='1234',
                     database="railway")
    cur = mn.cursor()

    try:
        # Check if sample data already exists
        cur.execute("SELECT COUNT(*) FROM passengers")
        if cur.fetchone()[0] > 0:
            print("Sample data already exists, skipping...")
            return

        # --- Passengers ---
        passengers = [
            ("Rajesh Kumar", 35, "Male", "123456789001", "9876543210", "rajesh@email.com"),
            ("Priya Sharma", 28, "Female", "123456789002", "9876543211", "priya@email.com"),
            ("Amit Patel", 42, "Male", "123456789003", "9876543212", "amit@email.com"),
            ("Sunita Devi", 55, "Female", "123456789004", "9876543213", "sunita@email.com"),
            ("Vikram Singh", 30, "Male", "123456789005", "9876543214", "vikram@email.com"),
            ("Neha Gupta", 25, "Female", "123456789006", "9876543215", "neha@email.com"),
            ("Suresh Reddy", 48, "Male", "123456789007", "9876543216", "suresh@email.com"),
            ("Anjali Mishra", 33, "Female", "123456789008", "9876543217", "anjali@email.com"),
            ("Deepak Joshi", 38, "Male", "123456789009", "9876543218", "deepak@email.com"),
            ("Kavita Nair", 29, "Female", "123456789010", "9876543219", "kavita@email.com"),
            ("Rohit Verma", 45, "Male", "123456789011", "9876543220", "rohit@email.com"),
            ("Meena Iyer", 31, "Female", "123456789012", "9876543221", "meena@email.com"),
        ]
        cur.executemany(
            "INSERT INTO passengers (Name, Age, Gender, Aadhaar_No, Mobile_No, Email) "
            "VALUES (%s, %s, %s, %s, %s, %s)", passengers
        )

        # --- Stations ---
        stations = [
            ("NDLS", "New Delhi", "New Delhi", "Delhi"),
            ("BCT", "Mumbai Central", "Mumbai", "Maharashtra"),
            ("HWH", "Howrah Junction", "Kolkata", "West Bengal"),
            ("MAS", "Chennai Central", "Chennai", "Tamil Nadu"),
            ("SBC", "KSR Bengaluru", "Bengaluru", "Karnataka"),
            ("JP", "Jaipur Junction", "Jaipur", "Rajasthan"),
            ("LKO", "Lucknow Charbagh", "Lucknow", "Uttar Pradesh"),
            ("PNBE", "Patna Junction", "Patna", "Bihar"),
            ("ADI", "Ahmedabad Junction", "Ahmedabad", "Gujarat"),
            ("BPL", "Bhopal Junction", "Bhopal", "Madhya Pradesh"),
            ("HYB", "Hyderabad Deccan", "Hyderabad", "Telangana"),
            ("CSTM", "CST Mumbai", "Mumbai", "Maharashtra"),
            ("AGC", "Agra Cantt", "Agra", "Uttar Pradesh"),
            ("CNB", "Kanpur Central", "Kanpur", "Uttar Pradesh"),
            ("GWL", "Gwalior Junction", "Gwalior", "Madhya Pradesh"),
        ]
        cur.executemany(
            "INSERT INTO stations (Station_Code, Station_Name, City, State) "
            "VALUES (%s, %s, %s, %s)", stations
        )

        # --- Trains ---
        trains = [
            (12951, "Mumbai Rajdhani Express", "Rajdhani", 20, "Daily"),
            (12952, "New Delhi Rajdhani Express", "Rajdhani", 20, "Daily"),
            (12301, "Howrah Rajdhani Express", "Rajdhani", 18, "Daily"),
            (12627, "Karnataka Express", "Superfast", 22, "Daily"),
            (12259, "Sealdah Duronto Express", "Duronto", 16, "Mon,Wed,Fri"),
            (12431, "Trivandrum Rajdhani", "Rajdhani", 18, "Tue,Fri"),
            (12002, "Bhopal Shatabdi", "Shatabdi", 14, "Daily"),
            (12309, "Rajdhani Express", "Rajdhani", 20, "Mon,Thu,Sat"),
            (22691, "Rajdhani Express", "Rajdhani", 18, "Tue,Sat"),
            (12049, "Gatimaan Express", "Gatimaan", 10, "Daily"),
        ]
        cur.executemany(
            "INSERT INTO trains (Train_No, Train_Name, Train_Type, Total_Coaches, Run_Days) "
            "VALUES (%s, %s, %s, %s, %s)", trains
        )

        # --- Coaches ---
        coaches = [
            (12951, "S1", "Sleeper", 72), (12951, "S2", "Sleeper", 72),
            (12951, "S3", "Sleeper", 72), (12951, "S4", "Sleeper", 72),
            (12951, "B1", "AC-3", 64), (12951, "B2", "AC-3", 64),
            (12951, "B3", "AC-3", 64),
            (12951, "A1", "AC-2", 48), (12951, "A2", "AC-2", 48),
            (12951, "H1", "AC-1", 24),
            (12301, "S1", "Sleeper", 72), (12301, "S2", "Sleeper", 72),
            (12301, "B1", "AC-3", 64), (12301, "B2", "AC-3", 64),
            (12301, "A1", "AC-2", 48),
            (12301, "H1", "AC-1", 24),
            (12002, "C1", "AC-3", 78), (12002, "C2", "AC-3", 78),
            (12002, "C3", "AC-2", 52), (12002, "C4", "AC-1", 24),
        ]
        cur.executemany(
            "INSERT INTO coaches (Train_No, Coach_Name, Class, Total_Seats) "
            "VALUES (%s, %s, %s, %s)", coaches
        )

        # --- Seat Availability (for next 7 days) ---
        import datetime
        seat_data = []
        train_classes = [
            (12951, "Sleeper", 288), (12951, "AC-3", 192),
            (12951, "AC-2", 96), (12951, "AC-1", 24),
            (12301, "Sleeper", 144), (12301, "AC-3", 128),
            (12301, "AC-2", 48), (12301, "AC-1", 24),
            (12002, "AC-3", 156), (12002, "AC-2", 52), (12002, "AC-1", 24),
        ]
        for i in range(7):
            travel_date = (datetime.date.today() + datetime.timedelta(days=i+1)).strftime("%Y-%m-%d")
            for train_no, cls, total in train_classes:
                import random
                avail = random.randint(0, total)
                wl = random.randint(0, 20) if avail == 0 else 0
                seat_data.append((train_no, cls, travel_date, avail, wl))

        cur.executemany(
            "INSERT INTO seat_availability (Train_No, Class, Travel_Date, Available_Seats, Waiting_List) "
            "VALUES (%s, %s, %s, %s, %s)", seat_data
        )

        mn.commit()
        print("Sample data inserted successfully!")

    except Exception as e:
        print(f"Error inserting sample data: {e}")
        mn.rollback()
    finally:
        cur.close()
        mn.close()
