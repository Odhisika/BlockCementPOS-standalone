#!/usr/bin/env python3
"""
Create a clean production database for BlockCementPOS installer
This script creates a fresh database with only sample products and admin user
"""

import sqlite3
import bcrypt
import os
import shutil
from datetime import datetime

def create_clean_database():
    """Create a clean production database"""
    
    # Backup existing database if it exists
    if os.path.exists('blocks_cement.db'):
        backup_name = f'blocks_cement_backup_{datetime.now().strftime("%Y%m%d_%H%M%S")}.db'
        shutil.copy2('blocks_cement.db', backup_name)
        print(f"✅ Backed up existing database to: {backup_name}")
    
    # Remove existing database
    if os.path.exists('blocks_cement.db'):
        os.remove('blocks_cement.db')
        print("✅ Removed old database")
    
    # Create new clean database
    conn = sqlite3.connect('blocks_cement.db')
    
    try:
        # Apply pragmas for better performance and integrity
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA foreign_keys=ON;")
        
        cursor = conn.cursor()
        
        # Create products table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            category TEXT,
            type TEXT,
            unit_price REAL NOT NULL,
            stock INTEGER NOT NULL DEFAULT 0
        )
        ''')
        
        # Create sales table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS sales (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            quantity INTEGER,
            total_price REAL,
            sale_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
        ''')
        
        # Create inventory logs table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS inventory_logs (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            product_id INTEGER,
            change_qty INTEGER,
            note TEXT,
            log_date TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (product_id) REFERENCES products(id)
        )
        ''')
        
        # Create users table
        cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            password_hash BLOB NOT NULL
        )
        ''')
        
        # Add clean sample products (with zero stock for fresh start)
        sample_products = [
            ("5 inch Solid Block", "Block", "5 inch Solid", 5.0, 0),
            ("6 inch Solid Block", "Block", "6 inch Solid", 6.0, 0),
            ("9 inch Solid Block", "Block", "9 inch Solid", 9.0, 0),
            ("Dangote Cement", "Cement", "Dangote Cement", 90.0, 0),
            ("Ghacem Cement", "Cement", "Ghacem Cement", 85.0, 0)
        ]
        
        cursor.executemany(
            "INSERT INTO products (name, category, type, unit_price, stock) VALUES (?, ?, ?, ?, ?)",
            sample_products
        )
        
        # Create default admin user
        default_password = "admin123".encode('utf-8')
        hashed_password = bcrypt.hashpw(default_password, bcrypt.gensalt())
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("admin", hashed_password)
        )
        
        conn.commit()
        print("✅ Created clean database with:")
        print("   - 5 sample products (zero stock)")
        print("   - Admin user (username: admin, password: admin123)")
        print("   - No test sales or inventory logs")
        
    except Exception as e:
        print(f"❌ Error creating database: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == "__main__":
    print("🔧 Creating clean production database...")
    create_clean_database()
    print("✅ Clean database created successfully!")
    print("\n📋 Next steps:")
    print("1. Test the application with the clean database")
    print("2. Run build_windows.bat to rebuild the executable")
    print("3. Run create_installer.bat to create the installer")
