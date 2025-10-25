from flask import Flask, render_template, request, redirect, url_for, session, jsonify, flash
from flask_wtf.csrf import CSRFProtect
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime
import psycopg2
from psycopg2.extras import RealDictCursor
import os
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get('SESSION_SECRET', 'vedaai-secret-key-2024')
csrf = CSRFProtect(app)

def get_db_connection():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    return conn

def init_db():
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id SERIAL PRIMARY KEY,
            username VARCHAR(100) UNIQUE NOT NULL,
            email VARCHAR(150) UNIQUE NOT NULL,
            password VARCHAR(255) NOT NULL,
            is_admin BOOLEAN DEFAULT FALSE,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS categories (
            id SERIAL PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            icon VARCHAR(50)
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS products (
            id SERIAL PRIMARY KEY,
            name VARCHAR(200) NOT NULL,
            description TEXT,
            price DECIMAL(10, 2) NOT NULL,
            image_url VARCHAR(500),
            category_id INTEGER REFERENCES categories(id),
            unit VARCHAR(50),
            stock INTEGER DEFAULT 100,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS cart (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id),
            product_id INTEGER REFERENCES products(id),
            quantity INTEGER DEFAULT 1,
            added_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            UNIQUE(user_id, product_id)
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS orders (
            id SERIAL PRIMARY KEY,
            user_id INTEGER REFERENCES users(id),
            total_amount DECIMAL(10, 2) NOT NULL,
            status VARCHAR(50) DEFAULT 'pending',
            delivery_address TEXT,
            payment_method VARCHAR(50),
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    cur.execute('''
        CREATE TABLE IF NOT EXISTS order_items (
            id SERIAL PRIMARY KEY,
            order_id INTEGER REFERENCES orders(id),
            product_id INTEGER REFERENCES products(id),
            quantity INTEGER NOT NULL,
            price DECIMAL(10, 2) NOT NULL
        )
    ''')
    
    conn.commit()
    cur.close()
    conn.close()

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue', 'warning')
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            flash('Please login to continue', 'warning')
            return redirect(url_for('login'))
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute('SELECT is_admin FROM users WHERE id = %s', (session['user_id'],))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if not user or not user['is_admin']:
            flash('Admin access required', 'danger')
            return redirect(url_for('index'))
        return f(*args, **kwargs)
    return decorated_function

@app.route('/')
def index():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('SELECT * FROM categories ORDER BY name')
    categories = cur.fetchall()
    
    category_id = request.args.get('category')
    search_query = request.args.get('search', '').strip()
    
    if search_query:
        cur.execute('''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE LOWER(p.name) LIKE %s OR LOWER(p.description) LIKE %s
            ORDER BY p.name
        ''', (f'%{search_query.lower()}%', f'%{search_query.lower()}%'))
    elif category_id:
        cur.execute('''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            WHERE p.category_id = %s
            ORDER BY p.name
        ''', (category_id,))
    else:
        cur.execute('''
            SELECT p.*, c.name as category_name 
            FROM products p 
            LEFT JOIN categories c ON p.category_id = c.id
            ORDER BY p.created_at DESC
            LIMIT 50
        ''')
    
    products = cur.fetchall()
    
    cart_count = 0
    if 'user_id' in session:
        cur.execute('SELECT COALESCE(SUM(quantity), 0) as count FROM cart WHERE user_id = %s', (session['user_id'],))
        result = cur.fetchone()
        cart_count = result['count'] if result else 0
    
    cur.close()
    conn.close()
    
    return render_template('index.html', products=products, categories=categories, cart_count=cart_count, search_query=search_query)

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        if not username or not email or not password:
            flash('All fields are required', 'danger')
            return redirect(url_for('register'))
        
        conn = get_db_connection()
        cur = conn.cursor()
        
        try:
            hashed_password = generate_password_hash(password)
            cur.execute(
                'INSERT INTO users (username, email, password) VALUES (%s, %s, %s)',
                (username, email, hashed_password)
            )
            conn.commit()
            flash('Registration successful! Please login.', 'success')
            cur.close()
            conn.close()
            return redirect(url_for('login'))
        except psycopg2.IntegrityError:
            conn.rollback()
            cur.close()
            conn.close()
            flash('Username or email already exists', 'danger')
            return redirect(url_for('register'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email = request.form.get('email')
        password = request.form.get('password')
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        cur.execute('SELECT * FROM users WHERE email = %s', (email,))
        user = cur.fetchone()
        cur.close()
        conn.close()
        
        if user and check_password_hash(user['password'], password):
            session['user_id'] = user['id']
            session['username'] = user['username']
            session['is_admin'] = user['is_admin']
            flash(f'Welcome back, {user["username"]}!', 'success')
            return redirect(url_for('index'))
        else:
            flash('Invalid email or password', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('index'))

@app.route('/cart')
@login_required
def cart():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        SELECT c.id, c.quantity, p.id as product_id, p.name, p.price, p.image_url, p.unit,
               (c.quantity * p.price) as subtotal
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s
    ''', (session['user_id'],))
    
    cart_items = cur.fetchall()
    
    total = sum(item['subtotal'] for item in cart_items)
    
    cur.close()
    conn.close()
    
    return render_template('cart.html', cart_items=cart_items, total=total)

@app.route('/add-to-cart/<int:product_id>', methods=['POST'])
@login_required
def add_to_cart(product_id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    try:
        cur.execute('''
            INSERT INTO cart (user_id, product_id, quantity)
            VALUES (%s, %s, 1)
            ON CONFLICT (user_id, product_id)
            DO UPDATE SET quantity = cart.quantity + 1
        ''', (session['user_id'], product_id))
        conn.commit()
        
        cur.execute('SELECT COALESCE(SUM(quantity), 0) as count FROM cart WHERE user_id = %s', (session['user_id'],))
        result = cur.fetchone()
        cart_count = result[0] if result else 0
        
        cur.close()
        conn.close()
        
        return jsonify({'success': True, 'cart_count': cart_count})
    except Exception as e:
        conn.rollback()
        cur.close()
        conn.close()
        return jsonify({'success': False, 'error': str(e)}), 400

@app.route('/update-cart/<int:cart_id>', methods=['POST'])
@login_required
def update_cart(cart_id):
    data = request.get_json()
    quantity = data.get('quantity', 1)
    
    if quantity < 1:
        return jsonify({'success': False, 'error': 'Invalid quantity'}), 400
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute(
        'UPDATE cart SET quantity = %s WHERE id = %s AND user_id = %s',
        (quantity, cart_id, session['user_id'])
    )
    conn.commit()
    cur.close()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/remove-from-cart/<int:cart_id>', methods=['POST'])
@login_required
def remove_from_cart(cart_id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('DELETE FROM cart WHERE id = %s AND user_id = %s', (cart_id, session['user_id']))
    conn.commit()
    cur.close()
    conn.close()
    
    return jsonify({'success': True})

@app.route('/checkout', methods=['GET', 'POST'])
@login_required
def checkout():
    if request.method == 'POST':
        address = request.form.get('address')
        payment_method = request.form.get('payment_method')
        
        if not address:
            flash('Delivery address is required', 'danger')
            return redirect(url_for('checkout'))
        
        conn = get_db_connection()
        cur = conn.cursor(cursor_factory=RealDictCursor)
        
        cur.execute('''
            SELECT c.quantity, p.id as product_id, p.price
            FROM cart c
            JOIN products p ON c.product_id = p.id
            WHERE c.user_id = %s
        ''', (session['user_id'],))
        
        cart_items = cur.fetchall()
        
        if not cart_items:
            flash('Your cart is empty', 'warning')
            cur.close()
            conn.close()
            return redirect(url_for('cart'))
        
        total = sum(item['quantity'] * item['price'] for item in cart_items)
        
        cur.execute(
            'INSERT INTO orders (user_id, total_amount, delivery_address, payment_method, status) VALUES (%s, %s, %s, %s, %s) RETURNING id',
            (session['user_id'], total, address, payment_method, 'confirmed')
        )
        order_id = cur.fetchone()['id']
        
        for item in cart_items:
            cur.execute(
                'INSERT INTO order_items (order_id, product_id, quantity, price) VALUES (%s, %s, %s, %s)',
                (order_id, item['product_id'], item['quantity'], item['price'])
            )
        
        cur.execute('DELETE FROM cart WHERE user_id = %s', (session['user_id'],))
        
        conn.commit()
        cur.close()
        conn.close()
        
        flash('Order placed successfully!', 'success')
        return redirect(url_for('order_details', order_id=order_id))
    
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        SELECT c.quantity, p.name, p.price, p.unit, (c.quantity * p.price) as subtotal
        FROM cart c
        JOIN products p ON c.product_id = p.id
        WHERE c.user_id = %s
    ''', (session['user_id'],))
    
    cart_items = cur.fetchall()
    total = sum(item['subtotal'] for item in cart_items)
    
    cur.close()
    conn.close()
    
    return render_template('checkout.html', cart_items=cart_items, total=total)

@app.route('/orders')
@login_required
def orders():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        SELECT * FROM orders 
        WHERE user_id = %s 
        ORDER BY created_at DESC
    ''', (session['user_id'],))
    
    orders = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('orders.html', orders=orders)

@app.route('/order/<int:order_id>')
@login_required
def order_details(order_id):
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('SELECT * FROM orders WHERE id = %s AND user_id = %s', (order_id, session['user_id']))
    order = cur.fetchone()
    
    if not order:
        flash('Order not found', 'danger')
        cur.close()
        conn.close()
        return redirect(url_for('orders'))
    
    cur.execute('''
        SELECT oi.quantity, oi.price, p.name, p.unit
        FROM order_items oi
        JOIN products p ON oi.product_id = p.id
        WHERE oi.order_id = %s
    ''', (order_id,))
    
    items = cur.fetchall()
    cur.close()
    conn.close()
    
    return render_template('order_details.html', order=order, items=items)

@app.route('/admin')
@admin_required
def admin_dashboard():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('SELECT COUNT(*) as count FROM products')
    product_count = cur.fetchone()['count']
    
    cur.execute('SELECT COUNT(*) as count FROM orders')
    order_count = cur.fetchone()['count']
    
    cur.execute('SELECT COUNT(*) as count FROM users')
    user_count = cur.fetchone()['count']
    
    cur.execute('SELECT COALESCE(SUM(total_amount), 0) as total FROM orders WHERE status != %s', ('cancelled',))
    total_revenue = cur.fetchone()['total']
    
    cur.execute('SELECT * FROM orders ORDER BY created_at DESC LIMIT 10')
    recent_orders = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('admin/dashboard.html', 
                         product_count=product_count,
                         order_count=order_count,
                         user_count=user_count,
                         total_revenue=total_revenue,
                         recent_orders=recent_orders)

@app.route('/admin/products')
@admin_required
def admin_products():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        SELECT p.*, c.name as category_name 
        FROM products p 
        LEFT JOIN categories c ON p.category_id = c.id
        ORDER BY p.created_at DESC
    ''')
    products = cur.fetchall()
    
    cur.execute('SELECT * FROM categories ORDER BY name')
    categories = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('admin/products.html', products=products, categories=categories)

@app.route('/admin/products/add', methods=['POST'])
@admin_required
def admin_add_product():
    name = request.form.get('name')
    description = request.form.get('description')
    price = request.form.get('price')
    category_id = request.form.get('category_id')
    unit = request.form.get('unit')
    image_url = request.form.get('image_url')
    stock = request.form.get('stock', 100)
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute(
        'INSERT INTO products (name, description, price, category_id, unit, image_url, stock) VALUES (%s, %s, %s, %s, %s, %s, %s)',
        (name, description, price, category_id, unit, image_url, stock)
    )
    conn.commit()
    cur.close()
    conn.close()
    
    flash('Product added successfully', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/products/delete/<int:product_id>', methods=['POST'])
@admin_required
def admin_delete_product(product_id):
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('DELETE FROM products WHERE id = %s', (product_id,))
    conn.commit()
    cur.close()
    conn.close()
    
    flash('Product deleted successfully', 'success')
    return redirect(url_for('admin_products'))

@app.route('/admin/orders')
@admin_required
def admin_orders():
    conn = get_db_connection()
    cur = conn.cursor(cursor_factory=RealDictCursor)
    
    cur.execute('''
        SELECT o.*, u.username, u.email
        FROM orders o
        JOIN users u ON o.user_id = u.id
        ORDER BY o.created_at DESC
    ''')
    orders = cur.fetchall()
    
    cur.close()
    conn.close()
    
    return render_template('admin/orders.html', orders=orders)

@app.route('/admin/orders/update-status/<int:order_id>', methods=['POST'])
@admin_required
def admin_update_order_status(order_id):
    status = request.form.get('status')
    
    conn = get_db_connection()
    cur = conn.cursor()
    
    cur.execute('UPDATE orders SET status = %s WHERE id = %s', (status, order_id))
    conn.commit()
    cur.close()
    conn.close()
    
    flash('Order status updated', 'success')
    return redirect(url_for('admin_orders'))

if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=5000, debug=True)
