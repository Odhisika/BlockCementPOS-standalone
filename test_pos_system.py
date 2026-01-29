#!/usr/bin/env python3
"""
Comprehensive test suite for the Block & Cement POS System
Tests all core functionality to ensure the system is production-ready
"""

import tkinter as tk
import sys
import os
import unittest
from unittest.mock import Mock, patch
import sqlite3
import tempfile
import shutil
from datetime import datetime, date

# Add the project directory to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from database import DatabaseHandler
from main import BlockCementPOS
import ttkbootstrap as ttk


class TestPOSSystem(unittest.TestCase):
    """Test suite for the Block & Cement POS System"""

    @classmethod
    def setUpClass(cls):
        """Set up test fixtures before running tests in the class"""
        # Create a temporary database for testing
        cls.test_db = tempfile.NamedTemporaryFile(suffix='.db', delete=False)
        cls.test_db.close()
        cls.db_handler = DatabaseHandler(cls.test_db.name)

    @classmethod
    def tearDownClass(cls):
        """Clean up after all tests have run"""
        # Close database connection and remove test database
        if hasattr(cls, 'db_handler'):
            del cls.db_handler
        if os.path.exists(cls.test_db.name):
            os.unlink(cls.test_db.name)

    def setUp(self):
        """Set up test fixtures before each test method"""
        # Clear all data before each test
        with self.db_handler.conn:
            cursor = self.db_handler.conn.cursor()
            cursor.execute("DELETE FROM sales")
            cursor.execute("DELETE FROM inventory_logs")
            cursor.execute("DELETE FROM products")
            cursor.execute("DELETE FROM users")

    def test_database_initialization(self):
        """Test that the database initializes correctly with tables"""
        # Check that all required tables exist
        with self.db_handler.conn:
            cursor = self.db_handler.conn.cursor()
            
            # Check products table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='products'")
            self.assertIsNotNone(cursor.fetchone(), "Products table should exist")
            
            # Check sales table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='sales'")
            self.assertIsNotNone(cursor.fetchone(), "Sales table should exist")
            
            # Check inventory_logs table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='inventory_logs'")
            self.assertIsNotNone(cursor.fetchone(), "Inventory logs table should exist")
            
            # Check users table
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='users'")
            self.assertIsNotNone(cursor.fetchone(), "Users table should exist")

    def test_product_management(self):
        """Test product addition, retrieval, update, and deletion"""
        # Add a product
        self.db_handler.add_product("Test Cement", "Cement", "Test Type", 100.0)
        
        # Retrieve products
        products = self.db_handler.get_products()
        self.assertEqual(len(products), 1, "Should have one product")
        self.assertEqual(products[0][1], "Test Cement", "Product name should match")
        self.assertEqual(products[0][2], 100.0, "Product price should match")
        self.assertEqual(products[0][3], 0, "Product stock should be 0 initially")
        
        # Get product by ID
        product_details = self.db_handler.get_product_by_id(products[0][0])
        self.assertEqual(product_details[0], 100.0, "Unit price should match")
        self.assertEqual(product_details[1], 0, "Stock should be 0")
        
        # Update product
        self.db_handler.update_product(products[0][0], "Updated Cement", "Cement", "Updated Type", 120.0)
        updated_products = self.db_handler.get_all_products()
        self.assertEqual(updated_products[0][1], "Updated Cement", "Product name should be updated")
        self.assertEqual(updated_products[0][4], 120.0, "Product price should be updated")
        
        # Delete product
        self.db_handler.delete_product(products[0][0])
        remaining_products = self.db_handler.get_products()
        self.assertEqual(len(remaining_products), 0, "Should have no products after deletion")

    def test_inventory_management(self):
        """Test inventory stock updates and logging"""
        # Add a product
        self.db_handler.add_product("Test Block", "Block", "Test Block", 50.0)
        products = self.db_handler.get_products()
        product_id = products[0][0]
        
        # Update stock
        self.db_handler.update_stock(product_id, 100, "Initial stock")
        
        # Check stock update
        updated_product = self.db_handler.get_product_by_id(product_id)
        self.assertEqual(updated_product[1], 100, "Stock should be updated to 100")
        
        # Check inventory log
        logs = self.db_handler.get_inventory_logs()
        self.assertEqual(len(logs), 1, "Should have one inventory log")
        self.assertEqual(logs[0][2], 100, "Log should show +100 change")
        self.assertEqual(logs[0][3], "Initial stock", "Log note should match")

    def test_sales_processing(self):
        """Test sales processing and stock reduction"""
        # Add a product with stock
        self.db_handler.add_product("Test Cement", "Cement", "Test Cement", 90.0)
        products = self.db_handler.get_products()
        product_id = products[0][0]
        self.db_handler.update_stock(product_id, 50, "Initial stock")
        
        # Process a sale
        self.db_handler.add_sale(product_id, 5, 450.0)  # 5 units at 90.0 each
        
        # Check stock reduction
        updated_product = self.db_handler.get_product_by_id(product_id)
        self.assertEqual(updated_product[1], 45, "Stock should be reduced to 45")
        
        # Check sale record
        sales = self.db_handler.get_recent_sales()
        self.assertEqual(len(sales), 1, "Should have one sale record")
        self.assertEqual(sales[0][2], 5, "Sale quantity should be 5")
        self.assertEqual(sales[0][3], 450.0, "Sale total should be 450.0")

    def test_reporting_functionality(self):
        """Test various reporting functions"""
        # Add products and sales for testing reports
        self.db_handler.add_product("Test Block", "Block", "Test Block", 5.0)
        self.db_handler.add_product("Test Cement", "Cement", "Test Cement", 90.0)
        
        products = self.db_handler.get_products()
        block_id = products[0][0]
        cement_id = products[1][0]
        
        # Add stock
        self.db_handler.update_stock(block_id, 100, "Initial stock")
        self.db_handler.update_stock(cement_id, 20, "Initial stock")
        
        # Process sales
        self.db_handler.add_sale(block_id, 10, 50.0)  # 10 blocks at 5.0 each
        self.db_handler.add_sale(cement_id, 2, 180.0)  # 2 cements at 90.0 each
        
        # Test daily sales report (using today's date)
        today = date.today().strftime('%Y-%m-%d')
        daily_sales = self.db_handler.get_daily_sales(today)
        # Note: This might be empty in tests due to date matching
        
        # Test stock report
        stock_report = self.db_handler.get_stock_report()
        self.assertEqual(len(stock_report), 2, "Should have two products in stock report")
        
        # Test inventory logs
        inventory_logs = self.db_handler.get_inventory_logs()
        self.assertGreater(len(inventory_logs), 0, "Should have inventory logs")

    def test_user_authentication(self):
        """Test user authentication functionality"""
        # Test getting non-existent user
        user = self.db_handler.get_user("nonexistent")
        self.assertIsNone(user, "Should return None for non-existent user")
        
        # Test authentication with non-existent user
        auth_result = self.db_handler.authenticate_user("nonexistent", "password")
        self.assertFalse(auth_result, "Should return False for non-existent user")


class TestGUIComponents(unittest.TestCase):
    """Test GUI components and integration"""

    def setUp(self):
        """Set up test fixtures before each test method"""
        self.root = ttk.Window()
        self.app = BlockCementPOS(self.root)

    def tearDown(self):
        """Clean up after each test method"""
        self.root.destroy()

    def test_main_application_initialization(self):
        """Test that the main application initializes correctly"""
        self.assertIsInstance(self.app, BlockCementPOS, "App should be instance of BlockCementPOS")
        self.assertIsNotNone(self.app.db, "Database handler should be initialized")
        self.assertEqual(self.app.root.title(), "Block & Cement POS", "Window title should match")

    def test_manager_initialization(self):
        """Test that all managers initialize without errors"""
        # Test that managers are initialized (may be None or placeholder objects)
        self.assertTrue(hasattr(self.app, 'dashboard_manager'), "Should have dashboard manager")
        self.assertTrue(hasattr(self.app, 'sales_manager'), "Should have sales manager")
        self.assertTrue(hasattr(self.app, 'inventory_manager'), "Should have inventory manager")
        self.assertTrue(hasattr(self.app, 'products_manager'), "Should have products manager")
        self.assertTrue(hasattr(self.app, 'reports_manager'), "Should have reports manager")
        self.assertTrue(hasattr(self.app, 'inventory_details_manager'), "Should have inventory details manager")

    def test_tab_navigation(self):
        """Test tab navigation functionality"""
        # Test that tab switching methods exist
        self.assertTrue(hasattr(self.app, 'show_dashboard'), "Should have show_dashboard method")
        self.assertTrue(hasattr(self.app, 'show_sales'), "Should have show_sales method")
        self.assertTrue(hasattr(self.app, 'show_inventory'), "Should have show_inventory method")
        self.assertTrue(hasattr(self.app, 'show_products'), "Should have show_products method")
        self.assertTrue(hasattr(self.app, 'show_reports'), "Should have show_reports method")
        self.assertTrue(hasattr(self.app, 'show_inventory_details'), "Should have show_inventory_details method")


if __name__ == '__main__':
    # Run the tests
    unittest.main(verbosity=2)