from flask import Flask, render_template, request, redirect, session
import sqlite3
from sqlite3 import Error

import calendar
from datetime import datetime, timedelta

from flask_bcrypt import Bcrypt


app = Flask(__name__)
bcrypt = Bcrypt(app)
app.secret_key = "lordofthemysteries"

DATABASE = 'MainCalendar'


@app.route("/log_to_console", methods=["GET", "POST"])
def log_to_console():
    data = request.get_json()
    if data and 'log' in data:
        print(f"JS Console: {data['log']}")  # This prints to terminal
    return '', 204  # Return empty response


def is_logged_in():
    if session.get("user_id") is None:
        print("Not Logged In")
        return False
    else:
        print("logged in")
        return True


def create_db_connection(db_file):
    """
       creates a connection with the specified database
       :param db_file: a string that contains the location of the database file
       :return: returns the connection to the database
    """
    try:
        connection = sqlite3.connect(db_file)
        return connection
    except Error as e:
        print(e)
    return None


def create_table(db_file, query, field_parameters=()):
    """
    creates the table or the results from a specified database with the query(command)
    :param field_parameters:
    :param db_file: a string that contains the database location
    :param query: a sqlite3 command that we will execute that contains the needs
    :return:
    """
    con = create_db_connection(db_file)
    cur = con.cursor()

    if field_parameters:
        cur.execute(query, field_parameters)
    else:
        cur.execute(query)
    results = cur. fetchall()
    con.close()
    return results


@app.route('/')
def render_home_page():
    return render_template('home.html', logged_in=is_logged_in())


@app.route("/meetings", methods=["GET", "POST"])
def render_all_meetings():
    if request.method == "POST":
        order_method = request.form.get("order")  # returns strings 'date' or 'subject'
        order_type = request.form.get("order_type")  # returns strings 'ascending' or 'descending'

        print(order_method)
        print(order_type)
        return render_template("meetings.html")

    query = """
    SELECT 
        meeting_date,
        start_time,
        end_time,
        subject_name,
        student.first_name,
        student.last_name,
        teacher.first_name,
        teacher.last_name

    FROM
        meetings 
        INNER JOIN subjects 
            ON meetings.fk_subject_id=subjects.subject_id 
        INNER JOIN users AS student
            ON student.user_id=meetings.student_id
        INNER JOIN users AS teacher
            ON teacher.user_id=meetings.teacher_id
    """

    subjects_query = "SELECT subject_id, subject_name FROM subjects"
    subjects = create_table(DATABASE, subjects_query)
    print(subjects)
    results = create_table(DATABASE, query)
    return render_template("meetings.html", meetings=results, subjects=subjects)


@app.route('/calendar')
def render_calendar_page():
    """

    :param week_no:
    :return:
    """

    """
    Variable Formatting Notes:
    day_range_query/month_range_query/year_range_query = a string version of days_included/months_included/year_included
    %Y is year 2026
    %m is month as 03
    %B/b as text month Januaray/Jan
    %d as day 07
    
    %H/h as hour in 24hour and 12hour 13/01
    %p as AM/PM
    %M as minute 45
    %S as seconds 05
    
    %A as weekday Monday
    """
    # note .day returns the day .month returns the month
    current_datetime = datetime.now()  # gets the full year-day-month hour-min-sec in datetime format
    next_7days_datetime = []
    for i in range(7):
        next_7days_datetime.append(current_datetime + timedelta(days=i))

    # convert datetimes into str
    next_day_datetime_str = []
    for date in next_7days_datetime:
        next_day_datetime_str.append(date.strftime("%Y-%m-%d"))  # this is 2026-03-18 format which is STANDARD

    # gets the weekday name from the datetime list
    weekdays_str_included = []
    for date in next_7days_datetime:
        weekdays_str_included.append(date.strftime("%A"))

    date_query = ", ".join("?" for _ in next_day_datetime_str)
    query = f"""SELECT * FROM meetings WHERE meeting_date IN ({date_query})"""
    meetings_list = create_table(DATABASE, query, next_day_datetime_str)

    # initialize an empty 2d list with 7 days and 48 values inside each
    timetable = []  # will be the list that will have
    # note that the timetable[0] will be a list of the time for a single day
    for day in range(7):  # 7 days so 7 values/rows
        day_list = []
        for period in range(48):
            day_list.append(0)
        timetable.append(day_list)

    for meeting in meetings_list:
        *_, meeting_date, start_time, end_time = meeting
        start_time = datetime.strptime(start_time, "%H:%M")
        end_time = datetime.strptime(end_time, "%H:%M")
        day_index = next_day_datetime_str.index(meeting_date)
        start_block = start_time.hour * 2 + (start_time.minute // 30)
        end_block = end_time.hour * 2 + (start_time.minute // 30)

        # update timetable to 1's
        for block in range(start_block, end_block):
            timetable[day_index][block] = 1

    return render_template('calendar.html', timetable=timetable, datetimes=next_7days_datetime, logged_in=is_logged_in())


@app.route('/booking/<subject_id>', methods=["GET", "POST"])
def render_booking_page(subject_id):
    if not is_logged_in():
        return redirect("/?error=user+is+not+logged+in")

    if request.method == "POST":
        subject_entered = int(subject_id)
        tutor_id_entered = int(request.form.get('tutor_id'))
        date_entered = request.form.get("date")
        start_time_entered = request.form.get("start_time")
        duration_entered = request.form.get("duration")

        # convert str into datetime objects
        date_formatting = "%Y-%m-%d"
        time_formatting = "%H:%M"
        date_entered = datetime.strptime(date_entered, date_formatting)
        start_time = datetime.strptime(start_time_entered, time_formatting)
        end_time = start_time + timedelta(minutes=int(duration_entered))

        # convert datetime objects into str
        date_entered = date_entered.strftime(date_formatting)
        start_time = start_time.strftime(time_formatting)
        end_time = end_time.strftime(time_formatting)

        # insert user details to the database
        query = "INSERT INTO meetings (student_id, teacher_id, fk_subject_id, meeting_date, start_time, end_time) VALUES (?, ?, ?, ?, ?, ?)"
        con = create_db_connection(DATABASE)
        cur = con.cursor()
        cur.execute(query, (session.get("user_id"), tutor_id_entered, subject_entered, date_entered, start_time, end_time))
        con.commit()
        con.close()

        return redirect("/")

    if int(subject_id) > 0:
        get_tutors_query = "SELECT user_id, first_name, last_name FROM users WHERE user_type=?"
        tutors = create_table(DATABASE, get_tutors_query, (2,))
        return render_template('subject_booking.html', logged_in=is_logged_in(), tutors=tutors)

    query = "SELECT subject_name FROM subjects"
    results = create_table(DATABASE, query)
    subjects = []
    for subject in results:
        for i in subject:
            subjects.append(i)
    return render_template("booking.html", subjects=subjects, logged_in=is_logged_in())


@app.route('/meetings_viewer/<user_str>')
def render_meetings_viewer(user_str):
    query = f"""
    SELECT 
        meeting_date,
        start_time,
        end_time,
        subject_name,
        student.first_name,
        student.last_name,
        teacher.first_name,
        teacher.last_name
        
    FROM
        meetings 
        INNER JOIN subjects 
            ON meetings.fk_subject_id=subjects.subject_id 
        INNER JOIN users AS student
            ON student.user_id=meetings.student_id
        INNER JOIN users AS teacher
            ON teacher.user_id=meetings.teacher_id
            
    WHERE student_id=? OR teacher_id=?
    """

    # this adds an additional coloumn in the tuple that is the name
    results = create_table(DATABASE, query, (session.get('user_id'), session.get('user_id')))
    print(results)
    return render_template("meetings_viewer.html", logged_in=is_logged_in(), meetings=results, user_str=user_str)


@app.route('/login', methods=["GET", "POST"])
def render_login_page():
    if request.method == "POST":
        email_entered = request.form.get("user_email")
        password_entered = request.form.get("user_password")

        query = "SELECT * FROM users WHERE email=?"
        user_info = create_table(DATABASE, query, (email_entered,))

        # check there are matching account in the database
        try:
            user_id, user_first_name, user_last_name, user_email, user_password, user_type = user_info[0]
        except IndexError:
            return redirect("/login?error=invalid+email+or+password")

        # check if password entered match the one in the users account
        if not bcrypt.check_password_hash(user_password, password_entered):
            return redirect("/login?error=invalid+email+or+password")

        session["user_id"] = user_id
        session["first_name"] = user_first_name
        session["last_name"] = user_last_name
        session["email"] = user_email
        session["user_type"] = user_type
        return redirect("/")
    return render_template('login.html', logged_in=is_logged_in())


@app.route('/signup', methods=["GET", "POST"])
def render_signup_page():
    if request.method == "POST":
        # get all the data posted to the server from user
        user_first_name = request.form.get("user_first_name")
        user_last_name = request.form.get("user_last_name")
        user_email = request.form.get("user_email")
        user_password = request.form.get("user_password")
        user_password2 = request.form.get("user_password2")
        user_type = int(request.form.get("user_type"))

        # check if passwords match requirements
        if user_password != user_password2:
            return redirect("/signup?error=passwords+do+not+match")
        if len(user_password) < 8:
            return redirect("/signup?error=passwords+do+not+exceed+8+characters")

        # check if account already exists
        query_check = "SELECT email FROM users WHERE email=?"
        matching_users = create_table(DATABASE, query_check, (user_email,))
        if matching_users:
            return redirect("/signup?error=account+already+exits")

        # hash and encrypt password
        hashed_password = bcrypt.generate_password_hash(user_password)

        # insert user details to the database
        query = "INSERT INTO users (first_name, last_name, email, password, user_type) VALUES (?, ?, ?, ?, ?)"
        con = create_db_connection(DATABASE)
        cur = con.cursor()
        cur.execute(query, (user_first_name, user_last_name, user_email, hashed_password, user_type))
        con.commit()
        con.close()

        return redirect("/login")
    return render_template('signup.html', logged_in=is_logged_in())


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/?message=see+you+next+time")


if __name__ == '__main__':
    print('running')
    app.run()
