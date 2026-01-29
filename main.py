import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from login import LoginManager
from database import DatabaseHandler
import logging
from logging.handlers import RotatingFileHandler
from gui_utils import configure_styles, show_toast, DesignSystem

# Configure rotating logging early
def _ensure_rotating_log():
    logger = logging.getLogger()
    if not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        logger.setLevel(logging.INFO)
        handler = RotatingFileHandler('pos.log', maxBytes=1_000_000, backupCount=5, encoding='utf-8')
        handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.handlers.clear()
        logger.addHandler(handler)

_ensure_rotating_log()


class BlockCementPOS:
    def __init__(self, root):
        self.root = root
        self.root.title("Block & Cement POS")
        self.root.geometry("1400x800")
        self.root.minsize(1200, 700)
        self.db = DatabaseHandler('blocks_cement.db')

        # Theme setup
        self.style = ttk.Style(theme='flatly')  # flatly, darkly, litera
        self.style.configure("TButton", font=("Helvetica", 12))
        self.style.configure("TLabel", font=("Helvetica", 12))
        self.style.configure("Treeview.Heading", font=("Helvetica", 12, "bold"))
        self.style.configure("Treeview", font=("Helvetica", 11), rowheight=25)
        
        # Apply extended styles
        try:
            configure_styles()
            self._apply_enhanced_styles()
        except Exception:
            pass

        # Initialize manager variables
        self.dashboard_manager = None
        self.sales_manager = None
        self.inventory_manager = None
        self.products_manager = None
        self.reports_manager = None
        self.inventory_details_manager = None

        self.create_login_screen()

    def _apply_enhanced_styles(self):
        """Apply additional modern styles for main app"""
        ds = DesignSystem()
        
        # Dashboard background
        self.style.configure("DashboardBG.TFrame",
                           background=ds.COLORS['background'])
        
        self.style.configure("DashboardHeader.TFrame",
                           background=ds.COLORS['white'])
        
        # Metric card styling
        self.style.configure("MetricCard.TFrame",
                           background=ds.COLORS['white'],
                           borderwidth=1,
                           relief="solid",
                           bordercolor=ds.COLORS['border'])

    def create_login_screen(self):
        """Create login screen"""
        self.login_manager = LoginManager(self.root, self.db, self.on_login_success)
        logging.info("Login screen initialized")

    def on_login_success(self, username):
        """Store current user and create the main app UI"""
        self.current_username = username
        self.create_main_app()

    def create_main_app(self):
        """Create main application interface with modern sidebar"""
        ds = DesignSystem()
        
        for widget in self.root.winfo_children():
            widget.destroy()

        # === MAIN CONTAINER ===
        self.main_frame = ttk.Frame(self.root)
        self.main_frame.pack(fill='both', expand=True)

        # === MODERN SIDEBAR ===
        self.sidebar = ttk.Frame(self.main_frame, width=260)
        self.sidebar.configure(style="Sidebar.TFrame")
        self.sidebar.pack(side='left', fill='y')
        self.sidebar.pack_propagate(False)  # Maintain fixed width
        
        # === SIDEBAR HEADER ===
        sidebar_header = ttk.Frame(self.sidebar, padding=(ds.SPACING['lg'], ds.SPACING['xl']))
        sidebar_header.configure(style="SidebarHeader.TFrame")
        sidebar_header.pack(fill='x')
        
        # App branding
        brand_container = ttk.Frame(sidebar_header)
        brand_container.configure(style="SidebarHeader.TFrame")
        brand_container.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        # App icon
        app_icon = ttk.Label(brand_container, text="⬛", 
                            font=("Helvetica", 24),
                            foreground="#4da3ff")
        app_icon.configure(style="SidebarTitle.TLabel")
        app_icon.pack(anchor='w')
        
        # App name
        app_name = ttk.Label(brand_container, text="Block & Cement", 
                            font=("Helvetica", 15, "bold"),
                            foreground="#ffffff")
        app_name.configure(style="SidebarTitle.TLabel")
        app_name.pack(anchor='w', pady=(ds.SPACING['xs'], 0))
        
        app_subtitle = ttk.Label(brand_container, text="Point of Sale", 
                                font=("Helvetica", 10),
                                foreground="#8892a3")
        app_subtitle.configure(style="SidebarTitle.TLabel")
        app_subtitle.pack(anchor='w')
        
        # Separator
        sep_canvas = tk.Canvas(sidebar_header, height=1, highlightthickness=0, bg="#0d1b2a")
        sep_canvas.create_line(0, 0, 260, 0, fill="#1b263b", width=1)
        sep_canvas.pack(fill='x', pady=(ds.SPACING['md'], ds.SPACING['lg']))
        
        # User profile section
        profile_container = ttk.Frame(sidebar_header)
        profile_container.configure(style="SidebarHeader.TFrame")
        profile_container.pack(fill='x')
        profile_container.bind("<Button-1>", lambda e: self.show_account())
        
        # Avatar circle
        avatar = tk.Canvas(profile_container, width=40, height=40, 
                          highlightthickness=0, bg="#0d1b2a")
        avatar.create_oval(2, 2, 38, 38, fill="#1b263b", outline="#4da3ff", width=2)
        avatar.create_text(20, 20, 
                          text=(self.current_username[0].upper() if hasattr(self, 'current_username') and self.current_username else "U"), 
                          fill="#ffffff", font=("Helvetica", 14, "bold"))
        avatar.pack(side='left', padx=(0, ds.SPACING['sm']))
        avatar.bind("<Button-1>", lambda e: self.show_account())
        
        # User info
        user_info = ttk.Frame(profile_container)
        user_info.configure(style="SidebarHeader.TFrame")
        user_info.pack(side='left', fill='x', expand=True)
        user_info.bind("<Button-1>", lambda e: self.show_account())
        
        name_text = self.current_username if hasattr(self, 'current_username') else "User"
        name_label = ttk.Label(user_info, text=name_text, 
                              font=("Helvetica", 12, "bold"),
                              foreground="#ffffff")
        name_label.configure(style="SidebarTitle.TLabel")
        name_label.pack(anchor='w')
        name_label.bind("<Button-1>", lambda e: self.show_account())
        
        role_label = ttk.Label(user_info, text="Administrator", 
                              font=("Helvetica", 9),
                              foreground="#8892a3")
        role_label.configure(style="SidebarTitle.TLabel")
        role_label.pack(anchor='w')
        role_label.bind("<Button-1>", lambda e: self.show_account())

        # === NAVIGATION SECTION ===
        nav_section = ttk.Frame(self.sidebar)
        nav_section.configure(style="Sidebar.TFrame")
        nav_section.pack(fill='both', expand=True, pady=(ds.SPACING['md'], 0))
        
        # Navigation label
        nav_label = ttk.Label(nav_section, text="NAVIGATION", 
                             font=("Helvetica", 9, "bold"),
                             foreground="#6b7280")
        nav_label.configure(style="SidebarTitle.TLabel")
        nav_label.pack(anchor='w', padx=ds.SPACING['lg'], pady=(ds.SPACING['md'], ds.SPACING['sm']))

        # Navigation items with icons
        nav_items = [
            ("📊", "Dashboard", self.show_dashboard),
            ("💳", "Sales", self.show_sales),
            ("📦", "Inventory", self.show_inventory),
            ("🏷️", "Products", self.show_products),
            ("📈", "Reports", self.show_reports),
            ("📋", "Inventory History", self.show_inventory_details),
        ]

        self.nav_buttons = {}
        for icon, text, command in nav_items:
            self._create_nav_button(nav_section, icon, text, command)
        
        # === BOTTOM SECTION ===
        bottom_section = ttk.Frame(self.sidebar, padding=(ds.SPACING['lg'], ds.SPACING['lg']))
        bottom_section.configure(style="Sidebar.TFrame")
        bottom_section.pack(side='bottom', fill='x')
        
        # Separator line
        sep_canvas_bottom = tk.Canvas(bottom_section, height=1, highlightthickness=0, bg="#0d1b2a")
        sep_canvas_bottom.create_line(0, 0, 260, 0, fill="#1b263b", width=1)
        sep_canvas_bottom.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        # Logout button - special styling
        logout_row = ttk.Frame(bottom_section)
        logout_row.configure(style="Sidebar.TFrame")
        logout_row.pack(fill='x')
        
        logout_btn = ttk.Button(
            logout_row, 
            text="🚪  Logout",
            command=self.logout,
            width=22
        )
        logout_btn.configure(style="Sidebar.TButton")
        logout_btn.pack(fill='x')

        # === CONTENT AREA ===
        self.content_frame = ttk.Frame(self.main_frame)
        self.content_frame.pack(side='left', fill='both', expand=True)

        # Initialize managers with error handling
        self.initialize_managers()

        # Safe hiding of tabs and show default
        self.hide_all_tabs()
        self.show_dashboard()  # Default tab
        logging.info("Main application interface initialized")

    def _create_nav_button(self, parent, icon, text, command):
        """Create a modern navigation button with icon and hover effect"""
        ds = DesignSystem()
        
        row = ttk.Frame(parent)
        row.configure(style="Sidebar.TFrame")
        row.pack(fill='x', padx=ds.SPACING['sm'], pady=2)
        
        # Active indicator (hidden by default)
        indicator = tk.Canvas(row, width=4, height=36, highlightthickness=0, bg="#0d1b2a")
        indicator_rect = indicator.create_rectangle(0, 0, 4, 36, fill="", outline="")
        indicator.pack(side='left', padx=(0, ds.SPACING['xs']))
        
        # Button container
        btn_container = ttk.Frame(row)
        btn_container.configure(style="Sidebar.TFrame")
        btn_container.pack(side='left', fill='x', expand=True)
        
        # Button with icon
        btn = ttk.Button(
            btn_container,
            text=f"{icon}  {text}",
            command=command,
            width=20
        )
        btn.configure(style="Sidebar.TButton")
        btn.pack(fill='x')
        
        self.nav_buttons[text] = {
            'button': btn,
            'indicator': (indicator, indicator_rect),
            'row': row
        }

    def initialize_managers(self):
        """Initialize all manager classes with error handling"""
        try:
            # Try to import and create managers
            try:
                from dashboard import DashboardManager
                self.dashboard_manager = DashboardManager(self, self.content_frame, self.db)
                logging.info("Dashboard manager initialized")
            except Exception as e:
                logging.warning(f"DashboardManager failed to load ({e}), creating placeholder")
                self.dashboard_manager = self.create_placeholder_manager("Dashboard")

            try:
                from sales import SalesManager
                self.sales_manager = SalesManager(self, self.content_frame, self.db)
                logging.info("Sales manager initialized")
            except Exception as e:
                logging.warning(f"SalesManager failed to load ({e}), creating placeholder")
                self.sales_manager = self.create_placeholder_manager("Sales")

            try:
                from inventory import InventoryManager
                self.inventory_manager = InventoryManager(self, self.content_frame, self.db)
                logging.info("Inventory manager initialized")
            except Exception as e:
                logging.warning(f"InventoryManager failed to load ({e}), creating placeholder")
                self.inventory_manager = self.create_placeholder_manager("Inventory")

            try:
                from products import ProductsManager
                self.products_manager = ProductsManager(self, self.content_frame, self.db)
                logging.info("Products manager initialized")
            except Exception as e:
                logging.warning(f"ProductsManager failed to load ({e}), creating placeholder")
                self.products_manager = self.create_placeholder_manager("Products")

            try:
                from reports import ReportsManager
                self.reports_manager = ReportsManager(self, self.content_frame, self.db)
                logging.info("Reports manager initialized")
            except Exception as e:
                logging.warning(f"ReportsManager failed to load ({e}), creating placeholder")
                self.reports_manager = self.create_placeholder_manager("Reports")

            try:
                from inventory_details import InventoryDetailsManager
                self.inventory_details_manager = InventoryDetailsManager(self, self.content_frame, self.db)
                logging.info("Inventory details manager initialized")
            except Exception as e:
                logging.warning(f"InventoryDetailsManager failed to load ({e}), creating placeholder")
                self.inventory_details_manager = self.create_placeholder_manager("Inventory Details")

        except Exception as e:
            logging.error(f"Error initializing managers: {str(e)}")
            messagebox.showerror("Error", f"Error initializing application modules: {str(e)}")

    def create_placeholder_manager(self, name):
        """Create a placeholder manager when the actual manager is missing"""
        ds = DesignSystem()
        
        class PlaceholderManager:
            def __init__(self, parent_frame, name):
                self.frame_name = name.lower().replace(" ", "_") + "_frame"
                frame = ttk.Frame(parent_frame, padding=ds.SPACING['xxl'])
                setattr(self, self.frame_name, frame)
                
                # Create a modern placeholder content
                icon_map = {
                    "Dashboard": "📊",
                    "Sales": "💳",
                    "Inventory": "📦",
                    "Products": "🏷️",
                    "Reports": "📈",
                    "Inventory Details": "📋"
                }
                
                icon = icon_map.get(name, "⚙️")
                
                ttk.Label(frame, text=icon, 
                         font=("Helvetica", 64)).pack(pady=(50, 20))
                ttk.Label(frame, text=f"{name} Module", 
                         font=("Helvetica", 24, "bold"),
                         foreground=ds.COLORS['text_primary']).pack(pady=10)
                ttk.Label(frame, text=f"The {name} module is not yet implemented.", 
                         font=("Helvetica", 14),
                         foreground=ds.COLORS['text_secondary']).pack(pady=5)
                ttk.Label(frame, text="Please check that all required files are present.", 
                         font=("Helvetica", 12),
                         foreground=ds.COLORS['text_muted']).pack(pady=5)

        return PlaceholderManager(self.content_frame, name)

    def hide_all_tabs(self):
        """Hide all tab frames safely"""
        managers_and_frames = [
            (self.dashboard_manager, "dashboard_frame"),
            (self.sales_manager, "sales_frame"),
            (self.inventory_manager, "inventory_frame"),
            (self.products_manager, "products_frame"),
            (self.reports_manager, "reports_frame"),
            (getattr(self, 'account_manager', None), "account_frame"),
            (self.inventory_details_manager, "inv_details_frame"),
        ]

        for manager, frame_attr in managers_and_frames:
            if manager and hasattr(manager, frame_attr):
                frame = getattr(manager, frame_attr)
                if frame and frame.winfo_exists():
                    frame.pack_forget()

    def show_dashboard(self):
        if self.dashboard_manager:
            self.hide_all_tabs()
            frame = getattr(self.dashboard_manager, 'dashboard_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Dashboard")
            # Refresh dashboard data when shown
            if hasattr(self.dashboard_manager, 'refresh_dashboard'):
                self.dashboard_manager.refresh_dashboard()
            logging.info("Dashboard tab displayed")
        else:
            messagebox.showerror("Error", "Dashboard module not available")

    def show_sales(self):
        if self.sales_manager:
            self.hide_all_tabs()
            frame = getattr(self.sales_manager, 'sales_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Sales")
            # Ensure data is current when tab is shown
            try:
                if hasattr(self.sales_manager, 'refresh_product_list'):
                    self.sales_manager.refresh_product_list()
                if hasattr(self.sales_manager, 'refresh_recent_sales'):
                    self.sales_manager.refresh_recent_sales()
            except Exception:
                pass
            logging.info("Sales tab displayed")
        else:
            messagebox.showerror("Error", "Sales module not available")

    def show_inventory(self):
        if self.inventory_manager:
            self.hide_all_tabs()
            frame = getattr(self.inventory_manager, 'inventory_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Inventory")
            # Ensure data is current when tab is shown
            try:
                if hasattr(self.inventory_manager, 'refresh_current_stocks'):
                    self.inventory_manager.refresh_current_stocks()
                if hasattr(self.inventory_manager, 'refresh_product_list'):
                    self.inventory_manager.refresh_product_list()
            except Exception:
                pass
            logging.info("Inventory tab displayed")
        else:
            messagebox.showerror("Error", "Inventory module not available")

    def show_products(self):
        if self.products_manager:
            self.hide_all_tabs()
            frame = getattr(self.products_manager, 'products_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Products")
            # Ensure data is current when tab is shown
            try:
                if hasattr(self.products_manager, 'refresh_products_display'):
                    self.products_manager.refresh_products_display()
            except Exception:
                pass
            logging.info("Products tab displayed")
        else:
            messagebox.showerror("Error", "Products module not available")

    def show_reports(self):
        # If manager missing or is a placeholder (no show_stock_report), create real one
        if (not self.reports_manager) or (not hasattr(self.reports_manager, 'show_stock_report')):
            # Lazy initialize if missing
            try:
                from reports import ReportsManager
                self.reports_manager = ReportsManager(self, self.content_frame, self.db)
                logging.info("Reports manager lazily initialized")
            except Exception as e:
                logging.error(f"Failed to lazily initialize ReportsManager: {str(e)}")
                messagebox.showerror("Error", f"Reports module not available: {str(e)}")
                return
        if self.reports_manager:
            self.hide_all_tabs()
            frame = getattr(self.reports_manager, 'reports_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Reports")
            # Ensure data is current when tab is shown
            try:
                if hasattr(self.reports_manager, 'show_stock_report'):
                    self.reports_manager.show_stock_report()
            except Exception:
                pass
            logging.info("Reports tab displayed")
        else:
            messagebox.showerror("Error", "Reports module not available")

    def show_account(self):
        try:
            from account import AccountManager
            # (Re)create if missing or if the previous frame was destroyed
            if (
                not hasattr(self, 'account_manager') 
                or self.account_manager is None 
                or not hasattr(self.account_manager, 'account_frame') 
                or not self.account_manager.account_frame.winfo_exists()
            ):
                self.account_manager = AccountManager(self, self.content_frame, self.db)
            self.hide_all_tabs()
            frame = getattr(self.account_manager, 'account_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Account")
            logging.info("Account tab displayed")
        except Exception as e:
            logging.error(f"Error opening account tab: {str(e)}")
            messagebox.showerror("Error", f"Unable to open Account tab: {str(e)}")

    def show_inventory_details(self):
        # If manager missing or is a placeholder (no refresh_history), create real one
        if (not self.inventory_details_manager) or (not hasattr(self.inventory_details_manager, 'refresh_history')):
            # Lazy initialize if missing
            try:
                from inventory_details import InventoryDetailsManager
                self.inventory_details_manager = InventoryDetailsManager(self, self.content_frame, self.db)
                logging.info("Inventory details manager lazily initialized")
            except Exception as e:
                logging.error(f"Failed to lazily initialize InventoryDetailsManager: {str(e)}")
                messagebox.showerror("Error", f"Inventory Details module not available: {str(e)}")
                return
        if self.inventory_details_manager:
            self.hide_all_tabs()
            frame = getattr(self.inventory_details_manager, 'inv_details_frame', None)
            if frame:
                frame.pack(fill='both', expand=True)
            self.set_active_button("Inventory History")
            logging.info("Inventory History tab displayed")
        else:
            messagebox.showerror("Error", "Inventory Details module not available")

    def set_active_button(self, active_text):
        """Highlight the active sidebar button with modern indicator"""
        ds = DesignSystem()
        
        for text, parts in self.nav_buttons.items():
            btn = parts['button']
            indicator_canvas, indicator_rect = parts['indicator']
            
            if text == active_text:
                # Active state
                btn.configure(style="ActiveSidebar.TButton")
                # Show blue indicator bar
                indicator_canvas.itemconfig(indicator_rect, fill="#4da3ff", outline="#4da3ff")
            else:
                # Inactive state
                btn.configure(style="Sidebar.TButton")
                # Hide indicator bar
                indicator_canvas.itemconfig(indicator_rect, fill="", outline="")

    def refresh_all_managers(self):
        """Refresh all manager displays after data changes"""
        try:
            if hasattr(self.dashboard_manager, 'refresh_dashboard'):
                self.dashboard_manager.refresh_dashboard()
            if hasattr(self.inventory_manager, 'refresh_current_stocks'):
                self.inventory_manager.refresh_current_stocks()
            if hasattr(self.inventory_manager, 'refresh_product_list'):
                self.inventory_manager.refresh_product_list()
            if hasattr(self.products_manager, 'refresh_products_display'):
                self.products_manager.refresh_products_display()
            if hasattr(self.inventory_details_manager, 'refresh_history'):
                self.inventory_details_manager.refresh_history()
            if hasattr(self.reports_manager, 'refresh_reports'):
                self.reports_manager.refresh_reports()
            if hasattr(self.sales_manager, 'refresh_recent_sales'):
                self.sales_manager.refresh_recent_sales()
            logging.info("All managers refreshed")
        except Exception as e:
            logging.error(f"Error refreshing managers: {str(e)}")

    def notify_data_changed(self):
        """Public method for managers to notify the app that data changed.
        Triggers a refresh across all managers to keep the UI in sync immediately.
        """
        try:
            self.refresh_all_managers()
            logging.info("Data change notification handled: all managers refreshed")
            # Show a small toast to confirm sync
            try:
                show_toast(self.root, "Data synced across tabs", duration_ms=1200)
            except Exception:
                pass
        except Exception as e:
            logging.error(f"Error during data change notification: {str(e)}")

    def logout(self):
        """Log out and return to login screen"""
        try:
            if messagebox.askyesno("Confirm Logout", "Are you sure you want to logout?"):
                self.main_frame.destroy()
                self.create_login_screen()
                logging.info("User confirmed and logged out")
            else:
                logging.info("User cancelled logout")
        except Exception as e:
            logging.error(f"Error during logout confirmation: {str(e)}")


if __name__ == "__main__":
    root = ttk.Window()
    app = BlockCementPOS(root)
    root.mainloop()