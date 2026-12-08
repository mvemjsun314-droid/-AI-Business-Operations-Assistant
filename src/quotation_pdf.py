import os
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from xml.sax.saxutils import escape

from database import connect_db


# ==========================================
# GENERATE PDF FOR SELECTED QUOTATION
# ==========================================

def generate_pdf_for_quotation(quotation_id):

    connection = connect_db()
    cursor = connection.cursor()

    cursor.execute(
        "SELECT * FROM quotations WHERE id = ?",
        (quotation_id,)
    )

    quotation = cursor.fetchone()

    if not quotation:
        connection.close()
        raise ValueError("Quotation not found.")

    cursor.execute(
        """
        SELECT product_name, price, quantity, amount
        FROM quotation_items
        WHERE quotation_id = ?
        """,
        (quotation_id,)
    )

    items = cursor.fetchall()

    connection.close()

    if not items:
        raise ValueError("No products found in this quotation.")

    customer_name = quotation[1]
    customer_email = quotation[2]
    subtotal = quotation[3]
    gst = quotation[4]
    total = quotation[5]
    created_at = quotation[6]

    # Create Output Folder
    os.makedirs("outputs", exist_ok=True)

    filename = f"outputs/quotation_{quotation_id}.pdf"

    document = SimpleDocTemplate(
        filename,
        pagesize=A4
    )

    styles = getSampleStyleSheet()

    content = []

    # Title
    content.append(
        Paragraph("BUSINESS QUOTATION", styles["Title"])
    )

    content.append(Spacer(1, 20))

    # Quotation Details
    content.append(
        Paragraph(
            f"<b>Quotation ID:</b> {quotation_id}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Date:</b> {escape(str(created_at))}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 15))

    # Customer Details
    content.append(
        Paragraph(
            f"<b>Customer Name:</b> {escape(str(customer_name))}",
            styles["Normal"]
        )
    )

    content.append(
        Paragraph(
            f"<b>Customer Email:</b> "
            f"{escape(str(customer_email or 'Not provided'))}",
            styles["Normal"]
        )
    )

    content.append(Spacer(1, 25))

    # Product Table
    table_data = [
        ["Product", "Price (INR)", "Quantity", "Amount (INR)"]
    ]

    for item in items:

        table_data.append([
            escape(str(item[0])),
            f"{item[1]:.2f}",
            str(item[2]),
            f"{item[3]:.2f}"
        ])

    product_table = Table(
        table_data,
        colWidths=[180, 100, 70, 120]
    )

    product_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.darkblue),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 10),
    ]))

    content.append(product_table)

    content.append(Spacer(1, 25))

    # Price Summary
    summary_data = [
        ["Subtotal", f"INR {subtotal:.2f}"],
        ["GST (18%)", f"INR {gst:.2f}"],
        ["Grand Total", f"INR {total:.2f}"]
    ]

    summary_table = Table(
        summary_data,
        colWidths=[350, 120]
    )

    summary_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("ALIGN", (1, 0), (1, -1), "RIGHT"),
        ("PADDING", (0, 0), (-1, -1), 10),
        ("BACKGROUND", (0, 2), (-1, 2), colors.lightgrey),
    ]))

    content.append(summary_table)

    content.append(Spacer(1, 30))

    content.append(
        Paragraph(
            "Thank you for your business!",
            styles["Heading2"]
        )
    )

    # Generate PDF
    document.build(content)

    return filename


# ==========================================
# ORIGINAL CLI FUNCTION
# ==========================================

def generate_pdf():

    print("\n========== PDF QUOTATION GENERATOR ==========")

    quotation_id = input("Enter quotation ID: ")

    try:

        filename = generate_pdf_for_quotation(
            quotation_id
        )

        print("\nPDF generated successfully!")
        print("File location:", filename)

    except Exception as e:

        print("Error:", e)


if __name__ == "__main__":

    generate_pdf()