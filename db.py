"""
Database class for caching geocoding results
"""
import mysql.connector
from mysql.connector import Error
from decimal import Decimal


class Db:
    """Database handler for geocoding cache"""

    def __init__(self, config):
        """
        Initialize database connection

        Args:
            config: Dictionary with database configuration
        """
        self.config = config
        self.db = None

    def connect(self):
        """
        Connect to MySQL database

        Returns:
            bool: True if connection successful
        """
        try:
            self.db = mysql.connector.connect(
                host=self.config['host'],
                user=self.config['user'],
                password=self.config['password'],
                database=self.config['database']
            )

            if self.db.is_connected():
                print("Connected successfully to database")
                return True
        except Error as e:
            print(f"Error connecting to database: {e}")
            # Continue without database - geocoding will work but won't be cached
            self.db = None
            return False

    def get_data(self, lat_a, lon_a):
        """
        Get cached geocoding data from database

        Args:
            lat_a: Latitude rounded to 3 decimal places
            lon_a: Longitude rounded to 3 decimal places

        Returns:
            str or None: Cached address or None if not found
        """
        if not self.db or not self.db.is_connected():
            return None

        try:
            cursor = self.db.cursor(dictionary=True)

            query = """
                SELECT * FROM data
                WHERE CAST(latA AS DECIMAL(15,3)) = CAST(%s AS DECIMAL(15,3))
                AND CAST(lonA AS DECIMAL(15,3)) = CAST(%s AS DECIMAL(15,3))
                LIMIT 1
            """

            cursor.execute(query, (lat_a, lon_a))
            result = cursor.fetchone()
            cursor.close()

            if result:
                return result['address']

            return None
        except Error as e:
            print(f"Error reading from database: {e}")
            return None

    def set_data(self, lat_a, lon_a, address, response):
        """
        Save geocoding result to database

        Args:
            lat_a: Latitude rounded to 3 decimal places
            lon_a: Longitude rounded to 3 decimal places
            address: Geocoded address
            response: Full API response as JSON string
        """
        if not self.db or not self.db.is_connected():
            return

        try:
            cursor = self.db.cursor()

            query = """
                INSERT INTO `data` (`latA`, `lonA`, `address`, `response`)
                VALUES (%s, %s, %s, %s)
            """

            cursor.execute(query, (lat_a, lon_a, address, response))
            self.db.commit()
            cursor.close()
        except Error as e:
            print(f"Error writing to database: {e}")

    def close(self):
        """Close database connection"""
        if self.db and self.db.is_connected():
            self.db.close()
            print("Database connection closed")
