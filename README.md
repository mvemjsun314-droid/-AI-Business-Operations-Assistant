# AI Business Operations Assistant

An AI-powered business management application built using Python and Streamlit to simplify daily business operations through intelligent assistance, inventory management, customer management, and quotation generation.

## Features

- **Dashboard:** View business statistics, inventory information, and recent quotations.
- **Inventory Management:** Add, update, delete, and monitor product stock.
- **Customer Management:** Manage customer records and contact information.
- **AI Sales Assistant:** Get AI-powered responses based on business inventory and policies.
- **Quotation Generator:** Generate quotations with automatic GST calculations.
- **PDF Quotation Generator:** Download professional PDF quotations.
- **Business Knowledge Assistant:** Retrieve relevant information from business documents using AI.
- **Low Stock Alerts:** Identify products requiring restocking.
- **Sales Analytics:** Analyze quotation values and product performance.

## Tech Stack

- Python
- Streamlit
- SQLite
- Pandas
- Ollama (Llama 3.2)
- ReportLab

## Project Structure

```text
AI-Business-Operations-Assistant/
│
├── src/
│   ├── web_app.py
│   ├── database.py
│   └── other application modules
│
├── data/
├── requirements.txt
├── README.md
└── .gitignore
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
```

### 2. Navigate to the project

```bash
cd AI-Business-Operations-Assistant
```

### 3. Create a virtual environment

```bash
python -m venv venv
```

### 4. Activate the environment

Windows:

```bash
venv\Scripts\activate
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

### 6. Install and start Ollama

Install Ollama and download the required model:

```bash
ollama pull llama3.2:3b
```

Make sure the Ollama service is running.

### 7. Run the application

```bash
streamlit run src/web_app.py
```

## Project Objective

The objective of this project is to combine business management functionality with AI-powered assistance to make everyday business operations more efficient and organized.


## 📸 Application Screenshots

### 1. Dashboard
![Dashboard](screenshots/dashboard.png)

### 2. Inventory Management
![Inventory Management](screenshots/inventory.png)

### 3. Quotation Generator
![Quotation Generator](screenshots/quotation.png)

### 4. Quotation History
![Quotation History](screenshots/quotation_history.png)

### 5. PDF Quotation Generator
![PDF Quotation](screenshots/pdf_quotation.png)

### 6. Customer Management
![Customer Management](screenshots/customer_management.png)

### 7. AI Sales Assistant
![AI Sales Assistant](screenshots/ai_sales_assistant.png)

### 8. Low Stock Alerts
![Low Stock Alerts](screenshots/low_stock_alerts.png)

### 9. Sales Analytics
![Sales Analytics](screenshots/sales_analytics.png)

### Business Operations Assistant
![Business Operations Assistant](screenshots/Business_opt_assistant.png)


## Author

Deepika Bisht