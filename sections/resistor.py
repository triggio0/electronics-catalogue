import curses
from .base import Section

class Resistor(Section):
    def __init__(self, key, database):
        super().__init__(key, database)