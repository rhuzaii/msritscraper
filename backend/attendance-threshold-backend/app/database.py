import psycopg2

def get_db():
    return psycopg2.connect(
        host="localhost",
        database="attendance_db",
        user="postgres",
        password="postgres123"
    )