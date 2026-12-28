-- ============================================================
--  Hotel Room Booking Management System  –  Database Script
--  Run this in MySQL Workbench or the MySQL command line.
--  It is safe to run more than once (IF NOT EXISTS / IF EXISTS).
-- ============================================================

CREATE DATABASE IF NOT EXISTS hotel_booking_db
  CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE hotel_booking_db;

-- ------------------------------------------------------------
--  users  –  customers and hotel owners share this table
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS users (
    user_id       INT           PRIMARY KEY AUTO_INCREMENT,
    full_name     VARCHAR(100)  NOT NULL,
    email         VARCHAR(255)  NOT NULL UNIQUE,
    phone         VARCHAR(20)   NOT NULL,
    password_hash VARCHAR(255)  NOT NULL,
    role          ENUM('customer', 'owner') NOT NULL,
    created_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  admins  –  separate table; no public registration path
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS admins (
    admin_id      INT           PRIMARY KEY AUTO_INCREMENT,
    full_name     VARCHAR(100)  NOT NULL,
    email         VARCHAR(255)  NOT NULL UNIQUE,
    password_hash VARCHAR(255)  NOT NULL,
    created_at    TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  hotels  –  one hotel per owner (enforced in Python)
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS hotels (
    hotel_id       INT           PRIMARY KEY AUTO_INCREMENT,
    owner_id       INT           NOT NULL,
    hotel_name     VARCHAR(150)  NOT NULL,
    address        VARCHAR(255)  NOT NULL,
    city           VARCHAR(100)  NOT NULL,
    state          VARCHAR(100)  NOT NULL,
    pincode        VARCHAR(10)   NOT NULL,
    contact_number VARCHAR(20)   NOT NULL,
    hotel_email    VARCHAR(255)  NOT NULL,
    description    TEXT          NOT NULL,
    created_at     TIMESTAMP     NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_hotel_owner FOREIGN KEY (owner_id)
        REFERENCES users(user_id) ON DELETE CASCADE,
    INDEX idx_hotels_city (city),
    INDEX idx_hotels_name (hotel_name)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  rooms  –  room_number must be unique within a hotel
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS rooms (
    room_id         INT            PRIMARY KEY AUTO_INCREMENT,
    hotel_id        INT            NOT NULL,
    room_number     VARCHAR(20)    NOT NULL,
    room_type       ENUM('Single', 'Double', 'Deluxe', 'Suite') NOT NULL,
    price_per_night DECIMAL(10,2)  NOT NULL,
    capacity        INT            NOT NULL,
    description     VARCHAR(255)   NOT NULL,
    CONSTRAINT uq_hotel_room UNIQUE (hotel_id, room_number),
    CONSTRAINT fk_room_hotel FOREIGN KEY (hotel_id)
        REFERENCES hotels(hotel_id) ON DELETE CASCADE,
    CONSTRAINT chk_price    CHECK (price_per_night > 0),
    CONSTRAINT chk_capacity CHECK (capacity > 0)
) ENGINE=InnoDB;

-- ------------------------------------------------------------
--  bookings  –  core booking table
--  Overlap rule (checked in Python + enforced via transaction):
--    existing_check_in  < requested_check_out
--    existing_check_out > requested_check_in
-- ------------------------------------------------------------
CREATE TABLE IF NOT EXISTS bookings (
    booking_id   INT            PRIMARY KEY AUTO_INCREMENT,
    customer_id  INT            NOT NULL,
    room_id      INT            NOT NULL,
    check_in     DATE           NOT NULL,
    check_out    DATE           NOT NULL,
    total_nights INT            NOT NULL,
    total_amount DECIMAL(10,2)  NOT NULL,
    status       ENUM('Confirmed', 'Checked In', 'Completed', 'Cancelled')
                               NOT NULL DEFAULT 'Confirmed',
    booked_at    TIMESTAMP      NOT NULL DEFAULT CURRENT_TIMESTAMP,
    CONSTRAINT fk_booking_customer FOREIGN KEY (customer_id)
        REFERENCES users(user_id) ON DELETE CASCADE,
    CONSTRAINT fk_booking_room FOREIGN KEY (room_id)
        REFERENCES rooms(room_id) ON DELETE RESTRICT,
    CONSTRAINT chk_dates        CHECK (check_out > check_in),
    CONSTRAINT chk_total_nights CHECK (total_nights > 0),
    INDEX idx_booking_room_dates (room_id, check_in, check_out),
    INDEX idx_booking_customer   (customer_id),
    INDEX idx_booking_status     (status)
) ENGINE=InnoDB;
