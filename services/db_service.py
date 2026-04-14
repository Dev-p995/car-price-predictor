import os
from datetime import datetime
from pymongo import MongoClient
from bson.objectid import ObjectId
from config import MONGO_URI, MONGO_DB_NAME, get_logger

logger = get_logger(__name__)

class MarketplaceDBService:
    def __init__(self):
        self.uri = MONGO_URI
        self.db_name = MONGO_DB_NAME
        self.client = None
        self.db = None
        self._initialize_db()

    def get_connection(self):
        if not self.client:
            self.client = MongoClient(self.uri)
            self.db = self.client[self.db_name]
        return self.client, self.db

    def _initialize_db(self):
        """Test the connection and ensure collections exist logistically."""
        try:
            client, db = self.get_connection()
            # Send a ping to confirm a successful connection
            client.admin.command('ping')
            # Create a collection if it doesn't already exist indirectly
            # Though MongoDB creates collections lazily on first insert
            db.listings.create_index("created_at", direction=-1)
            logger.info("MarketplaceDBService: Connected to MongoDB and initialized successfully.")
        except Exception as e:
            logger.error(f"MarketplaceDBService: Failed to connect to MongoDB: {e}")

    def add_listing(self, data):
        """Insert a new car listing into the database."""
        try:
            _, db = self.get_connection()
            document = {
                'company': data['company'],
                'car_model': data['car_model'],
                'year': int(data['year']),
                'fuel_type': data['fuel_type'],
                'kms_driven': int(data['kms_driven']),
                'selling_price': float(data['selling_price']),
                'contact_number': data['contact_number'],
                'photo_filename': data.get('photo_filename'),
                'created_at': datetime.now()
            }
            db.listings.insert_one(document)
            return True
        except Exception as e:
            logger.error(f"MarketplaceDBService: Error adding listing: {e}")
            return False

    def get_all_listings(self):
        """Fetch all listings ordered by newest first."""
        try:
            _, db = self.get_connection()
            cursor = db.listings.find().sort("created_at", -1)
            listings = []
            for doc in cursor:
                doc['id'] = str(doc['_id'])
                del doc['_id']
                if 'created_at' in doc and isinstance(doc['created_at'], datetime):
                    doc['created_at'] = doc['created_at'].strftime('%Y-%m-%d %H:%M:%S')
                listings.append(doc)
            return listings
        except Exception as e:
            logger.error(f"MarketplaceDBService: Error fetching listings: {e}")
            return []

    def get_listing(self, listing_id):
        """Fetch a specific listing by ID."""
        try:
            _, db = self.get_connection()
            doc = db.listings.find_one({"_id": ObjectId(listing_id)})
            if doc:
                doc['id'] = str(doc['_id'])
                del doc['_id']
                if 'created_at' in doc and isinstance(doc['created_at'], datetime):
                    doc['created_at'] = doc['created_at'].strftime('%Y-%m-%d %H:%M:%S')
                return doc
            return None
        except Exception as e:
            logger.error(f"MarketplaceDBService: Error fetching listing {listing_id}: {e}")
            return None

    def delete_listing(self, listing_id):
        """Delete a listing by ID."""
        try:
            _, db = self.get_connection()
            result = db.listings.delete_one({"_id": ObjectId(listing_id)})
            return result.deleted_count > 0
        except Exception as e:
            logger.error(f"MarketplaceDBService: Error deleting listing {listing_id}: {e}")
            return False
