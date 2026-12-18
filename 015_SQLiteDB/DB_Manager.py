import sqlite3


def connect_to_db(db_name):
    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    return conn, cursor


def create_table(cursor, table_name):
    command = f"""
    CREATE TABLE IF NOT EXISTS {table_name} (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL,
        email TEXT NOT NULL
    )
    """
    cursor.execute(command)


def insert_record(cursor, table_name, username, email):
    cursor.execute(
        f"INSERT INTO {table_name} (username, email) VALUES (?, ?)",
        (username, email)
    )


def get_all_records(cursor, table_name):
    cursor.execute(f"SELECT * FROM {table_name}")
    return cursor.fetchall()


def commit_and_close(conn):
    conn.commit()
    conn.close()