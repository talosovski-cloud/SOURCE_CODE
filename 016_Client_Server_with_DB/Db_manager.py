import sqlite3

class Db_manager:
    def __init__(self):
        self.connection = sqlite3.connect("clients.db")
        self.cursor = self.connection.cursor()
        self.create_table("clients")

    def create_table(self, table_name):
        command = f"""
        CREATE TABLE IF NOT EXISTS {table_name} (
            id INTEGER PRIMARY KEY,
            login_email TEXT NOT NULL,
            password TEXT NOT NULL
        )
        """
        self.cursor.execute(command)


    def insert_record( self, table_name, login_email, password):
        self.cursor.execute(
            f"INSERT INTO {table_name} ( login_email, password ) VALUES (?, ?)",
            ( login_email, password)
        )


    def user_exists(self, table_name, login_email):
        """Return True if a client with this login is already registered"""
        self.cursor.execute(
            f"SELECT 1 FROM {table_name} WHERE login_email = ?",
            (login_email,)
        )
        return self.cursor.fetchone() is not None


    def check_login(self, table_name, login_email, password):
        """Return True if a client with this login and password exists in the table"""
        self.cursor.execute(
            f"SELECT 1 FROM {table_name} WHERE login_email = ? AND password = ?",
            (login_email, password)
        )
        # fetchone() returns one row, or None if nothing was found
        return self.cursor.fetchone() is not None


    def get_all_records(self, table_name):
        self.cursor.execute(f"SELECT * FROM {table_name}")
        return self.cursor.fetchall()


    def commit_and_close(self):
        self.connection.commit()
        self.connection.close()

if __name__ == "__main__":
    db_mngr = Db_manager()
    db_mngr.create_table("clients")