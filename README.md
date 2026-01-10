# DesktopERP - Desktop Application

**DesktopERP** is a modern desktop application designed for small and medium businesses to manage their operations efficiently. Built using **Python** and **PySide6**, it provides a clean, responsive, and user-friendly interface for business management tasks like dashboard reporting, inventory, sales, customer management, and more.

---

## Features

The application comes with several core modules and features:

### 1. Dashboard
- Overview of business operations at a glance.
- Key metrics like sales, orders, visitors, and revenue.
- Quick insights with charts and tables.
- Online/offline status indicator.

### 2. Inventory Management
- Track stock levels and product details.
- Add, update, or remove products.
- Low stock alerts and notifications.

### 3. Sales Management
- Manage sales orders.
- Track payments and order status.
- Generate daily/weekly/monthly sales reports.

### 4. Customer Management
- Add, edit, and view customer information.
- Track customer orders and history.
- Manage customer communications.

### 5. Reports & Analytics
- Generate and view detailed reports.
- Sales, revenue, and customer analytics.
- Export data for external use.

### 6. Settings
- Manage user accounts and permissions.
- Configure application settings.
- Customize dashboard and notifications.

### 7. Extra Utilities
- Responsive UI with Topbar, Sidebar, and ContentArea.
- Simple and extendable page system for future modules.
- Offline mode support for local database operations.
- SQLite integration for local storage.

---

## Screenshots

> Screenshots are placeholders. Replace with your actual screenshots.

![Dashboard](screenshots/dashboard.png)
![Inventory](screenshots/inventory.png)
![Sales](screenshots/sales.png)

---

## Installation

1. Clone the repository:
```bash
git clone https://github.com/yourusername/DesktopERP.git
cd DesktopERP

python -m venv venv
# Windows
venv\Scripts\activate
# Linux / Mac
source venv/bin/activate

pip install -r requirements.txt

python main.py
