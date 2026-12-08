print("================================")
print(" AI BUSINESS OPERATIONS ASSISTANT")
print("================================")

business_name = input("Enter your business name: ")

print("\nWelcome,", business_name)

stock = int(input("\nEnter available product quantity: "))

if stock > 0:
    print("Product is available!")
else:
    print("Sorry, product is out of stock.")

print("\nThank you for using our assistant!")