"""
generate_doc.py
---------------
Generates LuxeStay_Hotel_Booking_Management_System.docx
Run: python generate_doc.py
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
import copy

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_NAVY   = RGBColor(0x0D, 0x1B, 0x2A)   # headings
GOLD        = RGBColor(0xC9, 0xA8, 0x4C)   # accent / table header bg
WHITE       = RGBColor(0xFF, 0xFF, 0xFF)
LIGHT_GREY  = RGBColor(0xF5, 0xF5, 0xF5)   # alternate table row

# ── Helper: shade a table cell ────────────────────────────────────────────────
def shade_cell(cell, hex_color: str):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)

# ── Helper: set cell borders ──────────────────────────────────────────────────
def set_table_borders(table):
    tbl   = table._tbl
    tblPr = tbl.tblPr
    tblBorders = OxmlElement("w:tblBorders")
    for side in ("top", "left", "bottom", "right", "insideH", "insideV"):
        border = OxmlElement(f"w:{side}")
        border.set(qn("w:val"),   "single")
        border.set(qn("w:sz"),    "4")
        border.set(qn("w:space"), "0")
        border.set(qn("w:color"), "C9A84C")
        tblBorders.append(border)
    tblPr.append(tblBorders)

# ── Helper: styled table ──────────────────────────────────────────────────────
def add_table(headers, rows, col_widths=None):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_borders(table)

    # Header row
    hdr_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        shade_cell(cell, "C9A84C")
        p   = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold       = True
        run.font.color.rgb = WHITE
        run.font.size  = Pt(9)
        p.alignment    = WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Data rows
    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg  = "F5F5F5" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, val in enumerate(row_data):
            cell = row.cells[c_idx]
            shade_cell(cell, bg)
            p    = cell.paragraphs[0]
            run  = p.add_run(str(val))
            run.font.size  = Pt(9)
            run.font.color.rgb = DARK_NAVY
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    # Column widths
    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)

    doc.add_paragraph()   # spacing after table
    return table

# ── Helper: styled heading ────────────────────────────────────────────────────
def h1(text):
    p = doc.add_heading(text, level=1)
    p.runs[0].font.color.rgb = DARK_NAVY
    p.runs[0].font.size      = Pt(18)
    p.runs[0].bold           = True

def h2(text):
    p = doc.add_heading(text, level=2)
    p.runs[0].font.color.rgb = DARK_NAVY
    p.runs[0].font.size      = Pt(14)
    p.runs[0].bold           = True

def h3(text):
    p = doc.add_heading(text, level=3)
    p.runs[0].font.color.rgb = GOLD
    p.runs[0].font.size      = Pt(12)
    p.runs[0].bold           = True

def body(text, bold=False):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size      = Pt(10.5)
    run.font.color.rgb = DARK_NAVY
    run.bold           = bold
    return p

def bullet(text):
    p   = doc.add_paragraph(style="List Bullet")
    run = p.add_run(text)
    run.font.size      = Pt(10.5)
    run.font.color.rgb = DARK_NAVY

def code_block(text):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.name      = "Courier New"
    run.font.size      = Pt(9)
    run.font.color.rgb = RGBColor(0x2D, 0x2D, 0x2D)
    p.paragraph_format.left_indent  = Inches(0.4)
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(2)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "F0F0F0")
    p._p.get_or_add_pPr().append(shd)
    return p

def divider():
    p   = doc.add_paragraph()
    pPr = p._p.get_or_add_pPr()
    pBdr = OxmlElement("w:pBdr")
    bottom = OxmlElement("w:bottom")
    bottom.set(qn("w:val"),   "single")
    bottom.set(qn("w:sz"),    "6")
    bottom.set(qn("w:color"), "C9A84C")
    pBdr.append(bottom)
    pPr.append(pBdr)


# ══════════════════════════════════════════════════════════════════════════════
#  TITLE PAGE
# ══════════════════════════════════════════════════════════════════════════════
title_p = doc.add_paragraph()
title_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title_p.add_run("🏨  LuxeStay")
run.font.size      = Pt(32)
run.font.bold      = True
run.font.color.rgb = DARK_NAVY

sub_p = doc.add_paragraph()
sub_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
run2 = sub_p.add_run("Hotel Room Booking Management System")
run2.font.size      = Pt(18)
run2.font.color.rgb = GOLD
run2.font.bold      = True

doc.add_paragraph()
sub2 = doc.add_paragraph()
sub2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = sub2.add_run("Project Documentation")
r.font.size      = Pt(13)
r.font.color.rgb = DARK_NAVY
r.font.italic    = True

doc.add_paragraph()
divider()
doc.add_paragraph()

stack_p = doc.add_paragraph()
stack_p.alignment = WD_ALIGN_PARAGRAPH.CENTER
rs = stack_p.add_run("Python 3  ·  Flask  ·  MySQL  ·  HTML5  ·  CSS3  ·  JavaScript")
rs.font.size      = Pt(10)
rs.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  TABLE OF CONTENTS  (manual)
# ══════════════════════════════════════════════════════════════════════════════
h1("Table of Contents")
toc_items = [
    "1.  Project Overview",
    "2.  Objectives",
    "3.  Technology Stack",
    "4.  System Architecture",
    "5.  Database Design",
    "6.  Module Description",
    "7.  User Roles & Features",
    "8.  API Reference",
    "9.  File Structure",
    "10. Setup & Installation",
    "11. How to Run",
    "12. System Workflow",
    "13. Validation & Security",
    "14. Limitations & Future Scope",
]
for item in toc_items:
    bullet(item)

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  1. PROJECT OVERVIEW
# ══════════════════════════════════════════════════════════════════════════════
h1("1.  Project Overview")
divider()
body(
    "LuxeStay is a web-based Hotel Room Booking Management System that allows customers to discover "
    "and book hotel rooms, hotel owners to manage their property and monitor revenue, and administrators "
    "to oversee the entire platform. The system is built with Python (Flask) on the backend, MySQL as "
    "the database, and plain HTML/CSS/JavaScript on the frontend — no external JavaScript frameworks are required."
)
doc.add_paragraph()
body(
    "The platform supports three distinct user roles — Customer, Hotel Owner, and Admin — each with its "
    "own dedicated dashboard and set of operations."
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  2. OBJECTIVES
# ══════════════════════════════════════════════════════════════════════════════
h1("2.  Objectives")
divider()
objectives = [
    "Provide customers with a simple interface to search hotels, check room availability by date, and make or cancel bookings.",
    "Give hotel owners tools to register their hotel, manage rooms, track incoming bookings, and view monthly revenue reports.",
    "Allow administrators to monitor the entire system: view all users, hotels, rooms, and bookings; delete records; and generate platform-wide reports.",
    "Prevent double-booking through transactional overlap checks at the database level.",
    "Keep the architecture simple and deployable on any machine with Python 3 and MySQL.",
]
for o in objectives:
    bullet(o)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  3. TECHNOLOGY STACK
# ══════════════════════════════════════════════════════════════════════════════
h1("3.  Technology Stack")
divider()
add_table(
    ["Layer", "Technology"],
    [
        ["Backend",        "Python 3,  Flask"],
        ["Database",       "MySQL 8.x  (via mysql-connector-python)"],
        ["Frontend",       "HTML5,  CSS3,  Vanilla JavaScript"],
        ["Templating",     "Jinja2  (Flask's built-in engine)"],
        ["Session",        "Flask server-side sessions"],
        ["Deployment",     "Local  (python app.py),  portable to any WSGI host"],
    ],
    col_widths=[1.8, 4.2]
)

body("Python dependencies (requirements.txt):", bold=True)
code_block("mysql-connector-python>=9.0.0\ntabulate>=0.9.0")
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  4. SYSTEM ARCHITECTURE
# ══════════════════════════════════════════════════════════════════════════════
h1("4.  System Architecture")
divider()
body(
    "The system follows a classic three-tier architecture: a browser-based presentation layer, "
    "a Flask application layer, and a MySQL data layer."
)
doc.add_paragraph()
code_block(
    "Browser  (HTML + CSS + JS)\n"
    "        |\n"
    "        |  HTTP requests  (page loads + JSON API calls)\n"
    "        v\n"
    "  Flask Application  (app.py)\n"
    "        |\n"
    "        |  Python function calls\n"
    "        v\n"
    "  database.py  (fetch_all / fetch_one / execute helpers)\n"
    "        |\n"
    "        |  mysql-connector-python\n"
    "        v\n"
    "  MySQL Database  (hotel_booking_db)"
)
doc.add_paragraph()
body(
    "The frontend communicates with the backend exclusively through a REST-style JSON API (/api/... routes). "
    "Page navigation within each dashboard is handled client-side by showing and hiding <div> sections — "
    "no full page reloads occur after the initial load."
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  5. DATABASE DESIGN
# ══════════════════════════════════════════════════════════════════════════════
h1("5.  Database Design")
divider()
body("The database is named hotel_booking_db and contains four tables.")
doc.add_paragraph()

# 5.1 users
h2("5.1  users")
body("Stores both customers and hotel owners in a single table, distinguished by a role column.")
add_table(
    ["Column", "Type", "Description"],
    [
        ["user_id",       "INT (PK, AI)",               "Unique user identifier"],
        ["full_name",     "VARCHAR(100)",                "User's full name"],
        ["email",         "VARCHAR(255) UNIQUE",         "Login email (must be @gmail.com)"],
        ["phone",         "VARCHAR(20)",                 "10-digit phone number"],
        ["password_hash", "VARCHAR(255)",                "Stored password"],
        ["role",          "ENUM('customer','owner')",    "Determines which dashboard is shown"],
        ["created_at",    "TIMESTAMP",                   "Account creation time"],
    ],
    col_widths=[1.5, 2.2, 3.3]
)

# 5.2 admins
h2("5.2  admins")
body("Separate table for administrators. No public registration path exists; admins are created via create_admin.py.")
add_table(
    ["Column", "Type", "Description"],
    [
        ["admin_id",      "INT (PK, AI)",   "Unique admin identifier"],
        ["full_name",     "VARCHAR(100)",   "Admin's name"],
        ["email",         "VARCHAR(255)",   "Login email"],
        ["password_hash", "VARCHAR(255)",   "Stored password"],
        ["created_at",    "TIMESTAMP",      "Account creation time"],
    ],
    col_widths=[1.5, 2.2, 3.3]
)

# 5.3 hotels
h2("5.3  hotels")
body("Each owner can register exactly one hotel (enforced in Python).")
add_table(
    ["Column", "Type", "Description"],
    [
        ["hotel_id",       "INT (PK, AI)",    "Unique hotel identifier"],
        ["owner_id",       "INT (FK→users)",  "Owner who registered this hotel"],
        ["hotel_name",     "VARCHAR(150)",    "Name of the hotel"],
        ["address",        "VARCHAR(255)",    "Street address"],
        ["city",           "VARCHAR(100)",    "City (indexed for search)"],
        ["state",          "VARCHAR(100)",    "State"],
        ["pincode",        "VARCHAR(10)",     "Postal code"],
        ["contact_number", "VARCHAR(20)",     "Hotel phone"],
        ["hotel_email",    "VARCHAR(255)",    "Hotel contact email"],
        ["description",    "TEXT",            "Short description of the hotel"],
        ["created_at",     "TIMESTAMP",       "Registration time"],
    ],
    col_widths=[1.5, 2.2, 3.3]
)

# 5.4 rooms
h2("5.4  rooms")
body("Room numbers are unique within a hotel (composite unique constraint on hotel_id + room_number).")
add_table(
    ["Column", "Type", "Description"],
    [
        ["room_id",         "INT (PK, AI)",                        "Unique room identifier"],
        ["hotel_id",        "INT (FK→hotels)",                     "The hotel this room belongs to"],
        ["room_number",     "VARCHAR(20)",                         "Room number (e.g. '101', 'A-5')"],
        ["room_type",       "ENUM(Single/Double/Deluxe/Suite)",    "Room category"],
        ["price_per_night", "DECIMAL(10,2)",                       "Nightly rate in INR"],
        ["capacity",        "INT",                                 "Maximum number of guests"],
        ["description",     "VARCHAR(255)",                        "Brief description of the room"],
    ],
    col_widths=[1.6, 2.4, 3.0]
)

# 5.5 bookings
h2("5.5  bookings")
body(
    "Core booking table. The overlap rule is enforced both in Python (transaction with SELECT … FOR UPDATE) "
    "and via the date constraint check."
)
add_table(
    ["Column", "Type", "Description"],
    [
        ["booking_id",   "INT (PK, AI)",                                 "Unique booking identifier"],
        ["customer_id",  "INT (FK→users)",                               "Customer who made the booking"],
        ["room_id",      "INT (FK→rooms)",                               "Room that was booked"],
        ["check_in",     "DATE",                                          "Check-in date"],
        ["check_out",    "DATE",                                          "Check-out date"],
        ["total_nights", "INT",                                           "Number of nights"],
        ["total_amount", "DECIMAL(10,2)",                                 "Total cost (nights × price)"],
        ["status",       "ENUM(Confirmed/Checked In/Completed/Cancelled)", "Booking lifecycle state"],
        ["booked_at",    "TIMESTAMP",                                     "Booking creation time"],
    ],
    col_widths=[1.5, 2.5, 3.0]
)

h2("Entity Relationship Summary")
code_block(
    "users (owner) ──< hotels ──< rooms ──< bookings >── users (customer)\n"
    "                             admins  (separate table)"
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  6. MODULE DESCRIPTION
# ══════════════════════════════════════════════════════════════════════════════
h1("6.  Module Description")
divider()

modules = [
    (
        "app.py",
        "The main Flask application. Contains all route definitions — both page routes (which render HTML "
        "templates) and API routes (which return JSON). Key responsibilities include session management, "
        "role-based access control via decorators, all business logic (registration, authentication, "
        "hotel/room CRUD, booking creation and cancellation, revenue aggregation, admin reporting), and "
        "JSON serialization helpers to safely convert Decimal and date objects from MySQL."
    ),
    (
        "database.py",
        "Central database access layer. All queries go through three helpers: get_connection() (context "
        "manager), fetch_all() (returns a list of dicts), fetch_one() (returns first row or None), and "
        "execute() (runs INSERT/UPDATE/DELETE and returns the last inserted row ID)."
    ),
    (
        "config.py",
        "Database connection settings. All values can be overridden with environment variables "
        "(HOTEL_DB_HOST, HOTEL_DB_PORT, HOTEL_DB_USER, HOTEL_DB_PASSWORD, HOTEL_DB_NAME) so credentials "
        "are never hard-coded for production."
    ),
    (
        "create_admin.py",
        "A one-time utility script to create an admin account directly in the database, since admins "
        "cannot self-register through the web interface."
    ),
    (
        "templates/base.html",
        "Shared Jinja2 base layout containing CSS/JS links and common structure extended by all other templates."
    ),
    (
        "templates/index.html",
        "Public landing page with navbar, hero section, feature highlights, how-it-works steps, "
        "contact form, login modal, and registration modal."
    ),
    (
        "templates/customer.html",
        "Customer dashboard — all features in a sidebar-driven single-page layout."
    ),
    (
        "templates/owner.html",
        "Hotel owner dashboard — hotel management, room management, bookings, and revenue."
    ),
    (
        "templates/admin.html",
        "Administrator dashboard — all records, delete operations, and system-wide reports."
    ),
    (
        "static/js/home.js",
        "Handles login, registration (including @gmail.com validation), and the contact form on the landing page."
    ),
    (
        "static/js/customer.js",
        "All customer dashboard logic: browse hotels, search, check availability, book, cancel, profile."
    ),
    (
        "static/js/owner.js",
        "Owner dashboard logic: register/update hotel, add/update/delete rooms, view bookings, update status, revenue."
    ),
    (
        "static/js/admin.js",
        "Admin dashboard logic: view all records, delete accounts and hotels, reports."
    ),
    (
        "static/js/dashboard.js",
        "Shared utilities for all three dashboards: sidebar toggle, section switching, logout, password change, toast notifications, and table filtering."
    ),
    (
        "static/js/utils.js",
        "Shared low-level helpers: API fetch wrapper, toast display, and common UI utilities."
    ),
]
for name, desc in modules:
    h3(name)
    body(desc)
    doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  7. USER ROLES & FEATURES
# ══════════════════════════════════════════════════════════════════════════════
h1("7.  User Roles & Features")
divider()

h2("7.1  Customer")
body("Accesses the system at /customer after logging in with the Customer role.")
add_table(
    ["Feature", "Description"],
    [
        ["Dashboard Overview",   "Stat cards (total bookings, upcoming stays, completed, cancelled) and recent bookings"],
        ["All Hotels",           "Browse the full list of registered hotels in a filterable table"],
        ["Search Hotels",        "Search by hotel name or city"],
        ["Check Availability",   "Select a hotel and date range to see available rooms"],
        ["Book a Room",          "Select hotel, room, and dates; view live booking summary; confirm booking"],
        ["My Bookings",          "View full booking history with status"],
        ["Cancel Booking",       "Cancel any future confirmed booking"],
        ["My Profile",           "View account details"],
        ["Update Profile",       "Update full name and phone number"],
        ["Change Password",      "Update password with current-password verification"],
    ],
    col_widths=[1.8, 5.2]
)

h2("7.2  Hotel Owner")
body("Accesses the system at /owner after logging in with the Hotel Owner role.")
add_table(
    ["Feature", "Description"],
    [
        ["Dashboard Overview",    "Stat cards (rooms, bookings, revenue, status counts) and recent bookings"],
        ["Register Hotel",        "Register a hotel (one per owner) with full address and contact details"],
        ["View Hotel",            "View full hotel details"],
        ["Update Hotel",          "Edit any hotel field"],
        ["Add Room",              "Add a room with number, type, price, capacity, and description"],
        ["View Rooms",            "Filterable table of all rooms"],
        ["Update Room",           "Edit room type, price, capacity, and description"],
        ["Delete Room",           "Delete a room (blocked if active/future bookings exist)"],
        ["All Bookings",          "View all bookings for the hotel with customer names"],
        ["Update Booking Status", "Advance booking status: Confirmed → Checked In → Completed"],
        ["Revenue Report",        "Total revenue and a month-by-month revenue breakdown table"],
        ["Change Password",       "Same as customer"],
    ],
    col_widths=[1.8, 5.2]
)

h2("7.3  Administrator")
body("Accesses the system at /admin after logging in with the Admin role.")
add_table(
    ["Feature", "Description"],
    [
        ["Dashboard Overview",   "Platform-wide stat cards and recent bookings"],
        ["Customers",            "View all registered customers in a filterable table"],
        ["Hotel Owners",         "View all registered hotel owners"],
        ["Hotels",               "View all hotels with owner names"],
        ["Rooms",                "View all rooms across all hotels"],
        ["Bookings",             "View all bookings across the platform"],
        ["Delete Customer",      "Delete a customer account (cascades to their bookings)"],
        ["Delete Owner",         "Delete an owner account (cascades to their hotel and rooms)"],
        ["Delete Hotel",         "Delete a hotel (cascades to its rooms)"],
        ["System Reports",       "Hotel-wise revenue, monthly bookings, customer-wise spending, status distribution"],
        ["Change Password",      "Same as customer"],
    ],
    col_widths=[1.8, 5.2]
)

# ══════════════════════════════════════════════════════════════════════════════
#  8. API REFERENCE
# ══════════════════════════════════════════════════════════════════════════════
h1("8.  API Reference")
divider()
body("All API routes are prefixed with /api/. They accept and return JSON.")
doc.add_paragraph()

h2("Authentication")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["POST", "/api/register",  "Public", "Register a new customer or owner"],
        ["POST", "/api/login",     "Public", "Log in (customer, owner, or admin)"],
        ["POST", "/api/logout",    "Any",    "End the session"],
        ["GET",  "/api/session",   "Public", "Check current session state"],
    ],
    col_widths=[0.8, 2.2, 0.8, 3.2]
)

h2("Hotels")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["GET",  "/api/hotels",             "Public", "List all hotels"],
        ["GET",  "/api/hotels/search",      "Public", "Search hotels by name or city (?q=&by=)"],
        ["GET",  "/api/hotels/my",          "Owner",  "Get the authenticated owner's hotel"],
        ["POST", "/api/hotels/register",    "Owner",  "Register a new hotel"],
        ["PUT",  "/api/hotels/update",      "Owner",  "Update hotel details"],
    ],
    col_widths=[0.8, 2.5, 0.8, 2.9]
)

h2("Rooms")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["GET",    "/api/rooms/<hotel_id>",             "Public",  "List all rooms for a hotel"],
        ["GET",    "/api/rooms/<hotel_id>/available",   "Public",  "List available rooms for given dates"],
        ["GET",    "/api/rooms/my",                     "Owner",   "List rooms for the owner's hotel"],
        ["POST",   "/api/rooms/add",                    "Owner",   "Add a new room"],
        ["PUT",    "/api/rooms/update/<room_id>",        "Owner",   "Update a room"],
        ["DELETE", "/api/rooms/delete/<room_id>",        "Owner",   "Delete a room"],
    ],
    col_widths=[0.9, 2.8, 0.9, 2.4]
)

h2("Bookings")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["GET", "/api/bookings/my",                        "Customer", "Get the customer's own bookings"],
        ["GET", "/api/bookings/hotel",                     "Owner",    "Get all bookings for the owner's hotel"],
        ["POST","/api/bookings/create",                    "Customer", "Create a new booking"],
        ["PUT", "/api/bookings/cancel/<booking_id>",        "Customer", "Cancel a future confirmed booking"],
        ["PUT", "/api/bookings/status/<booking_id>",        "Owner",    "Advance booking status"],
    ],
    col_widths=[0.8, 2.8, 1.0, 2.4]
)

h2("Profile")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["GET", "/api/profile",                  "Any", "Get own profile"],
        ["PUT", "/api/profile/update",            "Any", "Update full name and phone"],
        ["PUT", "/api/profile/change-password",   "Any", "Change password"],
    ],
    col_widths=[0.8, 2.5, 0.7, 3.0]
)

h2("Revenue")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["GET", "/api/revenue", "Owner", "Total and monthly revenue for the owner's hotel"],
    ],
    col_widths=[0.8, 2.0, 0.8, 3.4]
)

h2("Admin")
add_table(
    ["Method", "Endpoint", "Auth", "Description"],
    [
        ["GET",    "/api/admin/stats",                  "Admin", "Platform-wide statistics"],
        ["GET",    "/api/admin/customers",              "Admin", "List all customers"],
        ["GET",    "/api/admin/owners",                 "Admin", "List all hotel owners"],
        ["GET",    "/api/admin/hotels",                 "Admin", "List all hotels"],
        ["GET",    "/api/admin/rooms",                  "Admin", "List all rooms"],
        ["GET",    "/api/admin/bookings",               "Admin", "List all bookings"],
        ["GET",    "/api/admin/search",                 "Admin", "Search across users and hotels"],
        ["GET",    "/api/admin/reports",                "Admin", "Hotel-wise, monthly, customer-wise reports"],
        ["DELETE", "/api/admin/delete/customer/<id>",   "Admin", "Delete a customer"],
        ["DELETE", "/api/admin/delete/owner/<id>",      "Admin", "Delete an owner"],
        ["DELETE", "/api/admin/delete/hotel/<id>",      "Admin", "Delete a hotel"],
    ],
    col_widths=[0.9, 2.8, 0.8, 2.5]
)

# ══════════════════════════════════════════════════════════════════════════════
#  9. FILE STRUCTURE
# ══════════════════════════════════════════════════════════════════════════════
h1("9.  File Structure")
divider()
code_block(
    "proj3/\n"
    "├── app.py                    # Flask application and all routes\n"
    "├── config.py                 # Database configuration\n"
    "├── database.py               # Database helper functions\n"
    "├── create_admin.py           # Script to create an admin account\n"
    "├── requirements.txt          # Python dependencies\n"
    "│\n"
    "├── database/\n"
    "│   └── hotel_booking.sql     # SQL script to create the database schema\n"
    "│\n"
    "├── templates/\n"
    "│   ├── base.html             # Shared base template\n"
    "│   ├── index.html            # Public landing page\n"
    "│   ├── customer.html         # Customer dashboard\n"
    "│   ├── owner.html            # Hotel owner dashboard\n"
    "│   └── admin.html            # Admin dashboard\n"
    "│\n"
    "└── static/\n"
    "    ├── css/\n"
    "    │   ├── home.css          # Landing page styles\n"
    "    │   └── style.css         # Dashboard styles\n"
    "    └── js/\n"
    "        ├── utils.js          # Shared API wrapper and utilities\n"
    "        ├── dashboard.js      # Shared dashboard functions\n"
    "        ├── home.js           # Landing page logic\n"
    "        ├── customer.js       # Customer dashboard logic\n"
    "        ├── owner.js          # Owner dashboard logic\n"
    "        └── admin.js          # Admin dashboard logic"
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  10. SETUP & INSTALLATION
# ══════════════════════════════════════════════════════════════════════════════
h1("10.  Setup & Installation")
divider()

h2("Prerequisites")
bullet("Python 3.10 or higher")
bullet("MySQL 8.x running locally")
bullet("pip")
doc.add_paragraph()

h2("Step 1 — Install Python dependencies")
code_block("cd C:\\proj3\npython -m pip install -r requirements.txt")

h2("Step 2 — Create the database")
body("Open MySQL Workbench or the MySQL command line and run:")
code_block("source C:/proj3/database/hotel_booking.sql")
body(
    "This creates the hotel_booking_db database and all four tables. "
    "The script is idempotent and safe to run multiple times."
)
doc.add_paragraph()

h2("Step 3 — Configure database credentials")
body("The defaults in config.py are:")
add_table(
    ["Setting", "Default Value"],
    [
        ["Host",     "127.0.0.1"],
        ["Port",     "3306"],
        ["User",     "root"],
        ["Password", "Vishal@123"],
        ["Database", "hotel_booking_db"],
    ],
    col_widths=[1.5, 3.5]
)
body("To override without editing source code, set environment variables before starting the app:")
code_block("$env:HOTEL_DB_USER     = \"root\"\n$env:HOTEL_DB_PASSWORD = \"yourpassword\"")

h2("Step 4 — Create an admin account")
code_block("python create_admin.py")
body("Follow the prompts to set the admin's name, email, and password.")
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  11. HOW TO RUN
# ══════════════════════════════════════════════════════════════════════════════
h1("11.  How to Run")
divider()
code_block("cd C:\\proj3\npython app.py")
doc.add_paragraph()
body("Open a browser and go to:  http://127.0.0.1:5000")
doc.add_paragraph()
body(
    "The landing page will load. Use the Sign Up button to register as a customer or hotel owner, "
    "or use the role tabs on the Login modal to access any of the three portals."
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  12. SYSTEM WORKFLOW
# ══════════════════════════════════════════════════════════════════════════════
h1("12.  System Workflow")
divider()

h2("Customer Workflow")
code_block(
    "Register (gmail.com email required)\n"
    "    → Login as Customer\n"
    "    → Browse / Search Hotels\n"
    "    → Check Room Availability  (select hotel + dates)\n"
    "    → Book a Room  (confirm booking summary)\n"
    "    → View My Bookings\n"
    "    → Cancel Booking  (if future + Confirmed status)"
)

h2("Hotel Owner Workflow")
code_block(
    "Register (gmail.com email required)\n"
    "    → Login as Owner\n"
    "    → Register Hotel  (one hotel per owner)\n"
    "    → Add Rooms to the Hotel\n"
    "    → View incoming Bookings from Customers\n"
    "    → Update Booking Status:  Confirmed → Checked In → Completed\n"
    "    → View Revenue Report  (total + monthly breakdown)"
)

h2("Admin Workflow")
code_block(
    "Login as Admin  (created via create_admin.py, no public registration)\n"
    "    → View Platform Statistics\n"
    "    → Browse all Customers, Owners, Hotels, Rooms, Bookings\n"
    "    → Delete Customer / Owner / Hotel as needed\n"
    "    → View System-wide Reports"
)

h2("Booking Status Lifecycle")
code_block(
    "[Created] → Confirmed → Checked In → Completed\n"
    "                ↓\n"
    "            Cancelled  (by customer, only if future date)"
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  13. VALIDATION & SECURITY
# ══════════════════════════════════════════════════════════════════════════════
h1("13.  Validation & Security")
divider()

h2("Input Validation")
add_table(
    ["Validation Check", "Where Enforced"],
    [
        ["All registration fields required",              "Frontend (JS) + Backend (Python)"],
        ["Email must end with @gmail.com",                "Frontend (JS) in handleRegister"],
        ["Email uniqueness",                              "MySQL UNIQUE constraint + IntegrityError catch"],
        ["Passwords must match",                          "Frontend (JS)"],
        ["Phone must be 10 digits",                       "HTML pattern attribute"],
        ["Check-out must be after check-in",              "Frontend + Backend"],
        ["Check-in must be a future date",                "Backend"],
        ["Room number unique within hotel",               "MySQL UNIQUE constraint"],
        ["Price > 0, Capacity > 0",                       "MySQL CHECK constraints"],
        ["Room type must be valid",                       "Backend ENUM validation"],
        ["Cannot delete a room with active bookings",     "Backend query check"],
        ["Cannot cancel a past or non-confirmed booking", "Backend query check"],
    ],
    col_widths=[3.5, 3.5]
)

h2("Access Control")
bullet("All API routes use @api_login_required(role=...) decorators.")
bullet("Page routes use @login_required(role=...) to redirect unauthenticated or wrong-role users.")
bullet("Admin accounts have no public registration endpoint.")
doc.add_paragraph()

h2("Double-Booking Prevention")
body("When a booking is created, the backend:")
steps = [
    "Opens a MySQL transaction.",
    "Locks the room row with SELECT … FOR UPDATE.",
    "Checks for any overlapping non-cancelled booking.",
    "Only commits the new booking if no overlap is found.",
]
for i, s in enumerate(steps, 1):
    p = doc.add_paragraph(style="List Number")
    run = p.add_run(s)
    run.font.size      = Pt(10.5)
    run.font.color.rgb = DARK_NAVY
doc.add_paragraph()
body("This prevents race conditions when two customers try to book the same room simultaneously.")
doc.add_paragraph()

h2("SQL Injection Prevention")
body(
    "All database queries use parameterized statements (%s placeholders via mysql-connector-python). "
    "No user input is ever interpolated directly into a query string."
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  14. LIMITATIONS & FUTURE SCOPE
# ══════════════════════════════════════════════════════════════════════════════
h1("14.  Limitations & Future Scope")
divider()

h2("Current Limitations")
limitations = [
    "Passwords are stored as plain text. A production system must use a hashing library such as bcrypt or werkzeug.security.",
    "The application uses Flask's default development server. For production, deploy behind a WSGI server such as Gunicorn with Nginx.",
    "Payment integration is not implemented; booking confirmation is immediate without any payment gateway.",
    "No email notifications are sent on booking confirmation or cancellation.",
    "Each owner can register only one hotel.",
    "The admin can delete records but cannot create or modify users or hotels.",
]
for lim in limitations:
    bullet(lim)
doc.add_paragraph()

h2("Future Scope")
future = [
    "Password hashing using bcrypt.",
    "Email notifications (booking confirmation, cancellation) via SMTP or a transactional email service.",
    "Payment gateway integration (Razorpay or Stripe) for real transactions.",
    "Image uploads for hotels and rooms.",
    "Multiple hotels per owner with an upgraded ownership model.",
    "Review and rating system for hotels.",
    "Advanced reporting with charts (Chart.js or similar).",
    "REST API versioning and OpenAPI/Swagger documentation.",
    "Docker deployment for consistent environment setup.",
]
for f in future:
    bullet(f)
doc.add_paragraph()

# ── Footer note ───────────────────────────────────────────────────────────────
divider()
foot = doc.add_paragraph()
foot.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = foot.add_run("Documentation prepared for LuxeStay — Hotel Room Booking Management System")
r.font.size      = Pt(9)
r.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
r.font.italic    = True

foot2 = doc.add_paragraph()
foot2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = foot2.add_run("Stack: Python 3 · Flask · MySQL · HTML5 · CSS3 · JavaScript")
r2.font.size      = Pt(9)
r2.font.color.rgb = RGBColor(0x88, 0x88, 0x88)
r2.font.italic    = True

# ── Save ──────────────────────────────────────────────────────────────────────
out_path = r"C:\proj3\LuxeStay_Hotel_Booking_Management_System.docx"
doc.save(out_path)
print(f"Saved → {out_path}")
