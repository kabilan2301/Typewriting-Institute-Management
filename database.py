import sqlite3
import os
from datetime import datetime, date

class Database:
    def __init__(self):
        self.db_name = "institute.db"
        self.init_database()
    
    def init_database(self):
        """Initialize database with required tables"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Students table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS students (
                id TEXT PRIMARY KEY,
                name TEXT NOT NULL,
                father_name TEXT,
                dob TEXT,
                category TEXT NOT NULL,
                joined_date TEXT NOT NULL,
                days_present INTEGER DEFAULT 0,
                recent_fees_date TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Attendance table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS attendance (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                date TEXT NOT NULL,
                status TEXT NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students (id)
            )
        ''')
        
        # Fees table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS fees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                month TEXT NOT NULL,
                year INTEGER NOT NULL,
                paid_date TEXT,
                amount REAL NOT NULL,
                FOREIGN KEY (student_id) REFERENCES students (id)
            )
        ''')
        
        # Admin table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS admin (
                id INTEGER PRIMARY KEY,
                password TEXT NOT NULL DEFAULT 'admin123'
            )
        ''')
        
        # Insert default admin if not exists
        cursor.execute("INSERT OR IGNORE INTO admin (id, password) VALUES (1, 'admin123')")
        
        conn.commit()
        conn.close()
    
    def get_connection(self):
        """Get database connection"""
        return sqlite3.connect(self.db_name)

# Fee structure dictionary
FEE_STRUCTURE = {
    'English_Lower': 300,
    'English_Higher': 500,
    'Tamil_Lower': 350,
    'Tamil_Higher': 600
}

CATEGORIES = list(FEE_STRUCTURE.keys())