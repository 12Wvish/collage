import os

# ----------------------------------------------------------------
#  Database connection settings
#  Override any value with environment variables before starting.
#
#  Windows Command Prompt examples:
#    set HOTEL_DB_USER=root
#    set HOTEL_DB_PASSWORD=your_mysql_password
#
#  PowerShell examples:
#    $env:HOTEL_DB_USER = "root"
#    $env:HOTEL_DB_PASSWORD = "your_mysql_password"
# ----------------------------------------------------------------
DB_CONFIG = {
    "host":     os.getenv("HOTEL_DB_HOST",     "127.0.0.1"),
    "port":     int(os.getenv("HOTEL_DB_PORT", "3306")),
    "user":     os.getenv("HOTEL_DB_USER",     "root"),
    "password": os.getenv("HOTEL_DB_PASSWORD", "Vishal@123"),
    "database": os.getenv("HOTEL_DB_NAME",     "hotel_booking_db"),
}
