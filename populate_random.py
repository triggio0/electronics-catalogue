"""Fill catalogue.db with random (but plausible) components.

Usage:
    python seed_database.py                # 40 entries per section, wipes old rows
    python seed_database.py -n 60          # 60 entries per section
    python seed_database.py --append       # keep existing rows, add more
    python seed_database.py --seed 1       # reproducible data
"""
import argparse
import random

from database import Database, SCHEMAS

MIN_PER_SECTION = 30

E12 = [1.0, 1.2, 1.5, 1.8, 2.2, 2.7, 3.3, 3.9, 4.7, 5.6, 6.8, 8.2]
E24 = [1.0, 1.1, 1.2, 1.3, 1.5, 1.6, 1.8, 2.0, 2.2, 2.4, 2.7, 3.0,
       3.3, 3.6, 3.9, 4.3, 4.7, 5.1, 5.6, 6.2, 6.8, 7.5, 8.2, 9.1]
E6 = [1.0, 1.5, 2.2, 3.3, 4.7, 6.8]

NOTES = ["", "", "", "", "", "salvaged", "bought in bulk", "drawer 3",
         "drawer 7", "tape reel", "from kit", "check datasheet",
         "low stock", "bin A", "bin B"]


def e_value(series, lo_exp, hi_exp):
    """A value from an E-series, e.g. 4.7 * 10**3 = 4700."""
    return round(random.choice(series) * 10 ** random.randint(lo_exp, hi_exp), 15)


def smd_package(sizes=("0402", "0603", "0805", "1206")):
    return random.choice(sizes)


# --- one generator per section; each returns a dict of the section's columns ---

def gen_res():
    smd = random.random() < 0.4
    return {
        "resistance": e_value(E24, 0, 6),
        "tolerance": random.choice([1, 1, 5, 5, 5, 2, 0.1]),
        "power": random.choice([0.063, 0.1, 0.125]) if smd else random.choice([0.25, 0.25, 0.5, 1, 2]),
        "bands": None if smd else random.choice([4, 5]),
        "smd": int(smd),
        "package": smd_package() if smd else "axial",
    }


def gen_cap():
    kind = random.choice(["ceramic", "ceramic", "electrolytic", "film", "tantalum"])
    polarized = kind in ("electrolytic", "tantalum")
    smd = kind in ("ceramic", "tantalum") and random.random() < 0.7
    if kind == "ceramic":
        cap, volt = e_value(E12, -12, -7), random.choice([16, 25, 50, 100])
    elif kind == "film":
        cap, volt = e_value(E6, -9, -6), random.choice([63, 100, 250, 400])
    elif kind == "tantalum":
        cap, volt = e_value(E6, -7, -5), random.choice([6.3, 10, 16, 25])
    else:
        cap, volt = e_value(E6, -6, -3), random.choice([6.3, 10, 16, 25, 35, 50])
    if smd:
        pkg = smd_package() if kind == "ceramic" else random.choice(["A", "B", "C"])
    else:
        pkg = "radial" if kind != "film" else "box"
    return {"capacitance": cap, "voltage": volt, "type": kind,
            "polarized": int(polarized), "smd": int(smd), "package": pkg}


def gen_ind():
    smd = random.random() < 0.5
    return {
        "inductance": e_value(E12, -7, -3),
        "max_current": random.choice([0.1, 0.3, 0.5, 1, 2, 3, 5]),
        "dcr": round(random.uniform(0.01, 2.5), 3),
        "smd": int(smd),
        "package": random.choice(["0805", "1210", "CD54", "CD75"]) if smd else random.choice(["axial", "radial", "toroid"]),
    }


DIODES = [  # part, type, max_voltage, max_current, smd
    ("1N4148", "signal", 100, 0.2, 0), ("1N4007", "rectifier", 1000, 1, 0),
    ("1N4001", "rectifier", 50, 1, 0), ("1N5819", "schottky", 40, 1, 0),
    ("1N5817", "schottky", 20, 1, 0), ("1N5822", "schottky", 40, 3, 0),
    ("BAT54", "schottky", 30, 0.2, 1), ("SS14", "schottky", 40, 1, 1),
    ("US1M", "rectifier", 1000, 1, 1), ("1N4733A", "zener", 5.1, 1, 0),
    ("1N4742A", "zener", 12, 1, 0), ("BZX84C3V3", "zener", 3.3, 0.25, 1),
    ("1N5408", "rectifier", 1000, 3, 0), ("UF4007", "fast", 1000, 1, 0),
]


def gen_dio():
    part, kind, v, i, smd = random.choice(DIODES)
    return {"part": part, "type": kind, "max_voltage": v, "max_current": i, "smd": smd}


LED_COLORS = {"red": 2.0, "green": 2.1, "yellow": 2.1, "orange": 2.0,
              "blue": 3.1, "white": 3.2, "ir": 1.3, "uv": 3.4}


def gen_led():
    color = random.choice(list(LED_COLORS))
    size = random.choice(["3mm", "5mm", "5mm", "0603", "0805", "1206"])
    return {
        "color": color,
        "vf": round(LED_COLORS[color] + random.uniform(-0.15, 0.15), 2),
        "current": random.choice([0.01, 0.02, 0.02, 0.03]),
        "size": size,
        "smd": int(size[0] == "0" or size == "1206"),
    }


BJTS = [  # part, polarity, vce_max, ic_max, package
    ("2N3904", "NPN", 40, 0.2, "TO-92"), ("2N3906", "PNP", 40, 0.2, "TO-92"),
    ("2N2222A", "NPN", 40, 0.8, "TO-92"), ("BC547", "NPN", 45, 0.1, "TO-92"),
    ("BC557", "PNP", 45, 0.1, "TO-92"), ("BC337", "NPN", 45, 0.8, "TO-92"),
    ("S8050", "NPN", 25, 0.5, "TO-92"), ("BD139", "NPN", 80, 1.5, "TO-126"),
    ("BD140", "PNP", 80, 1.5, "TO-126"), ("TIP120", "NPN", 60, 5, "TO-220"),
    ("TIP127", "PNP", 100, 5, "TO-220"), ("TIP31C", "NPN", 100, 3, "TO-220"),
    ("MMBT3904", "NPN", 40, 0.2, "SOT-23"), ("MMBT3906", "PNP", 40, 0.2, "SOT-23"),
]


def gen_bjt():
    part, pol, vce, ic, pkg = random.choice(BJTS)
    return {"part": part, "polarity": pol, "vce_max": vce, "ic_max": ic, "package": pkg}


MOSFETS = [  # part, channel, vds_max, id_max, rds_on, package
    ("2N7000", "N", 60, 0.2, 5.0, "TO-92"), ("BS170", "N", 60, 0.5, 5.0, "TO-92"),
    ("IRF540N", "N", 100, 33, 0.044, "TO-220"), ("IRLZ44N", "N", 55, 47, 0.022, "TO-220"),
    ("IRLB8721", "N", 30, 62, 0.0087, "TO-220"), ("IRF9540", "P", 100, 19, 0.2, "TO-220"),
    ("IRF4905", "P", 55, 74, 0.02, "TO-220"), ("FQP30N06L", "N", 60, 32, 0.035, "TO-220"),
    ("AO3400", "N", 30, 5.7, 0.033, "SOT-23"), ("AO3401", "P", 30, 4, 0.05, "SOT-23"),
    ("IRLML6402", "P", 20, 3.7, 0.065, "SOT-23"), ("IRF3205", "N", 55, 110, 0.008, "TO-220"),
]


def gen_mos():
    part, ch, vds, idm, rds, pkg = random.choice(MOSFETS)
    return {"part": part, "channel": ch, "vds_max": vds, "id_max": idm,
            "rds_on": rds, "package": pkg}


def gen_rly():
    return {
        "coil_voltage": random.choice([3, 5, 5, 12, 12, 24]),
        "contact_rating": random.choice(["1A 30VDC", "3A 125VAC", "5A 250VAC",
                                         "10A 250VAC", "16A 250VAC"]),
        "config": random.choice(["SPST-NO", "SPDT", "SPDT", "DPDT", "DPST"]),
        "package": random.choice(["SIP", "DIP", "PCB-5pin", "PCB-8pin", "automotive"]),
    }


def gen_fus():
    kind = random.choice(["fast", "slow", "blade", "resettable", "thermal"])
    if kind == "blade":
        cur, volt, pkg = random.choice([5, 7.5, 10, 15, 20, 30]), 32, random.choice(["ATO", "mini", "micro"])
    elif kind == "resettable":
        cur, volt, pkg = random.choice([0.1, 0.5, 1.1, 2.5, 5]), random.choice([6, 16, 30, 60]), random.choice(["radial", "1206", "1812"])
    else:
        cur, volt, pkg = random.choice([0.1, 0.25, 0.5, 1, 2, 3.15, 5, 10]), random.choice([125, 250]), random.choice(["5x20mm", "6x30mm", "axial"])
    return {"current": cur, "voltage": volt, "type": kind, "package": pkg}


def gen_pot():
    kind = random.choice(["rotary", "rotary", "trimmer", "multiturn", "slide"])
    return {
        "max_resistance": random.choice([100, 500, 1e3, 5e3, 10e3, 20e3, 50e3, 100e3, 500e3, 1e6]),
        "taper": random.choice(["linear", "linear", "log", "antilog"]),
        "type": kind,
        "mounting": "PCB" if kind in ("trimmer", "multiturn") else random.choice(["panel", "PCB", "panel"]),
    }


MISC_ITEMS = [
    ("crystal 16MHz", "HC-49S, 20pF load"), ("crystal 32.768kHz", "watch type"),
    ("buzzer", "5V active, 12mm"), ("tactile switch", "6x6mm, 4 pin"),
    ("toggle switch", "SPDT, panel mount"), ("slide switch", "SPDT, 2.54mm"),
    ("pin header", "1x40, 2.54mm"), ("female header", "1x20, 2.54mm"),
    ("DC barrel jack", "5.5x2.1mm"), ("terminal block", "2 pole, 5mm pitch"),
    ("heatsink", "TO-220 clip-on"), ("7805 regulator", "TO-220, 1A"),
    ("LM317", "adjustable, TO-220"), ("NE555", "DIP-8 timer"),
    ("LM358", "dual op-amp, DIP-8"), ("ATmega328P", "DIP-28"),
    ("optocoupler PC817", "DIP-4"), ("varistor", "14mm, 275VAC"),
    ("thermistor NTC", "10k, bead"), ("LDR", "5mm photoresistor"),
    ("ferrite bead", "0805, 600R@100MHz"), ("IC socket", "DIP-8"),
    ("IC socket", "DIP-16"), ("jumper wire", "dupont, 20cm"),
    ("speaker", "8 ohm 0.5W"), ("battery holder", "2xAA"),
    ("rotary encoder", "EC11, with switch"), ("7-segment display", "common cathode"),
    ("USB-C breakout", "16 pin"), ("mounting standoff", "M3 x 10mm"),
    ("screw terminal", "3 pole, 3.5mm"), ("relay driver ULN2003", "DIP-16"),
    ("TL431", "TO-92 reference"), ("bridge rectifier", "KBPC / DB107"),
    ("fuse holder", "5x20mm, PCB"),
]


def gen_msc(_items=[]):
    # draw without repetition until the list is used up, then reshuffle
    if not _items:
        _items.extend(random.sample(MISC_ITEMS, len(MISC_ITEMS)))
    name, details = _items.pop()
    return {"name": name, "details": details}


GENERATORS = {
    "res": gen_res, "cap": gen_cap, "ind": gen_ind, "dio": gen_dio,
    "led": gen_led, "bjt": gen_bjt, "mos": gen_mos, "msf": gen_mos,
    "rly": gen_rly, "fus": gen_fus, "pot": gen_pot, "msc": gen_msc,
}


def random_qty():
    r = random.random()
    if r < 0.08:
        return 0                          # a few out-of-stock entries
    if r < 0.5:
        return random.randint(1, 20)
    return random.randint(20, 500)


def make_entry(section):
    entry = GENERATORS[section]()
    entry["qty"] = random_qty()
    entry["notes"] = random.choice(NOTES)
    return entry


def seed(db, per_section=40, append=False):
    per_section = max(MIN_PER_SECTION, per_section)
    for section in SCHEMAS:
        if section not in GENERATORS:
            print(f"skipping {section!r}: no generator")
            continue
        if not append:
            db.conn.execute(f'DELETE FROM "{section}"')
        for _ in range(per_section):
            entry = make_entry(section)
            names = ", ".join(f'"{c}"' for c in entry)
            marks = ", ".join("?" for _ in entry)
            db.conn.execute(f'INSERT INTO "{section}" ({names}) VALUES ({marks})',
                            list(entry.values()))
        print(f"{section}: +{per_section}")
    db.conn.commit()   # single commit: much faster than one per row


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Populate the catalogue with random data")
    parser.add_argument("-n", type=int, default=40, help=f"entries per section (min {MIN_PER_SECTION})")
    parser.add_argument("--append", action="store_true", help="keep existing rows")
    parser.add_argument("--seed", type=int, default=None, help="random seed")
    args = parser.parse_args()

    if args.seed is not None:
        random.seed(args.seed)

    db = Database()
    seed(db, args.n, args.append)
    db.close()