import streamlit as st
import pandas as pd

from database import connect_db, create_tables
from llm_service import generate_ai_response
from datetime import datetime
from knowledge_assistant import load_documents, search_documents, generate_answer
from quotation_pdf import generate_pdf_for_quotation


# ==========================================
# PAGE CONFIGURATION
# ==========================================

st.set_page_config(
    page_title="AI Business Operations Assistant",
    page_icon="🤖",
    layout="wide"
)


# ==========================================
# CUSTOM WEBSITE DESIGN
# ==========================================

st.markdown("""
<style>

.stApp {
    background-color: #F5F7FB;
}

[data-testid="stAppViewContainer"] {
    background-color: #F5F7FB;
}

h1, h2, h3, h4 {
    color: #172554 !important;
    font-weight: 700 !important;
}

.stApp p,
.stApp label,
.stApp span,
.stApp small {
    color: #334155;
}

section[data-testid="stSidebar"] {
    background-color: #172554;
}

section[data-testid="stSidebar"] * {
    color: #FFFFFF !important;
}

div[data-testid="stMetric"] {
    background-color: #FFFFFF !important;
    padding: 22px;
    border-radius: 14px;
    border: 1px solid #E2E8F0;
    box-shadow: 0 3px 12px rgba(0,0,0,0.04);
}

div[data-testid="stMetricLabel"],
div[data-testid="stMetricLabel"] * {
    color: #334155 !important;
}

div[data-testid="stMetricValue"],
div[data-testid="stMetricValue"] * {
    color: #2563EB !important;
}

.stTextInput input,
.stNumberInput input {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
    border: 1px solid #CBD5E1 !important;
}

.stSelectbox div[data-baseweb="select"] {
    background-color: #FFFFFF !important;
    color: #1E293B !important;
}

[data-testid="stWidgetLabel"] p {
    color: #172554 !important;
    font-weight: 600 !important;
}

.stButton button,
.stFormSubmitButton button {
    background-color: #2563EB !important;
    color: #FFFFFF !important;
    border-radius: 8px;
    border: none;
}

[data-testid="stDataFrame"] {
    background-color: #FFFFFF;
}

hr {
    border-color: #E2E8F0;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# DASHBOARD DATA
# ==========================================

def get_dashboard_data():

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("SELECT COUNT(*) FROM products")
    total_products = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(quantity) FROM products")
    total_stock = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(price * quantity) FROM products")
    inventory_value = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM customers")
    total_customers = cursor.fetchone()[0] or 0

    cursor.execute("SELECT COUNT(*) FROM quotations")
    total_quotations = cursor.fetchone()[0] or 0

    cursor.execute("SELECT SUM(total) FROM quotations")
    quotation_value = cursor.fetchone()[0] or 0

    cursor.execute("""
        SELECT name, quantity, price
        FROM products
        WHERE quantity < 10
        ORDER BY quantity ASC
    """)

    low_stock_products = cursor.fetchall()

    cursor.execute("""
        SELECT id, customer_name, total, created_at
        FROM quotations
        ORDER BY id DESC
        LIMIT 5
    """)

    recent_quotations = cursor.fetchall()

    connection.close()

    return {
        "total_products": total_products,
        "total_stock": total_stock,
        "inventory_value": inventory_value,
        "total_customers": total_customers,
        "total_quotations": total_quotations,
        "quotation_value": quotation_value,
        "low_stock_products": low_stock_products,
        "recent_quotations": recent_quotations
    }


# ==========================================
# MAIN HEADER
# ==========================================

st.title("🤖 AI Business Operations Assistant")

st.markdown("### Smart Business Management Powered by AI")

st.write(
    "Manage your inventory, customers, sales, quotations "
    "and business analytics from one place."
)


# ==========================================
# SIDEBAR NAVIGATION
# ==========================================

st.sidebar.title("Business Assistant")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Inventory Management",
        "PDF Quotation Generator",
        "AI Sales Assistant",
        "Quotation Generator",
        "Customer Management",
        "Business Knowledge Assistant",
        "Low Stock Alerts",
        "Sales Analytics"
        
    ]
)


# ==========================================
# DASHBOARD
# ==========================================

if page == "Dashboard":
    create_tables()
    data = get_dashboard_data()

    st.subheader("Business Overview")

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Products", data["total_products"])
    col2.metric("Total Customers", data["total_customers"])
    col3.metric("Total Quotations", data["total_quotations"])

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Stock Units", data["total_stock"])

    col2.metric(
        "Inventory Value",
        f"₹{data['inventory_value']:,.2f}"
    )

    col3.metric(
        "Quotation Value",
        f"₹{data['quotation_value']:,.2f}"
    )

    st.divider()

    st.subheader("⚠️ Low Stock Alerts")

    if data["low_stock_products"]:

        df = pd.DataFrame(
            data["low_stock_products"],
            columns=["Product", "Quantity", "Price"]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.success("All products have sufficient stock.")

    st.divider()

    st.subheader("📋 Recent Quotations")

    if data["recent_quotations"]:

        df = pd.DataFrame(
            data["recent_quotations"],
            columns=["ID", "Customer", "Total", "Created At"]
        )

        st.dataframe(
            df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No recent quotations available.")

    st.divider()

    st.subheader("📦 Inventory Overview")

    connection = connect_db()

    inventory_df = pd.read_sql_query(
        "SELECT name, quantity, price FROM products",
        connection
    )

    connection.close()

    if not inventory_df.empty:

        st.bar_chart(
            inventory_df.set_index("name")["quantity"]
        )

    else:
        st.info("No inventory data available.")


# ==========================================
# INVENTORY MANAGEMENT
# ==========================================

elif page == "Inventory Management":

    st.header("📦 Inventory Management")

    # View Products

    st.subheader("Current Inventory")

    connection = connect_db()

    inventory_df = pd.read_sql_query(
        "SELECT id, name, price, quantity FROM products ORDER BY id DESC",
        connection
    )

    connection.close()

    if not inventory_df.empty:

        st.dataframe(
            inventory_df,
            use_container_width=True,
            hide_index=True
        )

    else:
        st.info("No products available.")

    st.divider()

    # Add Product

    st.subheader("➕ Add New Product")

    with st.form("add_product_form"):

        product_name = st.text_input("Product Name")

        product_price = st.number_input(
            "Product Price",
            min_value=0.0,
            step=100.0
        )

        product_quantity = st.number_input(
            "Product Quantity",
            min_value=0,
            step=1
        )

        add_button = st.form_submit_button("Add Product")

        if add_button:

            if not product_name.strip():

                st.error("Product name cannot be empty.")

            else:

                connection = connect_db()
                cursor = connection.cursor()

                cursor.execute(
                    """
                    INSERT INTO products (name, price, quantity)
                    VALUES (?, ?, ?)
                    """,
                    (
                        product_name.strip(),
                        product_price,
                        product_quantity
                    )
                )

                connection.commit()
                connection.close()

                st.success("Product added successfully!")

                st.rerun()

    st.divider()

    # Update Product

    st.subheader("✏️ Update Product")

    connection = connect_db()

    products = pd.read_sql_query(
        "SELECT id, name, price, quantity FROM products",
        connection
    )

    connection.close()

    if not products.empty:

        product_options = {
            f"{row['name']} (ID: {row['id']})": row["id"]
            for _, row in products.iterrows()
        }

        selected_product = st.selectbox(
            "Select Product to Update",
            list(product_options.keys()),
            key="update_product_select"
        )

        product_id = product_options[selected_product]

        selected_row = products[
            products["id"] == product_id
        ].iloc[0]

        with st.form("update_product_form"):

            new_price = st.number_input(
                "Updated Price",
                min_value=0.0,
                value=float(selected_row["price"])
            )

            new_quantity = st.number_input(
                "Updated Quantity",
                min_value=0,
                value=int(selected_row["quantity"])
            )

            update_button = st.form_submit_button("Update Product")

            if update_button:

                connection = connect_db()
                cursor = connection.cursor()

                cursor.execute(
                    """
                    UPDATE products
                    SET price = ?, quantity = ?
                    WHERE id = ?
                    """,
                    (new_price, new_quantity, product_id)
                )

                connection.commit()
                connection.close()

                st.success("Product updated successfully!")

                st.rerun()

    else:
        st.info("No products available to update.")

    st.divider()

    # Delete Product

    st.subheader("🗑️ Delete Product")

    connection = connect_db()

    products = pd.read_sql_query(
        "SELECT id, name FROM products",
        connection
    )

    connection.close()

    if not products.empty:

        product_options = {
            f"{row['name']} (ID: {row['id']})": row["id"]
            for _, row in products.iterrows()
        }

        selected_product = st.selectbox(
            "Select Product to Delete",
            list(product_options.keys()),
            key="delete_product_select"
        )

        product_id = product_options[selected_product]

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this product."
        )

        if st.button("Delete Product", type="primary"):

            if confirm_delete:

                connection = connect_db()
                cursor = connection.cursor()

                cursor.execute(
                    "DELETE FROM products WHERE id = ?",
                    (product_id,)
                )

                connection.commit()
                connection.close()

                st.success("Product deleted successfully!")

                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No products available to delete.")


# ==========================================
# CUSTOMER MANAGEMENT
# ==========================================

elif page == "Customer Management":

    st.header("👥 Customer Management")

    st.write("Manage your business customers.")

    # Get Customer Table Structure

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute("PRAGMA table_info(customers)")
    customer_columns = cursor.fetchall()

    connection.close()

    editable_columns = [
        column for column in customer_columns
        if column[1].lower() != "id" and column[5] == 0
    ]

    if not editable_columns:

        st.error("No editable customer columns were found.")

    else:

        # View Customers

        st.subheader("📋 Customer List")

        connection = connect_db()

        customers = pd.read_sql_query(
            "SELECT * FROM customers",
            connection
        )

        connection.close()

        if not customers.empty:

            # Customer Search

            st.subheader("🔍 Search Customers")

            search_query = st.text_input(
                "Search by customer details",
                placeholder="Enter name, email, phone..."
            )

            if search_query:

                search_results = customers[
                    customers.astype(str).apply(
                        lambda row: row.str.contains(
                            search_query,
                            case=False,
                            na=False
                        ).any(),
                        axis=1
                    )
                ]

            else:
                search_results = customers

            st.dataframe(
                search_results,
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                f"Showing {len(search_results)} of {len(customers)} customers"
            )

        else:
            st.info("No customers found.")

        st.divider()

        # Add Customer

        st.subheader("➕ Add New Customer")

        with st.form("add_customer_form"):

            customer_values = {}

            for column in editable_columns:

                column_name = column[1]

                customer_values[column_name] = st.text_input(
                    column_name.replace("_", " ").title()
                )

            add_button = st.form_submit_button("Add Customer")

            if add_button:

                required_missing = [
                    column[1]
                    for column in editable_columns
                    if column[3] == 1
                    and not customer_values[column[1]].strip()
                ]

                if required_missing:

                    st.error(
                        "Please fill required fields: "
                        + ", ".join(required_missing)
                    )

                else:

                    columns = list(customer_values.keys())
                    values = list(customer_values.values())

                    placeholders = ", ".join(["?"] * len(columns))

                    column_names = ", ".join(
                        [f'"{column}"' for column in columns]
                    )

                    query = (
                        f"INSERT INTO customers "
                        f"({column_names}) VALUES ({placeholders})"
                    )

                    connection = connect_db()
                    cursor = connection.cursor()

                    cursor.execute(query, values)

                    connection.commit()
                    connection.close()

                    st.success("Customer added successfully!")

                    st.rerun()

    st.divider()

    # Search Customer
    st.subheader("🔍 Search Customer")

    search_query = st.text_input(
        "Search by Name, Email or Phone",
        placeholder="Enter customer name, email or phone"
    )

    if search_query:

        connection = connect_db()

        search_results = pd.read_sql_query(
            """
            SELECT id, name, email, phone, created_at
            FROM customers
            WHERE name LIKE ?
            OR email LIKE ?
            OR phone LIKE ?
            ORDER BY id DESC
            """,
            connection,
            params=(
                f"%{search_query}%",
                f"%{search_query}%",
                f"%{search_query}%"
            )
        )

        connection.close()

        if not search_results.empty:
            st.success(f"{len(search_results)} customer(s) found.")
            st.dataframe(search_results, use_container_width=True)
        else:
            st.warning("No matching customers found.")

    st.divider()

    # Update Customer
    st.subheader("✏️ Update Customer")

    connection = connect_db()

    customers = pd.read_sql_query(
        "SELECT id, name, email, phone FROM customers",
        connection
    )

    connection.close()

    if not customers.empty:

        customer_options = {
            f"{row['name']} (ID: {row['id']})": row["id"]
            for _, row in customers.iterrows()
        }

        selected_customer = st.selectbox(
            "Select Customer",
            list(customer_options.keys()),
            key="update_customer_select"
        )

        customer_id = customer_options[selected_customer]

        selected_row = customers[
            customers["id"] == customer_id
        ].iloc[0]

        with st.form("update_customer_form"):

            new_name = st.text_input(
                "Customer Name",
                value=str(selected_row["name"])
            )

            new_email = st.text_input(
                "Email",
                value=str(selected_row["email"] or "")
            )

            new_phone = st.text_input(
                "Phone",
                value=str(selected_row["phone"] or "")
            )

            update_button = st.form_submit_button("Update Customer")

            if update_button:

                if not new_name.strip():
                    st.error("Customer name cannot be empty.")

                else:
                    connection = connect_db()
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        UPDATE customers
                        SET name = ?, email = ?, phone = ?
                        WHERE id = ?
                        """,
                        (
                            new_name.strip(),
                            new_email.strip(),
                            new_phone.strip(),
                            customer_id
                        )
                    )

                    connection.commit()
                    connection.close()

                    st.success("Customer updated successfully!")
                    st.rerun()

    else:
        st.info("No customers available to update.")

    st.divider()

    # Delete Customer
    st.subheader("🗑️ Delete Customer")

    connection = connect_db()

    customers = pd.read_sql_query(
        "SELECT id, name, email, phone FROM customers",
        connection
    )

    connection.close()

    if not customers.empty:

        customer_options = {
            f"{row['name']} (ID: {row['id']})": row["id"]
            for _, row in customers.iterrows()
        }

        selected_customer = st.selectbox(
            "Select Customer to Delete",
            list(customer_options.keys()),
            key="delete_customer_select"
        )

        customer_id = customer_options[selected_customer]

        confirm_delete = st.checkbox(
            "I confirm that I want to delete this customer.",
            key="confirm_delete_customer"
        )

        if st.button("Delete Customer", type="primary"):

            if confirm_delete:

                connection = connect_db()
                cursor = connection.cursor()

                cursor.execute(
                    "DELETE FROM customers WHERE id = ?",
                    (customer_id,)
                )

                connection.commit()
                connection.close()

                st.success("Customer deleted successfully!")
                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

    else:
        st.info("No customers available to delete.")


# ==========================================
# AI SALES ASSISTANT
# ==========================================

elif page == "AI Sales Assistant":

    st.title("🤖 AI Sales Assistant")

    st.write(
        "Ask about products, prices and availability."
    )

    # Initialize chat history
    if "sales_messages" not in st.session_state:
        st.session_state.sales_messages = []

    # Clear Chat Button
    if st.button("🗑️ Clear Chat"):

        st.session_state.sales_messages = []

        st.rerun()

    # Display Chat History
    for message in st.session_state.sales_messages:

        with st.chat_message(message["role"]):

            st.markdown(message["content"])

    # User Chat Input
    user_input = st.chat_input(
        "Ask about a product..."
    )

    if user_input:

        # Save User Message
        st.session_state.sales_messages.append({
            "role": "user",
            "content": user_input
        })

        with st.chat_message("user"):

            st.markdown(user_input)

        # Search Products in Database
        connection = connect_db()
        cursor = connection.cursor()

        cursor.execute(
            "SELECT name, price, quantity FROM products"
        )

        all_products = cursor.fetchall()

        connection.close()

        # Match Product Name in Customer Question
        product = None

        user_question = user_input.lower()

        for item in all_products:

            product_name = item[0].lower()

            if product_name in user_question:

                product = item

                break

        # Generate AI Response
        with st.chat_message("assistant"):

            if product:

                name, price, quantity = product

                prompt = f"""
You are a professional and friendly AI Sales Assistant.

Product Name: {name}
Price: Rs. {price}
Available Stock: {quantity}

Customer Query: {user_input}

Instructions:
1. Answer the customer politely.
2. Mention the product price.
3. Mention product availability.
4. If stock is zero, clearly say the product is out of stock.
5. Do not invent product details.
6. Keep the response clear and professional.
"""

                with st.spinner(
                    "AI is preparing your response..."
                ):

                    answer = generate_ai_response(prompt)

                st.markdown(answer)

            else:

                answer = (
                    "Sorry, I couldn't find a matching product "
                    "in our inventory. Please try another "
                    "product name."
                )

                st.warning(answer)

        # Save AI Response in Chat History
        st.session_state.sales_messages.append({
            "role": "assistant",
            "content": answer
        })

# ==========================================
# QUOTATION GENERATOR
# ==========================================

elif page == "Quotation Generator":

    st.header("📄 Quotation Generator")

    st.write(
        "Create professional customer quotations with automatic GST calculation."
    )

    connection = connect_db()

    # Load Customers
    customers_df = pd.read_sql_query(
        "SELECT * FROM customers",
        connection
    )

    # Load Products
    products_df = pd.read_sql_query(
        "SELECT name, price, quantity FROM products",
        connection
    )

    connection.close()

    st.divider()

    # Customer Details
    st.subheader("👤 Customer Details")

    with st.form("quotation_customer_form"):

        customer_name = st.text_input("Customer Name")

        customer_email = st.text_input("Customer Email")

        st.divider()

        # Product Selection
        st.subheader("📦 Select Products")

        if products_df.empty:

            st.warning("No products available in inventory.")

        else:

            selected_products = []

            for index, row in products_df.iterrows():

                st.markdown(f"### {row['name']}")

                st.write(
                    f"Price: ₹{row['price']:.2f} | "
                    f"Available Stock: {row['quantity']}"
                )

                quantity = st.number_input(
                    f"Quantity for {row['name']}",
                    min_value=0,
                    max_value=int(row['quantity']),
                    value=0,
                    step=1,
                    key=f"quotation_quantity_{index}"
                )

                if quantity > 0:

                    selected_products.append({
                        "name": row["name"],
                        "price": float(row["price"]),
                        "quantity": int(quantity),
                        "amount": float(row["price"]) * int(quantity)
                    })

            st.divider()

            # Calculate Totals
            subtotal = sum(
                item["amount"] for item in selected_products
            )

            gst = subtotal * 0.18

            total = subtotal + gst

            st.subheader("💰 Quotation Summary")

            st.write(f"Subtotal: ₹{subtotal:.2f}")

            st.write(f"GST (18%): ₹{gst:.2f}")

            st.markdown(f"### Grand Total: ₹{total:.2f}")

            generate_button = st.form_submit_button(
                "Generate Quotation",
                type="primary"
            )

            if generate_button:

                if not customer_name.strip():

                    st.error("Please enter customer name.")

                elif not selected_products:

                    st.error("Please select at least one product.")

                else:

                    connection = connect_db()
                    cursor = connection.cursor()

                    cursor.execute(
                        """
                        INSERT INTO quotations
                        (
                            customer_name,
                            customer_email,
                            subtotal,
                            gst,
                            total,
                            created_at
                        )
                        VALUES (?, ?, ?, ?, ?, ?)
                        """,
                        (
                            customer_name.strip(),
                            customer_email.strip(),
                            subtotal,
                            gst,
                            total,
                            datetime.now().strftime(
                                "%Y-%m-%d %H:%M:%S"
                            )
                        )
                    )

                    quotation_id = cursor.lastrowid

                    for item in selected_products:

                        cursor.execute(
                            """
                            INSERT INTO quotation_items
                            (
                                quotation_id,
                                product_name,
                                price,
                                quantity,
                                amount
                            )
                            VALUES (?, ?, ?, ?, ?)
                            """,
                            (
                                quotation_id,
                                item["name"],
                                item["price"],
                                item["quantity"],
                                item["amount"]
                            )
                        )

                    connection.commit()
                    connection.close()

                    st.success(
                        f"Quotation #{quotation_id} generated successfully!"
                    )

                    st.balloons()

                    st.subheader("Quotation Details")

                    st.write(f"Customer: {customer_name}")

                    st.write(f"Email: {customer_email}")

                    st.dataframe(
                        pd.DataFrame(selected_products),
                        use_container_width=True,
                        hide_index=True
                    )

                    st.write(f"Subtotal: ₹{subtotal:.2f}")

                    st.write(f"GST (18%): ₹{gst:.2f}")

                    st.markdown(f"### Total: ₹{total:.2f}")

                    st.info(
                        "Quotation saved successfully in the database."
                    )

    # ==========================================
    # QUOTATION HISTORY
    # ==========================================

    st.divider()

    st.header("📚 Quotation History")

    search_customer = st.text_input(
        "🔍 Search quotation by customer name"
    )

    connection = connect_db()

    if search_customer.strip():
        quotations_df = pd.read_sql_query(
            """
            SELECT * FROM quotations
            WHERE customer_name LIKE ?
            ORDER BY id DESC
            """,
            connection,
            params=(f"%{search_customer.strip()}%",)
        )
    else:
        quotations_df = pd.read_sql_query(
            """
            SELECT * FROM quotations
            ORDER BY id DESC
            """,
            connection
        )

    connection.close()

    if quotations_df.empty:

        st.info("No quotations found.")

    else:

        st.subheader("Generated Quotations")

        st.dataframe(
            quotations_df,
            use_container_width=True,
            hide_index=True
        )

        quotation_ids = quotations_df["id"].tolist()

        selected_id = st.selectbox(
            "Select Quotation ID to view details",
            quotation_ids
        )

        if st.button("View Quotation Details"):

            connection = connect_db()

            quotation = pd.read_sql_query(
                "SELECT * FROM quotations WHERE id = ?",
                connection,
                params=(selected_id,)
            )

            items = pd.read_sql_query(
                """
                SELECT product_name, price, quantity, amount
                FROM quotation_items
                WHERE quotation_id = ?
                """,
                connection,
                params=(selected_id,)
            )

            connection.close()

            st.subheader(f"📄 Quotation #{selected_id}")

            st.write("Customer:", quotation.iloc[0]["customer_name"])
            st.write("Email:", quotation.iloc[0]["customer_email"])
            st.write("Date:", quotation.iloc[0]["created_at"])

            st.subheader("Products")

            st.dataframe(
                items,
                use_container_width=True,
                hide_index=True
            )

            st.write(
                f"Subtotal: ₹{quotation.iloc[0]['subtotal']:.2f}"
            )

            st.write(
                f"GST: ₹{quotation.iloc[0]['gst']:.2f}"
            )

            st.markdown(
                f"### Grand Total: ₹{quotation.iloc[0]['total']:.2f}"
            )
            
            st.divider()

        # ==========================================
        # DELETE SELECTED QUOTATION
        # ==========================================

        st.subheader("🗑️ Delete Selected Quotation")

        delete_options = {
            f"Quotation #{row['id']} - {row['customer_name']} (₹{row['total']:.2f})":
            row["id"]
            for _, row in quotations_df.iterrows()
        }

        delete_label = st.selectbox(
            "Select quotation to delete",
            list(delete_options.keys()),
            key="delete_quotation_select"
        )

        delete_id = delete_options[delete_label]

        confirm_single_delete = st.checkbox(
            "I confirm that I want to delete this quotation.",
            key="confirm_single_quotation_delete"
        )

        if st.button("Delete Selected Quotation", type="primary"):

            if confirm_single_delete:

                connection = connect_db()
                cursor = connection.cursor()

                cursor.execute(
                    "DELETE FROM quotation_items WHERE quotation_id = ?",
                    (delete_id,)
                )

                cursor.execute(
                    "DELETE FROM quotations WHERE id = ?",
                    (delete_id,)
                )

                connection.commit()
                connection.close()

                st.success(
                    f"Quotation #{delete_id} deleted successfully!"
                )

                st.rerun()

            else:
                st.warning("Please confirm before deleting.")

        st.divider()

        # ==========================================
        # DELETE ALL QUOTATIONS
        # ==========================================

        st.subheader("⚠️ Delete All Quotations")

        st.warning(
            "This action will permanently delete all quotation "
            "records and their associated items."
        )

        delete_all_confirmation = st.text_input(
            'Type "DELETE ALL" to confirm',
            key="delete_all_quotations_confirmation"
        )

        if st.button("Delete All Quotations", type="primary"):

            if delete_all_confirmation == "DELETE ALL":

                connection = connect_db()
                cursor = connection.cursor()

                cursor.execute("DELETE FROM quotation_items")
                cursor.execute("DELETE FROM quotations")

                connection.commit()
                connection.close()

                st.success("All quotations deleted successfully!")

                st.rerun()

            else:
                st.error('Please type exactly "DELETE ALL".')

# ==========================================
# BUSINESS KNOWLEDGE ASSISTANT
# ==========================================

elif page == "Business Knowledge Assistant":

    st.header("📚 Business Knowledge Assistant")

    st.write(
        "Ask questions about your business policies, "
        "products, services and operations."
    )

    st.divider()

    # ==========================================
    # LOAD BUSINESS DOCUMENTS
    # ==========================================

    documents = load_documents()

    if not documents:

        st.warning(
            "No business documents found. "
            "Please add .txt files inside the documents folder."
        )

    else:

        st.success(
            f"Knowledge Base Connected: {len(documents)} document(s) loaded."
        )

        # ==========================================
        # CHAT SESSION
        # ==========================================

        if "knowledge_messages" not in st.session_state:
            st.session_state.knowledge_messages = []

        col1, col2 = st.columns([4, 1])

        with col1:
            st.subheader("💬 Business AI Assistant")

        with col2:

            if st.button("🗑️ Clear Chat"):

                st.session_state.knowledge_messages = []

                st.rerun()

        st.divider()

        # ==========================================
        # DISPLAY CHAT HISTORY
        # ==========================================

        for message in st.session_state.knowledge_messages:

            with st.chat_message(message["role"]):

                st.markdown(message["content"])

        # ==========================================
        # USER QUESTION
        # ==========================================

        user_question = st.chat_input(
            "Ask your business-related question..."
        )

        if user_question:

            # Display User Message
            st.session_state.knowledge_messages.append(
                {
                    "role": "user",
                    "content": user_question
                }
            )

            with st.chat_message("user"):
                st.markdown(user_question)

            # Generate AI Answer
            with st.chat_message("assistant"):

                with st.spinner(
                    "Searching business documents and generating answer..."
                ):

                    try:

                        context = search_documents(
                            user_question,
                            documents
                        )

                        if not context:

                            answer = (
                                "No relevant business documents "
                                "were found."
                            )

                        else:

                            answer = generate_answer(
                                user_question,
                                context
                            )

                        st.markdown(answer)

                        st.session_state.knowledge_messages.append(
                            {
                                "role": "assistant",
                                "content": answer
                            }
                        )

                    except Exception as e:

                        st.error(
                            f"Unable to generate answer: {str(e)}"
                        )

# ==========================================
# LOW STOCK ALERT SYSTEM
# ==========================================

elif page == "Low Stock Alerts":

    st.header("📦 Low Stock Alert System")

    st.write(
        "Monitor inventory and identify products "
        "that need immediate restocking."
    )

    LOW_STOCK_LIMIT = 10

    # Fetch Inventory Data
    connection = connect_db()

    inventory_df = pd.read_sql_query(
        """
        SELECT name, price, quantity
        FROM products
        ORDER BY quantity ASC
        """,
        connection
    )

    connection.close()

    # Check Inventory
    if inventory_df.empty:

        st.warning("No products available in inventory.")

    else:

        # Identify Low Stock Products
        low_stock_df = inventory_df[
            inventory_df["quantity"] < LOW_STOCK_LIMIT
        ].copy()

        critical_stock_df = inventory_df[
            inventory_df["quantity"] <= 5
        ].copy()

        out_of_stock_df = inventory_df[
            inventory_df["quantity"] == 0
        ].copy()

        # Dashboard Metrics
        total_products = len(inventory_df)
        low_stock_count = len(low_stock_df)
        critical_count = len(critical_stock_df)
        out_of_stock_count = len(out_of_stock_df)

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "📦 Total Products",
            total_products
        )

        col2.metric(
            "⚠️ Low Stock",
            low_stock_count
        )

        col3.metric(
            "🚨 Critical Stock",
            critical_count
        )

        col4.metric(
            "❌ Out of Stock",
            out_of_stock_count
        )

        st.divider()

        # Out of Stock Alert
        if out_of_stock_count > 0:

            st.error(
                f"🚨 {out_of_stock_count} product(s) are out of stock!"
            )

            st.dataframe(
                out_of_stock_df,
                use_container_width=True,
                hide_index=True
            )

        # Critical Stock Alert
        if critical_count > 0:

            st.warning(
                f"⚠️ {critical_count} product(s) have critical stock "
                f"(5 units or less)."
            )

            st.dataframe(
                critical_stock_df,
                use_container_width=True,
                hide_index=True
            )

        # Low Stock Products
        st.subheader("📉 Low Stock Products")

        if low_stock_df.empty:

            st.success(
                "All products have sufficient stock! 🎉"
            )

        else:

            st.info(
                f"{low_stock_count} product(s) need restocking."
            )

            st.dataframe(
                low_stock_df,
                use_container_width=True,
                hide_index=True
            )

        st.divider()

        # Complete Inventory
        st.subheader("📋 Complete Inventory Stock Status")

        st.dataframe(
            inventory_df,
            use_container_width=True,
            hide_index=True
        )

        # Restock Recommendations
        if low_stock_count > 0:

            st.subheader("🛒 Restock Recommendations")

            restock_df = low_stock_df.copy()

            restock_df["Recommended Restock"] = (
                LOW_STOCK_LIMIT * 3 - restock_df["quantity"]
            ).clip(lower=0)

            st.dataframe(
                restock_df[
                    ["name", "quantity", "Recommended Restock"]
                ],
                use_container_width=True,
                hide_index=True
            )

            st.caption(
                "Recommendation: Increase stock to approximately "
                "30 units per product."
            )

   
            
# ==========================================
# SALES ANALYTICS DASHBOARD
# ==========================================

elif page == "Sales Analytics":

    st.header("📊 Sales Analytics Dashboard")

    st.write(
        "Analyze quotation revenue, sales trends, "
        "and top-performing products."
    )

    st.divider()

    connection = None

    try:
        connection = connect_db()

        quotations_df = pd.read_sql_query(
            """
            SELECT id, customer_name, subtotal, gst, total, created_at
            FROM quotations
            ORDER BY id DESC
            """,
            connection
        )

        items_df = pd.read_sql_query(
            """
            SELECT product_name, quantity, price, amount
            FROM quotation_items
            """,
            connection
        )

    except Exception as e:

        st.error(f"Unable to load sales analytics: {e}")

        quotations_df = pd.DataFrame()
        items_df = pd.DataFrame()

    finally:

        if connection is not None:
            connection.close()

    if quotations_df.empty:

        st.info(
            "No quotation data available yet. "
            "Generate quotations to view analytics."
        )

    else:

        # SALES METRICS

        total_revenue = quotations_df["total"].sum()

        total_quotations = len(quotations_df)

        average_quotation = (
            total_revenue / total_quotations
            if total_quotations > 0
            else 0
        )

        total_customers = quotations_df[
            "customer_name"
        ].nunique()

        col1, col2, col3, col4 = st.columns(4)

        col1.metric(
            "💰 Total Quotation Value",
            f"₹{total_revenue:,.2f}"
        )

        col2.metric(
            "📄 Total Quotations",
            total_quotations
        )

        col3.metric(
            "📈 Average Quotation",
            f"₹{average_quotation:,.2f}"
        )

        col4.metric(
            "👥 Customers",
            total_customers
        )

        st.divider()

        # REVENUE CHART

        st.subheader("📈 Quotation Revenue Overview")

        revenue_chart = quotations_df[
            ["customer_name", "total"]
        ].copy()

        revenue_chart = revenue_chart.rename(
            columns={
                "customer_name": "Customer",
                "total": "Quotation Value"
            }
        )

        st.bar_chart(
            revenue_chart.set_index("Customer")
        )

        st.divider()

        # TOP SELLING PRODUCTS

        st.subheader("🏆 Top Selling Products")

        if items_df.empty:

            st.info("No product sales data available.")

        else:

            product_sales = items_df.groupby(
                "product_name"
            ).agg(
                Total_Quantity=("quantity", "sum"),
                Total_Revenue=("amount", "sum")
            ).reset_index()

            product_sales = product_sales.sort_values(
                by="Total_Quantity",
                ascending=False
            )

            st.dataframe(
                product_sales,
                use_container_width=True,
                hide_index=True
            )

            st.bar_chart(
                product_sales.set_index(
                    "product_name"
                )["Total_Quantity"]
            )

        st.divider()

        # QUOTATION HISTORY TABLE

        st.subheader("📋 Quotation Sales History")

        st.dataframe(
            quotations_df,
            use_container_width=True,
            hide_index=True
        )

        # DOWNLOAD REPORT

        csv_data = quotations_df.to_csv(
            index=False
        ).encode("utf-8")

        st.download_button(
            label="📥 Download Sales Report CSV",
            data=csv_data,
            file_name="sales_analytics_report.csv",
            mime="text/csv"
        )


# ==========================================
# PDF QUOTATION GENERATOR
# ==========================================

elif page == "PDF Quotation Generator":

    st.header("📄 PDF Quotation Generator")

    st.write(
        "Generate and download professional PDF quotations "
        "for your customers."
    )

    st.divider()

    connection = None
    quotations_df = pd.DataFrame()

    try:

        connection = connect_db()

        quotations_df = pd.read_sql_query(
            """
            SELECT id, customer_name, customer_email, total, created_at
            FROM quotations
            ORDER BY id DESC
            """,
            connection
        )

    except Exception as e:

        st.error(f"Database Error: {e}")

    finally:

        if connection is not None:
            connection.close()

    if quotations_df.empty:

        st.warning(
            "No quotations available. "
            "Please generate a quotation first."
        )

    else:

        st.subheader("📋 Available Quotations")

        st.dataframe(
            quotations_df,
            use_container_width=True,
            hide_index=True
        )

        st.divider()

        st.subheader("Generate PDF")

        quotation_ids = quotations_df["id"].tolist()

        selected_id = st.selectbox(
            "Select Quotation ID",
            quotation_ids
        )

        selected_quotation = quotations_df[
            quotations_df["id"] == selected_id
        ].iloc[0]

        # QUOTATION DETAILS

        col1, col2, col3 = st.columns(3)

        col1.metric(
            "Customer",
            selected_quotation["customer_name"]
        )

        col2.metric(
            "Quotation Amount",
            f"₹{selected_quotation['total']:,.2f}"
        )

        col3.metric(
            "Quotation ID",
            selected_id
        )

        st.divider()

        # GENERATE PDF

        if st.button(
            "📄 Generate PDF",
            type="primary"
        ):

            try:

                pdf_path = generate_pdf_for_quotation(
                    selected_id
                )

                with open(pdf_path, "rb") as pdf_file:

                    pdf_bytes = pdf_file.read()

                st.success(
                    "PDF quotation generated successfully! 🎉"
                )

                st.download_button(
                    label="⬇️ Download Quotation PDF",
                    data=pdf_bytes,
                    file_name=f"quotation_{selected_id}.pdf",
                    mime="application/pdf"
                )

            except Exception as e:

                st.error(
                    f"Unable to generate PDF: {str(e)}"
                )