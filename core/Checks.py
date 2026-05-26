# This Module has the Functions that Verify the Requirements of the Project

# Importing Required Modules

import mysql.connector as con
from mysql.connector.errors import ProgrammingError, Error
import core.InsertData as Insert

# Functions


def CheckDatabase():
    """
    CheckDatabase() -> Checks if the Database required Exists or not

    Parameters -> None
    """

    print("Checking Database Requirements..")

    db = con.connect(host="localhost", user='root',
                     database="", password='1234')
    cur = db.cursor()
    result = None

    try:
        cur.execute("use railway;")
    except ProgrammingError:
        print("Database does not Exist!")
        result = False
    else:
        result = True

    if result is True:
        print("Database exists!")
    else:
        print("Creating Database with the Required Tables..")
        print("Please be Patient!")
        cur.execute("create database railway;")
        cur.execute("use railway;")
        CreateTables()
        print("Database and Tables Created!")

    cur.close()
    db.close()


def CreateTables():
    """
    CreateTables() -> Creates all the Required Tables

    Parameters -> None
    """

    db = con.connect(host="localhost", user='root',
                     database="railway", password='1234')
    cur = db.cursor()

    # 1. train_info (original)
    cur.execute(
        "create table if not exists train_info (Train_No varchar(10) NOT NULL, Train_Name varchar(50) NOT NULL, SEQ varchar(10) NOT NULL, Station_Code varchar(20) NOT NULL, Station_Name varchar(30) NOT NULL, Arrival_Time varchar(20) NOT NULL, Departure_Time varchar(20) NOT NULL, Distance varchar(10) NOT NULL, Source_Station_Code varchar(20) NOT NULL, Source_Station_Name varchar(70) NOT NULL, Destination_Station_Code varchar(20) NOT NULL, Destination_Station_Name varchar(60) NOT NULL);")

    # 2. bookings (original, now with PRIMARY KEY)
    cur.execute(
        "create table if not exists bookings (Train_No int NOT NULL, Passenger_Name varchar(30) NOT NULL, Mobile_No varchar(10) NOT NULL, Passenger_Adhaar varchar(12) NOT NULL, Date_Of_Booking varchar(20) NOT NULL, Booking_ID int NOT NULL PRIMARY KEY, Class varchar(20) NOT NULL);")

    # 3. passengers
    cur.execute("""
        CREATE TABLE IF NOT EXISTS passengers (
            Passenger_ID INT AUTO_INCREMENT PRIMARY KEY,
            Name VARCHAR(50) NOT NULL,
            Age INT,
            Gender VARCHAR(10),
            Aadhaar_No VARCHAR(12) UNIQUE NOT NULL,
            Mobile_No VARCHAR(10) NOT NULL,
            Email VARCHAR(50)
        );
    """)

    # 4. stations
    cur.execute("""
        CREATE TABLE IF NOT EXISTS stations (
            Station_ID INT AUTO_INCREMENT PRIMARY KEY,
            Station_Code VARCHAR(10) UNIQUE NOT NULL,
            Station_Name VARCHAR(70) NOT NULL,
            City VARCHAR(50),
            State VARCHAR(50)
        );
    """)

    # 5. trains
    cur.execute("""
        CREATE TABLE IF NOT EXISTS trains (
            Train_No INT PRIMARY KEY,
            Train_Name VARCHAR(50) NOT NULL,
            Train_Type VARCHAR(20),
            Total_Coaches INT,
            Run_Days VARCHAR(30)
        );
    """)

    # 6. train_schedule
    cur.execute("""
        CREATE TABLE IF NOT EXISTS train_schedule (
            Schedule_ID INT AUTO_INCREMENT PRIMARY KEY,
            Train_No INT NOT NULL,
            Station_Code VARCHAR(10),
            Stop_Number INT,
            Arrival_Time VARCHAR(10),
            Departure_Time VARCHAR(10),
            Distance_From_Source INT,
            Platform_No INT
        );
    """)

    # 7. coaches
    cur.execute("""
        CREATE TABLE IF NOT EXISTS coaches (
            Coach_ID INT AUTO_INCREMENT PRIMARY KEY,
            Train_No INT NOT NULL,
            Coach_Name VARCHAR(10),
            Class VARCHAR(20),
            Total_Seats INT
        );
    """)

    # 8. seat_availability
    cur.execute("""
        CREATE TABLE IF NOT EXISTS seat_availability (
            Availability_ID INT AUTO_INCREMENT PRIMARY KEY,
            Train_No INT NOT NULL,
            Class VARCHAR(20),
            Travel_Date DATE,
            Available_Seats INT,
            Waiting_List INT DEFAULT 0
        );
    """)

    # 9. payments
    cur.execute("""
        CREATE TABLE IF NOT EXISTS payments (
            Payment_ID INT AUTO_INCREMENT PRIMARY KEY,
            Booking_ID INT NOT NULL,
            Amount DECIMAL(10,2) NOT NULL,
            Payment_Method VARCHAR(20),
            Payment_Status VARCHAR(20),
            Payment_Date DATETIME,
            Transaction_ID VARCHAR(30)
        );
    """)

    # 10. cancellations
    cur.execute("""
        CREATE TABLE IF NOT EXISTS cancellations (
            Cancellation_ID INT AUTO_INCREMENT PRIMARY KEY,
            Booking_ID INT NOT NULL,
            Cancellation_Date DATETIME,
            Refund_Amount DECIMAL(10,2),
            Refund_Status VARCHAR(20),
            Reason VARCHAR(100)
        );
    """)

    db.commit()

    # Insert seed data for trains CSV and new sample data
    Insert.InsertDataTrain()
    Insert.InsertSampleData()

    cur.close()
    db.close()


def CheckConnection():
    """
    CheckConnection() -> Tests the Connection with the Mysql Server

    Parameter -> None
    """

    try:
        print("Checking the Connection to the MySQL Server..")
        connection = con.connect(host='localhost',
                                 database='',
                                 user='root',
                                 password='1234')
        if connection.is_connected():
            db_Info = connection.get_server_info()
            print("Connected to MySQL Server Version", db_Info)

    except Error:

        print("Error connecting to MySQL Server, Make sure the MySQL Server is running and then try again!")
        print("Exiting!")
        return False

    else:
        return True
