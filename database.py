import os
import sqlite3
from pathlib import Path

from dotenv import load_dotenv

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
DB_BACKEND = os.getenv("DB_BACKEND", "sqlite").strip().lower()
SQLITE_PATH = Path(os.getenv("SQLITE_PATH", str(BASE_DIR / "pg_life.sqlite3")))


class SQLiteCursor:
    def __init__(self, cursor):
        self.cursor = cursor

    def execute(self, query, params=()):
        self.cursor.execute(query.replace("%s", "?"), params)
        return self

    def fetchone(self):
        row = self.cursor.fetchone()
        return dict(row) if row is not None else None

    def fetchall(self):
        return [dict(row) for row in self.cursor.fetchall()]

    def close(self):
        self.cursor.close()


class SQLiteConnection:
    def __init__(self, path):
        path.parent.mkdir(parents=True, exist_ok=True)
        self.connection = sqlite3.connect(path, check_same_thread=False)
        self.connection.row_factory = sqlite3.Row
        self.connection.execute("PRAGMA foreign_keys = ON")
        initialize_sqlite(self.connection)

    def cursor(self, dictionary=False):
        return SQLiteCursor(self.connection.cursor())

    def commit(self):
        self.connection.commit()

    def rollback(self):
        self.connection.rollback()

    def close(self):
        self.connection.close()


def initialize_sqlite(connection):
    connection.executescript(
        """
        CREATE TABLE IF NOT EXISTS cities (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL UNIQUE
        );
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            full_name TEXT NOT NULL,
            phone TEXT NOT NULL,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL,
            college_name TEXT NOT NULL,
            gender TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS properties (
            id INTEGER PRIMARY KEY,
            city_id INTEGER NOT NULL,
            name TEXT NOT NULL,
            address TEXT,
            description TEXT,
            gender TEXT NOT NULL,
            rent INTEGER NOT NULL,
            rating_clean REAL,
            rating_food REAL,
            rating_safety REAL,
            FOREIGN KEY (city_id) REFERENCES cities(id)
        );
        CREATE TABLE IF NOT EXISTS amenities (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            type TEXT,
            icon TEXT
        );
        CREATE TABLE IF NOT EXISTS properties_amenities (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_id INTEGER NOT NULL,
            amenity_id INTEGER NOT NULL,
            FOREIGN KEY (property_id) REFERENCES properties(id),
            FOREIGN KEY (amenity_id) REFERENCES amenities(id)
        );
        CREATE TABLE IF NOT EXISTS testimonials (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            property_id INTEGER NOT NULL,
            user_name TEXT NOT NULL,
            content TEXT NOT NULL,
            FOREIGN KEY (property_id) REFERENCES properties(id)
        );
        CREATE TABLE IF NOT EXISTS interested_users_properties (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            property_id INTEGER NOT NULL,
            UNIQUE (user_id, property_id),
            FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
            FOREIGN KEY (property_id) REFERENCES properties(id) ON DELETE CASCADE
        );
        """
    )
    connection.executemany("INSERT OR IGNORE INTO cities (id, name) VALUES (?, ?)", [
        (1, "Delhi"), (2, "Mumbai"), (3, "Bengaluru"), (4, "Hyderabad")
    ])
    connection.executemany(
        "INSERT OR IGNORE INTO properties (id, city_id, name, address, description, gender, rent, rating_clean, rating_food, rating_safety) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (6, 4, "Lakeview Student PG", "Madhapur, Hyderabad, Telangana", "Furnished student PG with Wi-Fi, meals, and common area.", "other", 7800, 4.2, 4.0, 4.4),
            (7, 3, "Green Nest Paying Guest", "Marathahalli, Bengaluru, Karnataka", "Furnished PG with shared kitchen and convenient transport access.", "female", 9000, 4.3, 4.1, 4.5),
        ],
    )
    connection.execute(
        "CREATE UNIQUE INDEX IF NOT EXISTS uq_properties_amenities ON properties_amenities (property_id, amenity_id)"
    )
    if connection.execute("SELECT COUNT(*) FROM amenities").fetchone()[0]:
        connection.executemany("INSERT OR IGNORE INTO properties_amenities (property_id, amenity_id) VALUES (?, ?)", [
            (6, 1), (6, 2), (6, 13), (7, 1), (7, 5),
        ])
    connection.commit()

    base_count = connection.execute("SELECT COUNT(*) FROM properties WHERE id BETWEEN 1 AND 5").fetchone()[0]
    if base_count == 5:
        return

    connection.executemany(
        "INSERT OR IGNORE INTO properties (id, city_id, name, address, description, gender, rent, rating_clean, rating_food, rating_safety) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
        [
            (1, 1, "Saxena's Paying Guest", "H.No. 3958 Kaseru Walan, Pahar Ganj, New Delhi, Delhi 110055", "Furnished PG with shared living area and nearby metro access.", "male", 5000, 4.3, 3.4, 4.8),
            (2, 1, "Navrang PG Home", "644-C, Mohalla Baoli, Paharganj, New Delhi, Delhi 110055", "Comfortable furnished PG near local shops and transport.", "other", 6000, 2.9, 3.4, 3.8),
            (3, 2, "Navkar Paying Guest", "44, Juhu Scheme, Juhu, Mumbai, Maharashtra 400058", "Furnished PG with shared kitchen and common area.", "female", 9500, 3.9, 3.8, 4.9),
            (4, 2, "PG for Girls Borivali West", "Plot no.258/D4, Gorai no.2, Borivali West, Mumbai, Maharashtra 400092", "Furnished accommodation in Borivali West.", "female", 8000, 4.2, 4.1, 4.5),
            (5, 2, "Ganpati Paying Guest", "Police Beat, Sainath Complex, SV Rd, Borivali East, Mumbai 400066", "Furnished PG with shared living area and nearby transport.", "male", 8500, 4.2, 3.9, 4.6),
        ],
    )
    amenities = [
        (1, "Wi-Fi", "Common Area", "wifi"), (2, "Power Backup", "Building", "powerbackup"),
        (3, "Fire Extinguisher", "Building", "fireext"), (4, "TV", "Common Area", "tv"),
        (5, "Bed with Mattress", "Bedroom", "bed"), (6, "Parking", "Building", "parking"),
        (7, "Water Purifier", "Common Area", "rowater"), (8, "Dining", "Common Area", "dining"),
        (9, "Air Conditioner", "Bedroom", "ac"), (10, "Washing Machine", "Common Area", "washingmachine"),
        (11, "Lift", "Building", "lift"), (12, "CCTV", "Building", "cctv"), (13, "Geyser", "Washroom", "geyser"),
    ]
    connection.executemany("INSERT OR IGNORE INTO amenities (id, name, type, icon) VALUES (?, ?, ?, ?)", amenities)
    connection.executemany("INSERT INTO properties_amenities (property_id, amenity_id) VALUES (?, ?)", [
        (1, 1), (1, 2), (1, 5), (1, 13), (2, 1), (3, 1), (3, 5), (4, 1), (4, 13), (5, 1), (5, 2),
        (6, 1), (6, 2), (6, 13), (7, 1), (7, 5),
    ])
    connection.commit()


def get_db():
    if DB_BACKEND == "sqlite":
        conn = SQLiteConnection(SQLITE_PATH)
    elif DB_BACKEND == "mysql":
        import mysql.connector

        conn = mysql.connector.connect(
            host=os.getenv("DB_HOST", "127.0.0.1"),
            port=int(os.getenv("DB_PORT", "3306")),
            user=os.getenv("DB_USER", "root"),
            password=os.getenv("DB_PASSWORD", ""),
            database=os.getenv("DB_NAME", "pg_life"),
        )
    else:
        raise ValueError("DB_BACKEND must be either 'sqlite' or 'mysql'.")

    try:
        yield conn
    finally:
        conn.close()
