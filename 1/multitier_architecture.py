# Зертханалық жұмыс 1 - Көпдеңгейлі архитектура
# UI қабаты + Бизнес-логика + Дерекқор

import sqlite3
import json
from datetime import datetime

# ======= ДЕРЕКҚОР ҚАБАТЫ (Data Layer) =======
class DatabaseLayer:
    """Дерекқормен жұмыс істейтін қабат"""
    
    def __init__(self, db_name='multitier_app.db'):
        self.db_name = db_name
        self.init_database()
        
    def init_database(self):
        """Дерекқорды бастапқы қалпына келтіру"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
        ''')
        
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                price REAL NOT NULL,
                stock INTEGER NOT NULL
            )
        ''')
        
        conn.commit()
        conn.close()
        print("[ДЕРЕКҚОР] Инициализацияланды")
        
    def execute_query(self, query, params=()):
        """SQL сұранысын орындау"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        cursor.execute(query, params)
        conn.commit()
        result = cursor.fetchall()
        conn.close()
        return result
        
    def create_user(self, username, email):
        """Жаңа қолданушы қосу"""
        query = "INSERT INTO users (username, email, created_at) VALUES (?, ?, ?)"
        timestamp = datetime.now().isoformat()
        self.execute_query(query, (username, email, timestamp))
        
    def get_all_users(self):
        """Барлық қолданушыларды алу"""
        query = "SELECT * FROM users"
        return self.execute_query(query)
        
    def create_product(self, name, price, stock):
        """Жаңа өнім қосу"""
        query = "INSERT INTO products (name, price, stock) VALUES (?, ?, ?)"
        self.execute_query(query, (name, price, stock))
        
    def get_all_products(self):
        """Барлық өнімдерді алу"""
        query = "SELECT * FROM products"
        return self.execute_query(query)


# ======= БИЗНЕС-ЛОГИКА ҚАБАТЫ (Business Logic Layer) =======
class BusinessLogicLayer:
    """Бизнес-логикасын өңдейтін қабат"""
    
    def __init__(self, db_layer):
        self.db = db_layer
        
    def register_user(self, username, email):
        """Қолданушыны тіркеу - валидациямен"""
        # Валидация
        if not username or len(username) < 3:
            return {"success": False, "error": "Қолданушы аты кем дегенде 3 таңбадан тұруы керек"}
            
        if '@' not in email:
            return {"success": False, "error": "Email қате форматта"}
            
        try:
            self.db.create_user(username, email)
            return {"success": True, "message": f"Қолданушы '{username}' тіркелді"}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    def add_product(self, name, price, stock):
        """Өнім қосу - валидациямен"""
        # Валидация
        if not name:
            return {"success": False, "error": "Өнім атауы бос болмауы керек"}
            
        if price <= 0:
            return {"success": False, "error": "Баға оң сан болуы керек"}
            
        if stock < 0:
            return {"success": False, "error": "Қор теріс болмауы керек"}
            
        try:
            self.db.create_product(name, price, stock)
            return {"success": True, "message": f"Өнім '{name}' қосылды"}
        except Exception as e:
            return {"success": False, "error": str(e)}
            
    def get_user_report(self):
        """Қолданушылар туралы есеп"""
        users = self.db.get_all_users()
        return {
            "total_users": len(users),
            "users": [
                {"id": u[0], "username": u[1], "email": u[2], "created": u[3]}
                for u in users
            ]
        }
        
    def get_product_report(self):
        """Өнімдер туралы есеп"""
        products = self.db.get_all_products()
        total_value = sum(p[2] * p[3] for p in products)  # price * stock
        
        return {
            "total_products": len(products),
            "total_inventory_value": total_value,
            "products": [
                {"id": p[0], "name": p[1], "price": p[2], "stock": p[3]}
                for p in products
            ]
        }


# ======= КӨРІНІС ҚАБАТЫ (Presentation/UI Layer) =======
class PresentationLayer:
    """Қолданушы интерфейсі қабаты (CLI)"""
    
    def __init__(self, business_logic):
        self.bl = business_logic
        
    def show_menu(self):
        """Негізгі меню"""
        print("\n" + "="*50)
        print("КӨПДЕҢГЕЙЛІ АРХИТЕКТУРА - ДЕМО ҚОСЫМША")
        print("="*50)
        print("1. Жаңа қолданушы тіркеу")
        print("2. Барлық қолданушыларды көру")
        print("3. Жаңа өнім қосу")
        print("4. Барлық өнімдерді көру")
        print("5. Қолданушылар есебі")
        print("6. Өнімдер есебі")
        print("0. Шығу")
        print("="*50)
        
    def run(self):
        """Қосымшаны іске қосу"""
        while True:
            self.show_menu()
            choice = input("\nТаңдауыңыз: ")
            
            if choice == '1':
                username = input("Қолданушы аты: ")
                email = input("Email: ")
                result = self.bl.register_user(username, email)
                self.display_result(result)
                
            elif choice == '2':
                report = self.bl.get_user_report()
                print(f"\nБарлығы қолданушылар: {report['total_users']}")
                for user in report['users']:
                    print(f"  - {user['username']} ({user['email']}) - {user['created']}")
                    
            elif choice == '3':
                name = input("Өнім атауы: ")
                try:
                    price = float(input("Бағасы: "))
                    stock = int(input("Қор саны: "))
                    result = self.bl.add_product(name, price, stock)
                    self.display_result(result)
                except ValueError:
                    print("ҚАТЕ: Баға немесе қор саны қате форматта")
                    
            elif choice == '4':
                report = self.bl.get_product_report()
                print(f"\nБарлығы өнімдер: {report['total_products']}")
                for product in report['products']:
                    print(f"  - {product['name']}: ${product['price']} (Қор: {product['stock']})")
                    
            elif choice == '5':
                report = self.bl.get_user_report()
                print("\n" + json.dumps(report, indent=2, ensure_ascii=False))
                
            elif choice == '6':
                report = self.bl.get_product_report()
                print("\n" + json.dumps(report, indent=2, ensure_ascii=False))
                
            elif choice == '0':
                print("Қоштасу!")
                break
                
            else:
                print("Қате таңдау!")
                
    def display_result(self, result):
        """Нәтижені көрсету"""
        if result['success']:
            print(f"✓ {result['message']}")
        else:
            print(f"✗ ҚАТЕ: {result['error']}")


# ======= НЕГІЗГІ БАҒДАРЛАМА =======
if __name__ == "__main__":
    # Қабаттарды құру
    db_layer = DatabaseLayer()
    business_layer = BusinessLogicLayer(db_layer)
    ui_layer = PresentationLayer(business_layer)
    
    print("Көпдеңгейлі архитектура:")
    print("  1. Дерекқор қабаты (SQLite)")
    print("  2. Бизнес-логика қабаты")
    print("  3. Көрініс қабаты (CLI)")
    
    # Қосымшаны іске қосу
    ui_layer.run()

