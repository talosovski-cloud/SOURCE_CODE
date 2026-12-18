import sqlite3

# Connect to DB (if it doesn't exist, it will be created)
conn = sqlite3.connect('My_users.db')

# Create object 'cursor' to execute SQL-queries
cursor = conn.cursor()

# Table creation

cursor.execute('''
    CREATE TABLE IF NOT EXISTS my_users_table (
        id INTEGER PRIMARY KEY,
        username TEXT NOT NULL,
        email TEXT NOT NULL
    )
''')

# Insert data-record
cursor.execute('''
    INSERT INTO my_users_table (username, email) VALUES (?, ?)
''', ('john_doe', 'john@example.com'))

# Confirm and save changes to DB
conn.commit()

# Data selection
cursor.execute('SELECT * FROM my_users_table')
rows = cursor.fetchall()
for row in rows:
    print(row)

# Close connection
conn.close()

