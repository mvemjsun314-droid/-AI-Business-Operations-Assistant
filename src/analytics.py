from database import connect_db
import matplotlib.pyplot as plt


def sales_dashboard():

    connection = connect_db()
    cursor = connection.cursor()

    # Total quotations
    cursor.execute("SELECT COUNT(*) FROM quotations")
    total_quotations = cursor.fetchone()[0]

    # Total quotation value
    cursor.execute("SELECT COALESCE(SUM(total), 0) FROM quotations")
    total_revenue = cursor.fetchone()[0]

    # Average quotation value
    cursor.execute("SELECT COALESCE(AVG(total), 0) FROM quotations")
    average_value = cursor.fetchone()[0]

    # Total items quoted
    cursor.execute("""
        SELECT COALESCE(SUM(quantity), 0)
        FROM quotation_items
    """)
    total_items = cursor.fetchone()[0]

    # Top products
    cursor.execute("""
        SELECT product_name, SUM(quantity)
        FROM quotation_items
        GROUP BY product_name
        ORDER BY SUM(quantity) DESC
        LIMIT 5
    """)

    popular_products = cursor.fetchall()

    # Individual quotation values
    cursor.execute("""
        SELECT id, total
        FROM quotations
        ORDER BY id
    """)

    quotation_values = cursor.fetchall()

    connection.close()

    # Text dashboard
    print("\n" + "=" * 50)
    print("          SALES ANALYTICS DASHBOARD")
    print("=" * 50)

    print(f"\nTotal Quotations       : {total_quotations}")
    print(f"Total Quotation Value  : ₹{total_revenue:.2f}")
    print(f"Average Quotation Value: ₹{average_value:.2f}")
    print(f"Total Items Quoted     : {total_items}")

    print("\n---------- TOP 5 QUOTED PRODUCTS ----------")

    for product in popular_products:
        print(f"{product[0]} : {product[1]} units")

    print("=" * 50)

    # Stop if no data exists
    if not popular_products:
        print("No data available for graphical charts.")
        return

    # Chart 1: Top Products
    product_names = [item[0] for item in popular_products]
    quantities = [item[1] for item in popular_products]

    plt.figure(figsize=(9, 5))
    plt.bar(product_names, quantities)
    plt.title("Top Quoted Products")
    plt.xlabel("Product Name")
    plt.ylabel("Quantity Quoted")
    plt.tight_layout()
    plt.savefig("outputs/top_quoted_products.png")
    plt.show()

    # Chart 2: Product Distribution
    plt.figure(figsize=(7, 7))
    plt.pie(
        quantities,
        labels=product_names,
        autopct="%1.1f%%",
        startangle=90
    )
    plt.title("Product-wise Quantity Distribution")
    plt.tight_layout()
    plt.savefig("outputs/product_distribution.png")
    plt.show()

    # Chart 3: Quotation Values
    if quotation_values:

        quotation_ids = [f"Q-{item[0]}" for item in quotation_values]
        values = [item[1] for item in quotation_values]

        plt.figure(figsize=(9, 5))
        plt.bar(quotation_ids, values)
        plt.title("Quotation Value Analysis")
        plt.xlabel("Quotation ID")
        plt.ylabel("Quotation Value (₹)")
        plt.tight_layout()
        plt.savefig("outputs/quotation_values.png")
        plt.show()


if __name__ == "__main__":
    sales_dashboard()