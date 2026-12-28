"""
app.py
------
Flask web application for the Hotel Room Booking Management System.
Reuses the existing database.py, config.py, and authentication/auth.py.

Run:
    python app.py

Then open http://127.0.0.1:5000 in your browser.
"""

from flask import Flask, jsonify, redirect, render_template, request, session, url_for
from functools import wraps
from datetime import date
from decimal import Decimal

from database import execute, fetch_all, fetch_one, get_connection

from mysql.connector import IntegrityError

app = Flask(__name__)
app.secret_key = "luxestay_secret_key_change_in_production"

# ------------------------------------------------------------------
#  Helpers
# ------------------------------------------------------------------

def login_required(role=None):
    """Decorator: redirect to login if not signed in (or wrong role)."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                return redirect(url_for("index"))
            if role and session.get("role") != role:
                return redirect(url_for("index"))
            return f(*args, **kwargs)
        return decorated
    return decorator


def api_login_required(role=None):
    """Decorator for API routes: returns JSON error instead of redirect."""
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            if "user_id" not in session:
                return jsonify({"error": "Not authenticated"}), 401
            if role and session.get("role") != role:
                return jsonify({"error": "Forbidden"}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def decimal_safe(obj):
    """Convert Decimal / date objects so jsonify can handle them."""
    if isinstance(obj, Decimal):
        return float(obj)
    if isinstance(obj, date):
        return str(obj)
    return obj


def clean_rows(rows):
    """Make a list of DB dicts JSON-safe."""
    cleaned = []
    for row in rows:
        cleaned.append({k: decimal_safe(v) for k, v in row.items()})
    return cleaned


def clean_row(row):
    if row is None:
        return None
    return {k: decimal_safe(v) for k, v in row.items()}


# ------------------------------------------------------------------
#  Page routes  (render HTML templates)
# ------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/customer")
@login_required(role="customer")
def customer_page():
    return render_template("customer.html")


@app.route("/owner")
@login_required(role="owner")
def owner_page():
    return render_template("owner.html")


@app.route("/admin")
@login_required(role="admin")
def admin_page():
    return render_template("admin.html")


# ------------------------------------------------------------------
#  AUTH API
# ------------------------------------------------------------------

@app.route("/api/register", methods=["POST"])
def api_register():
    data = request.get_json()
    name     = (data.get("full_name")  or "").strip()
    email    = (data.get("email")      or "").strip().lower()
    phone    = (data.get("phone")      or "").strip()
    pwd      = data.get("password",    "")
    role     = data.get("role",        "customer")

    if not all([name, email, phone, pwd]):
        return jsonify({"error": "All fields are required."}), 400
    if role not in ("customer", "owner"):
        return jsonify({"error": "Invalid role."}), 400

    try:
        user_id = execute(
            "INSERT INTO users (full_name, email, phone, password_hash, role) "
            "VALUES (%s, %s, %s, %s, %s)",
            (name, email, phone, pwd, role),
        )
        session.clear()
        session["user_id"]   = user_id
        session["full_name"] = name
        session["email"]     = email
        session["role"]      = role
        return jsonify({"message": f"Welcome, {name}!", "role": role, "full_name": name})
    except IntegrityError:
        return jsonify({"error": "Email already registered. Please log in."}), 409
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/login", methods=["POST"])
def api_login():
    data     = request.get_json()
    email    = (data.get("email")    or "").strip().lower()
    pwd      = data.get("password",  "")
    role     = data.get("role",      "customer")

    if role == "admin":
        admin = fetch_one("SELECT * FROM admins WHERE email = %s", (email,))
        if admin and pwd == admin["password_hash"]:
            session.clear()
            session["user_id"]   = admin["admin_id"]
            session["full_name"] = admin["full_name"]
            session["email"]     = admin["email"]
            session["role"]      = "admin"
            return jsonify({"message": f"Welcome, {admin['full_name']}!", "role": "admin", "full_name": admin["full_name"]})
        return jsonify({"error": "Invalid email or password."}), 401

    user = fetch_one(
        "SELECT * FROM users WHERE email = %s AND role = %s", (email, role)
    )
    if user and pwd == user["password_hash"]:
        session.clear()
        session["user_id"]   = user["user_id"]
        session["full_name"] = user["full_name"]
        session["email"]     = user["email"]
        session["role"]      = role
        return jsonify({"message": f"Welcome back, {user['full_name']}!", "role": role, "full_name": user["full_name"]})
    return jsonify({"error": "Invalid email or password."}), 401


@app.route("/api/logout", methods=["POST"])
def api_logout():
    session.clear()
    return jsonify({"message": "Logged out."})


@app.route("/api/session")
def api_session():
    if "user_id" in session:
        return jsonify({
            "logged_in":  True,
            "user_id":    session["user_id"],
            "full_name":  session["full_name"],
            "email":      session["email"],
            "role":       session["role"],
        })
    return jsonify({"logged_in": False})


# ------------------------------------------------------------------
#  HOTELS API  (public read + owner/admin write)
# ------------------------------------------------------------------

@app.route("/api/hotels", methods=["GET"])
def api_hotels():
    rows = fetch_all(
        "SELECT hotel_id, hotel_name, address, city, state, pincode, "
        "contact_number, hotel_email, description "
        "FROM hotels ORDER BY hotel_name"
    )
    return jsonify(clean_rows(rows))


@app.route("/api/hotels/search", methods=["GET"])
def api_hotels_search():
    term = "%" + request.args.get("q", "") + "%"
    by   = request.args.get("by", "name")  # 'name' or 'city'
    col  = "hotel_name" if by == "name" else "city"
    rows = fetch_all(
        f"SELECT hotel_id, hotel_name, address, city, state, pincode, "
        f"contact_number, hotel_email, description "
        f"FROM hotels WHERE {col} LIKE %s ORDER BY hotel_name",
        (term,)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/hotels/my", methods=["GET"])
@api_login_required(role="owner")
def api_my_hotel():
    hotel = fetch_one("SELECT * FROM hotels WHERE owner_id = %s", (session["user_id"],))
    return jsonify(clean_row(hotel))


@app.route("/api/hotels/register", methods=["POST"])
@api_login_required(role="owner")
def api_register_hotel():
    existing = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if existing:
        return jsonify({"error": "You already have a registered hotel."}), 400

    data = request.get_json()
    required_fields = ["hotel_name", "address", "city", "state", "pincode", "contact_number", "hotel_email", "description"]
    for f in required_fields:
        if not data.get(f, "").strip():
            return jsonify({"error": f"'{f}' is required."}), 400

    hotel_id = execute(
        "INSERT INTO hotels (owner_id, hotel_name, address, city, state, pincode, "
        "contact_number, hotel_email, description) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)",
        (session["user_id"], data["hotel_name"].strip(), data["address"].strip(),
         data["city"].strip(), data["state"].strip(), data["pincode"].strip(),
         data["contact_number"].strip(), data["hotel_email"].strip(), data["description"].strip())
    )
    return jsonify({"message": "Hotel registered successfully!", "hotel_id": hotel_id})


@app.route("/api/hotels/update", methods=["PUT"])
@api_login_required(role="owner")
def api_update_hotel():
    hotel = fetch_one("SELECT * FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if not hotel:
        return jsonify({"error": "No hotel found."}), 404

    data = request.get_json()
    execute(
        "UPDATE hotels SET hotel_name=%s, address=%s, city=%s, state=%s, "
        "pincode=%s, contact_number=%s, hotel_email=%s, description=%s "
        "WHERE hotel_id=%s AND owner_id=%s",
        (data.get("hotel_name",     hotel["hotel_name"]),
         data.get("address",        hotel["address"]),
         data.get("city",           hotel["city"]),
         data.get("state",          hotel["state"]),
         data.get("pincode",        hotel["pincode"]),
         data.get("contact_number", hotel["contact_number"]),
         data.get("hotel_email",    hotel["hotel_email"]),
         data.get("description",    hotel["description"]),
         hotel["hotel_id"], session["user_id"])
    )
    return jsonify({"message": "Hotel updated successfully!"})


# ------------------------------------------------------------------
#  ROOMS API
# ------------------------------------------------------------------

@app.route("/api/rooms/<int:hotel_id>", methods=["GET"])
def api_rooms(hotel_id):
    rows = fetch_all(
        "SELECT room_id, room_number, room_type, price_per_night, capacity, description "
        "FROM rooms WHERE hotel_id = %s ORDER BY room_number",
        (hotel_id,)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/rooms/<int:hotel_id>/available", methods=["GET"])
def api_available_rooms(hotel_id):
    check_in  = request.args.get("check_in")
    check_out = request.args.get("check_out")
    if not check_in or not check_out:
        return jsonify({"error": "check_in and check_out are required."}), 400
    if check_in >= check_out:
        return jsonify({"error": "check_out must be after check_in."}), 400

    rows = fetch_all(
        "SELECT r.room_id, r.room_number, r.room_type, r.price_per_night, "
        "       r.capacity, r.description "
        "FROM rooms r "
        "WHERE r.hotel_id = %s "
        "  AND NOT EXISTS ("
        "      SELECT 1 FROM bookings b "
        "      WHERE b.room_id   = r.room_id "
        "        AND b.status   <> 'Cancelled' "
        "        AND b.check_in  < %s "
        "        AND b.check_out > %s "
        "  ) ORDER BY r.room_number",
        (hotel_id, check_out, check_in)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/rooms/my", methods=["GET"])
@api_login_required(role="owner")
def api_my_rooms():
    hotel = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if not hotel:
        return jsonify([])
    rows = fetch_all(
        "SELECT room_id, room_number, room_type, price_per_night, capacity, description "
        "FROM rooms WHERE hotel_id = %s ORDER BY room_number",
        (hotel["hotel_id"],)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/rooms/add", methods=["POST"])
@api_login_required(role="owner")
def api_add_room():
    hotel = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if not hotel:
        return jsonify({"error": "Register a hotel first."}), 400

    data        = request.get_json()
    room_number = (data.get("room_number") or "").strip()
    room_type   = (data.get("room_type")   or "").strip().title()
    price       = data.get("price_per_night")
    capacity    = data.get("capacity")
    description = (data.get("description") or "").strip()

    if not all([room_number, room_type, price, capacity, description]):
        return jsonify({"error": "All room fields are required."}), 400
    if room_type not in ("Single", "Double", "Deluxe", "Suite"):
        return jsonify({"error": "Invalid room type."}), 400

    duplicate = fetch_one(
        "SELECT room_id FROM rooms WHERE hotel_id=%s AND room_number=%s",
        (hotel["hotel_id"], room_number)
    )
    if duplicate:
        return jsonify({"error": f"Room '{room_number}' already exists in your hotel."}), 409

    try:
        room_id = execute(
            "INSERT INTO rooms (hotel_id, room_number, room_type, price_per_night, capacity, description) "
            "VALUES (%s,%s,%s,%s,%s,%s)",
            (hotel["hotel_id"], room_number, room_type, float(price), int(capacity), description)
        )
        return jsonify({"message": f"Room {room_number} added!", "room_id": room_id})
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.route("/api/rooms/update/<int:room_id>", methods=["PUT"])
@api_login_required(role="owner")
def api_update_room(room_id):
    hotel = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if not hotel:
        return jsonify({"error": "No hotel found."}), 404

    room = fetch_one("SELECT * FROM rooms WHERE room_id=%s AND hotel_id=%s", (room_id, hotel["hotel_id"]))
    if not room:
        return jsonify({"error": "Room not found."}), 404

    data      = request.get_json()
    room_type = (data.get("room_type") or room["room_type"]).strip().title()
    if room_type not in ("Single", "Double", "Deluxe", "Suite"):
        return jsonify({"error": "Invalid room type."}), 400

    execute(
        "UPDATE rooms SET room_type=%s, price_per_night=%s, capacity=%s, description=%s "
        "WHERE room_id=%s AND hotel_id=%s",
        (room_type,
         float(data.get("price_per_night", room["price_per_night"])),
         int(data.get("capacity",          room["capacity"])),
         data.get("description",           room["description"]),
         room_id, hotel["hotel_id"])
    )
    return jsonify({"message": "Room updated!"})


@app.route("/api/rooms/delete/<int:room_id>", methods=["DELETE"])
@api_login_required(role="owner")
def api_delete_room(room_id):
    hotel = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if not hotel:
        return jsonify({"error": "No hotel found."}), 404

    room = fetch_one("SELECT room_id FROM rooms WHERE room_id=%s AND hotel_id=%s", (room_id, hotel["hotel_id"]))
    if not room:
        return jsonify({"error": "Room not found."}), 404

    active = fetch_one(
        "SELECT booking_id FROM bookings "
        "WHERE room_id=%s AND status<>'Cancelled' AND check_out >= CURDATE()",
        (room_id,)
    )
    if active:
        return jsonify({"error": "Cannot delete — active/future bookings exist for this room."}), 400

    execute("DELETE FROM rooms WHERE room_id=%s AND hotel_id=%s", (room_id, hotel["hotel_id"]))
    return jsonify({"message": "Room deleted."})


# ------------------------------------------------------------------
#  BOOKINGS API
# ------------------------------------------------------------------

@app.route("/api/bookings/my", methods=["GET"])
@api_login_required(role="customer")
def api_my_bookings():
    rows = fetch_all(
        "SELECT b.booking_id, h.hotel_name, r.room_number, r.room_type, "
        "       b.check_in, b.check_out, b.total_nights, b.total_amount, "
        "       b.status, b.booked_at "
        "FROM bookings b "
        "JOIN rooms  r ON b.room_id  = r.room_id "
        "JOIN hotels h ON r.hotel_id = h.hotel_id "
        "WHERE b.customer_id = %s ORDER BY b.check_in DESC",
        (session["user_id"],)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/bookings/hotel", methods=["GET"])
@api_login_required(role="owner")
def api_hotel_bookings():
    hotel = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id = %s", (session["user_id"],))
    if not hotel:
        return jsonify([])
    rows = fetch_all(
        "SELECT b.booking_id, u.full_name AS customer, "
        "       r.room_number, r.room_type, "
        "       b.check_in, b.check_out, b.total_nights, b.total_amount, b.status "
        "FROM bookings b "
        "JOIN users  u ON b.customer_id = u.user_id "
        "JOIN rooms  r ON b.room_id     = r.room_id "
        "WHERE r.hotel_id = %s ORDER BY b.check_in DESC",
        (hotel["hotel_id"],)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/bookings/create", methods=["POST"])
@api_login_required(role="customer")
def api_create_booking():
    data      = request.get_json()
    room_id   = data.get("room_id")
    check_in  = data.get("check_in")
    check_out = data.get("check_out")

    if not all([room_id, check_in, check_out]):
        return jsonify({"error": "room_id, check_in and check_out are required."}), 400
    if check_in >= check_out:
        return jsonify({"error": "check_out must be after check_in."}), 400

    today = str(date.today())
    if check_in <= today:
        return jsonify({"error": "Check-in must be a future date."}), 400

    room = fetch_one("SELECT * FROM rooms WHERE room_id=%s", (room_id,))
    if not room:
        return jsonify({"error": "Room not found."}), 404

    from datetime import datetime
    nights = (datetime.strptime(check_out, "%Y-%m-%d") - datetime.strptime(check_in, "%Y-%m-%d")).days
    total  = Decimal(str(room["price_per_night"])) * nights

    with get_connection() as conn:
        cursor = conn.cursor(dictionary=True)
        try:
            # Lock the room row
            cursor.execute("SELECT room_id FROM rooms WHERE room_id=%s FOR UPDATE", (room_id,))
            cursor.fetchall()  # consume result so next query can run

            # Check for overlapping bookings
            cursor.execute(
                "SELECT booking_id FROM bookings "
                "WHERE room_id=%s AND status<>'Cancelled' "
                "  AND check_in<%s AND check_out>%s",
                (room_id, check_out, check_in)
            )
            overlap = cursor.fetchall()
            if overlap:
                conn.rollback()
                return jsonify({"error": "Room is already booked for those dates."}), 409

            cursor.execute(
                "INSERT INTO bookings "
                "(customer_id, room_id, check_in, check_out, total_nights, total_amount) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (session["user_id"], room_id, check_in, check_out, nights, float(total))
            )
            conn.commit()
            booking_id = cursor.lastrowid
        except Exception as exc:
            conn.rollback()
            return jsonify({"error": str(exc)}), 500
        finally:
            cursor.close()

    return jsonify({
        "message":    f"Booking confirmed! Booking ID: {booking_id}",
        "booking_id": booking_id,
        "total":      float(total),
        "nights":     nights,
    })


@app.route("/api/bookings/cancel/<int:booking_id>", methods=["PUT"])
@api_login_required(role="customer")
def api_cancel_booking(booking_id):
    today   = str(date.today())
    booking = fetch_one(
        "SELECT * FROM bookings "
        "WHERE booking_id=%s AND customer_id=%s AND status='Confirmed' AND check_in>%s",
        (booking_id, session["user_id"], today)
    )
    if not booking:
        return jsonify({"error": "Only future confirmed bookings can be cancelled."}), 400
    execute("UPDATE bookings SET status='Cancelled' WHERE booking_id=%s", (booking_id,))
    return jsonify({"message": "Booking cancelled successfully."})


@app.route("/api/bookings/status/<int:booking_id>", methods=["PUT"])
@api_login_required(role="owner")
def api_update_booking_status(booking_id):
    hotel = fetch_one("SELECT hotel_id FROM hotels WHERE owner_id=%s", (session["user_id"],))
    if not hotel:
        return jsonify({"error": "No hotel found."}), 404

    booking = fetch_one(
        "SELECT b.booking_id, b.status FROM bookings b "
        "JOIN rooms r ON b.room_id=r.room_id "
        "WHERE b.booking_id=%s AND r.hotel_id=%s",
        (booking_id, hotel["hotel_id"])
    )
    if not booking:
        return jsonify({"error": "Booking not found."}), 404

    next_map = {"Confirmed": "Checked In", "Checked In": "Completed"}
    new_status = next_map.get(booking["status"])
    if not new_status:
        return jsonify({"error": f"Booking status '{booking['status']}' cannot be advanced."}), 400

    execute("UPDATE bookings SET status=%s WHERE booking_id=%s", (new_status, booking_id))
    return jsonify({"message": f"Status updated to '{new_status}'.", "new_status": new_status})


# ------------------------------------------------------------------
#  PROFILE API
# ------------------------------------------------------------------

@app.route("/api/profile", methods=["GET"])
@api_login_required()
def api_profile():
    if session["role"] == "admin":
        row = fetch_one(
            "SELECT admin_id AS user_id, full_name, email, created_at FROM admins WHERE admin_id=%s",
            (session["user_id"],)
        )
    else:
        row = fetch_one(
            "SELECT user_id, full_name, email, phone, role, created_at FROM users WHERE user_id=%s",
            (session["user_id"],)
        )
    return jsonify(clean_row(row))


@app.route("/api/profile/update", methods=["PUT"])
@api_login_required()
def api_update_profile():
    data  = request.get_json()
    name  = (data.get("full_name") or "").strip()
    phone = (data.get("phone")     or "").strip()
    if not name:
        return jsonify({"error": "Full name is required."}), 400
    execute(
        "UPDATE users SET full_name=%s, phone=%s WHERE user_id=%s",
        (name, phone, session["user_id"])
    )
    session["full_name"] = name
    return jsonify({"message": "Profile updated!"})


@app.route("/api/profile/change-password", methods=["PUT"])
@api_login_required()
def api_change_password():
    data    = request.get_json()
    current = data.get("current_password", "")
    new_pwd = data.get("new_password",     "")
    confirm = data.get("confirm_password", "")

    if new_pwd != confirm:
        return jsonify({"error": "New passwords do not match."}), 400
    if len(new_pwd) < 6:
        return jsonify({"error": "Password must be at least 6 characters."}), 400

    table  = "admins" if session["role"] == "admin" else "users"
    id_col = "admin_id" if session["role"] == "admin" else "user_id"
    stored = fetch_one(f"SELECT password_hash FROM {table} WHERE {id_col}=%s", (session["user_id"],))

    if not stored or current != stored["password_hash"]:
        return jsonify({"error": "Current password is incorrect."}), 400

    execute(f"UPDATE {table} SET password_hash=%s WHERE {id_col}=%s",
            (new_pwd, session["user_id"]))
    return jsonify({"message": "Password changed successfully!"})


# ------------------------------------------------------------------
#  REVENUE API  (owner)
# ------------------------------------------------------------------

@app.route("/api/revenue", methods=["GET"])
@api_login_required(role="owner")
def api_revenue():
    hotel = fetch_one("SELECT * FROM hotels WHERE owner_id=%s", (session["user_id"],))
    if not hotel:
        return jsonify({"total": 0, "monthly": []})

    total_row = fetch_one(
        "SELECT COALESCE(SUM(b.total_amount),0) AS total_revenue "
        "FROM bookings b JOIN rooms r ON b.room_id=r.room_id "
        "WHERE r.hotel_id=%s AND b.status<>'Cancelled'",
        (hotel["hotel_id"],)
    )
    monthly = fetch_all(
        "SELECT DATE_FORMAT(b.booked_at,'%Y-%m') AS month, "
        "       COUNT(*) AS bookings, "
        "       COALESCE(SUM(b.total_amount),0) AS revenue "
        "FROM bookings b JOIN rooms r ON b.room_id=r.room_id "
        "WHERE r.hotel_id=%s AND b.status<>'Cancelled' "
        "GROUP BY month ORDER BY month DESC",
        (hotel["hotel_id"],)
    )
    return jsonify({
        "total":   float(total_row["total_revenue"]) if total_row else 0,
        "monthly": clean_rows(monthly),
        "hotel":   clean_row(hotel),
    })


# ------------------------------------------------------------------
#  ADMIN API
# ------------------------------------------------------------------

@app.route("/api/admin/stats", methods=["GET"])
@api_login_required(role="admin")
def api_admin_stats():
    counts = fetch_one(
        "SELECT "
        "  (SELECT COUNT(*) FROM users  WHERE role='customer')       AS customers, "
        "  (SELECT COUNT(*) FROM users  WHERE role='owner')          AS hotel_owners, "
        "  (SELECT COUNT(*) FROM hotels)                             AS hotels, "
        "  (SELECT COUNT(*) FROM rooms)                              AS rooms, "
        "  (SELECT COUNT(*) FROM bookings)                           AS total_bookings, "
        "  (SELECT COUNT(*) FROM bookings WHERE status='Confirmed')  AS confirmed, "
        "  (SELECT COUNT(*) FROM bookings WHERE status='Checked In') AS checked_in, "
        "  (SELECT COUNT(*) FROM bookings WHERE status='Completed')  AS completed, "
        "  (SELECT COUNT(*) FROM bookings WHERE status='Cancelled')  AS cancelled, "
        "  (SELECT COALESCE(SUM(total_amount),0) "
        "   FROM bookings WHERE status<>'Cancelled')                 AS total_revenue"
    )
    return jsonify(clean_row(counts))


@app.route("/api/admin/customers", methods=["GET"])
@api_login_required(role="admin")
def api_admin_customers():
    rows = fetch_all(
        "SELECT user_id, full_name, email, phone, created_at "
        "FROM users WHERE role='customer' ORDER BY full_name"
    )
    return jsonify(clean_rows(rows))


@app.route("/api/admin/owners", methods=["GET"])
@api_login_required(role="admin")
def api_admin_owners():
    rows = fetch_all(
        "SELECT user_id, full_name, email, phone, created_at "
        "FROM users WHERE role='owner' ORDER BY full_name"
    )
    return jsonify(clean_rows(rows))


@app.route("/api/admin/hotels", methods=["GET"])
@api_login_required(role="admin")
def api_admin_hotels():
    rows = fetch_all(
        "SELECT h.hotel_id, h.hotel_name, h.city, h.state, "
        "       h.contact_number, u.full_name AS owner "
        "FROM hotels h JOIN users u ON h.owner_id=u.user_id "
        "ORDER BY h.hotel_name"
    )
    return jsonify(clean_rows(rows))


@app.route("/api/admin/rooms", methods=["GET"])
@api_login_required(role="admin")
def api_admin_rooms():
    rows = fetch_all(
        "SELECT r.room_id, h.hotel_name, r.room_number, r.room_type, "
        "       r.price_per_night, r.capacity "
        "FROM rooms r JOIN hotels h ON r.hotel_id=h.hotel_id "
        "ORDER BY h.hotel_name, r.room_number"
    )
    return jsonify(clean_rows(rows))


@app.route("/api/admin/bookings", methods=["GET"])
@api_login_required(role="admin")
def api_admin_bookings():
    rows = fetch_all(
        "SELECT b.booking_id, u.full_name AS customer, h.hotel_name, "
        "       r.room_number, b.check_in, b.check_out, "
        "       b.total_amount, b.status, b.booked_at "
        "FROM bookings b "
        "JOIN users  u ON b.customer_id=u.user_id "
        "JOIN rooms  r ON b.room_id=r.room_id "
        "JOIN hotels h ON r.hotel_id=h.hotel_id "
        "ORDER BY b.booked_at DESC"
    )
    return jsonify(clean_rows(rows))


@app.route("/api/admin/search", methods=["GET"])
@api_login_required(role="admin")
def api_admin_search():
    term = "%" + request.args.get("q", "") + "%"
    rows = fetch_all(
        "SELECT 'Customer' AS type, user_id AS id, full_name AS name, email, NULL AS extra "
        "FROM users WHERE role='customer' AND (full_name LIKE %s OR email LIKE %s) "
        "UNION ALL "
        "SELECT 'Owner', user_id, full_name, email, NULL "
        "FROM users WHERE role='owner' AND (full_name LIKE %s OR email LIKE %s) "
        "UNION ALL "
        "SELECT 'Hotel', hotel_id, hotel_name, hotel_email, city "
        "FROM hotels WHERE hotel_name LIKE %s OR hotel_email LIKE %s OR city LIKE %s",
        (term, term, term, term, term, term, term)
    )
    return jsonify(clean_rows(rows))


@app.route("/api/admin/reports", methods=["GET"])
@api_login_required(role="admin")
def api_admin_reports():
    hotel_wise = fetch_all(
        "SELECT h.hotel_name, h.city, "
        "       COUNT(b.booking_id) AS bookings, "
        "       COALESCE(SUM(CASE WHEN b.status<>'Cancelled' THEN b.total_amount ELSE 0 END),0) AS revenue "
        "FROM hotels h "
        "LEFT JOIN rooms    r ON h.hotel_id=r.hotel_id "
        "LEFT JOIN bookings b ON r.room_id=b.room_id "
        "GROUP BY h.hotel_id, h.hotel_name, h.city ORDER BY revenue DESC"
    )
    monthly = fetch_all(
        "SELECT DATE_FORMAT(booked_at,'%Y-%m') AS month, "
        "       COUNT(*) AS bookings, "
        "       COALESCE(SUM(CASE WHEN status<>'Cancelled' THEN total_amount ELSE 0 END),0) AS revenue "
        "FROM bookings GROUP BY month ORDER BY month DESC"
    )
    customer_wise = fetch_all(
        "SELECT u.full_name AS customer, u.email, "
        "       COUNT(b.booking_id) AS bookings, "
        "       COALESCE(SUM(CASE WHEN b.status<>'Cancelled' THEN b.total_amount ELSE 0 END),0) AS total_spent "
        "FROM users u LEFT JOIN bookings b ON u.user_id=b.customer_id "
        "WHERE u.role='customer' "
        "GROUP BY u.user_id, u.full_name, u.email ORDER BY total_spent DESC"
    )
    return jsonify({
        "hotel_wise":    clean_rows(hotel_wise),
        "monthly":       clean_rows(monthly),
        "customer_wise": clean_rows(customer_wise),
    })


@app.route("/api/admin/delete/customer/<int:user_id>", methods=["DELETE"])
@api_login_required(role="admin")
def api_delete_customer(user_id):
    user = fetch_one("SELECT user_id, full_name FROM users WHERE user_id=%s AND role='customer'", (user_id,))
    if not user:
        return jsonify({"error": "Customer not found."}), 404
    execute("DELETE FROM users WHERE user_id=%s AND role='customer'", (user_id,))
    return jsonify({"message": f"Customer '{user['full_name']}' deleted."})


@app.route("/api/admin/delete/owner/<int:user_id>", methods=["DELETE"])
@api_login_required(role="admin")
def api_delete_owner(user_id):
    user = fetch_one("SELECT user_id, full_name FROM users WHERE user_id=%s AND role='owner'", (user_id,))
    if not user:
        return jsonify({"error": "Owner not found."}), 404
    execute("DELETE FROM users WHERE user_id=%s AND role='owner'", (user_id,))
    return jsonify({"message": f"Owner '{user['full_name']}' deleted."})


@app.route("/api/admin/delete/hotel/<int:hotel_id>", methods=["DELETE"])
@api_login_required(role="admin")
def api_delete_hotel(hotel_id):
    hotel = fetch_one("SELECT hotel_id, hotel_name FROM hotels WHERE hotel_id=%s", (hotel_id,))
    if not hotel:
        return jsonify({"error": "Hotel not found."}), 404
    execute("DELETE FROM hotels WHERE hotel_id=%s", (hotel_id,))
    return jsonify({"message": f"Hotel '{hotel['hotel_name']}' deleted."})


# ------------------------------------------------------------------
#  Run
# ------------------------------------------------------------------

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)
