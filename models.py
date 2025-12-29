from datetime import datetime, date
import sqlite3
from database import Database

class Student:
    def __init__(self, student_id, name, father_name, dob, category, joined_date, days_present=0, recent_fees_date=None):
        self.id = student_id
        self.name = name
        self.father_name = father_name
        self.dob = dob
        self.category = category
        self.joined_date = joined_date
        self.days_present = days_present
        self.recent_fees_date = recent_fees_date
    
    @staticmethod
    def generate_id(name, joined_date):
        """Generate student ID: YY + First 2 letters of name + 3-digit sequential number"""
        try:
            # Extract last 2 digits of year from joined_date
            year_last2 = joined_date[2:4]  # Assuming joined_date format: YYYY-MM-DD
            
            # Get first 2 letters of name (uppercase)
            name_part = ''.join([c for c in name if c.isalpha()])[:2].upper()
            
            # Get sequential number
            db = Database()
            conn = db.get_connection()
            cursor = conn.cursor()
            
            # Count existing students with same year and name initials
            pattern = f"{year_last2}{name_part}%"
            cursor.execute("SELECT COUNT(*) FROM students WHERE id LIKE ?", (pattern,))
            count = cursor.fetchone()[0]
            conn.close()
            
            # Generate sequential number (001, 002, etc.)
            seq_num = str(count + 1).zfill(3)
            
            return f"{year_last2}{name_part}{seq_num}"
            
        except:
            # Fallback to timestamp if error occurs
            timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
            return f"ST{timestamp[-6:]}"