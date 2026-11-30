import json
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parent / "catalogue.db"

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
    "mos": [("part", "TEXT"),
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
COMMON = [("id", "INTEGER PRIMARY KEY AUTOINCREMENT"),
          ("qty", "INTEGER NOT NULL DEFAULT 0"),
          ("notes", "TEXT NOT NULL DEFAULT ''")]

class Database:
    def __init__(self, path=DB_PATH):
        self.conn = sqlite3.connect(path)
        self.conn.row_factory = sqlite3.Row
        for section, extra in SCHEMAS.items():
            cols = ", ".join(f'"{n}" {t}' for n, t in COMMON + extra)
            self.conn.execute(f'CREATE TABLE IF NOT EXISTS "{section}" ({cols})')
        self.conn.commit()

    @staticmethod
    def columns(section):
        """All column names of a section, common ones first."""
        return [n for n, _ in COMMON + SCHEMAS[section]]

    def get_entries(self, section: str, search=None, order="id", descending=False)->list[dict]:
        if section not in SCHEMAS:
            return []
        if order not in self.columns(section):
            raise ValueError(f"{section!r} has no column {order!r}")

        sql = f'SELECT * FROM "{section}"'
        params = []
        if search:
            # search every text column, plus notes
            text_cols = [n for n, t in SCHEMAS[section] if t == "TEXT"] + ["notes"]
            sql += " WHERE " + " OR ".join(f'"{c}" LIKE ?' for c in text_cols)
            params = [f"%{search}%"] * len(text_cols)
        sql += f' ORDER BY "{order}" {"DESC" if descending else "ASC"}'

        return [dict(r) for r in self.conn.execute(sql, params)]

    def add_entry(self, section: str, component: dict):
        valid = set(self.columns(section)) - {"id"}
        unknown = set(component) - valid
        if unknown:
            raise ValueError(f"unknown columns for {section!r}: {sorted(unknown)}")

        names = ", ".join(f'"{c}"' for c in component)
        marks = ", ".join("?" for _ in component)
        self.conn.execute(
            f'INSERT INTO "{section}" ({names}) VALUES ({marks})',
            list(component.values()),
        )
        self.conn.commit()

    def close(self):
        self.conn.close()