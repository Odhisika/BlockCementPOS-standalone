import tkinter as tk
from tkinter import messagebox
import ttkbootstrap as ttk
from ttkbootstrap.constants import *
from datetime import datetime, timedelta
import logging
from logging.handlers import RotatingFileHandler
from gui_utils import create_card_frame, DesignSystem
import calendar

# Safe ToolTip import
try:
    from ttkbootstrap.tooltip import ToolTip
except ImportError:
    try:
        from ttkbootstrap import ToolTip
    except ImportError:
        class ToolTip:
            def __init__(self, widget, text="", bootstyle=None, **kwargs):
                pass

# Configure rotating logging (noop if already configured)
def _ensure_rotating_log():
    logger = logging.getLogger()
    if not any(isinstance(h, RotatingFileHandler) for h in logger.handlers):
        logger.setLevel(logging.INFO)
        handler = RotatingFileHandler('pos.log', maxBytes=1_000_000, backupCount=5, encoding='utf-8')
        handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
        logger.handlers.clear()
        logger.addHandler(handler)

_ensure_rotating_log()

class DashboardManager:
    def __init__(self, app, parent, db):
        self.app = app
        self.db = db
        self.dashboard_frame = ttk.Frame(parent, padding=0)
        self.dashboard_frame.configure(style="DashboardBG.TFrame")
        self.create_dashboard()

    def create_dashboard(self):
        """Create a professional dashboard with modern design"""
        ds = DesignSystem()
        
        # === HEADER SECTION ===
        header_container = ttk.Frame(self.dashboard_frame, padding=(ds.SPACING['xl'], ds.SPACING['lg']))
        header_container.pack(fill='x')
        header_container.configure(style="DashboardHeader.TFrame")
        
        # Left side - Welcome message
        left_header = ttk.Frame(header_container)
        left_header.pack(side='left')
        
        welcome_label = ttk.Label(left_header, text="Dashboard", 
                                 font=("Helvetica", 26, "bold"), 
                                 foreground=ds.COLORS['text_primary'])
        welcome_label.pack(anchor='w')
        
        subtitle_label = ttk.Label(left_header, 
                                   text="Monitor your business performance", 
                                   font=ds.FONTS['body_large'], 
                                   foreground=ds.COLORS['text_secondary'])
        subtitle_label.pack(anchor='w', pady=(2, 0))
        
        # Right side - Tools and date
        right_header = ttk.Frame(header_container)
        right_header.pack(side='right')
        
        # Search bar with icon
        search_container = ttk.Frame(right_header)
        search_container.pack(side='left', padx=(0, ds.SPACING['lg']))
        
        search_icon = ttk.Label(search_container, text="🔍", font=("Helvetica", 11))
        search_icon.pack(side='left', padx=(0, ds.SPACING['xs']))
        
        self.search_var = tk.StringVar()
        search_entry = ttk.Entry(search_container, textvariable=self.search_var, 
                                width=24, font=ds.FONTS['body_medium'])
        search_entry.pack(side='left')
        search_entry.configure(style="Modern.TEntry")
        
        # Date display with calendar icon
        date_container = ttk.Frame(right_header)
        date_container.pack(side='left')
        
        date_icon = ttk.Label(date_container, text="📅", font=("Helvetica", 11))
        date_icon.pack(side='left', padx=(0, ds.SPACING['xs']))
        
        date_label = ttk.Label(date_container, 
                              text=datetime.now().strftime("%B %d, %Y"), 
                              font=ds.FONTS['body_medium'], 
                              foreground=ds.COLORS['text_secondary'])
        date_label.pack(side='left')

        # === MAIN CONTENT WITH SCROLLING ===
        main_container = ttk.Frame(self.dashboard_frame)
        main_container.pack(fill='both', expand=True)

        # Create scrollable canvas
        canvas = tk.Canvas(main_container, highlightthickness=0, bg=ds.COLORS['background'])
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=canvas.yview)
        self.scrollable_frame = ttk.Frame(canvas)
        self.scrollable_frame.configure(style="DashboardBG.TFrame")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: canvas.configure(scrollregion=canvas.bbox("all"))
        )

        canvas.create_window((0, 0), window=self.scrollable_frame, anchor="nw", width=canvas.winfo_width())
        canvas.configure(yscrollcommand=scrollbar.set)

        # Ensure canvas width matches container
        def _configure_canvas_width(event):
            canvas.itemconfig(canvas.find_withtag("all")[0], width=event.width)
        canvas.bind('<Configure>', _configure_canvas_width)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Bind mousewheel to canvas
        def _on_mousewheel(event):
            canvas.yview_scroll(int(-1*(event.delta/120)), "units")
        canvas.bind_all("<MouseWheel>", _on_mousewheel)

        # === DASHBOARD SECTIONS ===
        # Add padding wrapper for all content
        content_wrapper = ttk.Frame(self.scrollable_frame, padding=(ds.SPACING['xl'], ds.SPACING['md']))
        content_wrapper.pack(fill='both', expand=True)
        
        self.create_metrics_overview(content_wrapper)
        self.create_stock_overview(content_wrapper)
        self.create_sales_analytics(content_wrapper)
        self.create_recent_activity(content_wrapper)

        # Refresh data
        self.refresh_dashboard()
        logging.info("Dashboard initialized")

    def create_metrics_overview(self, parent):
        """Create key metrics overview cards"""
        ds = DesignSystem()
        
        # Section header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        ttk.Label(header_frame, text="Key Metrics", 
                 font=("Helvetica", 16, "bold"), 
                 foreground=ds.COLORS['text_primary']).pack(side='left')
        
        ttk.Label(header_frame, text="Real-time overview", 
                 font=ds.FONTS['body_small'], 
                 foreground=ds.COLORS['text_muted']).pack(side='left', padx=(ds.SPACING['sm'], 0))

        # Metrics cards container with grid
        cards_container = ttk.Frame(parent)
        cards_container.pack(fill='x', pady=(0, ds.SPACING['xxl']))

        # Configure 5 equal columns
        for i in range(5):
            cards_container.columnconfigure(i, weight=1, uniform="metric")

        # Today's Sales Card
        self.today_sales_card = self.create_metric_card(
            cards_container, "Today's Sales", "GH₵0.00", 
            "success", "📈", 0, 0
        )
        
        # This Month's Sales Card
        self.month_sales_card = self.create_metric_card(
            cards_container, "This Month", "GH₵0.00", 
            "info", "💰", 0, 1
        )
        
        # This Year's Sales Card
        self.year_sales_card = self.create_metric_card(
            cards_container, "This Year", "GH₵0.00", 
            "primary", "🎯", 0, 2
        )
        
        # Total Products Card
        self.total_products_card = self.create_metric_card(
            cards_container, "Total Products", "0", 
            "warning", "📦", 0, 3
        )
        
        # Low Stock Alert Card
        self.low_stock_card = self.create_metric_card(
            cards_container, "Low Stock Items", "0", 
            "danger", "⚠️", 0, 4
        )

    def create_metric_card(self, parent, title, value, style, icon, row, col):
        """Create a modern metric card with shadow effect"""
        ds = DesignSystem()
        
        # Card frame with enhanced styling
        card = ttk.Frame(parent, padding=(ds.SPACING['lg'], ds.SPACING['md']))
        card.configure(style="MetricCard.TFrame")
        card.grid(row=row, column=col, padx=(0 if col == 0 else ds.SPACING['sm'], 
                                             0 if col == 4 else ds.SPACING['sm']), 
                 pady=ds.SPACING['xs'], sticky="ew")
        
        # Color mapping
        color_map = {
            "success": ds.COLORS['success'],
            "info": ds.COLORS['info'], 
            "primary": ds.COLORS['primary'],
            "warning": ds.COLORS['warning'],
            "danger": ds.COLORS['danger']
        }
        card_color = color_map.get(style, ds.COLORS['primary'])
        
        # Top row - Icon and title
        top_row = ttk.Frame(card)
        top_row.pack(fill='x', pady=(0, ds.SPACING['sm']))
        
        # Icon badge
        icon_label = ttk.Label(top_row, text=icon, font=("Helvetica", 20))
        icon_label.pack(side='left', padx=(0, ds.SPACING['sm']))
        
        # Title
        title_label = ttk.Label(top_row, text=title, 
                               font=ds.FONTS['body_small'],
                               foreground=ds.COLORS['text_secondary'])
        title_label.pack(side='left', anchor='w')
        
        # Value - Large and bold
        value_label = ttk.Label(card, text=value, 
                               font=("Helvetica", 24, "bold"),
                               foreground=card_color)
        value_label.pack(anchor='w', pady=(ds.SPACING['xs'], 0))
        
        # Colored bottom accent bar
        accent_bar = tk.Frame(card, height=3, bg=card_color)
        accent_bar.pack(fill='x', side='bottom', pady=(ds.SPACING['sm'], 0))
        
        return {"card": card, "title": title_label, "value": value_label}

    def create_stock_overview(self, parent):
        """Create stock overview section"""
        ds = DesignSystem()
        
        # Section header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        ttk.Label(header_frame, text="Stock Overview", 
                 font=("Helvetica", 16, "bold"), 
                 foreground=ds.COLORS['text_primary']).pack(side='left')
        
        ttk.Label(header_frame, text="Current inventory levels", 
                 font=ds.FONTS['body_small'], 
                 foreground=ds.COLORS['text_muted']).pack(side='left', padx=(ds.SPACING['sm'], 0))

        # Stock cards container
        self.stock_cards_frame = ttk.Frame(parent)
        self.stock_cards_frame.pack(fill='x', pady=(0, ds.SPACING['xxl']))

    def create_sales_analytics(self, parent):
        """Create sales analytics section"""
        ds = DesignSystem()
        
        # Section header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        ttk.Label(header_frame, text="Sales Analytics", 
                 font=("Helvetica", 16, "bold"), 
                 foreground=ds.COLORS['text_primary']).pack(side='left')
        
        ttk.Label(header_frame, text="Performance trends", 
                 font=ds.FONTS['body_small'], 
                 foreground=ds.COLORS['text_muted']).pack(side='left', padx=(ds.SPACING['sm'], 0))

        # Analytics container with two columns
        analytics_container = ttk.Frame(parent)
        analytics_container.pack(fill='x', pady=(0, ds.SPACING['xxl']))
        analytics_container.columnconfigure(0, weight=1)
        analytics_container.columnconfigure(1, weight=1)

        # Daily Sales Chart
        daily_card = self._create_modern_card(analytics_container, "Daily Sales", "Last 7 Days")
        daily_card.grid(row=0, column=0, padx=(0, ds.SPACING['md']), sticky="ew")
        
        self.daily_sales_tree = ttk.Treeview(daily_card, columns=('Date', 'Sales'), 
                                           show='headings', height=6)
        self.daily_sales_tree.configure(style="Modern.Treeview")
        self.daily_sales_tree.heading('Date', text='Date')
        self.daily_sales_tree.heading('Sales', text='Sales (GH₵)')
        self.daily_sales_tree.column('Date', width=120, anchor='center')
        self.daily_sales_tree.column('Sales', width=120, anchor='e')
        self.daily_sales_tree.pack(fill='x', padx=ds.SPACING['md'], pady=(0, ds.SPACING['md']))

        # Monthly Sales Chart
        monthly_card = self._create_modern_card(analytics_container, "Monthly Sales", "Last 6 Months")
        monthly_card.grid(row=0, column=1, padx=(ds.SPACING['md'], 0), sticky="ew")
        
        self.monthly_sales_tree = ttk.Treeview(monthly_card, columns=('Month', 'Sales'), 
                                             show='headings', height=6)
        self.monthly_sales_tree.configure(style="Modern.Treeview")
        self.monthly_sales_tree.heading('Month', text='Month')
        self.monthly_sales_tree.heading('Sales', text='Sales (GH₵)')
        self.monthly_sales_tree.column('Month', width=120, anchor='center')
        self.monthly_sales_tree.column('Sales', width=120, anchor='e')
        self.monthly_sales_tree.pack(fill='x', padx=ds.SPACING['md'], pady=(0, ds.SPACING['md']))

        # Yearly Product Sales - Full width
        yearly_card = self._create_modern_card(analytics_container, "Top Products", "This Year")
        yearly_card.grid(row=1, column=0, columnspan=2, pady=(ds.SPACING['lg'], 0), sticky="ew")
        
        self.yearly_sales_tree = ttk.Treeview(yearly_card, columns=('Product', 'Quantity', 'Revenue'), 
                                            show='headings', height=8)
        self.yearly_sales_tree.configure(style="Modern.Treeview")
        self.yearly_sales_tree.heading('Product', text='Product')
        self.yearly_sales_tree.heading('Quantity', text='Quantity Sold')
        self.yearly_sales_tree.heading('Revenue', text='Revenue (GH₵)')
        self.yearly_sales_tree.column('Product', width=200, anchor='w')
        self.yearly_sales_tree.column('Quantity', width=120, anchor='center')
        self.yearly_sales_tree.column('Revenue', width=120, anchor='e')
        self.yearly_sales_tree.pack(fill='x', padx=ds.SPACING['md'], pady=(0, ds.SPACING['md']))

    def create_recent_activity(self, parent):
        """Create recent activity section"""
        ds = DesignSystem()
        
        # Section header
        header_frame = ttk.Frame(parent)
        header_frame.pack(fill='x', pady=(0, ds.SPACING['md']))
        
        ttk.Label(header_frame, text="Recent Activity", 
                 font=("Helvetica", 16, "bold"), 
                 foreground=ds.COLORS['text_primary']).pack(side='left')
        
        ttk.Label(header_frame, text="Latest transactions", 
                 font=ds.FONTS['body_small'], 
                 foreground=ds.COLORS['text_muted']).pack(side='left', padx=(ds.SPACING['sm'], 0))

        # Recent activity container
        activity_container = ttk.Frame(parent)
        activity_container.pack(fill='both', expand=True, pady=(0, ds.SPACING['lg']))
        activity_container.columnconfigure(0, weight=1)
        activity_container.columnconfigure(1, weight=1)

        # Recent Sales
        sales_card = self._create_modern_card(activity_container, "Recent Sales", "Latest 10")
        sales_card.grid(row=0, column=0, padx=(0, ds.SPACING['md']), sticky="nsew")
        
        self.recent_sales_tree = ttk.Treeview(sales_card, columns=('Product', 'Quantity', 'Total'), 
                                            show='headings', height=8)
        self.recent_sales_tree.configure(style="Modern.Treeview")
        self.recent_sales_tree.heading('Product', text='Product')
        self.recent_sales_tree.heading('Quantity', text='Qty')
        self.recent_sales_tree.heading('Total', text='Total')
        self.recent_sales_tree.column('Product', width=150, anchor='w')
        self.recent_sales_tree.column('Quantity', width=60, anchor='center')
        self.recent_sales_tree.column('Total', width=80, anchor='e')
        self.recent_sales_tree.pack(fill='both', expand=True, padx=ds.SPACING['md'], pady=(0, ds.SPACING['md']))

        # Recent Inventory Changes
        inventory_card = self._create_modern_card(activity_container, "Inventory Changes", "Latest 10")
        inventory_card.grid(row=0, column=1, padx=(ds.SPACING['md'], 0), sticky="nsew")
        
        self.recent_inventory_tree = ttk.Treeview(inventory_card, columns=('Product', 'Change', 'Note'), 
                                                show='headings', height=8)
        self.recent_inventory_tree.configure(style="Modern.Treeview")
        self.recent_inventory_tree.heading('Product', text='Product')
        self.recent_inventory_tree.heading('Change', text='Change')
        self.recent_inventory_tree.heading('Note', text='Note')
        self.recent_inventory_tree.column('Product', width=120, anchor='w')
        self.recent_inventory_tree.column('Change', width=60, anchor='center')
        self.recent_inventory_tree.column('Note', width=100, anchor='w')
        self.recent_inventory_tree.pack(fill='both', expand=True, padx=ds.SPACING['md'], pady=(0, ds.SPACING['md']))

        # Configure row weight for expansion
        activity_container.rowconfigure(0, weight=1)

    def _create_modern_card(self, parent, title, subtitle):
        """Create a modern card with title and subtitle"""
        ds = DesignSystem()
        
        card = ttk.Frame(parent, padding=(ds.SPACING['md'], ds.SPACING['md']))
        card.configure(style="Card.TFrame")
        
        # Header with title and subtitle
        header = ttk.Frame(card)
        header.pack(fill='x', pady=(0, ds.SPACING['sm']))
        
        title_label = ttk.Label(header, text=title, 
                               font=ds.FONTS['heading_small'],
                               foreground=ds.COLORS['text_primary'])
        title_label.pack(side='left')
        
        subtitle_label = ttk.Label(header, text=subtitle, 
                                   font=ds.FONTS['caption'],
                                   foreground=ds.COLORS['text_muted'])
        subtitle_label.pack(side='right')
        
        # Separator
        separator = ttk.Separator(card, orient='horizontal')
        separator.pack(fill='x', pady=(0, ds.SPACING['sm']))
        
        return card

    def refresh_dashboard(self):
        """Refresh all dashboard data"""
        try:
            self.refresh_metrics()
            self.refresh_stock_overview()
            self.refresh_sales_analytics()
            self.refresh_recent_activity()
            logging.info("Dashboard data refreshed")
        except Exception as e:
            logging.error(f"Error refreshing dashboard: {str(e)}")
            messagebox.showerror("Error", f"Failed to refresh dashboard: {str(e)}")

    def refresh_metrics(self):
        """Refresh key metrics cards"""
        try:
            # Today's sales
            today = datetime.now().strftime('%Y-%m-%d')
            today_sales = self.db.get_daily_sales(today)
            today_total = sum(row[2] for row in today_sales) if today_sales else 0
            self.today_sales_card["value"].configure(text=f"GH₵{today_total:.2f}")

            # This month's sales
            current_month = datetime.now().strftime('%Y-%m')
            month_sales = self.db.get_monthly_sales(current_month)
            month_total = sum(row[3] for row in month_sales) if month_sales else 0
            self.month_sales_card["value"].configure(text=f"GH₵{month_total:.2f}")

            # This year's sales
            current_year = datetime.now().year
            year_sales = self.db.get_yearly_product_sales(current_year)
            year_total = sum(row[2] for row in year_sales) if year_sales else 0
            self.year_sales_card["value"].configure(text=f"GH₵{year_total:.2f}")

            # Total products
            products = self.db.get_all_products()
            self.total_products_card["value"].configure(text=str(len(products)))

            # Low stock items
            low_stock_count = 0
            for product in products:
                _, _, category, _, _, stock = product
                if (category == 'Block' and stock < 10) or (category == 'Cement' and stock < 5):
                    low_stock_count += 1
            self.low_stock_card["value"].configure(text=str(low_stock_count))

        except Exception as e:
            logging.error(f"Error refreshing metrics: {str(e)}")

    def refresh_stock_overview(self):
        """Refresh stock overview cards"""
        try:
            # Clear existing stock cards
            for widget in self.stock_cards_frame.winfo_children():
                widget.destroy()

            # Get products grouped by category
            products = self.db.get_all_products()
            categories = {}
            
            for product in products:
                _, name, category, _, _, stock = product
                if category not in categories:
                    categories[category] = {"total_stock": 0, "products": []}
                categories[category]["total_stock"] += stock
                categories[category]["products"].append({"name": name, "stock": stock})

            # Create cards for each category
            col = 0
            for category, data in categories.items():
                self.create_stock_category_card(self.stock_cards_frame, category, 
                                              data["total_stock"], data["products"], col)
                col += 1

        except Exception as e:
            logging.error(f"Error refreshing stock overview: {str(e)}")

    def create_stock_category_card(self, parent, category, total_stock, products, col):
        """Create a stock category card with modern styling"""
        ds = DesignSystem()
        
        card = ttk.Frame(parent, padding=(ds.SPACING['lg'], ds.SPACING['md']))
        card.configure(style="Card.TFrame")
        card.grid(row=0, column=col, padx=(0 if col == 0 else ds.SPACING['sm'], ds.SPACING['sm']), 
                 pady=ds.SPACING['xs'], sticky="ew")
        parent.columnconfigure(col, weight=1)

        # Category header
        header_frame = ttk.Frame(card)
        header_frame.pack(fill='x', pady=(0, ds.SPACING['sm']))
        
        ttk.Label(header_frame, text=category, 
                 font=ds.FONTS['heading_small'], 
                 foreground=ds.COLORS['primary']).pack(side='left')
        
        ttk.Label(header_frame, text=f"{total_stock} units", 
                 font=ds.FONTS['body_small'], 
                 foreground=ds.COLORS['info']).pack(side='right')
        
        # Separator
        separator = ttk.Separator(card, orient='horizontal')
        separator.pack(fill='x', pady=(0, ds.SPACING['sm']))

        # Individual products
        for product in products[:5]:  # Show top 5 products
            product_frame = ttk.Frame(card)
            product_frame.pack(fill='x', pady=ds.SPACING['xs'])
            
            # Product name
            name_label = ttk.Label(product_frame, text=product["name"], 
                                  font=ds.FONTS['body_small'],
                                  foreground=ds.COLORS['text_primary'])
            name_label.pack(side='left')
            
            # Stock badge with color coding
            stock = product["stock"]
            if (category == 'Block' and stock < 10) or (category == 'Cement' and stock < 5):
                badge_color = ds.COLORS['danger']
                badge_text = "●"
            elif stock < 20:
                badge_color = ds.COLORS['warning']
                badge_text = "●"
            else:
                badge_color = ds.COLORS['success']
                badge_text = "●"
            
            badge_label = ttk.Label(product_frame, text=badge_text, 
                                   font=("Helvetica", 14),
                                   foreground=badge_color)
            badge_label.pack(side='right', padx=(ds.SPACING['xs'], 0))
                
            stock_label = ttk.Label(product_frame, text=str(stock), 
                                   font=("Helvetica", 11, "bold"), 
                                   foreground=badge_color)
            stock_label.pack(side='right')

    def refresh_sales_analytics(self):
        """Refresh sales analytics data"""
        try:
            # Daily sales (last 7 days)
            self.refresh_daily_sales()
            
            # Monthly sales (last 6 months)
            self.refresh_monthly_sales()
            
            # Yearly product sales
            self.refresh_yearly_sales()

        except Exception as e:
            logging.error(f"Error refreshing sales analytics: {str(e)}")

    def refresh_daily_sales(self):
        """Refresh daily sales data"""
        # Clear existing data
        for item in self.daily_sales_tree.get_children():
            self.daily_sales_tree.delete(item)

        # Get last 7 days of sales
        for i in range(6, -1, -1):
            date = (datetime.now() - timedelta(days=i)).strftime('%Y-%m-%d')
            sales_data = self.db.get_daily_sales(date)
            total = sum(row[2] for row in sales_data) if sales_data else 0
            
            display_date = (datetime.now() - timedelta(days=i)).strftime('%m/%d')
            self.daily_sales_tree.insert("", "end", values=(display_date, f"{total:.2f}"))

    def refresh_monthly_sales(self):
        """Refresh monthly sales data"""
        # Clear existing data
        for item in self.monthly_sales_tree.get_children():
            self.monthly_sales_tree.delete(item)

        # Get last 6 months of sales
        for i in range(5, -1, -1):
            date = datetime.now() - timedelta(days=i*30)
            month_str = date.strftime('%Y-%m')
            sales_data = self.db.get_monthly_sales(month_str)
            total = sum(row[3] for row in sales_data) if sales_data else 0
            
            display_month = date.strftime('%b %Y')
            self.monthly_sales_tree.insert("", "end", values=(display_month, f"{total:.2f}"))

    def refresh_yearly_sales(self):
        """Refresh yearly product sales data"""
        # Clear existing data
        for item in self.yearly_sales_tree.get_children():
            self.yearly_sales_tree.delete(item)

        # Get current year sales by product
        current_year = datetime.now().year
        yearly_sales = self.db.get_yearly_product_sales(current_year)
        
        for row in yearly_sales:
            product_name, total_qty, total_revenue = row
            self.yearly_sales_tree.insert("", "end", values=(
                product_name, total_qty, f"{total_revenue:.2f}"
            ))

    def refresh_recent_activity(self):
        """Refresh recent activity data"""
        try:
            # Recent sales
            for item in self.recent_sales_tree.get_children():
                self.recent_sales_tree.delete(item)
            
            recent_sales = self.db.get_recent_sales()
            for sale in recent_sales[:10]:  # Show last 10 sales
                _, product_name, quantity, total_price, _ = sale
                self.recent_sales_tree.insert("", "end", values=(
                    product_name, quantity, f"GH₵{total_price:.2f}"
                ))

            # Recent inventory changes
            for item in self.recent_inventory_tree.get_children():
                self.recent_inventory_tree.delete(item)
            
            recent_logs = self.db.get_inventory_logs()
            for log in recent_logs[:10]:  # Show last 10 changes
                _, product_name, change_qty, note, _ = log
                change_text = f"+{change_qty}" if change_qty > 0 else str(change_qty)
                self.recent_inventory_tree.insert("", "end", values=(
                    product_name, change_text, note or "N/A"
                ))

        except Exception as e:
            logging.error(f"Error refreshing recent activity: {str(e)}")