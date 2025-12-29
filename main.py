import tkinter as tk
from gui import InstituteApp

def main():
    root = tk.Tk()
    
    # Set application icon (optional)
    try:
        root.iconbitmap('icon.ico')
    except:
        pass
    
    app = InstituteApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()