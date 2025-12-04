#!/usr/bin/env python3
"""
Flask Vulnerable Lab - Initialization Script
Configures and starts the vulnerable web application
"""

import os
import sys
import sqlite3
from datetime import datetime

def init_database():
    """Initialize SQLite database with vulnerable data"""
    print("[*] Initializing database...")
    
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    db_path = os.path.join(BASE_DIR, "vuln.db")
    
    if os.path.exists(db_path):
        os.remove(db_path)
    
    conn = sqlite3.connect(db_path)
    cur = conn.cursor()
    
    # Create tables
    cur.execute("""
    CREATE TABLE users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT NOT NULL UNIQUE,
        password TEXT NOT NULL,
        email TEXT NOT NULL,
        fullname TEXT NOT NULL,
        role TEXT DEFAULT 'user',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_login TIMESTAMP
    )
    """)
    
    cur.execute("""
    CREATE TABLE products (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT NOT NULL,
        description TEXT,
        price REAL NOT NULL,
        stock INTEGER DEFAULT 0,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    cur.execute("""
    CREATE TABLE orders (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        product_id INTEGER NOT NULL,
        quantity INTEGER NOT NULL,
        total_price REAL NOT NULL,
        status TEXT DEFAULT 'pending',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id),
        FOREIGN KEY (product_id) REFERENCES products(id)
    )
    """)
    
    cur.execute("""
    CREATE TABLE notes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER NOT NULL,
        title TEXT NOT NULL,
        content TEXT NOT NULL,
        is_private INTEGER DEFAULT 1,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        FOREIGN KEY (user_id) REFERENCES users(id)
    )
    """)
    
    cur.execute("""
    CREATE TABLE access_logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        action TEXT NOT NULL,
        endpoint TEXT NOT NULL,
        ip_address TEXT NOT NULL,
        user_agent TEXT,
        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    )
    """)
    
    # Insert test users
    users = [
        ("admin", "Password123!", "admin@company.com", "Administrator", "admin"),
        ("jsmith", "Smith2024!", "john.smith@company.com", "John Smith", "user"),
        ("mgarcia", "Garcia@123", "maria.garcia@company.com", "Maria Garcia", "user"),
        ("dbrown", "Brown123#", "david.brown@company.com", "David Brown", "user"),
        ("alee", "Lee2024!", "alice.lee@company.com", "Alice Lee", "manager"),
    ]
    
    for username, password, email, fullname, role in users:
        cur.execute(
            "INSERT INTO users (username, password, email, fullname, role, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (username, password, email, fullname, role, datetime.now())
        )
    
    # Insert products
    products = [
        ("Laptop Dell XPS 13", "High-performance ultrabook", 1299.99, 15),
        ("Wireless Mouse Logitech", "Ergonomic wireless mouse", 49.99, 50),
        ("USB-C Hub", "7-in-1 USB-C hub", 89.99, 30),
        ("Monitor LG 4K", "27-inch 4K monitor", 599.99, 8),
        ("Mechanical Keyboard", "RGB Mechanical keyboard", 149.99, 25),
    ]
    
    for name, description, price, stock in products:
        cur.execute(
            "INSERT INTO products (name, description, price, stock, created_at) VALUES (?, ?, ?, ?, ?)",
            (name, description, price, stock, datetime.now())
        )
    
    # Insert orders
    orders = [
        (1, 1, 1, 1299.99, "completed"),
        (2, 2, 2, 99.98, "completed"),
        (3, 3, 1, 89.99, "pending"),
        (1, 4, 1, 599.99, "shipped"),
    ]
    
    for user_id, product_id, quantity, total, status in orders:
        cur.execute(
            "INSERT INTO orders (user_id, product_id, quantity, total_price, status, created_at) VALUES (?, ?, ?, ?, ?, ?)",
            (user_id, product_id, quantity, total, status, datetime.now())
        )
    
    # Insert sensitive notes
    notes = [
        (1, "API Keys", "Production API Keys:\nStripe: sk_live_5r6t7y8u9i0o\nAWS: AKIAIOSFODNN7EXAMPLE", 1),
        (1, "Database Credentials", "MySQL: root:Sup3rS3cr3t@localhost:3306", 1),
        (2, "Personal Notes", "Need to finish project by next week", 0),
        (3, "Important", "Client credit card: 4532-1234-5678-9010", 1),
    ]
    
    for user_id, title, content, is_private in notes:
        cur.execute(
            "INSERT INTO notes (user_id, title, content, is_private, created_at) VALUES (?, ?, ?, ?, ?)",
            (user_id, title, content, is_private, datetime.now())
        )
    
    conn.commit()
    conn.close()
    
    print(f"✓ Database created: {db_path}")
    print("✓ Test users created")
    print("✓ Products created")
    print("✓ Orders created")
    print("✓ Sensitive notes created")

if __name__ == "__main__":
    try:
        init_database()
        print("\n[+] Database initialization completed successfully!")
        sys.exit(0)
    except Exception as e:
        print(f"[-] Error initializing database: {e}")
        sys.exit(1)
