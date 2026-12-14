# database.py - Without Admin Features
import sqlite3
import hashlib
import os

class Database:
    def __init__(self):
        self.conn = None
        self.init_database()
    
    def init_database(self):
        """Initialize database connection and create tables"""
        try:
            if self.conn:
                self.conn.close()
            
            self.conn = sqlite3.connect('real_estate.db', check_same_thread=False)
            self.create_tables()
        except Exception as e:
            print(f"Database initialization error: {e}")
            raise
    
    def create_tables(self):
        """Create tables if they don't exist"""
        cursor = self.conn.cursor()
        
        # Drop existing tables to start fresh
        cursor.execute("DROP TABLE IF EXISTS predictions")
        cursor.execute("DROP TABLE IF EXISTS users")
        
        # Create users table (without is_admin column)
        cursor.execute('''
            CREATE TABLE users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                phone TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create predictions table with all fields
        cursor.execute('''
            CREATE TABLE predictions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                area REAL,
                bedrooms INTEGER,
                bathrooms INTEGER,
                location TEXT,
                age INTEGER,
                floor TEXT,
                facing TEXT,
                predicted_price REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        self.conn.commit()
        print("✅ Database tables created successfully!")
    
    def hash_password(self, password):
        return hashlib.sha256(password.encode()).hexdigest()
    
    def register_user(self, name, email, password, phone=None):
        """Register a new user - phone is optional"""
        cursor = self.conn.cursor()
        try:
            hashed = self.hash_password(password)
            cursor.execute("""
                INSERT INTO users (name, email, password, phone) 
                VALUES (?, ?, ?, ?)
            """, (name, email, hashed, phone or ""))
            self.conn.commit()
            print(f"✅ User registered: {email}")
            return True
        except sqlite3.IntegrityError:
            print(f"❌ Registration failed - email exists: {email}")
            return False
        except Exception as e:
            print(f"❌ Registration error: {e}")
            return False
    
    def authenticate_user(self, email, password):
        cursor = self.conn.cursor()
        hashed = self.hash_password(password)
        cursor.execute("""
            SELECT id, name FROM users 
            WHERE email = ? AND password = ?
        """, (email, hashed))
        result = cursor.fetchone()
        if result:
            print(f"✅ User authenticated: {email}")
        else:
            print(f"❌ Authentication failed: {email}")
        return result
    
    def save_prediction(self, user_id, area, bedrooms, bathrooms, location, age, floor, facing, price):
        cursor = self.conn.cursor()
        try:
            print(f"Saving prediction for user {user_id}: area={area}, bedrooms={bedrooms}, location={location}")
            cursor.execute('''
                INSERT INTO predictions 
                (user_id, area, bedrooms, bathrooms, location, age, floor, facing, predicted_price)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (user_id, area, bedrooms, bathrooms, location, age, floor, facing, price))
            self.conn.commit()
            print(f"✅ Prediction saved successfully!")
            return True
        except Exception as e:
            print(f"❌ Error saving prediction: {e}")
            return False
    
    def get_user_predictions(self, user_id):
        cursor = self.conn.cursor()
        try:
            print(f"Fetching predictions for user_id: {user_id}")
            cursor.execute('''
                SELECT id, area, bedrooms, location, age, floor, facing, predicted_price, created_at 
                FROM predictions 
                WHERE user_id = ? 
                ORDER BY created_at DESC
            ''', (user_id,))
            results = cursor.fetchall()
            print(f"📊 Found {len(results)} predictions for user_id: {user_id}")
            for row in results:
                print(f"  - Prediction: {row}")
            return results
        except Exception as e:
            print(f"❌ Error fetching predictions: {e}")
            return []
    
    def delete_prediction(self, prediction_id, user_id):
        cursor = self.conn.cursor()
        try:
            cursor.execute("DELETE FROM predictions WHERE id = ? AND user_id = ?", (prediction_id, user_id))
            self.conn.commit()
            deleted = cursor.rowcount > 0
            print(f"Deleted prediction {prediction_id}: {deleted}")
            return deleted
        except Exception as e:
            print(f"Error deleting prediction: {e}")
            return False
    
    def delete_all_predictions(self, user_id):
        cursor = self.conn.cursor()
        try:
            cursor.execute("DELETE FROM predictions WHERE user_id = ?", (user_id,))
            self.conn.commit()
            deleted = cursor.rowcount
            print(f"Deleted {deleted} predictions for user {user_id}")
            return deleted
        except Exception as e:
            print(f"Error deleting predictions: {e}")
            return 0
    
    def close(self):
        if self.conn:
            self.conn.close()