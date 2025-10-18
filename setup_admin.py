#!/usr/bin/env python3
"""
Setup script for admin user
"""

import sys
from database import get_db_session, Admin, create_tables

def setup_admin(telegram_id: int):
    """Setup admin user"""
    try:
        # Create tables if they don't exist
        create_tables()
        
        # Add admin user
        db = get_db_session()
        
        # Check if admin already exists
        existing_admin = db.query(Admin).filter(Admin.telegram_id == telegram_id).first()
        
        if existing_admin:
            existing_admin.is_active = True
            print(f"Admin {telegram_id} reactivated")
        else:
            admin = Admin(telegram_id=telegram_id)
            db.add(admin)
            print(f"Admin {telegram_id} created")
        
        db.commit()
        db.close()
        
        print(f"Admin setup completed!")
        print(f"Admin Telegram ID: {telegram_id}")
        print(f"You can now use the admin panel with this user ID.")
        
    except Exception as e:
        print(f"Error setting up admin: {e}")
        sys.exit(1)

def main():
    """Main function"""
    if len(sys.argv) != 2:
        print("Usage: python setup_admin.py <telegram_id>")
        print("Example: python setup_admin.py 123456789")
        sys.exit(1)
    
    try:
        telegram_id = int(sys.argv[1])
        setup_admin(telegram_id)
    except ValueError:
        print("Invalid telegram ID. Please provide a valid number.")
        sys.exit(1)

if __name__ == "__main__":
    main()
