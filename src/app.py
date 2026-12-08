from analytics import sales_dashboard
from inventory import inventory_menu
from sales_assistant import sales_menu
from quotation_generator import quotation_menu
from quotation_pdf import generate_pdf
from knowledge_assistant import knowledge_assistant
from inventory_alerts import check_low_stock
from customers import customer_menu


def main():

    print("\nChecking inventory for low-stock products...")
    check_low_stock()

    while True:

        print("\n")
        print("=" * 55)
        print("       AI BUSINESS OPERATIONS ASSISTANT")
        print("=" * 55)

        print("\n1. Inventory Management")
        print("2. AI Sales Assistant")
        print("3. Quotation Generator")
        print("4. PDF Quotation Generator")
        print("5. Business Knowledge Assistant")
        print("6. Low Stock Alerts")
        print("7. Sales Analytics Dashboard")
        print("8. Customer Management")
        print("9. Exit Application")
 
        choice = input("\nSelect an option: ")

        if choice == "1":
            inventory_menu()

        elif choice == "2":
            sales_menu()

        elif choice == "3":
            quotation_menu()

        elif choice == "4":
            generate_pdf()

        elif choice == "5":
            knowledge_assistant()

        elif choice == "6":
            check_low_stock()

        elif choice == "7":
            sales_dashboard()

        elif choice == "8":
            customer_menu()

        elif choice == "9":
            print("\nThank you for using AI Business Operations Assistant!")
            break

        else:
            print("\nInvalid option. Please try again.")


if __name__ == "__main__":
    main()