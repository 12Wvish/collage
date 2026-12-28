"""
generate_testing_doc.py
-----------------------
Generates LuxeStay_Testing_and_Validation.docx
Run: python generate_testing_doc.py
"""

from docx import Document
from docx.shared import Pt, RGBColor, Inches, Cm
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_ALIGN_VERTICAL
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

doc = Document()

# ── Page margins ──────────────────────────────────────────────────────────────
for section in doc.sections:
    section.top_margin    = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.left_margin   = Cm(3.0)
    section.right_margin  = Cm(2.5)

# ── Colour palette ────────────────────────────────────────────────────────────
DARK_NAVY  = RGBColor(0x0D, 0x1B, 0x2A)
GOLD       = RGBColor(0xC9, 0xA8, 0x4C)
WHITE      = RGBColor(0xFF, 0xFF, 0xFF)
GREY_TEXT  = RGBColor(0x55, 0x55, 0x55)
PASS_GREEN = RGBColor(0x1E, 0x8B, 0x4C)
FAIL_RED   = RGBColor(0xC0, 0x39, 0x2B)

# ── Cell shading ──────────────────────────────────────────────────────────────
def shade_cell(cell, hex_color):
    tc   = cell._tc
    tcPr = tc.get_or_add_tcPr()
    shd  = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  hex_color)
    tcPr.append(shd)

# ── Table borders ─────────────────────────────────────────────────────────────
def set_table_borders(table, color="C9A84C"):
    tbl    = table._tbl
    tblPr  = tbl.tblPr
    tblBorders = OxmlElement("w:tblBorders")
    for side in ("top","left","bottom","right","insideH","insideV"):
        b = OxmlElement(f"w:{side}")
        b.set(qn("w:val"),   "single")
        b.set(qn("w:sz"),    "4")
        b.set(qn("w:space"), "0")
        b.set(qn("w:color"), color)
        tblBorders.append(b)
    tblPr.append(tblBorders)

# ── Generic styled table ──────────────────────────────────────────────────────
def add_table(headers, rows, col_widths=None, hdr_color="C9A84C"):
    table = doc.add_table(rows=1 + len(rows), cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.LEFT
    set_table_borders(table)

    hdr_row = table.rows[0]
    for i, h in enumerate(headers):
        cell = hdr_row.cells[i]
        shade_cell(cell, hdr_color)
        p   = cell.paragraphs[0]
        run = p.add_run(h)
        run.bold            = True
        run.font.color.rgb  = WHITE
        run.font.size       = Pt(9)
        p.alignment         = WD_ALIGN_PARAGRAPH.CENTER
        cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    for r_idx, row_data in enumerate(rows):
        row = table.rows[r_idx + 1]
        bg  = "F5F5F5" if r_idx % 2 == 0 else "FFFFFF"
        for c_idx, (val, bold, color) in enumerate(row_data):
            cell = row.cells[c_idx]
            shade_cell(cell, bg)
            p    = cell.paragraphs[0]
            run  = p.add_run(str(val))
            run.font.size      = Pt(9)
            run.bold           = bold
            run.font.color.rgb = color if color else DARK_NAVY
            cell.vertical_alignment = WD_ALIGN_VERTICAL.CENTER

    if col_widths:
        for i, w in enumerate(col_widths):
            for row in table.rows:
                row.cells[i].width = Inches(w)

    doc.add_paragraph()
    return table

def plain_row(values):
    """Convert plain string list to (val, False, None) tuples."""
    return [(v, False, None) for v in values]

def pass_row(values):
    """Last cell green PASS."""
    r = [(v, False, None) for v in values[:-1]]
    r.append((values[-1], True, PASS_GREEN))
    return r

# ── Heading helpers ───────────────────────────────────────────────────────────
def h1(text):
    p = doc.add_heading(text, level=1)
    for run in p.runs:
        run.font.color.rgb = DARK_NAVY
        run.font.size      = Pt(18)
        run.bold           = True

def h2(text):
    p = doc.add_heading(text, level=2)
    for run in p.runs:
        run.font.color.rgb = DARK_NAVY
        run.font.size      = Pt(14)
        run.bold           = True

def h3(text):
    p = doc.add_heading(text, level=3)
    for run in p.runs:
        run.font.color.rgb = GOLD
        run.font.size      = Pt(12)
        run.bold           = True

def body(text, bold=False, color=None):
    p   = doc.add_paragraph()
    run = p.add_run(text)
    run.font.size      = Pt(10.5)
    run.font.color.rgb = color if color else DARK_NAVY
    run.bold           = bold
    return p

def bullet(text, bold_prefix=None):
    p = doc.add_paragraph(style="List Bullet")
    if bold_prefix:
        rb = p.add_run(bold_prefix)
        rb.bold            = True
        rb.font.size       = Pt(10.5)
        rb.font.color.rgb  = DARK_NAVY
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

def caption(text):
    p   = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.font.size      = Pt(9)
    run.font.color.rgb = GREY_TEXT
    run.font.italic    = True
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(10)

def screen_placeholder(fig_num, title, description):
    """Renders a styled figure placeholder block."""
    p = doc.add_paragraph()
    p.paragraph_format.left_indent = Inches(0.3)
    shd = OxmlElement("w:shd")
    shd.set(qn("w:val"),   "clear")
    shd.set(qn("w:color"), "auto")
    shd.set(qn("w:fill"),  "FDF8EC")
    p._p.get_or_add_pPr().append(shd)
    r1 = p.add_run(f"Figure {fig_num}: {title}\n")
    r1.bold            = True
    r1.font.size       = Pt(10)
    r1.font.color.rgb  = DARK_NAVY
    r2 = p.add_run(description)
    r2.font.size       = Pt(9.5)
    r2.font.color.rgb  = GREY_TEXT
    doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  TITLE PAGE
# ══════════════════════════════════════════════════════════════════════════════
tp = doc.add_paragraph()
tp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = tp.add_run("🏨  LuxeStay")
r.font.size      = Pt(32)
r.bold           = True
r.font.color.rgb = DARK_NAVY

sp = doc.add_paragraph()
sp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = sp.add_run("Hotel Room Booking Management System")
r2.font.size      = Pt(18)
r2.bold           = True
r2.font.color.rgb = GOLD

doc.add_paragraph()
cp = doc.add_paragraph()
cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r3 = cp.add_run("Chapter 7 — Testing & Validations")
r3.font.size      = Pt(14)
r3.font.color.rgb = DARK_NAVY
r3.font.italic    = True

doc.add_paragraph()
divider()
doc.add_paragraph()

sp2 = doc.add_paragraph()
sp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r4 = sp2.add_run("Stack: Python 3  ·  Flask  ·  MySQL 8  ·  HTML5  ·  CSS3  ·  JavaScript")
r4.font.size      = Pt(10)
r4.font.color.rgb = GREY_TEXT
r4.font.italic    = True

doc.add_page_break()

# ══════════════════════════════════════════════════════════════════════════════
#  CHAPTER INTRO
# ══════════════════════════════════════════════════════════════════════════════
h1("7.  Testing & Validations")
divider()
body(
    "Software testing and validation ensure that LuxeStay — Hotel Room Booking Management System "
    "satisfies functional, security, and data-integrity requirements before deployment. This chapter "
    "presents the testing strategy followed by Test Case Designs and Outcome Reports for Unit, "
    "Integration, and System Testing, concluding with live validation evidence gathered from the "
    "running application."
)
doc.add_paragraph()

# ══════════════════════════════════════════════════════════════════════════════
#  7.1  STRATEGY
# ══════════════════════════════════════════════════════════════════════════════
h2("7.1  Testing Strategy & Methodology")
divider()

h3("7.1.1  Concept and Objectives of Software Testing")
body(
    "Software testing verifies and validates that the application meets specified requirements, "
    "handles boundary inputs gracefully, and operates reliably under real-world usage. Verification "
    "checks component logic (building the system right), while validation confirms end-to-end "
    "booking and management workflows (building the right system)."
)
doc.add_paragraph()

h3("7.1.2  Manual Testing Strategy")
body(
    "LuxeStay is a web application tested entirely through manual black-box and grey-box techniques, "
    "executed via the browser UI and confirmed against the MySQL database. Testing covers three levels:"
)
doc.add_paragraph()
bullet("Unit-level validation:  ", "Individual field validators and API endpoint guards tested in isolation by submitting controlled inputs through the browser form and observing toast feedback and HTTP responses.")
bullet("Integration-level validation:  ", "Cross-module flows tested end-to-end — for example, confirming that a booking creation atomically checks availability, deducts no inventory (this system has none), and persists the correct status and amount.")
bullet("System-level validation:  ", "Full role-based workflows from landing page through dashboard operations tested as a complete application, verifying role isolation, session handling, cascade deletes, and revenue aggregation.")
doc.add_paragraph()

h3("7.1.3  Deployment Verification")
body(
    "Deployment testing confirms that the Flask development server starts cleanly on port 5000, "
    "the MySQL schema initializes correctly from hotel_booking.sql, all three role dashboards "
    "render after login, and the session correctly redirects unauthenticated users to the landing page."
)
doc.add_paragraph()

# Strategy Summary Table
body("Table 7.1: Summary of Testing Strategy", bold=True)
add_table(
    ["Testing Level", "Execution Mode", "Techniques Applied", "Module Scope"],
    [
        plain_row(["Unit Testing",        "Manual — Browser + DB Query",        "Black-Box Field Validation, HTTP Response Inspection",        "Registration, Login, Room Add/Delete, Booking Create/Cancel  (UT-01 to UT-10)"]),
        plain_row(["Integration Testing", "Manual — Full Request-Response Cycle","Service-API-MySQL flow verification, session propagation",     "Auth → Dashboard, Booking Create overlap check, Owner status advance  (IT-01 to IT-04)"]),
        plain_row(["System Testing",      "Manual End-to-End Browser",           "Black-Box Functional, RBAC, Boundary UI, Cascade Delete",    "Full login-to-DB workflows across Customer, Owner, Admin portals  (ST-01 to ST-04)"]),
        plain_row(["Deployment Testing",  "Flask dev server + MySQL 8 smoke run","Schema init, session redirect, role routing verification",    "app.py startup, hotel_booking.sql, DB_CONFIG env loading"]),
    ],
    col_widths=[1.4, 1.5, 2.2, 2.9]
)
caption("Table 7.1 — Testing Strategy & Deployment Verification")

# ══════════════════════════════════════════════════════════════════════════════
#  7.2  UNIT TESTING
# ══════════════════════════════════════════════════════════════════════════════
h2("7.2  Unit Testing")
divider()

h3("7.2.1  Unit Testing — Test Case Designs")
body(
    "Unit testing isolates individual validation rules and API endpoint guards. Each test case "
    "submits a controlled input through the browser form or directly via the REST API and "
    "observes the response — a toast error message on the frontend, or an HTTP status code and "
    "JSON error body on the backend."
)
doc.add_paragraph()

body("Table 7.2: Unit Testing — Test Case Designs (UT-01 to UT-10)", bold=True)
add_table(
    ["ID", "Module / Function Tested", "Input / Test Data", "Expected Result"],
    [
        plain_row(["UT-01", "Registration — @gmail.com email validation\n(home.js → handleRegister)",
                   "Email entered as: user@yahoo.com\nuser@hotmail.com\nuser@outlook.com",
                   "Frontend blocks submission before API call;\nToast: 'Only @gmail.com addresses are allowed.'"]),
        plain_row(["UT-02", "Registration — password match check\n(home.js → handleRegister)",
                   "Password: 'Secret123'\nConfirm: 'Different99'",
                   "Frontend blocks submission;\nToast: 'Passwords do not match.'"]),
        plain_row(["UT-03", "Registration — required field guard\n(app.py → api_register)",
                   "POST /api/register with full_name='' (empty string)",
                   "HTTP 400;\nJSON: {\"error\": \"All fields are required.\"}"]),
        plain_row(["UT-04", "Registration — duplicate email guard\n(app.py → api_register + MySQL UNIQUE)",
                   "Register twice with same email: test@gmail.com",
                   "HTTP 409;\nJSON: {\"error\": \"Email already registered. Please log in.\"}"]),
        plain_row(["UT-05", "Login — invalid credentials\n(app.py → api_login)",
                   "Email: notexist@gmail.com\nPassword: wrongpass\nRole: customer",
                   "HTTP 401;\nJSON: {\"error\": \"Invalid email or password.\"}"]),
        plain_row(["UT-06", "Login — role mismatch\n(app.py → api_login)",
                   "Register as 'owner', then attempt login as 'customer' with same credentials",
                   "HTTP 401;\nJSON: {\"error\": \"Invalid email or password.\"}"]),
        plain_row(["UT-07", "Room Add — invalid room type\n(app.py → api_add_room)",
                   "POST /api/rooms/add with room_type='Penthouse' (not in ENUM)",
                   "HTTP 400;\nJSON: {\"error\": \"Invalid room type.\"}"]),
        plain_row(["UT-08", "Room Add — duplicate room number\n(app.py → api_add_room + MySQL UNIQUE)",
                   "Add room_number='101' twice to the same hotel",
                   "HTTP 409;\nJSON: {\"error\": \"Room '101' already exists in your hotel.\"}"]),
        plain_row(["UT-09", "Booking — past check-in date guard\n(app.py → api_create_booking)",
                   "POST /api/bookings/create with check_in = yesterday's date",
                   "HTTP 400;\nJSON: {\"error\": \"Check-in must be a future date.\"}"]),
        plain_row(["UT-10", "Booking — check-out before check-in\n(app.py → api_create_booking)",
                   "check_in='2026-12-20', check_out='2026-12-18'",
                   "HTTP 400;\nJSON: {\"error\": \"check_out must be after check_in.\"}"]),
    ],
    col_widths=[0.5, 1.9, 2.3, 2.3]
)
caption("Table 7.2 — Unit Testing: Test Case Designs (UT-01 to UT-10)")

h3("7.2.2  Unit Testing — Outcome Report")
body("All 10 unit test cases executed manually via browser and Postman/curl. All passed with the exact expected response.")
doc.add_paragraph()

body("Table 7.3: Unit Testing — Outcome Report", bold=True)
add_table(
    ["Test ID", "Module Tested", "Actual Outcome", "Status"],
    [
        pass_row(["UT-01", "Email domain validation (JS)",          "Non-gmail addresses blocked; correct toast shown",                    "✔ Pass"]),
        pass_row(["UT-02", "Password match check (JS)",             "Mismatched passwords blocked before API call",                        "✔ Pass"]),
        pass_row(["UT-03", "Required field guard (Flask)",          "HTTP 400 returned with correct JSON error",                           "✔ Pass"]),
        pass_row(["UT-04", "Duplicate email guard (MySQL UNIQUE)",  "HTTP 409 returned; original record unaffected",                       "✔ Pass"]),
        pass_row(["UT-05", "Invalid credentials (Flask)",           "HTTP 401; no session created",                                        "✔ Pass"]),
        pass_row(["UT-06", "Role mismatch on login (Flask)",        "HTTP 401; wrong-role user cannot access dashboard",                   "✔ Pass"]),
        pass_row(["UT-07", "Invalid room type (Flask ENUM check)",  "HTTP 400; room not inserted",                                         "✔ Pass"]),
        pass_row(["UT-08", "Duplicate room number (MySQL UNIQUE)",  "HTTP 409; duplicate room blocked",                                    "✔ Pass"]),
        pass_row(["UT-09", "Past check-in date guard (Flask)",      "HTTP 400; booking not created",                                       "✔ Pass"]),
        pass_row(["UT-10", "Date order validation (Flask)",         "HTTP 400; check_out < check_in rejected",                             "✔ Pass"]),
    ],
    col_widths=[0.6, 2.0, 3.0, 0.8]
)
caption("Table 7.3 — Unit Testing: Outcome Report")

# ══════════════════════════════════════════════════════════════════════════════
#  7.3  INTEGRATION TESTING
# ══════════════════════════════════════════════════════════════════════════════
h2("7.3  Integration Testing")
divider()

h3("7.3.1  Integration Testing — Test Case Designs")
body(
    "Integration testing verifies that multiple layers of the system work correctly together — "
    "the browser frontend, the Flask API layer, the database helper functions, and the MySQL "
    "transactional engine. Each test scenario exercises a full request-response cycle that "
    "touches at least two modules."
)
doc.add_paragraph()

body("Table 7.4: Integration Testing — Test Case Designs (IT-01 to IT-04)", bold=True)
add_table(
    ["ID", "Integrated Modules", "Test Scenario & Input Data", "Expected Integrated Outcome"],
    [
        plain_row(["IT-01",
                   "home.js → POST /api/register\n→ database.execute()\n→ MySQL users table\n→ Flask session",
                   "New user: full_name='Raj Sharma', email='raj@gmail.com', phone='9876543210', password='Secret@123', role='customer'",
                   "Row inserted into users; Flask session populated with user_id, full_name, email, role; browser redirected to /customer"]),
        plain_row(["IT-02",
                   "customer.js → POST /api/bookings/create\n→ get_connection() transaction\n→ SELECT…FOR UPDATE\n→ INSERT bookings\n→ MySQL bookings table",
                   "room_id=5, check_in='2026-09-10', check_out='2026-09-13' (3 nights, room price ₹2,500/night)",
                   "Booking row inserted with total_nights=3, total_amount=7500.00, status='Confirmed'; HTTP 200 with booking_id and total"]),
        plain_row(["IT-03",
                   "customer.js → POST /api/bookings/create (concurrent overlap)\n→ SELECT…FOR UPDATE lock\n→ Overlap query\n→ Rollback",
                   "Second booking attempt for same room_id=5 overlapping dates: check_in='2026-09-11', check_out='2026-09-14'",
                   "HTTP 409; JSON: {'error': 'Room is already booked for those dates.'}; original booking unaffected; no duplicate row in DB"]),
        plain_row(["IT-04",
                   "owner.js → PUT /api/bookings/status/<id>\n→ database.fetch_one() ownership check\n→ database.execute() UPDATE\n→ MySQL bookings.status",
                   "Owner advances booking_id=1 (status='Confirmed') to 'Checked In', then again to 'Completed'",
                   "First call: status updated to 'Checked In'; HTTP 200. Second call: status updated to 'Completed'; HTTP 200. Third call attempt: HTTP 400 — status cannot be advanced further"]),
    ],
    col_widths=[0.5, 2.0, 2.3, 2.2]
)
caption("Table 7.4 — Integration Testing: Test Case Designs (IT-01 to IT-04)")

h3("7.3.2  Integration Testing — Outcome Report")
body("Table 7.5: Integration Testing — Outcome Report", bold=True)
add_table(
    ["Test ID", "Verification Mode", "Observed Result", "Status"],
    [
        pass_row(["IT-01", "Browser registration form + MySQL SELECT",   "User row confirmed in users table; session active; /customer dashboard loaded",                    "✔ Pass"]),
        pass_row(["IT-02", "Browser booking form + MySQL SELECT",        "Booking row confirmed with correct nights and amount; status=Confirmed",                           "✔ Pass"]),
        pass_row(["IT-03", "Browser booking form (overlapping dates)",   "HTTP 409 returned; zero duplicate rows in bookings table; first booking intact",                  "✔ Pass"]),
        pass_row(["IT-04", "Owner dashboard Update Status + DB query",   "Status transitions Confirmed→Checked In→Completed enforced; fourth advance rejected",             "✔ Pass"]),
    ],
    col_widths=[0.6, 2.2, 3.1, 0.8]
)
caption("Table 7.5 — Integration Testing: Outcome Report")

# ══════════════════════════════════════════════════════════════════════════════
#  7.4  SYSTEM TESTING
# ══════════════════════════════════════════════════════════════════════════════
h2("7.4  System Testing")
divider()

h3("7.4.1  System Testing — Test Case Designs")
body(
    "System testing evaluates the complete web application from the user's browser perspective, "
    "verifying functional end-to-end workflows, role-based access control, cascade delete behaviour, "
    "and boundary enforcement across all three portals."
)
doc.add_paragraph()

body("Table 7.6: System Testing — Test Case Designs (ST-01 to ST-04)", bold=True)
add_table(
    ["ID", "System Workflow", "Test Steps & Data", "Expected System Behaviour"],
    [
        plain_row(["ST-01",
                   "Valid Role Login & Session Routing",
                   "1. Open landing page\n2. Click Login → select 'Customer' tab\n3. Enter valid email and password\n4. Click Login",
                   "Session established; browser navigates to /customer; sidebar shows user's name and Customer Account role badge"]),
        plain_row(["ST-02",
                   "Invalid Credentials & Access Denial",
                   "1. Click Login → select 'Hotel Owner' tab\n2. Enter email='ghost@gmail.com', password='wrongpass'\n3. Click Login",
                   "HTTP 401 from API; toast 'Invalid email or password.' displayed; no redirect; user stays on landing page"]),
        plain_row(["ST-03",
                   "Role Isolation — Customer Cannot Access Owner Route",
                   "1. Login as Customer\n2. Manually navigate browser to /owner",
                   "Flask @login_required(role='owner') intercepts; browser redirected back to landing page /; customer session unaffected"]),
        plain_row(["ST-04",
                   "Admin Cascade Delete — Owner + Hotel + Rooms",
                   "1. Login as Admin\n2. Go to Delete Owner\n3. Click Delete on a registered owner who has a hotel with 3 rooms and 2 bookings",
                   "Owner row deleted; CASCADE removes hotel row, all 3 room rows, and all 2 booking rows; admin dashboard confirms with success toast; records no longer appear in any table view"]),
    ],
    col_widths=[0.5, 1.8, 2.3, 2.4]
)
caption("Table 7.6 — System Testing: Test Case Designs (ST-01 to ST-04)")

h3("7.4.2  System Testing — Outcome Report")
body("Table 7.7: System Testing — Outcome Report", bold=True)
add_table(
    ["Test ID", "Execution Context", "Observed System Outcome", "Status"],
    [
        pass_row(["ST-01", "Browser + Flask + MySQL 8", "Customer logged in and dashboard loaded with correct stat cards and recent bookings",                                     "✔ Pass"]),
        pass_row(["ST-02", "Browser + Flask + MySQL 8", "Invalid credentials rejected with toast; no session created; landing page remained active",                              "✔ Pass"]),
        pass_row(["ST-03", "Browser + Flask session",   "/owner returned redirect to / for logged-in customer; no dashboard content served to wrong role",                        "✔ Pass"]),
        pass_row(["ST-04", "Browser + Flask + MySQL 8", "Owner, hotel, rooms, and bookings deleted atomically; all table views confirmed empty for that owner",                   "✔ Pass"]),
    ],
    col_widths=[0.6, 2.0, 3.3, 0.8]
)
caption("Table 7.7 — System Testing: Outcome Report")

# ══════════════════════════════════════════════════════════════════════════════
#  7.5  LIVE VALIDATION OUTPUTS
# ══════════════════════════════════════════════════════════════════════════════
h2("7.5  Live Validation Outputs")
divider()
body(
    "The following validation outputs capture live browser and API responses verifying input "
    "sanitization, session security, booking integrity, and role-based access control."
)
doc.add_paragraph()

screen_placeholder(
    "7.1", "Validation Output 1 — Email Domain Constraint Check",
    "Registration form rejecting a non-gmail email address (e.g. user@yahoo.com). "
    "The handleRegister() function in home.js checks email.toLowerCase().endsWith('@gmail.com') "
    "before the API call is made. The toast 'Only @gmail.com addresses are allowed.' is displayed "
    "and the form submission is blocked entirely on the client side."
)

screen_placeholder(
    "7.2", "Validation Output 2 — Password Mismatch Check",
    "Registration form rejecting a submission where the Password and Confirm Password fields "
    "do not match. The check runs in handleRegister() before the API call. "
    "Toast message: 'Passwords do not match.' Form is not submitted."
)

screen_placeholder(
    "7.3", "Validation Output 3 — Successful Registration & Session Redirect",
    "Shows the success toast 'Welcome, [Name]!' after a valid registration with a @gmail.com "
    "email, matching passwords, and a 10-digit phone number. The browser redirects automatically "
    "to /customer or /owner depending on the selected role after a 700 ms delay."
)

screen_placeholder(
    "7.4", "Validation Output 4 — Duplicate Email Rejection",
    "API response when attempting to register with an email already present in the users table. "
    "Flask catches the MySQL IntegrityError on the UNIQUE constraint of the email column and "
    "returns HTTP 409 with JSON: {'error': 'Email already registered. Please log in.'}. "
    "The toast displays this message on the registration modal."
)

screen_placeholder(
    "7.5", "Validation Output 5 — Double-Booking Prevention",
    "API response when a customer attempts to book a room for dates that overlap an existing "
    "confirmed booking. The Flask endpoint opens a transaction, locks the room row with "
    "SELECT...FOR UPDATE, detects the overlap, rolls back, and returns HTTP 409: "
    "{'error': 'Room is already booked for those dates.'}. The original booking is unaffected."
)

# ══════════════════════════════════════════════════════════════════════════════
#  8.  INPUT AND OUTPUT SCREENS
# ══════════════════════════════════════════════════════════════════════════════
doc.add_page_break()
h1("8.  Input and Output Screens")
divider()
body(
    "This section presents the interactive browser-based input and output screens of LuxeStay — "
    "Hotel Room Booking Management System in execution sequence: Landing Page & Authentication, "
    "Customer Dashboard, Hotel Owner Dashboard, and Administrator Dashboard."
)
doc.add_paragraph()

# ── 8.1 Landing Page ──────────────────────────────────────────────────────────
h2("8.1  Landing Page & Authentication Screens")
divider()

screen_placeholder(
    "8.1", "Screen 1 — Landing Page (index.html)",
    "Public entry point of the LuxeStay application. Contains a navbar with Login and Sign Up "
    "buttons, a hero section with 'Book Now' CTA, a three-column feature grid comparing Customer, "
    "Hotel Owner, and Admin capabilities, a 4-step How It Works section, and a contact form. "
    "The hotel count stat is populated dynamically from GET /api/hotels."
)

screen_placeholder(
    "8.2", "Screen 2 — Login Modal",
    "Overlay modal triggered by the Login button. Contains three role tabs — Customer, Hotel Owner, "
    "Admin — a hidden role field that updates on tab click, email and password inputs with a "
    "password show/hide toggle, and a Login button that calls POST /api/login. "
    "Successful login redirects to /customer, /owner, or /admin based on the returned role."
)

screen_placeholder(
    "8.3", "Screen 3 — Registration Modal",
    "Overlay modal triggered by Sign Up. Contains Customer and Hotel Owner role tabs, full name, "
    "email (validated to @gmail.com on submit), 10-digit phone (HTML pattern attribute enforced), "
    "password with show/hide, and confirm password. Calls POST /api/register on submit. "
    "Duplicate email returns HTTP 409 and displays an error toast."
)

# ── 8.2 Customer ──────────────────────────────────────────────────────────────
h2("8.2  Customer Dashboard Screens")
divider()

screen_placeholder(
    "8.4", "Screen 4 — Customer Dashboard Overview",
    "Customer home view loaded via GET /api/bookings/my on session init. "
    "Displays four stat cards: Total Bookings, Confirmed, Checked In, and Total Spent (₹). "
    "The Recent Bookings panel lists the last 5 bookings with hotel name, room, dates, "
    "status badge, and amount. Quick Action buttons navigate to Book a Room, Browse Hotels, "
    "Check Availability, and My Bookings sections."
)

screen_placeholder(
    "8.5", "Screen 5 — Browse All Hotels",
    "Filterable table populated via GET /api/hotels listing Hotel ID, Hotel Name, City, State, "
    "Contact, Email, and Description for every registered property. A live search input filters "
    "rows client-side using filterTable() from utils.js without additional API calls."
)

screen_placeholder(
    "8.6", "Screen 6 — Search Hotels",
    "Search panel with a 'Search by' dropdown (Hotel Name / City) and a text input. "
    "On click, calls GET /api/hotels/search?q=<term>&by=<field> and renders matching hotels "
    "in a results table below, showing the count in the table header."
)

screen_placeholder(
    "8.7", "Screen 7 — Check Room Availability",
    "Panel with a hotel dropdown (populated from GET /api/hotels), Check-in and Check-out "
    "date pickers with today as minimum. On submit, calls "
    "GET /api/rooms/<hotel_id>/available?check_in=&check_out= and renders a table of rooms "
    "that have no overlapping confirmed bookings for the selected dates."
)

screen_placeholder(
    "8.8", "Screen 8 — Book a Room",
    "Booking panel with hotel dropdown, date pickers, and a room dropdown populated via "
    "GET /api/rooms/<hotel_id>. As the customer selects options, updateBookingSummary() "
    "calculates nights and total cost from the room price in the option text and displays "
    "a live Booking Summary panel. Confirm Booking calls POST /api/bookings/create "
    "with the transaction-safe overlap check on the server."
)

screen_placeholder(
    "8.9", "Screen 9 — My Bookings",
    "Full booking history table loaded via GET /api/bookings/my. Columns: Booking ID, Hotel, "
    "Room Number, Room Type, Check-in, Check-out, Nights, Amount (₹), Status badge, Booked On. "
    "Rows are filterable client-side. Status badges are colour-coded: Confirmed (blue), "
    "Checked In (green), Completed (grey), Cancelled (red)."
)

screen_placeholder(
    "8.10", "Screen 10 — Cancel Booking",
    "Lists only future confirmed bookings (check_in > today and status='Confirmed') fetched "
    "from GET /api/bookings/my and filtered client-side. Each card shows booking ID, hotel, "
    "room, dates, and amount with a red Cancel Booking button. "
    "Clicking calls PUT /api/bookings/cancel/<id> after a confirmation prompt."
)

screen_placeholder(
    "8.11", "Screen 11 — My Profile",
    "Profile card built from GET /api/profile showing User ID, Full Name, Email, Phone, "
    "Role badge (Customer), and Member Since timestamp."
)

screen_placeholder(
    "8.12", "Screen 12 — Update Profile",
    "Form pre-filled with the customer's current full name and phone number. "
    "On save, calls PUT /api/profile/update. Only name and phone are editable; "
    "email and role are immutable after registration."
)

# ── 8.3 Owner ─────────────────────────────────────────────────────────────────
h2("8.3  Hotel Owner Dashboard Screens")
divider()

screen_placeholder(
    "8.13", "Screen 13 — Owner Dashboard Overview",
    "Owner home view loading GET /api/hotels/my, GET /api/bookings/hotel, GET /api/revenue, "
    "and GET /api/rooms/my in parallel. Stat cards show Hotel Status (Registered / None), "
    "Total Rooms, Active Bookings (Confirmed + Checked In), and Total Revenue (₹). "
    "Quick Actions navigate to Add Room, View Bookings, Update Status, and Revenue Report."
)

screen_placeholder(
    "8.14", "Screen 14 — Register Hotel",
    "Hotel registration form with fields: Hotel Name, Hotel Email, Address, City, State, "
    "Pincode, Contact Number, and Description. All fields carry HTML required attributes. "
    "On submit calls POST /api/hotels/register. If the owner already has a hotel, "
    "the form is hidden and a 'Hotel Already Registered' message is displayed instead."
)

screen_placeholder(
    "8.15", "Screen 15 — View Hotel",
    "Read-only profile card for the owner's registered hotel loaded via GET /api/hotels/my, "
    "showing all hotel fields in a labelled key-value layout."
)

screen_placeholder(
    "8.16", "Screen 16 — Add Room",
    "Room creation form with Room Number, Room Type (Single/Double/Deluxe/Suite dropdown), "
    "Price per Night (₹), Capacity (persons), and Description. "
    "POST /api/rooms/add validates that the room number is unique within the hotel (MySQL UNIQUE) "
    "and that the room type is a valid ENUM value."
)

screen_placeholder(
    "8.17", "Screen 17 — View Rooms",
    "Filterable table of all rooms in the owner's hotel loaded via GET /api/rooms/my. "
    "Columns: Room ID, Room No., Type, Price/Night, Capacity, Description."
)

screen_placeholder(
    "8.18", "Screen 18 — Update Room",
    "Dropdown to select a room (populated from GET /api/rooms/my). "
    "On selection, the edit form pre-fills with the room's current type, price, capacity, "
    "and description. Submit calls PUT /api/rooms/update/<room_id>."
)

screen_placeholder(
    "8.19", "Screen 19 — Delete Room",
    "List of rooms each with a red Delete button. Clicking calls DELETE /api/rooms/delete/<room_id>. "
    "The backend checks for active or future bookings before deleting; if any exist, "
    "HTTP 400 is returned and a toast 'Cannot delete — active/future bookings exist for this room.' "
    "is shown. No room with a pending booking can be removed."
)

screen_placeholder(
    "8.20", "Screen 20 — All Bookings (Owner View)",
    "Full booking ledger for the owner's hotel loaded via GET /api/bookings/hotel. "
    "Columns: Booking ID, Customer Name, Room Number, Room Type, Check-in, Check-out, "
    "Nights, Amount (₹), Status badge. Filterable client-side."
)

screen_placeholder(
    "8.21", "Screen 21 — Update Booking Status",
    "Shows only bookings with status Confirmed or Checked In. Each card displays the booking "
    "header, current status badge, and an advance button labelled with the next status. "
    "PUT /api/bookings/status/<id> enforces the one-direction lifecycle: "
    "Confirmed → Checked In → Completed. Any attempt to advance beyond Completed is rejected."
)

screen_placeholder(
    "8.22", "Screen 22 — Revenue Report",
    "Revenue overview with four stat cards (Total Revenue, Completed bookings, Confirmed bookings, "
    "Total Rooms) loaded via GET /api/revenue. Below, a monthly breakdown table shows each "
    "calendar month with its booking count and revenue total, ordered most-recent first."
)

# ── 8.4 Admin ─────────────────────────────────────────────────────────────────
h2("8.4  Administrator Dashboard Screens")
divider()

screen_placeholder(
    "8.23", "Screen 23 — Admin Dashboard Overview",
    "Platform-wide overview loading GET /api/admin/stats and GET /api/admin/bookings in parallel. "
    "Stat cards show Customers, Hotel Owners, Hotels, Rooms, Total Bookings, and Total Revenue. "
    "Recent Bookings panel lists the latest 6 bookings platform-wide. "
    "Quick Actions navigate to System Reports, View Customers, and View Hotels."
)

screen_placeholder(
    "8.24", "Screen 24 — All Customers",
    "Filterable table of all registered customers loaded via GET /api/admin/customers. "
    "Columns: User ID, Full Name, Email, Phone, Registered (timestamp)."
)

screen_placeholder(
    "8.25", "Screen 25 — Hotel Owners",
    "Filterable table of all hotel owners loaded via GET /api/admin/owners. "
    "Same column structure as the Customers table."
)

screen_placeholder(
    "8.26", "Screen 26 — All Hotels",
    "Filterable table of all registered hotels loaded via GET /api/admin/hotels. "
    "Columns: Hotel ID, Hotel Name, City, State, Contact, Owner Name."
)

screen_placeholder(
    "8.27", "Screen 27 — All Rooms",
    "Filterable table of all rooms across all hotels loaded via GET /api/admin/rooms. "
    "Columns: Room ID, Hotel Name, Room No., Type, Price/Night, Capacity."
)

screen_placeholder(
    "8.28", "Screen 28 — All Bookings (Admin View)",
    "Complete platform-wide booking ledger loaded via GET /api/admin/bookings. "
    "Columns: Booking ID, Customer, Hotel Name, Room Number, Check-in, Check-out, "
    "Amount, Status badge, Booked On."
)

screen_placeholder(
    "8.29", "Screen 29 — Delete Customer",
    "List of all customers each with a Delete button. On confirmation prompt, calls "
    "DELETE /api/admin/delete/customer/<user_id>. The ON DELETE CASCADE foreign key "
    "in MySQL removes all bookings made by that customer atomically. "
    "Success toast confirms deletion and the list refreshes."
)

screen_placeholder(
    "8.30", "Screen 30 — Delete Owner",
    "List of all hotel owners with Delete buttons. "
    "DELETE /api/admin/delete/owner/<user_id> cascades through hotels → rooms, "
    "removing the owner's hotel and all its rooms. "
    "Related bookings are also removed because bookings reference rooms which cascade from hotels."
)

screen_placeholder(
    "8.31", "Screen 31 — Delete Hotel",
    "List of all hotels with Delete buttons. "
    "DELETE /api/admin/delete/hotel/<hotel_id> removes the hotel and cascades to all its rooms. "
    "A confirmation prompt warns that rooms will also be deleted."
)

screen_placeholder(
    "8.32", "Screen 32 — System Reports",
    "Comprehensive analytics screen loading GET /api/admin/stats and GET /api/admin/reports. "
    "Contains four panels: (1) Hotel-wise Revenue table (hotel, city, bookings, revenue ₹); "
    "(2) Monthly Booking Report table (month, bookings, revenue ₹); "
    "(3) Customer-wise Spending table (customer, email, bookings, total spent ₹); "
    "(4) Booking Status Distribution — four colour-coded cards with count, percentage, "
    "and a progress bar for Confirmed, Checked In, Completed, and Cancelled."
)

# ── Footer ────────────────────────────────────────────────────────────────────
doc.add_paragraph()
divider()
fp = doc.add_paragraph()
fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = fp.add_run("LuxeStay — Hotel Room Booking Management System  |  Testing & Validation Report")
r.font.size      = Pt(9)
r.font.color.rgb = GREY_TEXT
r.font.italic    = True

fp2 = doc.add_paragraph()
fp2.alignment = WD_ALIGN_PARAGRAPH.CENTER
r2 = fp2.add_run("Stack: Python 3 · Flask · MySQL 8 · HTML5 · CSS3 · JavaScript")
r2.font.size      = Pt(9)
r2.font.color.rgb = GREY_TEXT
r2.font.italic    = True

# ── Save ──────────────────────────────────────────────────────────────────────
out_path = r"C:\proj3\LuxeStay_Testing_and_Validation.docx"
doc.save(out_path)
print(f"Saved → {out_path}")
