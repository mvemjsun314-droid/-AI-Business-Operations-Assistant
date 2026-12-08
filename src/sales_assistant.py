from database import connect_db
from llm_service import generate_ai_response


def sales_menu():

    while True:

        print("\n========== AI SALES ASSISTANT ==========")
        print("1. Ask about a product")
        print("2. Return to Main Menu")

        choice = input("Enter your choice: ")

        if choice == "1":

            product_name = input("Enter product name: ")

            conn = connect_db()
            cursor = conn.cursor()

            cursor.execute(
                "SELECT name, price, quantity FROM products WHERE name LIKE ?",
                (f"%{product_name}%",)
            )

            product = cursor.fetchone()

            conn.close()

            if product:

                name, price, quantity = product

                prompt = f"""
                You are an AI sales assistant.

                Product: {name}
                Price: Rs. {price}
                Available Stock: {quantity}

                Write a professional and friendly customer response.
                Mention the product price and availability.
                """

                answer = generate_ai_response(prompt)

                print("\nAI Response:")
                print(answer)

            else:

                print("Product not found in inventory.")

        elif choice == "2":

            break

        else:

            print("Invalid choice. Please try again.")


if __name__ == "__main__":

    sales_menu()