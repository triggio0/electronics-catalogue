import os
import sqlite3

DB_PATH = "components.db"

# Every section has these extra columns automatically: id, qty, location, notes
SCHEMAS = {
    "res": [("resistance", "REAL"),
            ("tolerance", "REAL"), 
            ("power", "REAL"),
            ("bands", "INTEGER"),
            ("smd", "INTEGER"),
            ("package", "TEXT")],
    "cap": [("capacitance", "REAL"),
            ("voltage", "REAL"),
            ("type", "TEXT"),
            ("polarized", "INTEGER"),
            ("smd", "INTEGER"),
            ("package", "TEXT")],
    "ind": [("inductance", "REAL"),
            ("max_current", "REAL"),
            ("dcr", "REAL"),
            ("smd", "INTEGER"),
            ("package", "TEXT")],
    "dio": [("part", "TEXT"),
            ("type", "TEXT"),
            ("max_voltage", "REAL"),
            ("max_current", "REAL"),
            ("smd", "INTEGER")],
    "led": [("color", "TEXT"),
            ("vf", "REAL"),
            ("current", "REAL"),
            ("size", "TEXT"),
            ("smd", "INTEGER")],
    "bjt": [("part", "TEXT"),
            ("polarity", "TEXT"),
            ("vce_max", "REAL"),
            ("ic_max", "REAL"),
            ("package", "TEXT")],
    "msf": [("part", "TEXT"),
            ("channel", "TEXT"),
            ("vds_max", "REAL"),
            ("id_max", "REAL"),
            ("rds_on", "REAL"),
            ("package", "TEXT")],
    "rly": [("coil_voltage", "REAL"),
            ("contact_rating", "TEXT"),
            ("config", "TEXT"),
            ("package", "TEXT")],
    "fus": [("current", "REAL"),
            ("voltage", "REAL"),
            ("type", "TEXT"),
            ("package", "TEXT")],
    "pot": [("max_resistance", "REAL"),
            ("taper", "TEXT"),
            ("type", "TEXT"),
            ("mounting", "TEXT")],
    "msc": [("name", "TEXT"),
            ("details", "TEXT")],
}

def create_tables(db):
    for name, fields in SCHEMAS.items():
        cols = ", ".join(f"{n} {t}" for n, t in fields)
        db.execute(
            f"CREATE TABLE IF NOT EXISTS {name} ("
            f"id INTEGER PRIMARY KEY, {cols}, "
            f"qty INTEGER DEFAULT 0, notes TEXT)"
        )