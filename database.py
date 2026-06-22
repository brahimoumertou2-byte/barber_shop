import mysql.connector
from mysql.connector import Error


class Database:
    """Small database helper for the barber appointment system."""

    def __init__(self):
        self.database_name = "barber_db"
        self.config = {
            "host": "localhost",
            "user": "root",
            "password": "",
            "database": self.database_name,
        }

    def get_connection(self):
        return mysql.connector.connect(**self.config)

    def initialize(self):
        """Create the database and appointments table if they do not exist."""
        server_config = self.config.copy()
        server_config.pop("database")

        create_appointments_table_query = """
            CREATE TABLE IF NOT EXISTS appointments (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                phone VARCHAR(30) NOT NULL,
                service VARCHAR(100) NOT NULL,
                appointment_date DATE NOT NULL,
                appointment_time TIME NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        create_reviews_table_query = """
            CREATE TABLE IF NOT EXISTS reviews (
                id INT AUTO_INCREMENT PRIMARY KEY,
                name VARCHAR(100) NOT NULL,
                rating TINYINT NOT NULL,
                comment TEXT NOT NULL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """

        try:
            connection = mysql.connector.connect(**server_config)
            cursor = connection.cursor()
            cursor.execute(f"CREATE DATABASE IF NOT EXISTS {self.database_name}")
            cursor.execute(f"USE {self.database_name}")
            cursor.execute(create_appointments_table_query)
            cursor.execute(create_reviews_table_query)
            connection.commit()
            return True, None
        except Error as error:
            return False, str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()

    def create_appointment(self, name, phone, service, appointment_date, appointment_time):
        query = """
            INSERT INTO appointments
            (name, phone, service, appointment_date, appointment_time)
            VALUES (%s, %s, %s, %s, %s)
        """
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (name, phone, service, appointment_date, appointment_time))
            connection.commit()
            return True, None
        except Error as error:
            return False, str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()

    def get_appointments(self, search=""):
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)

            if search:
                query = """
                    SELECT * FROM appointments
                    WHERE name LIKE %s OR phone LIKE %s
                    ORDER BY appointment_date DESC, appointment_time DESC
                """
                keyword = f"%{search}%"
                cursor.execute(query, (keyword, keyword))
            else:
                query = """
                    SELECT * FROM appointments
                    ORDER BY appointment_date DESC, appointment_time DESC
                """
                cursor.execute(query)

            return cursor.fetchall(), None
        except Error as error:
            return [], str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()

    def delete_appointment(self, appointment_id):
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM appointments WHERE id = %s", (appointment_id,))
            connection.commit()
            return True, None
        except Error as error:
            return False, str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()

    def create_review(self, name, rating, comment):
        query = """
            INSERT INTO reviews (name, rating, comment)
            VALUES (%s, %s, %s)
        """
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute(query, (name, rating, comment))
            connection.commit()
            return True, None
        except Error as error:
            return False, str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()

    def get_reviews(self, limit=None):
        try:
            connection = self.get_connection()
            cursor = connection.cursor(dictionary=True)

            if limit:
                cursor.execute(
                    "SELECT * FROM reviews ORDER BY created_at DESC LIMIT %s",
                    (limit,),
                )
            else:
                cursor.execute("SELECT * FROM reviews ORDER BY created_at DESC")

            return cursor.fetchall(), None
        except Error as error:
            return [], str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()

    def delete_review(self, review_id):
        try:
            connection = self.get_connection()
            cursor = connection.cursor()
            cursor.execute("DELETE FROM reviews WHERE id = %s", (review_id,))
            connection.commit()
            return True, None
        except Error as error:
            return False, str(error)
        finally:
            if "cursor" in locals():
                cursor.close()
            if "connection" in locals() and connection.is_connected():
                connection.close()
