# test_registration.py
from database import Database

print("Testing Registration System")
print("=" * 40)

db = Database()

# Test 1: Register
print("\n1. Registering new user...")
result = db.register_user("John Doe", "john@example.com", "password123", "9876543210")

if result:
    print("   ✅ Registration SUCCESSFUL!")
    
    # Test 2: Login
    print("\n2. Testing login...")
    user = db.authenticate_user("john@example.com", "password123")
    if user:
        print(f"   ✅ Login SUCCESSFUL! User ID: {user[0]}, Name: {user[1]}")
    else:
        print("   ❌ Login FAILED!")
else:
    print("   ❌ Registration FAILED!")

print("\n" + "=" * 40)