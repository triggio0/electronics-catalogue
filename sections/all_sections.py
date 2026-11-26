from .base import Section
from .resistor import Resistor

CLASS_NAMES = {
    "res": Resistor,
    # "cap": Capacitor,
}

def create_section(key, db):
    cls = CLASS_NAMES.get(key, Section)
    return cls(key, db)