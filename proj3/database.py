"""
database.py
-----------
Central module for MySQL connectivity.

All database access in the project goes through the three helpers below
so that parameterized queries are always used and connections are always
closed properly.
"""

from contextlib import contextmanager

import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG


@contextmanager
def get_connection():
    """Yield a live MySQL connection; close it when the block exits."""
    connection = None
    try:
        connection = mysql.connector.connect(**DB_CONFIG)
        yield connection
    except Error as exc:
        raise RuntimeError(f"Database connection error: {exc}") from exc
    finally:
        if connection and connection.is_connected():
            connection.close()


def fetch_all(query, params=()):
    """Return every matching row as a list of dicts."""
    with get_connection() as connection:
        cursor = connection.cursor(dictionary=True)
        cursor.execute(query, params)
        rows = cursor.fetchall()
        cursor.close()
        return rows


def fetch_one(query, params=()):
    """Return the first matching row as a dict, or None."""
    rows = fetch_all(query, params)
    return rows[0] if rows else None


def execute(query, params=(), *, commit=True):
    """Execute an INSERT / UPDATE / DELETE and return the last inserted row id."""
    with get_connection() as connection:
        cursor = connection.cursor()
        cursor.execute(query, params)
        if commit:
            connection.commit()
        last_id = cursor.lastrowid
        cursor.close()
        return last_id
