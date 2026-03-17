from flask import Flask, render_template, request, redirect, session
import sqlite3
from sqlite3 import Error

import calendar
from datetime import datetime

from flask_bcrypt import Bcrypt


app = Flask(__name__)
bcrypt = Bcrypt(app)
app.secret_key = "lordofthemysteries"

DATABASE = 'MainCalendar'


def is_logged_in():
    if session.get("user_id") is None:
        print("Not Logged In")
        return False
    else:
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


def convert_list_to_query_string(target_list):
    """
    This function converts the passed list into a string with the format '(value, value)'
    :param target_list: the target lists to convert into a string
    :return: returns a string
    """
    output_list = '('
    for i in range(len(target_list)):
        # checks if it's the last value in the list in oder to close string with ')'
        if i == (len(target_list) - 1):
            output_list += str(target_list[i]) + ')'
        else:
            output_list += str(target_list[i]) + ', '
    return output_list


@app.route('/')
def render_home_page():
    return render_template('home.html', logged_in=is_logged_in())


@app.route('/calendar/<week_no>')
def render_calendar_page(week_no):
    """

    :param week_no:
    :return:
    """

    """
    Variable Formatting Notes:
    day_range_query/month_range_query/year_range_query = a string version of days_included/months_included/year_included
    """
    # note .day returns the day .month returns the month
    current_datetime = datetime.now()  # gets the full year-day-month hour-min-sec in datetime format

    # trying to arrange the dates with the current as the first column
    weekday_no_included = []
    for i in range(7):
        weekday_no_added = int(current_datetime.weekday()) + i
        if weekday_no_added > 6:
            weekday_no_added -= 7
        weekday_no_included.append(weekday_no_added)

    # changes that list of days included into text form
    weekday_str_included = []
    for i in weekday_no_included:
        weekday_str_included.append(calendar.day_name[i])

    # make a list of the next 6 day's in day form
    first_weekday_of_month, last_day_of_month = calendar.monthrange(current_datetime.year, current_datetime.month)
    days_included = []
    temp_months_included = [current_datetime.month]
    # increases the day by 1 to get the next 7 days
    for i in range(7):
        day_to_add = current_datetime.day + i
        # checks if the day would be of the next months
        if day_to_add > last_day_of_month:
            day_to_add = day_to_add - last_day_of_month
            # add the month that is affected while updating the month to the next year if month is 13
            if (current_datetime.month + 1) > 12:
                temp_months_included.append(current_datetime.month - 12)
            else:
                temp_months_included.append(current_datetime.month+1)
        days_included.append(day_to_add)
    months_included = list(set(temp_months_included))

    # makes a list of the years that are affected by the calendars
    years_included = [current_datetime.year]
    if months_included[-1] < months_included[0]:
        years_included.append(current_datetime.year+1)

    # creates a string from the list of days/month/years affected by calendar
    day_range_query = convert_list_to_query_string(days_included)
    month_range_query = convert_list_to_query_string(months_included)
    year_range_query = convert_list_to_query_string(years_included)

    # query request
    query = "SELECT * FROM meetings WHERE day IN " + day_range_query + " AND year IN " + year_range_query + " AND month IN " + month_range_query
    meetings_list = create_table(DATABASE, query)

    # initialize an empty 2d list with 7 days and 48 values inside each
    timetable = []  # will be the list that will have
    # note that the timetable[0] will be a list of the time for a single day
    for day in range(7):  # 7 days so 7 values/rows
        day_list = []
        for period in range(48):
            day_list.append(0)
        timetable.append(day_list)

    for meeting in meetings_list:
        meeting_id, day, month, year, sh, sm, eh, em, student_id, teacher_id = meeting
        # check if the meeting falls in the next 7 days
        if day in days_included:
            day_index = days_included.index(day)
            start_block = sh * 2 + (sm // 30)
            end_block = eh * 2 + (em // 30)

            # update timetable to 1's
            for block in range(start_block, end_block):
                timetable[day_index][block] = 1

    return render_template('calendar.html', timetable=timetable, weekdays=weekday_str_included, days=days_included, logged_in=is_logged_in())


@app.route('/booking', methods=["GET", "POST"])
def render_booking_page():
    if request.method == "POST":
        subject_entered = request.form.get("subjects")
        date_entered = request.form.get("date")
        start_time_entered = request.form.get("start_time")
        end_time_entered = request.form.get("end_time")

        # convert data collected
        date_formatting = "%Y-%m-%d"
        time_formatting = "%H:%M"
        date_entered = datetime.strptime(date_entered, date_formatting)
        start_time_entered = datetime.strptime(start_time_entered, time_formatting)
        end_time_entered = datetime.strptime(end_time_entered, time_formatting)

        print(date_entered)
        query = "SELECT * FROM meetings WHERE fk_subject_id=? AND user_type=?"
        return redirect("/")

    if not is_logged_in():
        return redirect("/?error=user+is+not+logged+in")

    query = "SELECT subject_name FROM subjects"
    results = create_table(DATABASE, query)
    subjects = []
    for subject in results:
        for i in subject:
            subjects.append(i)
    return render_template("booking.html", subjects=subjects, logged_in=is_logged_in())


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
        query = "INSERT INTO users (first_name, last_name, email, password) VALUES (?, ?, ?, ?)"
        con = create_db_connection(DATABASE)
        cur = con.cursor()
        cur.execute(query, (user_first_name, user_last_name, user_email, hashed_password))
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
