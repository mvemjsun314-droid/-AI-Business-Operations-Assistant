from database import create_tables, connect_db


def add_product():
    print("\n--- Add New Product ---")

    name = input("Enter product name: ")
    price = float(input("Enter product price: ₹"))
    quantity = int(input("Enter available quantity: "))

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "INSERT INTO products (name, price, quantity) VALUES (?, ?, ?)",
        (name, price, quantity)
    )

    connection.commit()
    connection.close()

    print("\nProduct added successfully!")


def view_products():
    print("\n--- Product Inventory ---")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT * FROM products")
    products = cursor.fetchall()

    connection.close()

    if not products:
        print("No products available.")
        return

    for product in products:
        print("-------------------------")
        print("ID:", product[0])
        print("Product:", product[1])
        print("Price: ₹", product[2])
        print("Stock:", product[3])


def check_stock():
    name = input("\nEnter product name: ")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM products WHERE LOWER(name) = LOWER(?)",
        (name,)
    )

    product = cursor.fetchone()
    connection.close()

    if product:
        print("\nProduct:", product[1])
        print("Price: ₹", product[2])
        print("Available quantity:", product[3])
    else:
        print("Product not found.")


def delete_product():

    print("\n--- Delete Product ---")

    product_id = input("Enter Product ID to delete: ")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM products WHERE id = ?",
        (product_id,)
    )

    product = cursor.fetchone()

    if product:

        print("\nProduct Found:")
        print("Name:", product[1])
        print("Price: ₹", product[2])
        print("Stock:", product[3])

        confirm = input("\nAre you sure you want to delete this product? (yes/no): ")

        if confirm.lower() == "yes":

            cursor.execute(
                "DELETE FROM products WHERE id = ?",
                (product_id,)
            )

            connection.commit()
            print("\nProduct deleted successfully!")

        else:
            print("\nDeletion cancelled.")

    else:
        print("\nProduct not found.")

    connection.close()


def update_stock():

    print("\n--- Update Product Stock ---")

    product_id = input("Enter Product ID: ")

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT name, quantity FROM products WHERE id = ?",
        (product_id,)
    )

    product = cursor.fetchone()

    if product:

        print("\nProduct:", product[0])
        print("Current Stock:", product[1])

        try:
            new_quantity = int(input("Enter new stock quantity: "))

            if new_quantity < 0:
                print("\nStock quantity cannot be negative.")

            else:
                cursor.execute(
                    "UPDATE products SET quantity = ? WHERE id = ?",
                    (new_quantity, product_id)
                )

                connection.commit()

                print("\nStock updated successfully!")
                print("Updated Quantity:", new_quantity)

        except ValueError:
            print("\nPlease enter a valid whole number.")

    else:
        print("\nProduct not found.")

    connection.close()

def inventory_summary():

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT
            COUNT(*),
            COALESCE(SUM(quantity), 0),
            COALESCE(SUM(price * quantity), 0),
            COALESCE(SUM(CASE WHEN quantity < 10 THEN 1 ELSE 0 END), 0)
        FROM products
    """)

    result = cursor.fetchone()

    total_products = result[0]
    total_units = result[1]
    inventory_value = result[2]
    low_stock_products = result[3]

    conn.close()

    print("\n========== INVENTORY SUMMARY ==========")
    print(f"Total Products       : {total_products}")
    print(f"Total Stock Units    : {total_units}")
    print(f"Total Inventory Value: Rs. {inventory_value:.2f}")
    print(f"Low Stock Products   : {low_stock_products}")
    print("=======================================")
    
def inventory_menu():

    create_tables()

    while True:

        print("\n========== INVENTORY MANAGEMENT ==========")
        print("1. Add Product")
        print("2. View Products")
        print("3. Check Stock")
        print("4. Delete Product")
        print("5. Update Stock")
        print("6. Inventory Summary")
        print("7. Exit")

        choice = input("\nEnter your choice: ")

        if choice == "1":
            add_product()

        elif choice == "2":
            view_products()

        elif choice == "3":
            check_stock()

        elif choice == "4":
            delete_product()

        elif choice == "5":
            update_stock()

        elif choice == "6":
            inventory_summary()

        elif choice == "7":
            print("Exiting Inventory Management...")
            break

        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    inventory_menu()