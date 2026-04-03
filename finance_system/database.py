import sqlite3

def get_db_connection():
    """
    Creates a connection to the SQLite database.
    It uses the Row factory to return rows as dictionaries for easier access.
    """
    conn = sqlite3.connect('finance.db')
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    """
    Initializes the database by creating the required table 
    if it does not already exist.
    """
    conn = get_db_connection()
    # Create the 'records' table
    conn.execute('''
        CREATE TABLE IF NOT EXISTS records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            amount REAL NOT NULL,
            type TEXT NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            note TEXT
        )
    ''')
    conn.commit()
    conn.close()
