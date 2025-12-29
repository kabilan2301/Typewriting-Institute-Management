import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from datetime import datetime, date, timedelta
import calendar
from database import Database, FEE_STRUCTURE, CATEGORIES
from models import Student
import sqlite3
import os
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from fpdf import FPDF
from tkcalendar import Calendar, DateEntry
import tkinter.simpledialog as simpledialog

class InstituteApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Maha Lakshmi Typewriting Institute")
        
        # Set minimum window size
        self.root.minsize(1200, 700)
        
        # Make window responsive
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)
        
        # Center the window
        self.center_window()
        
        self.db = Database()
        self.admin_password = self.get_admin_password()
        
        # Configure styles
        self.configure_styles()
        
        # Main container with scrollbar for small screens
        self.main_canvas = tk.Canvas(root, bg='#f5f6fa')
        self.main_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Add scrollbar
        scrollbar = ttk.Scrollbar(root, orient="vertical", command=self.main_canvas.yview)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.main_canvas.configure(yscrollcommand=scrollbar.set)
        
        # Frame inside canvas
        self.main_frame = tk.Frame(self.main_canvas, bg='#f5f6fa')
        self.main_canvas_frame = self.main_canvas.create_window((0, 0), window=self.main_frame, anchor="nw")
        
        # Bind canvas resize
        self.main_frame.bind("<Configure>", self.on_frame_configure)
        self.main_canvas.bind("<Configure>", self.on_canvas_configure)
        
        # Bind mouse wheel for scrolling
        self.main_canvas.bind_all("<MouseWheel>", self._on_mousewheel)
        
        # Show dashboard initially
        self.show_dashboard()
    
    def _on_mousewheel(self, event):
        """Handle mouse wheel scrolling"""
        self.main_canvas.yview_scroll(int(-1*(event.delta/120)), "units")
    
    def on_frame_configure(self, event):
        """Reset the scroll region to encompass the inner frame"""
        self.main_canvas.configure(scrollregion=self.main_canvas.bbox("all"))
    
    def on_canvas_configure(self, event):
        """Reset the canvas window width"""
        canvas_width = event.width
        self.main_canvas.itemconfig(self.main_canvas_frame, width=canvas_width)
    
    def center_window(self):
        """Center the window on screen"""
        self.root.update_idletasks()
        screen_width = self.root.winfo_screenwidth()
        screen_height = self.root.winfo_screenheight()
        
        # Set window size to 90% of screen size
        width = int(screen_width * 0.9)
        height = int(screen_height * 0.85)
        
        x = (screen_width - width) // 2
        y = (screen_height - height) // 2
        
        self.root.geometry(f'{width}x{height}+{x}+{y}')
    
    def get_admin_password(self):
        """Get admin password from database"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT password FROM admin WHERE id = 1")
        result = cursor.fetchone()
        conn.close()
        return result[0] if result else 'admin123'
    
    def update_password(self, new_password):
        """Update admin password"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE admin SET password = ? WHERE id = 1", (new_password,))
        conn.commit()
        conn.close()
        self.admin_password = new_password
    
    def configure_styles(self):
        """Configure modern styles"""
        style = ttk.Style()
        style.theme_use('clam')
        
        # Colors
        self.primary_color = '#3498db'
        self.secondary_color = '#2c3e50'
        self.success_color = '#27ae60'
        self.danger_color = '#e74c3c'
        self.warning_color = '#f39c12'
        self.info_color = '#2980b9'
        self.light_bg = '#ecf0f1'
        self.dark_bg = '#2c3e50'
        self.white = '#ffffff'
        
        # Configure styles
        style.configure('Title.TLabel', font=('Segoe UI', 24, 'bold'), 
                       background=self.light_bg, foreground=self.secondary_color)
        style.configure('Heading.TLabel', font=('Segoe UI', 16, 'bold'), 
                       background=self.light_bg, foreground=self.secondary_color)
        style.configure('SubHeading.TLabel', font=('Segoe UI', 14), 
                       background=self.light_bg, foreground=self.info_color)
        style.configure('Normal.TLabel', font=('Segoe UI', 12), 
                       background=self.light_bg, foreground=self.secondary_color)
        
        # Button styles
        style.configure('Primary.TButton', font=('Segoe UI', 12, 'bold'),
                       background=self.primary_color, foreground=self.white,
                       borderwidth=1, focusthickness=3, focuscolor='none',
                       padding=10)
        style.map('Primary.TButton',
                 background=[('active', self.info_color)],
                 relief=[('pressed', 'sunken')])
        
        style.configure('Success.TButton', font=('Segoe UI', 12, 'bold'),
                       background=self.success_color, foreground=self.white,
                       borderwidth=1, padding=10)
        style.map('Success.TButton',
                 background=[('active', '#229954')])
        
        style.configure('Danger.TButton', font=('Segoe UI', 12, 'bold'),
                       background=self.danger_color, foreground=self.white,
                       borderwidth=1, padding=10)
        style.map('Danger.TButton',
                 background=[('active', '#c0392b')])
        
        style.configure('Warning.TButton', font=('Segoe UI', 12, 'bold'),
                       background=self.warning_color, foreground=self.white,
                       borderwidth=1, padding=10)
        style.map('Warning.TButton',
                 background=[('active', '#d68910')])
        
        style.configure('Secondary.TButton', font=('Segoe UI', 11),
                       background='#95a5a6', foreground=self.white,
                       borderwidth=1, padding=8)
    
    def clear_frame(self):
        """Clear all widgets from main frame"""
        for widget in self.main_frame.winfo_children():
            widget.destroy()
    
    def show_dashboard(self):
        """Display main dashboard"""
        self.clear_frame()
        
        # Main container for dashboard
        dashboard_container = tk.Frame(self.main_frame, bg=self.light_bg)
        dashboard_container.pack(fill=tk.BOTH, expand=True)
        
        # Title
        title_frame = tk.Frame(dashboard_container, bg=self.light_bg)
        title_frame.pack(pady=(30, 20))
        
        tk.Label(title_frame, text="🏫 Typewriting Institute", 
                font=('Segoe UI', 28, 'bold'), bg=self.light_bg, fg=self.secondary_color).pack()
        tk.Label(title_frame, text="Management System", 
                font=('Segoe UI', 16), bg=self.light_bg, fg=self.info_color).pack(pady=5)
        
        # Statistics frame
        stats_frame = tk.Frame(dashboard_container, bg=self.light_bg)
        stats_frame.pack(pady=20, padx=20)
        
        # Calculate statistics
        total_students = self.get_total_students()
        today_attendance = self.get_today_attendance_count()
        pending_fees = self.get_pending_fees_count()
        
        # Create stat cards
        stat_cards = [
            ("👥 Total Students", total_students, self.primary_color),
            ("✓ Today's Attendance", today_attendance, self.success_color),
            ("💰 Pending Fees", pending_fees, self.warning_color)
        ]
        
        for i, (label, value, color) in enumerate(stat_cards):
            card = tk.Frame(stats_frame, bg=color, relief=tk.RAISED, borderwidth=2)
            card.grid(row=0, column=i, padx=15, pady=10, sticky='nsew')
            stats_frame.grid_columnconfigure(i, weight=1)
            
            tk.Label(card, text=label, font=('Segoe UI', 12, 'bold'), 
                    bg=color, fg=self.white, wraplength=150).pack(pady=(10, 5))
            tk.Label(card, text=str(value), font=('Segoe UI', 20, 'bold'), 
                    bg=color, fg=self.white).pack(pady=(0, 10))
        
        # Dashboard buttons
        button_frame = tk.Frame(dashboard_container, bg=self.light_bg)
        button_frame.pack(fill=tk.BOTH, expand=True, pady=20, padx=40)
        
        # Button configurations
        buttons = [
            ("👥 View Students", self.show_students, self.primary_color),
            ("✓ Mark Attendance", self.show_attendance, self.success_color),
            ("💰 View Fees List", self.show_fees, self.warning_color),
            ("🔒 Change Password", self.change_password, self.info_color),
            ("🚪 Exit", self.root.quit, self.danger_color)
        ]
        
        for i, (text, command, color) in enumerate(buttons):
            btn = tk.Button(button_frame, text=text, font=('Segoe UI', 13, 'bold'),
                          bg=color, fg=self.white, padx=20, pady=15,
                          command=command, cursor='hand2', relief=tk.RAISED,
                          borderwidth=2, activebackground=color)
            btn.grid(row=i, column=0, pady=10, sticky='ew')
            button_frame.grid_rowconfigure(i, weight=1)
            
            # Add hover effect
            btn.bind("<Enter>", lambda e, b=btn, c=color: b.config(bg=self.darken_color(c)))
            btn.bind("<Leave>", lambda e, b=btn, c=color: b.config(bg=c))
        
        button_frame.grid_columnconfigure(0, weight=1)
        
        # Export buttons frame
        export_frame = tk.Frame(dashboard_container, bg=self.light_bg)
        export_frame.pack(pady=20)
        
        export_btn = tk.Button(export_frame, text="📊 Export All Data", 
                              font=('Segoe UI', 11, 'bold'),
                              bg='#9b59b6', fg=self.white, padx=20, pady=8,
                              command=self.export_all_data_dialog, cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        export_btn.pack()
        export_btn.bind("<Enter>", lambda e: export_btn.config(bg='#8e44ad'))
        export_btn.bind("<Leave>", lambda e: export_btn.config(bg='#9b59b6'))
        
        # Footer
        footer_frame = tk.Frame(dashboard_container, bg=self.dark_bg)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(20, 0))
        
        tk.Label(footer_frame, text="© 2024 Kabil Corp. All rights reserved.", 
                font=('Segoe UI', 10), bg=self.dark_bg, fg=self.white).pack(pady=10)
    
    def darken_color(self, color):
        """Darken a hex color"""
        hex_color = color.lstrip('#')
        rgb = tuple(int(hex_color[i:i+2], 16) for i in (0, 2, 4))
        darker_rgb = tuple(max(0, c - 30) for c in rgb)
        return f'#{darker_rgb[0]:02x}{darker_rgb[1]:02x}{darker_rgb[2]:02x}'
    
    def get_total_students(self):
        """Get total number of students"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM students")
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_today_attendance_count(self):
        """Get today's attendance count"""
        today = date.today().isoformat()
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT COUNT(*) FROM attendance WHERE date = ? AND status = 'Present'", (today,))
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def get_pending_fees_count(self):
        """Get count of students with pending fees for current month"""
        current_date = date.today()
        month_name = calendar.month_name[current_date.month]
        year = current_date.year
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            SELECT COUNT(*) FROM students s
            WHERE NOT EXISTS (
                SELECT 1 FROM fees f 
                WHERE f.student_id = s.id 
                AND f.month = ? 
                AND f.year = ?
            )
        """, (month_name, year))
        
        count = cursor.fetchone()[0]
        conn.close()
        return count
    
    def show_students(self):
        """Display students list"""
        self.clear_frame()
        
        # Main container with scrollbar
        main_container = tk.Frame(self.main_frame, bg=self.light_bg)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.light_bg)
        header_frame.pack(fill=tk.X, pady=15, padx=20)
        
        tk.Label(header_frame, text="👥 Students Management", 
                font=('Segoe UI', 22, 'bold'), bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        # Button frame
        btn_frame = tk.Frame(header_frame, bg=self.light_bg)
        btn_frame.pack(side=tk.RIGHT)
        
        # Add student button
        add_btn = tk.Button(btn_frame, text="➕ Add Student", font=('Segoe UI', 11, 'bold'),
                          bg=self.success_color, fg=self.white, padx=15, pady=6,
                          command=self.add_student_dialog, cursor='hand2',
                          relief=tk.RAISED, borderwidth=2)
        add_btn.pack(side=tk.LEFT, padx=5)
        
        # Export button
        export_btn = tk.Button(btn_frame, text="📊 Export", font=('Segoe UI', 11),
                             bg='#9b59b6', fg=self.white, padx=15, pady=6,
                             command=lambda: self.export_students_list(), cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # Back button
        back_btn = tk.Button(btn_frame, text="← Dashboard", font=('Segoe UI', 11),
                           bg='#95a5a6', fg=self.white, padx=15, pady=6,
                           command=self.show_dashboard, cursor='hand2',
                           relief=tk.RAISED, borderwidth=2)
        back_btn.pack(side=tk.LEFT, padx=5)
        
        # Treeview container
        tree_container = tk.Frame(main_container, bg=self.light_bg)
        tree_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Create treeview for students
        tree_frame = tk.Frame(tree_container)
        tree_frame.pack(fill=tk.BOTH, expand=True)
        
        # Treeview with scrollbar
        tree_scroll = tk.Scrollbar(tree_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.students_tree = ttk.Treeview(tree_frame, yscrollcommand=tree_scroll.set,
                                         selectmode='browse', height=15)
        self.students_tree.pack(fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.students_tree.yview)
        
        # Define columns
        self.students_tree['columns'] = ('ID', 'Name', 'Category', 'Joined Date', 'Days Present')
        self.students_tree.column('#0', width=0, stretch=tk.NO)
        self.students_tree.column('ID', width=120, minwidth=100, anchor=tk.W)
        self.students_tree.column('Name', width=200, minwidth=150, anchor=tk.W)
        self.students_tree.column('Category', width=120, minwidth=100, anchor=tk.W)
        self.students_tree.column('Joined Date', width=100, minwidth=80, anchor=tk.W)
        self.students_tree.column('Days Present', width=100, minwidth=80, anchor=tk.CENTER)
        
        # Create headings
        for col in self.students_tree['columns']:
            self.students_tree.heading(col, text=col, anchor=tk.W)
        
        # Bind click event
        self.students_tree.bind('<Double-Button-1>', self.view_student_detail)
        
        # Load students
        self.load_students()
        
        # Footer
        footer_frame = tk.Frame(main_container, bg=self.dark_bg)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        tk.Label(footer_frame, text="© 2024 Kabil Corp. All rights reserved.", 
                font=('Segoe UI', 10), bg=self.dark_bg, fg=self.white).pack(pady=8)
    
    def load_students(self):
        """Load students into treeview"""
        # Clear existing items
        for item in self.students_tree.get_children():
            self.students_tree.delete(item)
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, category, joined_date, days_present FROM students ORDER BY id")
        
        for i, row in enumerate(cursor.fetchall()):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.students_tree.insert('', tk.END, values=row, tags=(tag,))
        
        conn.close()
    
    def view_student_detail(self, event=None):
        """View student details"""
        selection = self.students_tree.selection()
        if not selection:
            return
        
        item = self.students_tree.item(selection[0])
        student_id = item['values'][0]
        
        # Fetch student details
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, father_name, dob, category, joined_date, 
                   days_present, recent_fees_date 
            FROM students WHERE id = ?
        """, (student_id,))
        
        student_data = cursor.fetchone()
        conn.close()
        
        if student_data:
            self.show_student_profile(student_data)
    
    def show_student_profile(self, student_data):
        """Display student profile"""
        self.clear_frame()
        
        # Main container
        main_container = tk.Frame(self.main_frame, bg=self.light_bg)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.light_bg)
        header_frame.pack(fill=tk.X, pady=15, padx=20)
        
        tk.Label(header_frame, text="📋 Student Profile", 
                font=('Segoe UI', 22, 'bold'), bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        # Button frame
        btn_frame = tk.Frame(header_frame, bg=self.light_bg)
        btn_frame.pack(side=tk.RIGHT)
        
        # Export button
        export_btn = tk.Button(btn_frame, text="📊 Export Profile", font=('Segoe UI', 11),
                             bg='#9b59b6', fg=self.white, padx=15, pady=6,
                             command=lambda: self.export_student_profile(student_data), 
                             cursor='hand2', relief=tk.RAISED, borderwidth=2)
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # Back button
        back_btn = tk.Button(btn_frame, text="← Back to List", font=('Segoe UI', 11),
                           bg='#95a5a6', fg=self.white, padx=15, pady=6,
                           command=self.show_students, cursor='hand2',
                           relief=tk.RAISED, borderwidth=2)
        back_btn.pack(side=tk.LEFT, padx=5)
        
        # Edit button
        edit_btn = tk.Button(btn_frame, text="✏️ Edit", font=('Segoe UI', 11),
                           bg=self.warning_color, fg=self.white, padx=15, pady=6,
                           command=lambda: self.edit_student_dialog(student_data[0]), 
                           cursor='hand2', relief=tk.RAISED, borderwidth=2)
        edit_btn.pack(side=tk.LEFT, padx=5)
        
        # Delete button
        delete_btn = tk.Button(btn_frame, text="🗑️ Delete", font=('Segoe UI', 11),
                             bg=self.danger_color, fg=self.white, padx=15, pady=6,
                             command=lambda: self.delete_student_dialog(student_data[0]),
                             cursor='hand2', relief=tk.RAISED, borderwidth=2)
        delete_btn.pack(side=tk.LEFT, padx=5)
        
        # Profile details frame
        details_frame = tk.Frame(main_container, bg=self.white, relief=tk.GROOVE, borderwidth=3)
        details_frame.pack(fill=tk.BOTH, expand=True, padx=30, pady=20)
        
        # Student details
        labels = [
            ("🎯 Student ID:", student_data[0], "bold"),
            ("👤 Name:", student_data[1], "bold"),
            ("👨 Father's Name:", student_data[2] if student_data[2] else "Not Provided", "normal"),
            ("🎂 Date of Birth:", student_data[3] if student_data[3] else "Not Provided", "normal"),
            ("📁 Category:", student_data[4], "bold"),
            ("📅 Joined Date:", student_data[5], "normal"),
            ("✅ Days Present:", str(student_data[6]), "bold"),
            ("💰 Recent Fees Paid:", student_data[7] if student_data[7] else "Not Paid", "normal")
        ]
        
        for i, (label, value, weight) in enumerate(labels):
            detail_frame = tk.Frame(details_frame, bg=self.white)
            detail_frame.pack(fill=tk.X, padx=20, pady=10)
            
            font_style = ('Segoe UI', 12, 'bold') if weight == 'bold' else ('Segoe UI', 11)
            
            tk.Label(detail_frame, text=label, font=font_style, 
                    bg=self.white, fg=self.secondary_color, width=20, anchor='w').pack(side=tk.LEFT)
            tk.Label(detail_frame, text=value, font=font_style, 
                    bg=self.white, fg=self.info_color if weight == 'bold' else self.secondary_color,
                    anchor='w').pack(side=tk.LEFT, padx=(10, 0), fill=tk.X, expand=True)
        
        # Footer
        footer_frame = tk.Frame(main_container, bg=self.dark_bg)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        tk.Label(footer_frame, text="© 2024 Kabil Corp. All rights reserved.", 
                font=('Segoe UI', 10), bg=self.dark_bg, fg=self.white).pack(pady=8)
    
    def add_student_dialog(self):
        """Open dialog to add new student"""
        dialog = tk.Toplevel(self.root)
        dialog.title("➕ Add New Student")
        dialog.geometry("550x600")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        # Center dialog
        self.center_dialog(dialog)
        
        # Create scrollable frame
        canvas = tk.Canvas(dialog, bg=self.light_bg)
        scrollbar = tk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.light_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        tk.Label(scrollable_frame, text="➕ Add New Student", font=('Segoe UI', 16, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(pady=20)
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        form_frame.pack(padx=30, pady=10)
        
        # Name
        tk.Label(form_frame, text="Student Name *", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=0, column=0, sticky='w', pady=10)
        name_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=30, relief=tk.GROOVE, borderwidth=2)
        name_entry.grid(row=0, column=1, pady=10, padx=10)
        
        # Father's Name
        tk.Label(form_frame, text="Father's Name", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=1, column=0, sticky='w', pady=10)
        father_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=30, relief=tk.GROOVE, borderwidth=2)
        father_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Date of Birth with DatePicker
        tk.Label(form_frame, text="Date of Birth", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=2, column=0, sticky='w', pady=10)
        
        dob_var = tk.StringVar(value=date.today().isoformat())
        dob_calendar = DateEntry(form_frame, textvariable=dob_var, width=18, 
                                background='darkblue', foreground='white',
                                borderwidth=2, date_pattern='yyyy-mm-dd')
        dob_calendar.grid(row=2, column=1, pady=10, padx=10, sticky='w')
        
        # Category
        tk.Label(form_frame, text="Category *", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=3, column=0, sticky='w', pady=10)
        category_var = tk.StringVar()
        category_combo = ttk.Combobox(form_frame, textvariable=category_var, 
                                     values=CATEGORIES, width=28, state='readonly',
                                     font=('Segoe UI', 11))
        category_combo.grid(row=3, column=1, pady=10, padx=10)
        
        # Joined Date with DatePicker
        tk.Label(form_frame, text="Joined Date *", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=4, column=0, sticky='w', pady=10)
        
        joined_var = tk.StringVar(value=date.today().isoformat())
        joined_calendar = DateEntry(form_frame, textvariable=joined_var, width=18,
                                   background='darkblue', foreground='white',
                                   borderwidth=2, date_pattern='yyyy-mm-dd')
        joined_calendar.grid(row=4, column=1, pady=10, padx=10, sticky='w')
        
        def save_student():
            """Save new student to database"""
            name = name_entry.get().strip()
            father_name = father_entry.get().strip()
            dob = dob_var.get()
            category = category_var.get()
            joined_date = joined_var.get()
            
            if not name or not category:
                messagebox.showerror("Error", "Name and Category are required!")
                return
            
            # Generate student ID
            student_id = Student.generate_id(name, joined_date)
            
            # Insert into database
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    INSERT INTO students (id, name, father_name, dob, category, joined_date)
                    VALUES (?, ?, ?, ?, ?, ?)
                """, (student_id, name, father_name, dob, category, joined_date))
                
                conn.commit()
                messagebox.showinfo("Success", f"✅ Student added successfully!\n\nStudent ID: {student_id}")
                dialog.destroy()
                self.load_students()
                
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"❌ Failed to add student: {str(e)}")
            finally:
                conn.close()
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        button_frame.pack(pady=30)
        
        save_btn = tk.Button(button_frame, text="💾 Save", font=('Segoe UI', 12, 'bold'),
                           bg=self.success_color, fg=self.white, padx=25, pady=8,
                           command=save_student, cursor='hand2',
                           relief=tk.RAISED, borderwidth=2)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 12),
                             bg='#95a5a6', fg=self.white, padx=25, pady=8,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Add hover effects
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg='#229954'))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.success_color))
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.config(bg='#7f8c8d'))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.config(bg='#95a5a6'))
    
    def edit_student_dialog(self, student_id):
        """Open dialog to edit student"""
        # First ask for password
        if not self.ask_password():
            return
        
        # Fetch current student data
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM students WHERE id = ?", (student_id,))
        student_data = cursor.fetchone()
        conn.close()
        
        if not student_data:
            messagebox.showerror("Error", "Student not found!")
            return
        
        dialog = tk.Toplevel(self.root)
        dialog.title("✏️ Edit Student")
        dialog.geometry("550x650")
        dialog.resizable(True, True)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        # Center dialog
        self.center_dialog(dialog)
        
        # Create scrollable frame
        canvas = tk.Canvas(dialog, bg=self.light_bg)
        scrollbar = tk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.light_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        # Bind mouse wheel
        canvas.bind_all("<MouseWheel>", lambda e: canvas.yview_scroll(int(-1*(e.delta/120)), "units"))
        
        tk.Label(scrollable_frame, text="✏️ Edit Student", font=('Segoe UI', 16, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(pady=20)
        
        # Form frame
        form_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        form_frame.pack(padx=30, pady=10)
        
        # Student ID (readonly)
        tk.Label(form_frame, text="Student ID", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=0, column=0, sticky='w', pady=10)
        tk.Label(form_frame, text=student_data[0], font=('Segoe UI', 11), 
                bg=self.light_bg, fg=self.info_color, anchor='w').grid(row=0, column=1, pady=10, padx=10, sticky='w')
        
        # Name
        tk.Label(form_frame, text="Student Name *", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=1, column=0, sticky='w', pady=10)
        name_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=30, relief=tk.GROOVE, borderwidth=2)
        name_entry.insert(0, student_data[1])
        name_entry.grid(row=1, column=1, pady=10, padx=10)
        
        # Father's Name
        tk.Label(form_frame, text="Father's Name", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=2, column=0, sticky='w', pady=10)
        father_entry = tk.Entry(form_frame, font=('Segoe UI', 11), width=30, relief=tk.GROOVE, borderwidth=2)
        father_entry.insert(0, student_data[2] if student_data[2] else "")
        father_entry.grid(row=2, column=1, pady=10, padx=10)
        
        # Date of Birth with DatePicker
        tk.Label(form_frame, text="Date of Birth", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=3, column=0, sticky='w', pady=10)
        
        dob_var = tk.StringVar(value=student_data[3] if student_data[3] else date.today().isoformat())
        dob_calendar = DateEntry(form_frame, textvariable=dob_var, width=18,
                                background='darkblue', foreground='white',
                                borderwidth=2, date_pattern='yyyy-mm-dd')
        dob_calendar.grid(row=3, column=1, pady=10, padx=10, sticky='w')
        
        # Category
        tk.Label(form_frame, text="Category *", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=4, column=0, sticky='w', pady=10)
        category_var = tk.StringVar(value=student_data[4])
        category_combo = ttk.Combobox(form_frame, textvariable=category_var, 
                                     values=CATEGORIES, width=28, state='readonly',
                                     font=('Segoe UI', 11))
        category_combo.grid(row=4, column=1, pady=10, padx=10)
        
        # Joined Date with DatePicker
        tk.Label(form_frame, text="Joined Date *", font=('Segoe UI', 11, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=5, column=0, sticky='w', pady=10)
        
        joined_var = tk.StringVar(value=student_data[5])
        joined_calendar = DateEntry(form_frame, textvariable=joined_var, width=18,
                                   background='darkblue', foreground='white',
                                   borderwidth=2, date_pattern='yyyy-mm-dd')
        joined_calendar.grid(row=5, column=1, pady=10, padx=10, sticky='w')
        
        def update_student():
            """Update student in database"""
            name = name_entry.get().strip()
            father_name = father_entry.get().strip()
            dob = dob_var.get()
            category = category_var.get()
            joined_date = joined_var.get()
            
            if not name or not category:
                messagebox.showerror("Error", "Name and Category are required!")
                return
            
            # Update database
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                cursor.execute("""
                    UPDATE students 
                    SET name = ?, father_name = ?, dob = ?, category = ?, joined_date = ?
                    WHERE id = ?
                """, (name, father_name, dob, category, joined_date, student_id))
                
                conn.commit()
                messagebox.showinfo("Success", "✅ Student updated successfully!")
                dialog.destroy()
                self.show_students()  # Refresh the student list
                
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"❌ Failed to update student: {str(e)}")
            finally:
                conn.close()
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        button_frame.pack(pady=30)
        
        update_btn = tk.Button(button_frame, text="🔄 Update", font=('Segoe UI', 12, 'bold'),
                              bg=self.success_color, fg=self.white, padx=25, pady=8,
                              command=update_student, cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        update_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 12),
                             bg='#95a5a6', fg=self.white, padx=25, pady=8,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Add hover effects
        update_btn.bind("<Enter>", lambda e: update_btn.config(bg='#229954'))
        update_btn.bind("<Leave>", lambda e: update_btn.config(bg=self.success_color))
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.config(bg='#7f8c8d'))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.config(bg='#95a5a6'))
    
    def center_dialog(self, dialog):
        """Center a dialog window"""
        dialog.update_idletasks()
        width = dialog.winfo_width()
        height = dialog.winfo_height()
        x = (dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (dialog.winfo_screenheight() // 2) - (height // 2)
        dialog.geometry(f'{width}x{height}+{x}+{y}')
    
    def delete_student_dialog(self, student_id):
        """Ask for confirmation and delete student"""
        # First ask for password
        if not self.ask_password():
            return
        
        if messagebox.askyesno("Confirm Delete", 
                               "⚠️ Are you sure you want to delete this student?\n\nThis action cannot be undone!"):
            conn = self.db.get_connection()
            cursor = conn.cursor()
            
            try:
                # Delete related records first
                cursor.execute("DELETE FROM attendance WHERE student_id = ?", (student_id,))
                cursor.execute("DELETE FROM fees WHERE student_id = ?", (student_id,))
                cursor.execute("DELETE FROM students WHERE id = ?", (student_id,))
                
                conn.commit()
                messagebox.showinfo("Success", "✅ Student deleted successfully!")
                self.show_students()  # Refresh the student list
                
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"❌ Failed to delete student: {str(e)}")
            finally:
                conn.close()
    
    def show_attendance(self):
        """Display attendance marking page"""
        self.clear_frame()
        
        # Main container
        main_container = tk.Frame(self.main_frame, bg=self.light_bg)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.light_bg)
        header_frame.pack(fill=tk.X, pady=15, padx=20)
        
        tk.Label(header_frame, text="✓ Attendance Management", 
                font=('Segoe UI', 22, 'bold'), bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        # Button frame
        btn_frame = tk.Frame(header_frame, bg=self.light_bg)
        btn_frame.pack(side=tk.RIGHT)
        
        # Export button
        export_btn = tk.Button(btn_frame, text="📊 Export", font=('Segoe UI', 11),
                             bg='#9b59b6', fg=self.white, padx=15, pady=6,
                             command=lambda: self.export_attendance(), cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # Back button
        back_btn = tk.Button(btn_frame, text="← Dashboard", font=('Segoe UI', 11),
                           bg='#95a5a6', fg=self.white, padx=15, pady=6,
                           command=self.show_dashboard, cursor='hand2',
                           relief=tk.RAISED, borderwidth=2)
        back_btn.pack(side=tk.LEFT, padx=5)
        
        # Main attendance frame
        att_frame = tk.Frame(main_container, bg=self.light_bg)
        att_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Left frame for marking attendance
        left_frame = tk.Frame(att_frame, bg=self.light_bg)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))
        
        # Attendance marking section
        mark_frame = tk.LabelFrame(left_frame, text=" Mark Attendance ", 
                                  font=('Segoe UI', 14, 'bold'), bg=self.light_bg, 
                                  fg=self.secondary_color, relief=tk.GROOVE, borderwidth=2)
        mark_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        
        # Date selection with DatePicker
        date_frame = tk.Frame(mark_frame, bg=self.light_bg)
        date_frame.pack(fill=tk.X, pady=10, padx=15)
        
        tk.Label(date_frame, text="📅 Date:", font=('Segoe UI', 12, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        self.att_date_var = tk.StringVar(value=date.today().isoformat())
        date_calendar = DateEntry(date_frame, textvariable=self.att_date_var, width=15,
                                 background='darkblue', foreground='white',
                                 borderwidth=2, date_pattern='yyyy-mm-dd')
        date_calendar.pack(side=tk.LEFT, padx=10)
        
        # Lock/unlock button for date
        self.date_locked = True
        self.lock_date_btn = tk.Button(date_frame, text="🔒", font=('Arial', 12),
                                     bg=self.warning_color, fg=self.white,
                                     command=self.toggle_date_lock, cursor='hand2',
                                     relief=tk.RAISED, borderwidth=2, width=3)
        self.lock_date_btn.pack(side=tk.LEFT)
        
        # Category selection
        cat_frame = tk.Frame(mark_frame, bg=self.light_bg)
        cat_frame.pack(fill=tk.X, pady=10, padx=15)
        
        tk.Label(cat_frame, text="📁 Category:", font=('Segoe UI', 12, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        self.category_var = tk.StringVar()
        category_combo = ttk.Combobox(cat_frame, textvariable=self.category_var, 
                                     values=CATEGORIES, width=20, state='readonly',
                                     font=('Segoe UI', 11))
        category_combo.pack(side=tk.LEFT, padx=10)
        category_combo.bind('<<ComboboxSelected>>', self.load_students_for_attendance)
        
        # Student selection
        student_frame = tk.Frame(mark_frame, bg=self.light_bg)
        student_frame.pack(fill=tk.X, pady=10, padx=15)
        
        tk.Label(student_frame, text="👤 Student:", font=('Segoe UI', 12, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        self.student_var = tk.StringVar()
        self.student_combo = ttk.Combobox(student_frame, textvariable=self.student_var, 
                                         width=25, state='disabled', font=('Segoe UI', 11))
        self.student_combo.pack(side=tk.LEFT, padx=10)
        
        # Search frame
        search_frame = tk.Frame(mark_frame, bg=self.light_bg)
        search_frame.pack(fill=tk.X, pady=10, padx=15)
        
        tk.Label(search_frame, text="🔍 Search (Name or ID):", font=('Segoe UI', 12, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        self.search_var = tk.StringVar()
        search_entry = tk.Entry(search_frame, textvariable=self.search_var, 
                               font=('Segoe UI', 11), width=20, relief=tk.GROOVE, borderwidth=2)
        search_entry.pack(side=tk.LEFT, padx=10)
        
        search_btn = tk.Button(search_frame, text="Search", font=('Segoe UI', 10, 'bold'),
                              bg=self.primary_color, fg=self.white, padx=12, pady=3,
                              command=self.search_student_attendance, cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        search_btn.pack(side=tk.LEFT)
        
        # Attendance buttons
        button_frame = tk.Frame(mark_frame, bg=self.light_bg)
        button_frame.pack(pady=15)
        
        present_btn = tk.Button(button_frame, text="✅ Mark Present", font=('Segoe UI', 13, 'bold'),
                               bg=self.success_color, fg=self.white, padx=30, pady=10,
                               command=lambda: self.mark_attendance('Present'), cursor='hand2',
                               relief=tk.RAISED, borderwidth=2)
        present_btn.pack(side=tk.LEFT, padx=10)
        
        absent_btn = tk.Button(button_frame, text="❌ Mark Absent", font=('Segoe UI', 13, 'bold'),
                              bg=self.danger_color, fg=self.white, padx=30, pady=10,
                              command=lambda: self.mark_attendance('Absent'), cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        absent_btn.pack(side=tk.LEFT, padx=10)
        
        # Right frame for attendance list
        right_frame = tk.Frame(att_frame, bg=self.light_bg)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 0))
        
        # Attendance list section
        list_frame = tk.LabelFrame(right_frame, text=f" Attendance List for {date.today().strftime('%d %b %Y')} ", 
                                  font=('Segoe UI', 14, 'bold'), bg=self.light_bg, 
                                  fg=self.secondary_color, relief=tk.GROOVE, borderwidth=2)
        list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Date filter for attendance list with DatePicker
        list_filter_frame = tk.Frame(list_frame, bg=self.light_bg)
        list_filter_frame.pack(fill=tk.X, pady=10, padx=10)
        
        tk.Label(list_filter_frame, text="Show for Date:", font=('Segoe UI', 11), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        self.list_date_var = tk.StringVar(value=date.today().isoformat())
        list_date_calendar = DateEntry(list_filter_frame, textvariable=self.list_date_var, width=15,
                                      background='darkblue', foreground='white',
                                      borderwidth=2, date_pattern='yyyy-mm-dd')
        list_date_calendar.pack(side=tk.LEFT, padx=10)
        list_date_calendar.bind("<<DateEntrySelected>>", lambda e: self.load_attendance_list())
        
        refresh_btn = tk.Button(list_filter_frame, text="🔄 Refresh", font=('Segoe UI', 10, 'bold'),
                               bg=self.primary_color, fg=self.white, padx=12, pady=3,
                               command=self.load_attendance_list, cursor='hand2',
                               relief=tk.RAISED, borderwidth=2)
        refresh_btn.pack(side=tk.LEFT)
        
        # Create treeview for attendance list
        tree_frame = tk.Frame(list_frame, bg=self.light_bg)
        tree_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        # Treeview with scrollbar
        tree_scroll = tk.Scrollbar(tree_frame)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.att_tree = ttk.Treeview(tree_frame, yscrollcommand=tree_scroll.set,
                                    selectmode='browse', height=12)
        self.att_tree.pack(fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.att_tree.yview)
        
        # Define columns
        self.att_tree['columns'] = ('Student ID', 'Name', 'Status', 'Date')
        self.att_tree.column('#0', width=0, stretch=tk.NO)
        self.att_tree.column('Student ID', width=100, minwidth=80, anchor=tk.W)
        self.att_tree.column('Name', width=150, minwidth=120, anchor=tk.W)
        self.att_tree.column('Status', width=80, minwidth=60, anchor=tk.CENTER)
        self.att_tree.column('Date', width=100, minwidth=80, anchor=tk.W)
        
        # Create headings
        for col in self.att_tree['columns']:
            self.att_tree.heading(col, text=col, anchor=tk.W)
        
        # Load attendance list
        self.load_attendance_list()
        
        # Footer
        footer_frame = tk.Frame(main_container, bg=self.dark_bg)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        tk.Label(footer_frame, text="© 2024 Kabil Corp. All rights reserved.", 
                font=('Segoe UI', 10), bg=self.dark_bg, fg=self.white).pack(pady=8)
    
    def toggle_date_lock(self):
        """Toggle date field lock/unlock"""
        if self.date_locked:
            # Ask for password before unlocking
            if not self.ask_password():
                return
            self.date_locked = False
            self.lock_date_btn.config(text="🔓", bg=self.success_color)
        else:
            self.date_locked = True
            self.lock_date_btn.config(text="🔒", bg=self.warning_color)
    
    def load_students_for_attendance(self, event=None):
        """Load students for selected category"""
        category = self.category_var.get()
        if not category:
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name FROM students WHERE category = ? ORDER BY name", (category,))
        
        students = cursor.fetchall()
        conn.close()
        
        # Update combobox
        student_names = [f"{name} ({sid})" for sid, name in students]
        self.student_combo['values'] = student_names
        self.student_combo['state'] = 'readonly' if student_names else 'disabled'
    
    def search_student_attendance(self):
        """Search student for attendance"""
        search_term = self.search_var.get().strip()
        if not search_term:
            return
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT id, name, category FROM students 
            WHERE name LIKE ? OR id LIKE ?
            ORDER BY name
        """, (f'%{search_term}%', f'%{search_term}%'))
        
        results = cursor.fetchall()
        conn.close()
        
        if results:
            # Create a dialog to select from results
            self.show_search_results(results)
        else:
            messagebox.showinfo("Not Found", "No student found with the given search term.")
    
    def show_search_results(self, results):
        """Show search results in a dialog"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🔍 Search Results")
        dialog.geometry("500x400")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        self.center_dialog(dialog)
        
        tk.Label(dialog, text="🔍 Select Student:", font=('Segoe UI', 14, 'bold'),
                bg=self.light_bg, fg=self.secondary_color).pack(pady=10)
        
        # Create listbox with scrollbar
        list_frame = tk.Frame(dialog, bg=self.light_bg)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        scrollbar = tk.Scrollbar(list_frame)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        listbox = tk.Listbox(list_frame, font=('Segoe UI', 11), yscrollcommand=scrollbar.set,
                            selectmode=tk.SINGLE, bg=self.white, relief=tk.GROOVE,
                            borderwidth=2, height=12)
        listbox.pack(fill=tk.BOTH, expand=True)
        scrollbar.config(command=listbox.yview)
        
        for sid, name, category in results:
            listbox.insert(tk.END, f"👤 {name} ({sid}) - 📁 {category}")
        
        def select_student():
            selection = listbox.curselection()
            if selection:
                selected_text = listbox.get(selection[0])
                # Extract student ID from text
                sid = selected_text.split('(')[1].split(')')[0]
                
                # Fetch student details
                conn = self.db.get_connection()
                cursor = conn.cursor()
                cursor.execute("SELECT name, category FROM students WHERE id = ?", (sid,))
                student = cursor.fetchone()
                conn.close()
                
                if student:
                    self.category_var.set(student[1])
                    self.load_students_for_attendance()
                    
                    # Find and select in combobox
                    student_names = self.student_combo['values']
                    for i, name in enumerate(student_names):
                        if sid in name:
                            self.student_combo.current(i)
                            break
                
                dialog.destroy()
        
        # Button frame
        button_frame = tk.Frame(dialog, bg=self.light_bg)
        button_frame.pack(pady=10)
        
        select_btn = tk.Button(button_frame, text="✅ Select", font=('Segoe UI', 11, 'bold'),
                              bg=self.success_color, fg=self.white, padx=20, pady=6,
                              command=select_student, cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        select_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 11),
                             bg='#95a5a6', fg=self.white, padx=20, pady=6,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=5)
    
    def mark_attendance(self, status):
        """Mark attendance for selected student"""
        if self.date_locked and self.att_date_var.get() != date.today().isoformat():
            messagebox.showerror("Error", "⚠️ Cannot change date while locked. Unlock with password first.")
            return
        
        student_text = self.student_var.get()
        if not student_text:
            messagebox.showerror("Error", "❌ Please select a student!")
            return
        
        # Extract student ID from text (format: "Name (ID)")
        try:
            student_id = student_text.split('(')[1].split(')')[0]
        except:
            messagebox.showerror("Error", "❌ Invalid student selection!")
            return
        
        att_date = self.att_date_var.get()
        
        # Check if attendance already marked for this date
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM attendance WHERE student_id = ? AND date = ?", 
                      (student_id, att_date))
        
        if cursor.fetchone():
            messagebox.showwarning("Already Marked", 
                                  "⚠️ Attendance already marked for this student on selected date!")
            conn.close()
            return
        
        # Insert attendance record
        try:
            cursor.execute("INSERT INTO attendance (student_id, date, status) VALUES (?, ?, ?)",
                          (student_id, att_date, status))
            
            # Update days present if status is Present
            if status == 'Present':
                cursor.execute("UPDATE students SET days_present = days_present + 1 WHERE id = ?",
                             (student_id,))
            
            conn.commit()
            messagebox.showinfo("Success", f"✅ Attendance marked as {status}")
            
            # Clear selection
            self.student_var.set('')
            
            # Refresh attendance list if viewing the same date
            if att_date == self.list_date_var.get():
                self.load_attendance_list()
            
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"❌ Failed to mark attendance: {str(e)}")
        finally:
            conn.close()
    
    def load_attendance_list(self):
        """Load attendance records for selected date"""
        # Clear existing items
        for item in self.att_tree.get_children():
            self.att_tree.delete(item)
        
        selected_date = self.list_date_var.get()
        
        # Update list title
        try:
            date_obj = datetime.strptime(selected_date, '%Y-%m-%d')
            formatted_date = date_obj.strftime('%d %b %Y')
            for widget in self.att_tree.master.master.winfo_children():
                if isinstance(widget, tk.LabelFrame):
                    widget.config(text=f" Attendance List for {formatted_date} ")
                    break
        except:
            pass
        
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT a.student_id, s.name, a.status, a.date 
            FROM attendance a
            JOIN students s ON a.student_id = s.id
            WHERE a.date = ?
            ORDER BY a.date DESC
        """, (selected_date,))
        
        for i, row in enumerate(cursor.fetchall()):
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.att_tree.insert('', tk.END, values=row, tags=(tag,))
        
        conn.close()
    
    def show_fees(self):
        """Display fees list"""
        self.clear_frame()
        
        # Main container
        main_container = tk.Frame(self.main_frame, bg=self.light_bg)
        main_container.pack(fill=tk.BOTH, expand=True)
        
        # Header
        header_frame = tk.Frame(main_container, bg=self.light_bg)
        header_frame.pack(fill=tk.X, pady=15, padx=20)
        
        tk.Label(header_frame, text="💰 Fees Management", 
                font=('Segoe UI', 22, 'bold'), bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        # Button frame
        btn_frame = tk.Frame(header_frame, bg=self.light_bg)
        btn_frame.pack(side=tk.RIGHT)
        
        # Export button
        export_btn = tk.Button(btn_frame, text="📊 Export", font=('Segoe UI', 11),
                             bg='#9b59b6', fg=self.white, padx=15, pady=6,
                             command=lambda: self.export_fees_list(), cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        export_btn.pack(side=tk.LEFT, padx=5)
        
        # Mark fee payment button
        mark_fee_btn = tk.Button(btn_frame, text="💵 Mark Payment", font=('Segoe UI', 11, 'bold'),
                                bg=self.success_color, fg=self.white, padx=15, pady=6,
                                command=self.mark_fee_payment_dialog, cursor='hand2',
                                relief=tk.RAISED, borderwidth=2)
        mark_fee_btn.pack(side=tk.LEFT, padx=5)
        
        # Back button
        back_btn = tk.Button(btn_frame, text="← Dashboard", font=('Segoe UI', 11),
                           bg='#95a5a6', fg=self.white, padx=15, pady=6,
                           command=self.show_dashboard, cursor='hand2',
                           relief=tk.RAISED, borderwidth=2)
        back_btn.pack(side=tk.LEFT, padx=5)
        
        # Month selection frame
        month_frame = tk.Frame(main_container, bg=self.light_bg)
        month_frame.pack(fill=tk.X, pady=15, padx=20)
        
        tk.Label(month_frame, text="📅 Select Month:", font=('Segoe UI', 12, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT)
        
        # Current month and year
        current_date = date.today()
        months = [calendar.month_name[i] for i in range(1, 13)]
        
        self.month_var = tk.StringVar(value=months[current_date.month - 1])
        self.year_var = tk.IntVar(value=current_date.year)
        
        month_combo = ttk.Combobox(month_frame, textvariable=self.month_var, 
                                  values=months, width=15, state='readonly',
                                  font=('Segoe UI', 11))
        month_combo.pack(side=tk.LEFT, padx=10)
        
        tk.Label(month_frame, text="Year:", font=('Segoe UI', 12, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(side=tk.LEFT, padx=20)
        
        # Generate year options (current year and previous 2 years)
        years = [current_date.year - 2, current_date.year - 1, current_date.year]
        year_combo = ttk.Combobox(month_frame, textvariable=self.year_var, 
                                 values=years, width=8, state='readonly',
                                 font=('Segoe UI', 11))
        year_combo.pack(side=tk.LEFT, padx=5)
        
        # Refresh button
        refresh_btn = tk.Button(month_frame, text="🔄 Refresh", font=('Segoe UI', 11, 'bold'),
                               bg=self.primary_color, fg=self.white, padx=15, pady=4,
                               command=self.load_fees_list, cursor='hand2',
                               relief=tk.RAISED, borderwidth=2)
        refresh_btn.pack(side=tk.LEFT, padx=20)
        
        # Create treeview for fees
        tree_container = tk.Frame(main_container)
        tree_container.pack(fill=tk.BOTH, expand=True, padx=20, pady=10)
        
        # Treeview with scrollbar
        tree_scroll = tk.Scrollbar(tree_container)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        
        self.fees_tree = ttk.Treeview(tree_container, yscrollcommand=tree_scroll.set,
                                     selectmode='browse', height=20)
        self.fees_tree.pack(fill=tk.BOTH, expand=True)
        tree_scroll.config(command=self.fees_tree.yview)
        
        # Define columns
        self.fees_tree['columns'] = ('ID', 'Name', 'Category', 'Fee Amount', 'Status', 'Paid Date')
        self.fees_tree.column('#0', width=0, stretch=tk.NO)
        self.fees_tree.column('ID', width=100, minwidth=80, anchor=tk.W)
        self.fees_tree.column('Name', width=150, minwidth=120, anchor=tk.W)
        self.fees_tree.column('Category', width=100, minwidth=80, anchor=tk.W)
        self.fees_tree.column('Fee Amount', width=80, minwidth=60, anchor=tk.CENTER)
        self.fees_tree.column('Status', width=80, minwidth=60, anchor=tk.CENTER)
        self.fees_tree.column('Paid Date', width=100, minwidth=80, anchor=tk.W)
        
        # Create headings
        for col in self.fees_tree['columns']:
            self.fees_tree.heading(col, text=col, anchor=tk.W)
        
        # Load fees list
        self.load_fees_list()
        
        # Footer
        footer_frame = tk.Frame(main_container, bg=self.dark_bg)
        footer_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))
        
        tk.Label(footer_frame, text="© 2024 Kabil Corp. All rights reserved.", 
                font=('Segoe UI', 10), bg=self.dark_bg, fg=self.white).pack(pady=8)
    
    def load_fees_list(self):
        """Load fees list for selected month"""
        # Clear existing items
        for item in self.fees_tree.get_children():
            self.fees_tree.delete(item)
        
        month_name = self.month_var.get()
        month_num = list(calendar.month_name).index(month_name)
        year = self.year_var.get()
        
        # Get all students
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, category, joined_date FROM students ORDER BY category, name")
        students = cursor.fetchall()
        
        for i, (student_id, name, category, joined_date) in enumerate(students):
            # Check if fee month is before joining date
            try:
                joined_year, joined_month, _ = map(int, joined_date.split('-'))
                if year < joined_year or (year == joined_year and month_num < joined_month):
                    # Skip this month/year as student wasn't joined yet
                    continue
            except:
                pass
            
            fee_amount = FEE_STRUCTURE.get(category, 0)
            
            # Check if fee is paid for this month
            cursor.execute("""
                SELECT paid_date FROM fees 
                WHERE student_id = ? AND month = ? AND year = ?
            """, (student_id, month_name, year))
            
            fee_record = cursor.fetchone()
            
            if fee_record:
                status = "✅ Paid"
                paid_date = fee_record[0]
            else:
                status = "⏳ Pending"
                paid_date = ""
            
            # Insert into treeview with alternating colors
            tag = 'evenrow' if i % 2 == 0 else 'oddrow'
            self.fees_tree.insert('', tk.END, values=(
                student_id, name, category, f"₹{fee_amount}", status, paid_date
            ), tags=(tag,))
        
        conn.close()
    
    def mark_fee_payment_dialog(self):
        """Open dialog to mark fee payment"""
        dialog = tk.Toplevel(self.root)
        dialog.title("💵 Mark Fee Payment")
        dialog.geometry("550x550")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        # Center dialog
        self.center_dialog(dialog)
        
        # Create scrollable frame
        canvas = tk.Canvas(dialog, bg=self.light_bg)
        scrollbar = tk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.light_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Label(scrollable_frame, text="💵 Mark Fee Payment", font=('Segoe UI', 16, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(pady=20)
        
        # Main frame
        main_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        main_frame.pack(padx=30, pady=10)
        
        # Student selection
        tk.Label(main_frame, text="👤 Select Student:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=0, column=0, sticky='w', pady=15)
        
        self.fee_student_var = tk.StringVar()
        self.fee_student_combo = ttk.Combobox(main_frame, textvariable=self.fee_student_var, 
                                             width=35, font=('Segoe UI', 11))
        self.fee_student_combo.grid(row=0, column=1, pady=15, padx=10)
        
        # Load all students
        self.load_all_students_for_fees()
        
        # Month selection
        tk.Label(main_frame, text="📅 Month:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=1, column=0, sticky='w', pady=15)
        
        current_date = date.today()
        months = [calendar.month_name[i] for i in range(1, 13)]
        self.fee_month_var = tk.StringVar(value=months[current_date.month - 1])
        fee_month_combo = ttk.Combobox(main_frame, textvariable=self.fee_month_var, 
                                      values=months, width=15, state='readonly', font=('Segoe UI', 11))
        fee_month_combo.grid(row=1, column=1, pady=15, padx=10, sticky='w')
        
        # Year selection
        tk.Label(main_frame, text="Year:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=2, column=0, sticky='w', pady=15)
        
        self.fee_year_var = tk.IntVar(value=current_date.year)
        fee_year_combo = ttk.Combobox(main_frame, textvariable=self.fee_year_var, 
                                     values=[current_date.year-1, current_date.year, current_date.year+1], 
                                     width=10, state='readonly', font=('Segoe UI', 11))
        fee_year_combo.grid(row=2, column=1, pady=15, padx=10, sticky='w')
        
        # Payment date with DatePicker
        tk.Label(main_frame, text="💳 Payment Date:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=3, column=0, sticky='w', pady=15)
        
        self.payment_date_var = tk.StringVar(value=date.today().isoformat())
        payment_date_calendar = DateEntry(main_frame, textvariable=self.payment_date_var, width=18,
                                         background='darkblue', foreground='white',
                                         borderwidth=2, date_pattern='yyyy-mm-dd')
        payment_date_calendar.grid(row=3, column=1, pady=15, padx=10, sticky='w')
        
        # Amount (readonly, will be auto-filled based on student category)
        tk.Label(main_frame, text="💰 Amount:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=4, column=0, sticky='w', pady=15)
        
        self.amount_var = tk.StringVar()
        amount_entry = tk.Entry(main_frame, textvariable=self.amount_var, 
                               font=('Segoe UI', 11), width=15, relief=tk.GROOVE, borderwidth=2,
                               state='readonly')
        amount_entry.grid(row=4, column=1, pady=15, padx=10, sticky='w')
        
        # Bind student selection change
        self.fee_student_combo.bind('<<ComboboxSelected>>', self.update_fee_amount)
        
        def save_payment():
            """Save fee payment to database"""
            student_text = self.fee_student_var.get()
            if not student_text:
                messagebox.showerror("Error", "❌ Please select a student!")
                return
            
            # Extract student ID
            try:
                student_id = student_text.split('(')[1].split(')')[0]
            except:
                messagebox.showerror("Error", "❌ Invalid student selection!")
                return
            
            # Get student's joining date
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT joined_date FROM students WHERE id = ?", (student_id,))
            result = cursor.fetchone()
            
            if not result:
                messagebox.showerror("Error", "❌ Student not found!")
                conn.close()
                return
            
            joined_date = result[0]
            joined_year, joined_month, _ = map(int, joined_date.split('-'))
            
            month_name = self.fee_month_var.get()
            month_num = list(calendar.month_name).index(month_name)
            year = self.fee_year_var.get()
            
            # Check if fee month is before joining date
            if year < joined_year or (year == joined_year and month_num < joined_month):
                messagebox.showerror("Error", f"❌ Cannot mark fee for {month_name} {year}.\n"
                                           f"Student joined on {joined_date}.")
                conn.close()
                return
            
            payment_date = self.payment_date_var.get()
            amount = self.amount_var.get().replace('₹', '')
            
            if not amount:
                messagebox.showerror("Error", "❌ Could not determine fee amount!")
                conn.close()
                return
            
            # Check if already paid
            cursor.execute("""
                SELECT id FROM fees 
                WHERE student_id = ? AND month = ? AND year = ?
            """, (student_id, month_name, year))
            
            if cursor.fetchone():
                messagebox.showwarning("Already Paid", 
                                      "⚠️ Fee already paid for this student for selected month!")
                conn.close()
                return
            
            # Insert fee record
            try:
                cursor.execute("""
                    INSERT INTO fees (student_id, month, year, paid_date, amount)
                    VALUES (?, ?, ?, ?, ?)
                """, (student_id, month_name, year, payment_date, float(amount)))
                
                # Update recent_fees_date in students table
                cursor.execute("""
                    UPDATE students 
                    SET recent_fees_date = ?
                    WHERE id = ?
                """, (payment_date, student_id))
                
                conn.commit()
                messagebox.showinfo("Success", "✅ Fee payment recorded successfully!")
                dialog.destroy()
                self.load_fees_list()  # Refresh the fees list
                
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"❌ Failed to record payment: {str(e)}")
            finally:
                conn.close()
        
        # Buttons frame
        button_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        button_frame.pack(pady=30)
        
        save_btn = tk.Button(button_frame, text="💾 Save Payment", font=('Segoe UI', 12, 'bold'),
                           bg=self.success_color, fg=self.white, padx=25, pady=8,
                           command=save_payment, cursor='hand2',
                           relief=tk.RAISED, borderwidth=2)
        save_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 12),
                             bg='#95a5a6', fg=self.white, padx=25, pady=8,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Add hover effects
        save_btn.bind("<Enter>", lambda e: save_btn.config(bg='#229954'))
        save_btn.bind("<Leave>", lambda e: save_btn.config(bg=self.success_color))
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.config(bg='#7f8c8d'))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.config(bg='#95a5a6'))
    
    def load_all_students_for_fees(self):
        """Load all students for fee payment combobox"""
        conn = self.db.get_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id, name, category FROM students ORDER BY name")
        
        students = cursor.fetchall()
        conn.close()
        
        # Update combobox
        student_names = [f"{name} ({sid}) - {category}" for sid, name, category in students]
        self.fee_student_combo['values'] = student_names
        self.fee_student_combo['state'] = 'readonly' if student_names else 'disabled'
    
    def update_fee_amount(self, event=None):
        """Update fee amount based on selected student's category"""
        student_text = self.fee_student_var.get()
        if not student_text:
            return
        
        try:
            # Extract student ID
            student_id = student_text.split('(')[1].split(')')[0]
            
            # Get student category
            conn = self.db.get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT category FROM students WHERE id = ?", (student_id,))
            result = cursor.fetchone()
            conn.close()
            
            if result:
                category = result[0]
                amount = FEE_STRUCTURE.get(category, 0)
                self.amount_var.set(f"₹{amount}")
        except:
            self.amount_var.set("")
    
    def change_password(self):
        """Change admin password - FIXED VERSION"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🔒 Change Password")
        dialog.geometry("500x450")  # Increased height
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        # Center dialog
        self.center_dialog(dialog)
        
        # Main container with scrollbar
        canvas = tk.Canvas(dialog, bg=self.light_bg)
        scrollbar = tk.Scrollbar(dialog, orient="vertical", command=canvas.yview)
        scrollable_frame = tk.Frame(canvas, bg=self.light_bg)
        
        scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )
        
        canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        canvas.configure(yscrollcommand=scrollbar.set)
        
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        
        tk.Label(scrollable_frame, text="🔒 Change Admin Password", font=('Segoe UI', 18, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(pady=30)
        
        # Main frame
        main_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        main_frame.pack(padx=40, pady=10)
        
        # Current password
        tk.Label(main_frame, text="Current Password:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=0, column=0, sticky='w', pady=15)
        
        current_var = tk.StringVar()
        current_entry = tk.Entry(main_frame, textvariable=current_var, show='*', 
                                font=('Segoe UI', 11), width=25, relief=tk.GROOVE, borderwidth=2)
        current_entry.grid(row=0, column=1, pady=15, padx=10)
        
        # New password
        tk.Label(main_frame, text="New Password:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=1, column=0, sticky='w', pady=15)
        
        new_var = tk.StringVar()
        new_entry = tk.Entry(main_frame, textvariable=new_var, show='*', 
                            font=('Segoe UI', 11), width=25, relief=tk.GROOVE, borderwidth=2)
        new_entry.grid(row=1, column=1, pady=15, padx=10)
        
        # Confirm new password
        tk.Label(main_frame, text="Confirm Password:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color, anchor='w').grid(row=2, column=0, sticky='w', pady=15)
        
        confirm_var = tk.StringVar()
        confirm_entry = tk.Entry(main_frame, textvariable=confirm_var, show='*', 
                                font=('Segoe UI', 11), width=25, relief=tk.GROOVE, borderwidth=2)
        confirm_entry.grid(row=2, column=1, pady=15, padx=10)
        
        # Show password checkbox
        show_var = tk.BooleanVar(value=False)
        
        def toggle_password():
            if show_var.get():
                current_entry.config(show='')
                new_entry.config(show='')
                confirm_entry.config(show='')
            else:
                current_entry.config(show='*')
                new_entry.config(show='*')
                confirm_entry.config(show='*')
        
        show_check = tk.Checkbutton(main_frame, text="👁️ Show Passwords", variable=show_var,
                                   command=toggle_password, bg=self.light_bg,
                                   font=('Segoe UI', 10), cursor='hand2')
        show_check.grid(row=3, column=0, columnspan=2, pady=15)
        
        def update_password():
            """Update the password"""
            current = current_var.get()
            new = new_var.get()
            confirm = confirm_var.get()
            
            if not current or not new or not confirm:
                messagebox.showerror("Error", "❌ All fields are required!")
                return
            
            if current != self.admin_password:
                messagebox.showerror("Error", "❌ Current password is incorrect!")
                return
            
            if new != confirm:
                messagebox.showerror("Error", "❌ New passwords do not match!")
                return
            
            if len(new) < 6:
                messagebox.showerror("Error", "❌ Password must be at least 6 characters!")
                return
            
            # Update password
            self.update_password(new)
            messagebox.showinfo("Success", "✅ Password changed successfully!")
            dialog.destroy()
        
        # Buttons frame - MAKE SURE THIS IS VISIBLE
        button_frame = tk.Frame(scrollable_frame, bg=self.light_bg)
        button_frame.pack(pady=30, padx=20)
        
        update_btn = tk.Button(button_frame, text="🔄 Update Password", font=('Segoe UI', 12, 'bold'),
                              bg=self.success_color, fg=self.white, padx=25, pady=8,
                              command=update_password, cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        update_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 12),
                             bg='#95a5a6', fg=self.white, padx=25, pady=8,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Add hover effects
        update_btn.bind("<Enter>", lambda e: update_btn.config(bg='#229954'))
        update_btn.bind("<Leave>", lambda e: update_btn.config(bg=self.success_color))
        cancel_btn.bind("<Enter>", lambda e: cancel_btn.config(bg='#7f8c8d'))
        cancel_btn.bind("<Leave>", lambda e: cancel_btn.config(bg='#95a5a6'))
        
        # Force update to ensure everything is visible
        dialog.update()
    
    def ask_password(self):
        """Ask for admin password"""
        dialog = tk.Toplevel(self.root)
        dialog.title("🔒 Admin Authentication")
        dialog.geometry("350x200")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        # Center dialog
        self.center_dialog(dialog)
        
        tk.Label(dialog, text="🔒 Enter Admin Password", font=('Segoe UI', 14, 'bold'),
                bg=self.light_bg, fg=self.secondary_color).pack(pady=30)
        
        password_var = tk.StringVar()
        password_entry = tk.Entry(dialog, textvariable=password_var, show='*', 
                                 font=('Segoe UI', 12), width=20, relief=tk.GROOVE, borderwidth=2)
        password_entry.pack(pady=10)
        
        result = {'authenticated': False}
        
        def check_password():
            if password_var.get() == self.admin_password:
                result['authenticated'] = True
                dialog.destroy()
            else:
                messagebox.showerror("Error", "❌ Incorrect password!")
                password_var.set('')
        
        password_entry.bind('<Return>', lambda e: check_password())
        
        # Button frame
        button_frame = tk.Frame(dialog, bg=self.light_bg)
        button_frame.pack(pady=20)
        
        ok_btn = tk.Button(button_frame, text="✅ OK", font=('Segoe UI', 11, 'bold'),
                          bg=self.success_color, fg=self.white, padx=20, pady=6,
                          command=check_password, cursor='hand2',
                          relief=tk.RAISED, borderwidth=2)
        ok_btn.pack(side=tk.LEFT, padx=5)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 11),
                             bg='#95a5a6', fg=self.white, padx=20, pady=6,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=5)
        
        self.root.wait_window(dialog)
        return result['authenticated']
    
    # ================= EXPORT FUNCTIONS =================
    
    def export_all_data_dialog(self):
        """Dialog to export all data"""
        dialog = tk.Toplevel(self.root)
        dialog.title("📊 Export All Data")
        dialog.geometry("400x350")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        # Center dialog
        self.center_dialog(dialog)
        
        tk.Label(dialog, text="📊 Export All Data", font=('Segoe UI', 16, 'bold'), 
                bg=self.light_bg, fg=self.secondary_color).pack(pady=20)
        
        # Options frame
        options_frame = tk.Frame(dialog, bg=self.light_bg)
        options_frame.pack(pady=20, padx=20)
        
        # Export format
        tk.Label(options_frame, text="Export Format:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color).pack(anchor='w', pady=10)
        
        format_var = tk.StringVar(value="Excel")
        format_frame = tk.Frame(options_frame, bg=self.light_bg)
        format_frame.pack()
        
        excel_radio = tk.Radiobutton(format_frame, text="Excel (.xlsx)", variable=format_var, 
                                    value="Excel", bg=self.light_bg, font=('Segoe UI', 11))
        excel_radio.pack(side=tk.LEFT, padx=10)
        
        pdf_radio = tk.Radiobutton(format_frame, text="PDF (.pdf)", variable=format_var, 
                                  value="PDF", bg=self.light_bg, font=('Segoe UI', 11))
        pdf_radio.pack(side=tk.LEFT, padx=10)
        
        # Data selection
        tk.Label(options_frame, text="Include:", font=('Segoe UI', 12, 'bold'),
                bg=self.light_bg, fg=self.secondary_color).pack(anchor='w', pady=10)
        
        include_var = tk.StringVar(value="All")
        include_frame = tk.Frame(options_frame, bg=self.light_bg)
        include_frame.pack()
        
        all_radio = tk.Radiobutton(include_frame, text="All Data", variable=include_var, 
                                  value="All", bg=self.light_bg, font=('Segoe UI', 11))
        all_radio.pack(side=tk.LEFT, padx=10)
        
        students_radio = tk.Radiobutton(include_frame, text="Students Only", variable=include_var, 
                                       value="Students", bg=self.light_bg, font=('Segoe UI', 11))
        students_radio.pack(side=tk.LEFT, padx=10)
        
        def export_data():
            if format_var.get() == "Excel":
                self.export_all_to_excel(include_var.get())
            else:
                self.export_all_to_pdf(include_var.get())
            dialog.destroy()
        
        # Buttons frame - MAKE SURE IT'S VISIBLE
        button_frame = tk.Frame(dialog, bg=self.light_bg)
        button_frame.pack(pady=30, padx=20)
        
        export_btn = tk.Button(button_frame, text="📤 Export", font=('Segoe UI', 12, 'bold'),
                              bg=self.success_color, fg=self.white, padx=25, pady=8,
                              command=export_data, cursor='hand2',
                              relief=tk.RAISED, borderwidth=2)
        export_btn.pack(side=tk.LEFT, padx=10)
        
        cancel_btn = tk.Button(button_frame, text="✖️ Cancel", font=('Segoe UI', 12),
                             bg='#95a5a6', fg=self.white, padx=25, pady=8,
                             command=dialog.destroy, cursor='hand2',
                             relief=tk.RAISED, borderwidth=2)
        cancel_btn.pack(side=tk.LEFT, padx=10)
        
        # Force update
        dialog.update()
    
    def export_students_list(self):
        """Export students list to Excel"""
        conn = self.db.get_connection()
        query = """
            SELECT id, name, father_name, dob, category, joined_date, 
                   days_present, recent_fees_date 
            FROM students ORDER BY id
        """
        df = pd.read_sql_query(query, conn)
        conn.close()
        
        # Ask for save location
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialfile="students_list.xlsx"
        )
        
        if file_path:
            try:
                # Create a Pandas Excel writer using XlsxWriter as the engine
                writer = pd.ExcelWriter(file_path, engine='xlsxwriter')
                df.to_excel(writer, sheet_name='Students', index=False)
                
                # Get the xlsxwriter workbook and worksheet objects
                workbook = writer.book
                worksheet = writer.sheets['Students']
                
                # Add a header format
                header_format = workbook.add_format({
                    'bold': True,
                    'text_wrap': True,
                    'valign': 'top',
                    'fg_color': '#D7E4BC',
                    'border': 1
                })
                
                # Write the column headers with the defined format
                for col_num, value in enumerate(df.columns.values):
                    worksheet.write(0, col_num, value, header_format)
                
                # Adjust column widths
                for i, col in enumerate(df.columns):
                    column_len = max(df[col].astype(str).str.len().max(), len(col)) + 2
                    worksheet.set_column(i, i, column_len)
                
                writer.close()
                messagebox.showinfo("Success", f"✅ Students list exported successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ Failed to export: {str(e)}")
    
    def export_student_profile(self, student_data):
        """Export student profile to PDF"""
        file_path = filedialog.asksaveasfilename(
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
            initialfile=f"student_{student_data[0]}.pdf"
        )
        
        if file_path:
            try:
                pdf = FPDF()
                pdf.add_page()
                
                # Set font for title
                pdf.set_font("Arial", 'B', 16)
                pdf.cell(200, 10, "Typewriting Institute - Student Profile", ln=True, align='C')
                pdf.ln(10)
                
                # Student information
                pdf.set_font("Arial", 'B', 12)
                pdf.cell(200, 10, f"Student ID: {student_data[0]}", ln=True)
                pdf.set_font("Arial", '', 12)
                pdf.cell(200, 10, f"Name: {student_data[1]}", ln=True)
                pdf.cell(200, 10, f"Father's Name: {student_data[2] if student_data[2] else 'Not Provided'}", ln=True)
                pdf.cell(200, 10, f"Date of Birth: {student_data[3] if student_data[3] else 'Not Provided'}", ln=True)
                pdf.cell(200, 10, f"Category: {student_data[4]}", ln=True)
                pdf.cell(200, 10, f"Joined Date: {student_data[5]}", ln=True)
                pdf.cell(200, 10, f"Days Present: {student_data[6]}", ln=True)
                pdf.cell(200, 10, f"Recent Fees Paid: {student_data[7] if student_data[7] else 'Not Paid'}", ln=True)
                
                # Footer
                pdf.ln(20)
                pdf.set_font("Arial", 'I', 10)
                pdf.cell(200, 10, "© 2024 Kabil Corp. All rights reserved.", ln=True, align='C')
                
                pdf.output(file_path)
                messagebox.showinfo("Success", f"✅ Student profile exported successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ Failed to export: {str(e)}")
    
    def export_attendance(self):
        """Export attendance data to Excel"""
        # Ask for date range
        dialog = tk.Toplevel(self.root)
        dialog.title("📊 Export Attendance")
        dialog.geometry("400x300")
        dialog.resizable(False, False)
        dialog.transient(self.root)
        dialog.grab_set()
        dialog.configure(bg=self.light_bg)
        
        self.center_dialog(dialog)
        
        tk.Label(dialog, text="Export Attendance by Date Range", 
                font=('Segoe UI', 14, 'bold'), bg=self.light_bg, fg=self.secondary_color).pack(pady=20)
        
        # Date frames
        from_frame = tk.Frame(dialog, bg=self.light_bg)
        from_frame.pack(pady=10, padx=30)
        tk.Label(from_frame, text="From:", bg=self.light_bg).pack(side=tk.LEFT)
        from_date_var = tk.StringVar(value=date.today().isoformat())
        from_date_calendar = DateEntry(from_frame, textvariable=from_date_var, width=12,
                                      background='darkblue', foreground='white',
                                      borderwidth=2, date_pattern='yyyy-mm-dd')
        from_date_calendar.pack(side=tk.LEFT, padx=5)
        
        to_frame = tk.Frame(dialog, bg=self.light_bg)
        to_frame.pack(pady=10, padx=30)
        tk.Label(to_frame, text="To:", bg=self.light_bg).pack(side=tk.LEFT)
        to_date_var = tk.StringVar(value=date.today().isoformat())
        to_date_calendar = DateEntry(to_frame, textvariable=to_date_var, width=12,
                                    background='darkblue', foreground='white',
                                    borderwidth=2, date_pattern='yyyy-mm-dd')
        to_date_calendar.pack(side=tk.LEFT, padx=5)
        
        def export():
            conn = self.db.get_connection()
            query = """
                SELECT a.date, a.student_id, s.name, s.category, a.status
                FROM attendance a
                JOIN students s ON a.student_id = s.id
                WHERE a.date BETWEEN ? AND ?
                ORDER BY a.date DESC
            """
            df = pd.read_sql_query(query, conn, params=(from_date_var.get(), to_date_var.get()))
            conn.close()
            
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile=f"attendance_{from_date_var.get()}_to_{to_date_var.get()}.xlsx"
            )
            
            if file_path:
                try:
                    df.to_excel(file_path, index=False)
                    messagebox.showinfo("Success", f"✅ Attendance exported successfully to:\n{file_path}")
                    dialog.destroy()
                except Exception as e:
                    messagebox.showerror("Error", f"❌ Failed to export: {str(e)}")
        
        # Buttons
        button_frame = tk.Frame(dialog, bg=self.light_bg)
        button_frame.pack(pady=20)
        
        tk.Button(button_frame, text="Export", command=export, 
                 bg=self.success_color, fg='white', padx=20, pady=6).pack(side=tk.LEFT, padx=10)
        tk.Button(button_frame, text="Cancel", command=dialog.destroy,
                 bg='#95a5a6', fg='white', padx=20, pady=6).pack(side=tk.LEFT, padx=10)
    
    def export_fees_list(self):
        """Export fees list to Excel"""
        month_name = self.month_var.get()
        year = self.year_var.get()
        
        conn = self.db.get_connection()
        query = """
            SELECT s.id, s.name, s.category, s.joined_date, 
                   f.month, f.year, f.paid_date, f.amount,
                   CASE WHEN f.paid_date IS NOT NULL THEN 'Paid' ELSE 'Pending' END as status
            FROM students s
            LEFT JOIN fees f ON s.id = f.student_id 
                AND f.month = ? AND f.year = ?
            ORDER BY s.category, s.name
        """
        df = pd.read_sql_query(query, conn, params=(month_name, year))
        conn.close()
        
        file_path = filedialog.asksaveasfilename(
            defaultextension=".xlsx",
            filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
            initialfile=f"fees_{month_name}_{year}.xlsx"
        )
        
        if file_path:
            try:
                df.to_excel(file_path, index=False)
                messagebox.showinfo("Success", f"✅ Fees list exported successfully to:\n{file_path}")
            except Exception as e:
                messagebox.showerror("Error", f"❌ Failed to export: {str(e)}")
    
    def export_all_to_excel(self, data_type="All"):
        """Export all data to Excel"""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".xlsx",
                filetypes=[("Excel files", "*.xlsx"), ("All files", "*.*")],
                initialfile="institute_data.xlsx"
            )
            
            if not file_path:
                return
            
            conn = self.db.get_connection()
            
            # Create a Pandas Excel writer using XlsxWriter as the engine
            with pd.ExcelWriter(file_path, engine='xlsxwriter') as writer:
                
                # Export Students
                if data_type in ["All", "Students"]:
                    students_df = pd.read_sql_query("SELECT * FROM students ORDER BY id", conn)
                    students_df.to_excel(writer, sheet_name='Students', index=False)
                
                # Export Attendance
                if data_type == "All":
                    attendance_df = pd.read_sql_query("""
                        SELECT a.*, s.name, s.category 
                        FROM attendance a 
                        JOIN students s ON a.student_id = s.id 
                        ORDER BY a.date DESC
                    """, conn)
                    attendance_df.to_excel(writer, sheet_name='Attendance', index=False)
                
                # Export Fees
                if data_type == "All":
                    fees_df = pd.read_sql_query("SELECT * FROM fees ORDER BY year, month, student_id", conn)
                    fees_df.to_excel(writer, sheet_name='Fees', index=False)
                
                # Format the Excel file
                workbook = writer.book
                
                # Define formats
                header_format = workbook.add_format({
                    'bold': True,
                    'text_wrap': True,
                    'valign': 'top',
                    'fg_color': '#D7E4BC',
                    'border': 1
                })
                
                # Apply formatting to each sheet
                for sheet_name in writer.sheets:
                    worksheet = writer.sheets[sheet_name]
                    # Write the column headers with the defined format
                    if data_type == "All":
                        if sheet_name == "Students":
                            df = students_df
                        elif sheet_name == "Attendance":
                            df = attendance_df
                        else:
                            df = fees_df
                    else:
                        df = students_df
                    
                    for col_num, value in enumerate(df.columns.values):
                        worksheet.write(0, col_num, value, header_format)
                    
                    # Adjust column widths
                    for i, col in enumerate(df.columns):
                        column_len = max(df[col].astype(str).str.len().max(), len(col)) + 2
                        worksheet.set_column(i, i, column_len)
            
            conn.close()
            messagebox.showinfo("Success", f"✅ Data exported successfully to:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ Failed to export: {str(e)}")
    
    def export_all_to_pdf(self, data_type="All"):
        """Export all data to PDF"""
        try:
            file_path = filedialog.asksaveasfilename(
                defaultextension=".pdf",
                filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")],
                initialfile="institute_report.pdf"
            )
            
            if not file_path:
                return
            
            conn = self.db.get_connection()
            
            # Create PDF document
            doc = SimpleDocTemplate(file_path, pagesize=letter)
            styles = getSampleStyleSheet()
            story = []
            
            # Title
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontSize=24,
                spaceAfter=30,
                alignment=1  # Center alignment
            )
            title = Paragraph("Typewriting Institute - Complete Report", title_style)
            story.append(title)
            story.append(Spacer(1, 20))
            
            # Export Date
            date_style = ParagraphStyle(
                'DateStyle',
                parent=styles['Normal'],
                fontSize=10,
                alignment=2  # Right alignment
            )
            export_date = Paragraph(f"Exported on: {date.today().strftime('%d-%b-%Y')}", date_style)
            story.append(export_date)
            story.append(Spacer(1, 30))
            
            # Students Section
            if data_type in ["All", "Students"]:
                # Students Table
                story.append(Paragraph("Students List", styles['Heading2']))
                story.append(Spacer(1, 12))
                
                cursor = conn.cursor()
                cursor.execute("SELECT id, name, category, joined_date, days_present FROM students ORDER BY id")
                students_data = cursor.fetchall()
                
                if students_data:
                    # Create table data
                    table_data = [['ID', 'Name', 'Category', 'Joined Date', 'Days Present']]
                    for row in students_data:
                        table_data.append(list(row))
                    
                    # Create table
                    table = Table(table_data)
                    table.setStyle(TableStyle([
                        ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                        ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                        ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                        ('FONTSIZE', (0, 0), (-1, 0), 12),
                        ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                        ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                        ('GRID', (0, 0), (-1, -1), 1, colors.black)
                    ]))
                    story.append(table)
                    story.append(Spacer(1, 30))
                else:
                    story.append(Paragraph("No students found.", styles['Normal']))
                    story.append(Spacer(1, 20))
            
            # Statistics
            if data_type == "All":
                story.append(Paragraph("Institute Statistics", styles['Heading2']))
                story.append(Spacer(1, 12))
                
                # Get statistics
                cursor.execute("SELECT COUNT(*) FROM students")
                total_students = cursor.fetchone()[0]
                
                cursor.execute("SELECT COUNT(DISTINCT student_id) FROM attendance WHERE date = ?", 
                             (date.today().isoformat(),))
                today_attendance = cursor.fetchone()[0]
                
                stats_text = f"""
                Total Students: {total_students}<br/>
                Today's Attendance: {today_attendance}<br/>
                Generated by: Typewriting Institute Management System
                """
                stats = Paragraph(stats_text, styles['Normal'])
                story.append(stats)
                story.append(Spacer(1, 30))
            
            # Footer
            footer = Paragraph("© 2025 Kabil Corp. All rights reserved.", 
                             ParagraphStyle('Footer', parent=styles['Normal'], fontSize=9, alignment=1))
            story.append(Spacer(1, 50))
            story.append(footer)
            
            # Build PDF
            doc.build(story)
            conn.close()
            
            messagebox.showinfo("Success", f"✅ PDF report exported successfully to:\n{file_path}")
            
        except Exception as e:
            messagebox.showerror("Error", f"❌ Failed to export PDF: {str(e)}")