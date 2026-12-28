# Hotel Room Booking Management System

A beginner-friendly Python CLI project using **MySQL**, built for a college
presentation. It supports three roles: **Customer**, **Hotel Owner**, and
**Admin** — all operated through the terminal.

---

## Technology Stack

| Item            | Choice                      |
|-----------------|-----------------------------|
| Language        | Python 3.10+                |
| Database        | MySQL (local installation)  |
| DB Connector    | mysql-connector-python      |
| Password Hash   | bcrypt                      |
| Table Display   | tabulate                    |
| Interface       | CLI (Command Line)          |

---

## Project Folder Structure

```
hotel_booking_system/
│
├── main.py                  ← Entry point / main menu
├── database.py              ← MySQL connection + query helpers
├── config.py                ← DB credentials (reads env vars)
├── create_admin.py          ← One-time admin account setup
├── requirements.txt         ← Python package list
│
├── authentication/
│   └── auth.py              ← Register, login, bcrypt hashing
│
├── customer/
│   └── customer_dashboard.py← Search, book, cancel, profile
│
├── owner/
│   └── owner_dashboard.py   ← Hotel, rooms, bookings, revenue
│
├── admin/
│   └── admin_dashboard.py   ← Manage all data, reports
│
├── utils/
│   ├── validation.py        ← Input validators (email, phone, dates…)
│   └── display.py           ← Table printing, title headers
│
└── database/
    └── hotel_booking.sql    ← Complete database creation script
```

---

## Step-by-Step Setup

### 1. Install MySQL

Download and install **MySQL Community Server** from
https://dev.mysql.com/downloads/mysql/ and make sure the service is running.

### 2. Run the SQL Script

Open **MySQL Workbench** or the **MySQL command line**:

```sql
-- In MySQL Workbench: File > Open SQL Script > hotel_booking.sql > Run
-- OR in the command line:
mysql -u root -p < database/hotel_booking.sql
```

This creates:
- Database: `hotel_booking_db`
- Tables: `users`, `admins`, `hotels`, `rooms`, `bookings`
- Foreign keys, indexes, and constraints

### 3. Create and Activate a Virtual Environment

```bash
# Create
python -m venv .venv

# Activate (Windows Command Prompt)
.venv\Scripts\activate

# Activate (PowerShell)
.venv\Scripts\Activate.ps1
```

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure MySQL Credentials

**Option A – Environment variables (recommended)**

```cmd
# Windows Command Prompt
set HOTEL_DB_USER=root
set HOTEL_DB_PASSWORD=your_mysql_password
```

```powershell
# PowerShell
$env:HOTEL_DB_USER = "root"
$env:HOTEL_DB_PASSWORD = "your_mysql_password"
```

**Option B – Edit config.py directly**

```python
DB_CONFIG = {
    "host":     "127.0.0.1",
    "port":     3306,
    "user":     "root",
    "password": "your_password_here",
    "database": "hotel_booking_db",
}
```

### 6. Create the First Admin Account

Admin registration is **not available** in the main menu for security.
Run this once to create the admin:

```bash
python create_admin.py
```

### 7. Start the Application

```bash
python main.py
```

---

## Main Menu

```
======================================================================
  Hotel Room Booking Management System
======================================================================
  1. Customer Login
  2. Customer Registration
  3. Hotel Owner Login
  4. Hotel Owner Registration
  5. Admin Login
  6. Exit
```

---

## Database Tables

### users
Stores customers and hotel owners (distinguished by the `role` column).

| Column        | Type         | Notes                     |
|---------------|--------------|---------------------------|
| user_id       | INT PK AI    | Primary key               |
| full_name     | VARCHAR(100) | NOT NULL                  |
| email         | VARCHAR(255) | UNIQUE, NOT NULL          |
| phone         | VARCHAR(20)  | NOT NULL                  |
| password_hash | VARCHAR(255) | bcrypt hash, NOT NULL     |
| role          | ENUM         | 'customer' or 'owner'     |
| created_at    | TIMESTAMP    | Auto-set on insert        |

### admins
Separate table – no public registration path.

### hotels
One hotel per owner. `owner_id` foreign key references `users`.

### rooms
`room_number` is unique within a hotel (`UNIQUE(hotel_id, room_number)`).

### bookings
Overlap rule enforced in Python (transaction + row lock):
```
existing_check_in  < requested_check_out
existing_check_out > requested_check_in
```

---

## Key Design Decisions

- **bcrypt** – passwords are hashed before storage; plain-text is never saved.
- **Parameterized queries** – all SQL uses `%s` placeholders to prevent SQL injection.
- **Row-level locking** – `FOR UPDATE` inside a transaction prevents two customers
  booking the same room for overlapping dates simultaneously.
- **Role scoping** – owners can only manage their own hotel, rooms, and bookings.
- **Admin isolation** – admin accounts live in a separate `admins` table; there is
  no public registration endpoint.
