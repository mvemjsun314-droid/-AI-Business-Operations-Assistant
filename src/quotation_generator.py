from database import connect_db
from datetime import datetime


def create_quotation_tables():
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quotations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            customer_name TEXT NOT NULL,
            customer_email TEXT,
            subtotal REAL NOT NULL,
            gst REAL NOT NULL,
            total REAL NOT NULL,
            created_at TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS quotation_items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            quotation_id INTEGER,
            product_name TEXT NOT NULL,
            price REAL NOT NULL,
            quantity INTEGER NOT NULL,
            amount REAL NOT NULL,
            FOREIGN KEY (quotation_id) REFERENCES quotations(id)
        )
    """)

    connection.commit()
    connection.close()


def get_product(name):
    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT name, price, quantity FROM products WHERE LOWER(name) = LOWER(?)",
        (name,)
    )

    product = cursor.fetchone()
    connection.close()

    return product


def generate_quotation():

    print("\n========== CREATE CUSTOMER QUOTATION ==========")

    customer_name = input("Customer name: ")
    customer_email = input("Customer email: ")

    items = []

    while True:

        product_name = input("\nEnter product name: ")
        product = get_product(product_name)

        if not product:
            print("Product not found. Please try again.")
            continue

        name, price, stock = product

        print("Product:", name)
        print("Price: ₹", price)
        print("Available stock:", stock)

        quantity = int(input("Enter required quantity: "))

        if quantity <= 0:
            print("Quantity must be greater than zero.")
            continue

        if quantity > stock:
            print("Insufficient stock. Available:", stock)
            continue

        amount = price * quantity

        items.append({
            "name": name,
            "price": price,
            "quantity": quantity,
            "amount": amount
        })

        print("Product added to quotation!")

        more = input("\nAdd another product? (yes/no): ").lower()

        if more != "yes":
            break

    if not items:
        print("No products added. Quotation cancelled.")
        return

    subtotal = sum(item["amount"] for item in items)
    gst = subtotal * 0.18
    total = subtotal + gst

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        INSERT INTO quotations
        (customer_name, customer_email, subtotal, gst, total, created_at)
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        customer_name,
        customer_email,
        subtotal,
        gst,
        total,
        datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    ))

    quotation_id = cursor.lastrowid

    for item in items:
        cursor.execute("""
            INSERT INTO quotation_items
            (quotation_id, product_name, price, quantity, amount)
            VALUES (?, ?, ?, ?, ?)
        """, (
            quotation_id,
            item["name"],
            item["price"],
            item["quantity"],
            item["amount"]
        ))

    connection.commit()
    connection.close()

    print("\n========== QUOTATION SUMMARY ==========")
    print("Quotation ID:", quotation_id)
    print("Customer:", customer_name)

    for item in items:
        print(
            f'{item["name"]} | ₹{item["price"]:.2f} '
            f'x {item["quantity"]} = ₹{item["amount"]:.2f}'
        )

    print("---------------------------------------")
    print(f"Subtotal: ₹{subtotal:.2f}")
    print(f"GST (18%): ₹{gst:.2f}")
    print(f"Grand Total: ₹{total:.2f}")
    print("---------------------------------------")

    print("Quotation saved successfully!")

def view_quotation_history():

    print("\n========== QUOTATION HISTORY ==========")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, customer_name, customer_email,
               subtotal, gst, total, created_at
        FROM quotations
        ORDER BY id DESC
    """)

    quotations = cursor.fetchall()
    connection.close()

    if not quotations:
        print("\nNo quotations found.")
        return

    for q in quotations:

        print("\n---------------------------------------")
        print("Quotation ID:", q[0])
        print("Customer:", q[1])
        print("Email:", q[2])
        print(f"Subtotal: ₹{q[3]:.2f}")
        print(f"GST: ₹{q[4]:.2f}")
        print(f"Grand Total: ₹{q[5]:.2f}")
        print("Date:", q[6])

    print("---------------------------------------")

def search_quotation():

    print("\n========== SEARCH QUOTATION ==========")

    customer_name = input("Enter customer name: ")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT id, customer_name, customer_email,
               subtotal, gst, total, created_at
        FROM quotations
        WHERE LOWER(customer_name) LIKE LOWER(?)
        ORDER BY id DESC
    """, (f"%{customer_name}%",))

    quotations = cursor.fetchall()
    connection.close()

    if not quotations:
        print("\nNo quotations found for this customer.")
        return

    for q in quotations:

        print("\n-----------------------------------")
        print("Quotation ID:", q[0])
        print("Customer:", q[1])
        print("Email:", q[2])
        print(f"Subtotal: ₹{q[3]:.2f}")
        print(f"GST: ₹{q[4]:.2f}")
        print(f"Grand Total: ₹{q[5]:.2f}")
        print("Date:", q[6])

    print("-----------------------------------")

def quotation_menu():

    create_quotation_tables()

    while True:

        print("\n========== QUOTATION GENERATOR ==========")
        print("1. Generate New Quotation")
        print("2. View Quotation History")
        print("3. Search Quotation by Customer")
        print("4. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            generate_quotation()

        elif choice == "2":
            view_quotation_history()

        elif choice == "3":
            search_quotation()

        elif choice == "4":
            print("Exiting Quotation Generator...")
            break

        else:
            print("Invalid choice.")