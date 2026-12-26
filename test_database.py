
from database.db_connection import get_db_connection

connection = get_db_connection()

if connection:
    print("Database test successful!")

    connection.close()
    print("Database connection closed.")

else:
    print("Database test failed!")
