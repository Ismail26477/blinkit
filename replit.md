# VedaAI - Quick Commerce Platform

## Overview
VedaAI is a Blinkit-inspired quick commerce grocery delivery web application built with Python Flask. The platform enables users to browse products, add items to cart, and place orders for quick delivery.

## Current State
- **Status**: MVP Complete
- **Last Updated**: October 25, 2025
- **Technology Stack**: Python Flask, PostgreSQL, HTML, CSS, JavaScript

## Features Implemented
1. **User Authentication**
   - User registration and login
   - Session-based authentication
   - Password hashing with werkzeug

2. **Product Catalog**
   - 8 product categories (Vegetables, Fruits, Dairy, Snacks, Beverages, Bakery, Household, Personal Care)
   - 35+ sample products with images
   - Search and filter by category
   - Product details with pricing and units

3. **Shopping Cart**
   - Add/remove items
   - Update quantities
   - Real-time cart count updates
   - Persistent cart storage

4. **Order Management**
   - Checkout process with delivery address
   - Multiple payment options (Cash on Delivery, UPI, Card)
   - Order history
   - Order status tracking

5. **Admin Panel**
   - Dashboard with statistics
   - Product management (add/delete)
   - Order management with status updates
   - User analytics

6. **UI/UX**
   - Blinkit-inspired green theme
   - Responsive design for mobile and desktop
   - Quick-add buttons similar to Blinkit
   - Category-based navigation

## Project Architecture

### Database Schema
- **users**: User accounts with admin flag
- **categories**: Product categories
- **products**: Product catalog
- **cart**: Shopping cart items
- **orders**: Order records
- **order_items**: Order line items

### File Structure
```
├── app.py                 # Main Flask application
├── seed_data.py          # Database seeding script
├── templates/            # HTML templates
│   ├── base.html
│   ├── index.html
│   ├── login.html
│   ├── register.html
│   ├── cart.html
│   ├── checkout.html
│   ├── orders.html
│   ├── order_details.html
│   └── admin/
│       ├── dashboard.html
│       ├── products.html
│       └── orders.html
├── static/
│   ├── css/
│   │   └── style.css
│   └── js/
│       └── main.js
└── replit.md
```

## Admin Access
- **Email**: admin@vedaai.com
- **Password**: admin123

## Environment Variables
- `DATABASE_URL`: PostgreSQL connection string
- `SESSION_SECRET`: Flask session secret key

## Recent Changes
- October 25, 2025: Initial MVP implementation with all core features
