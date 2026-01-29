import tkinter as tk
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from tkinter import messagebox
from gui_utils import DesignSystem, create_card_frame
import logging
import bcrypt

# Configure logging
logging.basicConfig(filename='pos.log', level=logging.INFO, 
                    format='%(asctime)s - %(levelname)s - %(message)s')

class AccountManager:
    def __init__(self, app, parent, db):
        self.app = app
        self.db = db
        self.account_frame = ttk.Frame(parent, padding=10)
        self.build_ui()

    def build_ui(self):
        ds = DesignSystem()
        current = getattr(self.app, 'current_username', None) or "Unknown"
        header = ttk.Label(self.account_frame, text=f"Account Settings • {current}", 
                           font=ds.FONTS['heading_large'], bootstyle="primary")
        header.pack(anchor='w', pady=(0, ds.SPACING['lg']))

        container = ttk.Frame(self.account_frame)
        container.pack(fill='x')
        container.columnconfigure(0, weight=1)
        container.columnconfigure(1, weight=1)

        # Username card
        uname_card = create_card_frame(container, "Change Username")
        uname_card.grid(row=0, column=0, padx=(0, 10), sticky="ew")
        self.current_username = tk.StringVar()
        self.new_username = tk.StringVar()
        row1 = ttk.Frame(uname_card); row1.pack(fill='x', pady=4)
        ttk.Label(row1, text="Current Username").pack(side='left')
        ttk.Entry(row1, textvariable=self.current_username, width=28).pack(side='right')
        row2 = ttk.Frame(uname_card); row2.pack(fill='x', pady=4)
        ttk.Label(row2, text="New Username").pack(side='left')
        ttk.Entry(row2, textvariable=self.new_username, width=28).pack(side='right')
        ttk.Button(uname_card, text="Update Username", bootstyle="primary", 
                   command=self.on_update_username).pack(anchor='e', pady=6)

        # Password card
        pass_card = create_card_frame(container, "Change Password")
        pass_card.grid(row=0, column=1, padx=(10, 0), sticky="ew")
        self.current_pass = tk.StringVar()
        self.new_pass = tk.StringVar()
        self.confirm_pass = tk.StringVar()
        r0 = ttk.Frame(pass_card); r0.pack(fill='x', pady=4)
        ttk.Label(r0, text="Current Password").pack(side='left')
        ttk.Entry(r0, textvariable=self.current_pass, width=28, show="*").pack(side='right')
        r1 = ttk.Frame(pass_card); r1.pack(fill='x', pady=4)
        ttk.Label(r1, text="New Password").pack(side='left')
        ttk.Entry(r1, textvariable=self.new_pass, width=28, show="*").pack(side='right')
        r2 = ttk.Frame(pass_card); r2.pack(fill='x', pady=4)
        ttk.Label(r2, text="Confirm Password").pack(side='left')
        ttk.Entry(r2, textvariable=self.confirm_pass, width=28, show="*").pack(side='right')
        ttk.Button(pass_card, text="Update Password", bootstyle="primary", 
                   command=self.on_update_password).pack(anchor='e', pady=6)

        # Admin Security Section
        security_frame = ttk.Frame(self.account_frame)
        security_frame.pack(fill='x', pady=(ds.SPACING['lg'], 0))
        
        security_header = ttk.Label(security_frame, text="🔒 Admin Security Operations", 
                                   font=ds.FONTS['heading_medium'], bootstyle="danger")
        security_header.pack(anchor='w', pady=(0, ds.SPACING['md']))
        
        # Warning label
        warning_label = ttk.Label(security_frame, 
                                 text="⚠️ WARNING: These operations require authentication and cannot be undone!",
                                 font=ds.FONTS['body_medium'], bootstyle="warning")
        warning_label.pack(anchor='w', pady=(0, ds.SPACING['md']))
        
        # Database Reset Card
        reset_card = create_card_frame(security_frame, "🗑️ Reset Database to Factory Defaults")
        reset_card.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        reset_info = ttk.Label(reset_card, 
                              text="This will permanently delete ALL data and reset to default state:\n" +
                                   "• All products, sales, and inventory logs will be deleted\n" +
                                   "• Sample products will be recreated with zero stock\n" +
                                   "• Admin user will be reset to default credentials",
                              font=ds.FONTS['body_small'], foreground="#dc3545")
        reset_info.pack(anchor='w', pady=(0, ds.SPACING['sm']))
        
        ttk.Button(reset_card, text="🔄 Reset Database", bootstyle="danger-outline",
                   command=self.on_reset_database).pack(anchor='e', pady=ds.SPACING['sm'])

    def on_update_username(self):
        cur = self.current_username.get().strip()
        new = self.new_username.get().strip()
        if not cur or not new:
            messagebox.showerror("Error", "Please fill both username fields.")
            return
        if len(new) < 3:
            messagebox.showerror("Error", "New username must be at least 3 characters.")
            return
            
        # Authenticate admin before username change
        auth_result = self.authenticate_admin("Change Username")
        if not auth_result.get('authenticated'):
            return
            
        # Verify the current username matches the authenticated user
        if cur != auth_result['username']:
            messagebox.showerror("Error", "Current username does not match authenticated user.")
            return
            
        ok, msg = self.db.update_username(cur, new)
        if ok:
            messagebox.showinfo("Success", f"✅ Username successfully changed from '{cur}' to '{new}'!\n\nPlease note: You may need to log in again with the new username.")
            # Clear form
            self.current_username.set("")
            self.new_username.set("")
            logging.info(f"Username changed from {cur} to {new}")
        else:
            messagebox.showerror("Error", msg)

    def on_update_password(self):
        current_user = getattr(self.app, 'current_username', None)
        if not current_user:
            messagebox.showerror("Error", "No user logged in.")
            return
            
        current_pass = self.current_pass.get()
        new_pass = self.new_pass.get()
        confirm_pass = self.confirm_pass.get()
        
        if not current_pass or not new_pass or not confirm_pass:
            messagebox.showerror("Error", "Please fill all password fields.")
            return
            
        if new_pass != confirm_pass:
            messagebox.showerror("Error", "New passwords do not match.")
            return
            
        if len(new_pass) < 6:
            messagebox.showerror("Error", "New password must be at least 6 characters.")
            return
            
        # Verify current password
        if not self.db.authenticate_user(current_user, current_pass):
            messagebox.showerror("Error", "Current password is incorrect.")
            return
            
        # Update password
        ok, msg = self.db.update_password(current_user, new_pass)
        if ok:
            messagebox.showinfo("Success", f"✅ Password successfully updated for user '{current_user}'!\n\nYour account is now more secure.")
            # Clear form
            self.current_pass.set("")
            self.new_pass.set("")
            self.confirm_pass.set("")
            logging.info(f"Password updated for user: {current_user}")
        else:
            messagebox.showerror("Error", msg)
    
    def authenticate_admin(self, operation_name):
        """Show authentication dialog for admin operations"""
        auth_window = tk.Toplevel(self.app.root)
        auth_window.title(f"Authenticate - {operation_name}")
        auth_window.geometry("400x250")
        auth_window.resizable(False, False)
        auth_window.transient(self.app.root)
        auth_window.grab_set()
        
        # Center the window
        auth_window.update_idletasks()
        x = (auth_window.winfo_screenwidth() // 2) - (auth_window.winfo_width() // 2)
        y = (auth_window.winfo_screenheight() // 2) - (auth_window.winfo_height() // 2)
        auth_window.geometry(f"+{x}+{y}")
        
        # Variables
        username_var = tk.StringVar()
        password_var = tk.StringVar()
        result = {'authenticated': False}
        
        # Main frame
        main_frame = ttk.Frame(auth_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        # Header
        header_label = ttk.Label(main_frame, text=f"🔐 Authentication Required", 
                                font=("Helvetica", 14, "bold"), bootstyle="danger")
        header_label.pack(pady=(0, 10))
        
        info_label = ttk.Label(main_frame, 
                              text=f"Enter your credentials to perform:\n{operation_name}",
                              font=("Helvetica", 10), justify='center')
        info_label.pack(pady=(0, 20))
        
        # Username field
        username_frame = ttk.Frame(main_frame)
        username_frame.pack(fill='x', pady=5)
        ttk.Label(username_frame, text="Username:", width=12).pack(side='left')
        username_entry = ttk.Entry(username_frame, textvariable=username_var, font=("Helvetica", 11))
        username_entry.pack(side='right', fill='x', expand=True)
        
        # Password field
        password_frame = ttk.Frame(main_frame)
        password_frame.pack(fill='x', pady=5)
        ttk.Label(password_frame, text="Password:", width=12).pack(side='left')
        password_entry = ttk.Entry(password_frame, textvariable=password_var, 
                                  show="*", font=("Helvetica", 11))
        password_entry.pack(side='right', fill='x', expand=True)
        
        # Buttons frame with proper spacing
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x', pady=(20, 0))
        
        def on_authenticate():
            username = username_var.get().strip()
            password = password_var.get()
            
            if not username or not password:
                messagebox.showerror("Error", "Please enter both username and password.")
                return
                
            if self.db.authenticate_user(username, password):
                result['authenticated'] = True
                result['username'] = username
                auth_window.destroy()
            else:
                messagebox.showerror("Authentication Failed", "Invalid username or password.")
                password_var.set("")
                password_entry.focus()
        
        def on_cancel():
            result['authenticated'] = False
            auth_window.destroy()
        
        # Create buttons with proper styling and spacing
        auth_btn = ttk.Button(button_frame, text="Authenticate", bootstyle="danger",
                             command=on_authenticate, width=12)
        auth_btn.pack(side='left', padx=(0, 10))
        
        cancel_btn = ttk.Button(button_frame, text="Cancel", bootstyle="outline-secondary",
                               command=on_cancel, width=12)
        cancel_btn.pack(side='left')
        
        # Bind Enter key
        auth_window.bind('<Return>', lambda e: on_authenticate())
        username_entry.focus()
        
        # Wait for window to close
        auth_window.wait_window()
        return result
    
    def on_reset_database(self):
        """Reset database to factory defaults with authentication"""
        # First confirmation
        if not messagebox.askyesno("Confirm Database Reset", 
                                  "⚠️ WARNING: This will permanently delete ALL data!\n\n" +
                                  "This action will:\n" +
                                  "• Delete all products, sales, and inventory\n" +
                                  "• Reset to factory defaults\n" +
                                  "• Cannot be undone\n\n" +
                                  "Do you want to continue?"):
            return
        
        # Authenticate admin
        auth_result = self.authenticate_admin("Database Factory Reset")
        if not auth_result.get('authenticated'):
            return
        
        # Final confirmation with typed confirmation
        confirm_window = tk.Toplevel(self.app.root)
        confirm_window.title("Final Confirmation")
        confirm_window.geometry("450x200")
        confirm_window.resizable(False, False)
        confirm_window.transient(self.app.root)
        confirm_window.grab_set()
        
        # Center window
        confirm_window.update_idletasks()
        x = (confirm_window.winfo_screenwidth() // 2) - (confirm_window.winfo_width() // 2)
        y = (confirm_window.winfo_screenheight() // 2) - (confirm_window.winfo_height() // 2)
        confirm_window.geometry(f"+{x}+{y}")
        
        confirm_var = tk.StringVar()
        proceed = {'value': False}
        
        main_frame = ttk.Frame(confirm_window, padding=20)
        main_frame.pack(fill='both', expand=True)
        
        ttk.Label(main_frame, text="🚨 FINAL CONFIRMATION", 
                 font=("Helvetica", 14, "bold"), bootstyle="danger").pack(pady=(0, 10))
        
        ttk.Label(main_frame, 
                 text="Type 'RESET DATABASE' to confirm this irreversible action:",
                 font=("Helvetica", 10)).pack(pady=(0, 10))
        
        confirm_entry = ttk.Entry(main_frame, textvariable=confirm_var, 
                                 font=("Helvetica", 12), width=30)
        confirm_entry.pack(pady=(0, 20))
        
        def on_final_confirm():
            if confirm_var.get().strip().upper() == "RESET DATABASE":
                proceed['value'] = True
                confirm_window.destroy()
            else:
                messagebox.showerror("Error", "Please type 'RESET DATABASE' exactly as shown.")
        
        button_frame = ttk.Frame(main_frame)
        button_frame.pack(fill='x')
        
        def on_cancel_final():
            proceed['value'] = False
            confirm_window.destroy()
        
        cancel_btn = ttk.Button(button_frame, text="Cancel", bootstyle="outline-secondary",
                               command=on_cancel_final, width=15)
        cancel_btn.pack(side='left')
        
        reset_btn = ttk.Button(button_frame, text="RESET DATABASE", bootstyle="danger",
                              command=on_final_confirm, width=15)
        reset_btn.pack(side='left', padx=(0, 10))
        
        confirm_entry.focus()
        confirm_window.bind('<Return>', lambda e: on_final_confirm())
        confirm_window.wait_window()
        
        if not proceed['value']:
            return
        
        # Perform the reset
        try:
            # Import and run the clean database script functionality
            import os
            import shutil
            from datetime import datetime
            
            # Backup current database
            backup_name = f"blocks_cement_backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
            if os.path.exists("blocks_cement.db"):
                shutil.copy2("blocks_cement.db", backup_name)
                logging.info(f"Database backed up to: {backup_name}")
            
            # Reset database to factory defaults
            self.db.reset_to_factory_defaults()
            
            messagebox.showinfo("Database Reset Complete", 
                               f"✅ Database has been reset to factory defaults.\n\n" +
                               f"Backup saved as: {backup_name}\n\n" +
                               "Default credentials:\n" +
                               "Username: admin\n" +
                               "Password: admin123\n\n" +
                               "Please restart the application.")
            
            logging.info(f"Database reset performed by user: {auth_result['username']}")
            
            # Close application after reset
            self.app.root.quit()
            
        except Exception as e:
            messagebox.showerror("Reset Failed", f"Failed to reset database: {str(e)}")
            logging.error(f"Database reset failed: {str(e)}")


