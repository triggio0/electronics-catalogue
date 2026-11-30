import curses
from .base import Section

class Resistor(Section):
    def __init__(self, key, database, pages):
        super().__init__(key, database, pages)