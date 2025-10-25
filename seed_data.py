import psycopg2
import os

def seed_database():
    conn = psycopg2.connect(os.environ['DATABASE_URL'])
    cur = conn.cursor()
    
    cur.execute('SELECT COUNT(*) FROM categories')
    if cur.fetchone()[0] == 0:
        categories = [
            ('Vegetables', '🥬'),
            ('Fruits', '🍎'),
            ('Dairy', '🥛'),
            ('Snacks', '🍿'),
            ('Beverages', '🥤'),
            ('Bakery', '🍞'),
            ('Household', '🧹'),
            ('Personal Care', '🧴')
        ]
        
        cur.executemany('INSERT INTO categories (name, icon) VALUES (%s, %s)', categories)
        print("Categories added!")
    
    cur.execute('SELECT COUNT(*) FROM products')
    if cur.fetchone()[0] == 0:
        products = [
            ('Fresh Tomatoes', 'Farm fresh red tomatoes', 45.00, 'https://images.unsplash.com/photo-1546094096-0df4bcaaa337?w=400', 1, '1 kg'),
            ('Green Capsicum', 'Fresh green bell peppers', 60.00, 'https://images.unsplash.com/photo-1563565375-f3fdfdbefa83?w=400', 1, '500 g'),
            ('Onions', 'Fresh onions for daily cooking', 35.00, 'https://images.unsplash.com/photo-1587049352846-4a222e784e38?w=400', 1, '1 kg'),
            ('Potatoes', 'Quality potatoes', 30.00, 'https://images.unsplash.com/photo-1518977676601-b53f82aba655?w=400', 1, '1 kg'),
            ('Spinach', 'Fresh green spinach', 25.00, 'https://images.unsplash.com/photo-1576045057995-568f588f82fb?w=400', 1, '250 g'),
            ('Carrots', 'Fresh orange carrots', 40.00, 'https://images.unsplash.com/photo-1598170845058-32b9d6a5da37?w=400', 1, '500 g'),
            
            ('Bananas', 'Fresh yellow bananas', 50.00, 'https://images.unsplash.com/photo-1603833665858-e61d17a86224?w=400', 2, '1 dozen'),
            ('Apples', 'Crisp red apples', 180.00, 'https://images.unsplash.com/photo-1560806887-1e4cd0b6cbd6?w=400', 2, '1 kg'),
            ('Oranges', 'Juicy fresh oranges', 90.00, 'https://images.unsplash.com/photo-1582979512210-99b6a53386f9?w=400', 2, '1 kg'),
            ('Mangoes', 'Sweet alphonso mangoes', 200.00, 'https://images.unsplash.com/photo-1553279768-865429fa0078?w=400', 2, '1 kg'),
            ('Grapes', 'Fresh green grapes', 120.00, 'https://images.unsplash.com/photo-1599819177331-6d6e0b9f265a?w=400', 2, '500 g'),
            ('Watermelon', 'Sweet red watermelon', 40.00, 'https://images.unsplash.com/photo-1589984662646-e7b2e4962f18?w=400', 2, '1 piece'),
            
            ('Fresh Milk', 'Full cream fresh milk', 60.00, 'https://images.unsplash.com/photo-1550583724-b2692b85b150?w=400', 3, '1 L'),
            ('Curd', 'Fresh creamy curd', 50.00, 'https://images.unsplash.com/photo-1628088062854-d1870b4553da?w=400', 3, '500 g'),
            ('Paneer', 'Fresh cottage cheese', 90.00, 'https://images.unsplash.com/photo-1631452180519-c014fe946bc7?w=400', 3, '200 g'),
            ('Butter', 'Creamy white butter', 55.00, 'https://images.unsplash.com/photo-1589985270826-4b7bb135bc9d?w=400', 3, '100 g'),
            ('Cheese Slices', 'Processed cheese slices', 120.00, 'https://images.unsplash.com/photo-1618164436241-4473940d1f5c?w=400', 3, '200 g'),
            
            ('Lays Chips', 'Classic salted potato chips', 20.00, 'https://images.unsplash.com/photo-1566478989037-eec170784d0b?w=400', 4, '50 g'),
            ('Kurkure', 'Crunchy masala munch', 20.00, 'https://images.unsplash.com/photo-1613919435635-f38e1ed49136?w=400', 4, '60 g'),
            ('Biscuits', 'Parle-G glucose biscuits', 10.00, 'https://images.unsplash.com/photo-1558961363-fa8fdf82db35?w=400', 4, '100 g'),
            ('Cookies', 'Chocolate chip cookies', 50.00, 'https://images.unsplash.com/photo-1499636136210-6f4ee915583e?w=400', 4, '150 g'),
            ('Namkeen', 'Mixed namkeen snacks', 40.00, 'https://images.unsplash.com/photo-1621939514649-280e2ee25f60?w=400', 4, '200 g'),
            
            ('Coca Cola', 'Chilled soft drink', 40.00, 'https://images.unsplash.com/photo-1554866585-cd94860890b7?w=400', 5, '750 ml'),
            ('Orange Juice', 'Fresh orange juice', 80.00, 'https://images.unsplash.com/photo-1600271886742-f049cd451bba?w=400', 5, '1 L'),
            ('Water Bottle', 'Packaged drinking water', 20.00, 'https://images.unsplash.com/photo-1548839140-29a749e1cf4d?w=400', 5, '1 L'),
            ('Tea', 'Premium tea leaves', 150.00, 'https://images.unsplash.com/photo-1576092768241-dec231879fc3?w=400', 5, '250 g'),
            ('Coffee', 'Instant coffee powder', 180.00, 'https://images.unsplash.com/photo-1497935586351-b67a49e012bf?w=400', 5, '100 g'),
            
            ('Bread', 'Fresh white bread', 35.00, 'https://images.unsplash.com/photo-1509440159596-0249088772ff?w=400', 6, '400 g'),
            ('Pav', 'Soft pav buns', 20.00, 'https://images.unsplash.com/photo-1586444248902-2f64eddc13df?w=400', 6, '6 pieces'),
            ('Cake', 'Vanilla sponge cake', 250.00, 'https://images.unsplash.com/photo-1578985545062-69928b1d9587?w=400', 6, '500 g'),
            
            ('Dish Soap', 'Liquid dishwashing soap', 120.00, 'https://images.unsplash.com/photo-1631889992960-2f760f3c6c8d?w=400', 7, '500 ml'),
            ('Detergent', 'Washing powder', 180.00, 'https://images.unsplash.com/photo-1610557892470-55d9e80c0bce?w=400', 7, '1 kg'),
            ('Floor Cleaner', 'Disinfectant floor cleaner', 150.00, 'https://images.unsplash.com/photo-1585421514738-01798e348b17?w=400', 7, '1 L'),
            
            ('Shampoo', 'Hair care shampoo', 200.00, 'https://images.unsplash.com/photo-1535585209827-a15fcdbc4c2d?w=400', 8, '340 ml'),
            ('Toothpaste', 'Fresh mint toothpaste', 80.00, 'https://images.unsplash.com/photo-1622372738946-62e02505feb3?w=400', 8, '150 g'),
            ('Soap', 'Bath soap bar', 35.00, 'https://images.unsplash.com/photo-1600857062241-98e5e6f7c1ec?w=400', 8, '100 g'),
            ('Hand Wash', 'Liquid hand wash', 90.00, 'https://images.unsplash.com/photo-1584305574115-2a933c7e9934?w=400', 8, '250 ml')
        ]
        
        cur.executemany(
            'INSERT INTO products (name, description, price, image_url, category_id, unit) VALUES (%s, %s, %s, %s, %s, %s)',
            products
        )
        print(f"Added {len(products)} products!")
    
    cur.execute('SELECT COUNT(*) FROM users WHERE is_admin = TRUE')
    if cur.fetchone()[0] == 0:
        from werkzeug.security import generate_password_hash
        admin_password = generate_password_hash('admin123')
        cur.execute(
            'INSERT INTO users (username, email, password, is_admin) VALUES (%s, %s, %s, %s)',
            ('admin', 'admin@vedaai.com', admin_password, True)
        )
        print("Admin user created (admin@vedaai.com / admin123)")
    
    conn.commit()
    cur.close()
    conn.close()
    print("Database seeded successfully!")

if __name__ == '__main__':
    seed_database()
