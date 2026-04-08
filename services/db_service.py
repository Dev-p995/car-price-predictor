import sqlite3
import os
from datetime import datetime
from config import DB_PATH, get_logger

logger = get_logger(__name__)

class MarketplaceDBService:
    def __init__(self):
        self.db_path = DB_PATH
        self._initialize_db()

    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _initialize_db(self):
        """Create the listings table if it doesn't exist."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    CREATE TABLE IF NOT EXISTS listings (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        company TEXT NOT NULL,
                        car_model TEXT NOT NULL,
                        year INTEGER NOT NULL,
                        fuel_type TEXT NOT NULL,
                        kms_driven INTEGER NOT NULL,
                        selling_price REAL NOT NULL,
                        contact_number TEXT NOT NULL,
                        photo_filename TEXT,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                ''')
                conn.commit()
                logger.info("MarketplaceDBService: Database initialized successfully.")
        except Exception as e:
            logger.error(f"MarketplaceDBService: Failed to initialize database: {e}")

    def add_listing(self, data):
        """Insert a new car listing into the database."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO listings (
                        company, car_model, year, fuel_type, kms_driven, selling_price, contact_number, photo_filename, created_at
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data['company'],
                    data['car_model'],
                    int(data['year']),
                    data['fuel_type'],
                    int(data['kms_driven']),
                    float(data['selling_price']),
                    data['contact_number'],
                    data.get('photo_filename'),
                    datetime.now()
                ))
                conn.commit()
                return True
        except Exception as e:
            logger.error(f"MarketplaceDBService: Error adding listing: {e}")
            return False

    def get_all_listings(self):
        """Fetch all listings ordered by newest first."""
        try:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                cursor.execute('SELECT * FROM listings ORDER BY created_at DESC')
                rows = cursor.fetchall()
                # Convert sqlite3.Row objects to standard dictionaries for easier JSON/template rendering
                return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"MarketplaceDBService: Error fetching listings: {e}")
            return []
