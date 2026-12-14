# test_simple.py - Simple registration test
import sqlite3
import hashlib

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

# Create a new database
conn = sqlite3.connect('real_estate.db')
cursor = conn.cursor()

# Create table
cursor.execute('''
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        email TEXT UNIQUE NOT NULL,
        password TEXT NOT NULL,
        phone TEXT
    )
''')
conn.commit()

# Try to insert a user
try:
    name = "Test User"
    email = "test@example.com"
    password = hash_password("test123")
    phone = "1234567890"
    
    cursor.execute("INSERT INTO users (name, email, password, phone) VALUES (?, ?, ?, ?)",
                   (name, email, password, phone))
    conn.commit()
    print("✅ User inserted successfully!")
    
    # Verify
    cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
    user = cursor.fetchone()
    if user:
        print(f"✅ User found: ID={user[0]}, Name={user[1]}, Email={user[2]}")
    else:
        print("❌ User not found after insertion")
        
except sqlite3.IntegrityError as e:
    print(f"❌ IntegrityError: {e}")
except Exception as e:
    print(f"❌ Error: {e}")

conn.close()