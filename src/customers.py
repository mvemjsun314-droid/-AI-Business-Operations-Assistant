from database import connect_db


def create_customer_table():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS customers (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE,
            phone TEXT,
            created_at TEXT NOT NULL
        )
    """)

    connection.commit()
    connection.close()


def add_customer():

    print("\n========== ADD NEW CUSTOMER ==========")

    name = input("Customer Name: ").strip()
    email = input("Customer Email: ").strip()
    phone = input("Customer Phone: ").strip()

    if not name:
        print("Customer name cannot be empty.")
        return

    connection = connect_db()
    cursor = connection.cursor()

    try:
        from datetime import datetime

        cursor.execute("""
            INSERT INTO customers (name, email, phone, created_at)
            VALUES (?, ?, ?, ?)
        """, (
            name,
            email if email else None,
            phone,
            datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        ))

        connection.commit()
        print("\nCustomer added successfully!")

    except Exception as e:
        print("\nUnable to add customer:", e)

    finally:
        connection.close()


def view_customers():

    print("\n========== CUSTOMER LIST ==========")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM customers ORDER BY id DESC")
    customers = cursor.fetchall()

    connection.close()

    if not customers:
        print("\nNo customers registered.")
        return

    for customer in customers:

        print("\n--------------------------------")
        print("Customer ID:", customer[0])
        print("Name:", customer[1])
        print("Email:", customer[2])
        print("Phone:", customer[3])
        print("Registered:", customer[4])

    print("--------------------------------")

def search_customer():

    print("\n========== SEARCH CUSTOMER ==========")

    search = input("Enter customer name, email or phone: ").strip()

    if not search:
        print("Please enter a search value.")
        return

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("""
        SELECT * FROM customers
        WHERE name LIKE ?
        OR email LIKE ?
        OR phone LIKE ?
    """, (
        f"%{search}%",
        f"%{search}%",
        f"%{search}%"
    ))

    customers = cursor.fetchall()
    connection.close()

    if not customers:
        print("\nNo matching customer found.")
        return

    print("\n========== SEARCH RESULTS ==========")

    for customer in customers:

        print("\n--------------------------------")
        print("Customer ID:", customer[0])
        print("Name:", customer[1])
        print("Email:", customer[2])
        print("Phone:", customer[3])
        print("Registered:", customer[4])

    print("--------------------------------")

def update_customer():

    print("\n========== UPDATE CUSTOMER ==========")

    customer_id = input("Enter Customer ID: ").strip()

    if not customer_id.isdigit():
        print("Please enter a valid Customer ID.")
        return

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM customers WHERE id = ?",
        (int(customer_id),)
    )

    customer = cursor.fetchone()

    if not customer:
        print("\nCustomer not found.")
        connection.close()
        return

    print("\nCurrent Customer Details:")
    print("Name:", customer[1])
    print("Email:", customer[2])
    print("Phone:", customer[3])

    print("\nEnter new details (press Enter to keep existing value).")

    name = input("New Name: ").strip() or customer[1]
    email = input("New Email: ").strip() or customer[2]
    phone = input("New Phone: ").strip() or customer[3]

    try:
        cursor.execute("""
            UPDATE customers
            SET name = ?, email = ?, phone = ?
            WHERE id = ?
        """, (name, email, phone, int(customer_id)))

        connection.commit()
        print("\nCustomer details updated successfully!")

    except Exception as e:
        print("\nUnable to update customer:", e)

    finally:
        connection.close()

def delete_customer():

    print("\n========== DELETE CUSTOMER ==========")

    customer_id = input("Enter Customer ID to delete: ").strip()

    if not customer_id.isdigit():
        print("Please enter a valid Customer ID.")
        return

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM customers WHERE id = ?",
        (int(customer_id),)
    )

    customer = cursor.fetchone()

    if not customer:
        print("\nCustomer not found.")
        connection.close()
        return

    print("\nCustomer Details:")
    print("Name:", customer[1])
    print("Email:", customer[2])
    print("Phone:", customer[3])

    confirm = input("\nAre you sure you want to delete this customer? (yes/no): ").strip().lower()

    if confirm == "yes":

        cursor.execute(
            "DELETE FROM customers WHERE id = ?",
            (int(customer_id),)
        )

        connection.commit()
        print("\nCustomer deleted successfully!")

    else:
        print("\nDeletion cancelled.")

    connection.close()

if __name__ == "__main__":

    create_customer_table()

    while True:

        print("\n========== CUSTOMER MANAGEMENT ==========")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Search Customer")
        print("4. Update Customer")
        print("5. Delete Customer")
        print("6. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_customer()

        elif choice == "2":
            view_customers()

        elif choice == "3":
            search_customer()

        elif choice == "4":
            update_customer()

        elif choice == "5":
            delete_customer()

        elif choice == "6":
            print("Exiting Customer Management...")
            break

        else:
            print("Invalid choice. Try again.")

def customer_menu():

    create_customer_table()

    while True:

        print("\n========== CUSTOMER MANAGEMENT ==========")
        print("1. Add Customer")
        print("2. View Customers")
        print("3. Search Customer")
        print("4. Update Customer")
        print("5. Delete Customer")
        print("6. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_customer()

        elif choice == "2":
            view_customers()

        elif choice == "3":
            search_customer()

        elif choice == "4":
            update_customer()

        elif choice == "5":
            delete_customer()

        elif choice == "6":
            print("Returning to Main Menu...")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    customer_menu()