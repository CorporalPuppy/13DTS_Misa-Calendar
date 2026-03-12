from flask import Flask, render_template
import sqlite3
from sqlite3 import Error

import calendar
from datetime import datetime


app = Flask(__name__)

DATABASE = 'MainCalendar'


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
    return render_template('home.html')


@app.route('/calendar/<week_no>')
def render_calendar_page(week_no):
    # note .day returns the day .month returns the month
    current_datetime = datetime.now()  # gets the full year-day-month hour-min-sec in datetime format
    current_weekday_int = int(datetime.now().weekday())  # gets the current day of the week as monday=0, tuesday=1 etc

    # trying to arrange the dates with the current as the first coloumn
    custom_weekday_list = []
    for i in range(7):
        weekday_to_add = current_weekday_int + i
        if weekday_to_add > 6:
            weekday_to_add = weekday_to_add - 7
        custom_weekday_list.append(weekday_to_add)

    # changes that list into text form
    days_of_the_week = []
    for i in custom_weekday_list:
        days_of_the_week.append(calendar.day_name[i])

    # make a list of the next 6 day's in day form
    first_weekday_of_month, last_day_of_month = calendar.monthrange(current_datetime.year, current_datetime.month)
    custom_day_list = []
    months_included_draft = [current_datetime.month]
    for i in range(7):
        day_to_add = current_datetime.day + i
        if day_to_add > last_day_of_month:
            day_to_add = day_to_add - last_day_of_month
            # add the month that is affected while updating the month to the next year if month is 13
            if (current_datetime.month + 1) > 12:
                months_included_draft.append(current_datetime.month - 12)
            else:
                months_included_draft.append(current_datetime.month+1)
        custom_day_list.append(day_to_add)
    months_included = list(set(months_included_draft))

    # change lists in string characters
    day_range = '('
    for i in range(len(custom_day_list)):
        if i == (len(custom_day_list)-1):
            day_range += str(custom_day_list[i]) + ')'
        else:
            day_range += str(custom_day_list[i]) + ', '

    month_range = '('
    for i in range(len(months_included)):
        if i == (len(months_included)-1):
            month_range += str(months_included[i]) + ')'
        else:
            month_range += str(months_included[i]) + ', '

    if months_included[-1] < months_included[0]:
        year_range = "(" + str(current_datetime.year) + ', ' + str(current_datetime.year + 1) + ")"
    else:
        year_range = "(" + str(current_datetime.year) + ")"

    # query request
    query = "SELECT * FROM meetings WHERE day IN " + day_range + " AND year IN " + year_range + " AND month IN " + month_range
    meetings_list = create_table(DATABASE, query)

    print(meetings_list)
    # make a 2D list that simulates the calendar
    timetable = []
    for row in range(48):
        timetable.append(1)

    return render_template('calendar.html', days_of_the_week=days_of_the_week)


@app.route('/login')
def render_login_page():
    return render_template('login.html')


@app.route('/signup')
def render_signup_page():
    return render_template('signup.html')


if __name__ == '__main__':
    print('running')
    app.run()
