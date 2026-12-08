from database import connect_db


def check_low_stock():

    print("\n========== LOW STOCK ALERT SYSTEM ==========")

    conn = connect_db()
    cursor = conn.cursor()

    cursor.execute("""
        SELECT name, quantity
        FROM products
        WHERE quantity < 10
        ORDER BY quantity ASC
    """)

    low_stock_products = cursor.fetchall()

    conn.close()

    if low_stock_products:

        print("\nWARNING! Low stock detected.\n")

        for name, quantity in low_stock_products:

            print(f"Product: {name}")
            print(f"Remaining Stock: {quantity}")
            print("Alert: Please restock this product.")
            print("--------------------------------")

    else:

        print("\nAll products have sufficient stock.")

    return low_stock_products


if __name__ == "__main__":

    check_low_stock()