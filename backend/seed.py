"""
Seeds the testbed database with a synthetic 60-day dataset across two
locations (Arabian Sea, Red Sea) and 7 sensors, matching Table 2 of
Razzaq et al. (2023). Values are generated from realistic oceanographic
ranges with daily seasonal drift + noise (NOT copied from the original
paper's dataset, which was not available to us -- this is a clearly
synthetic, documented substitute for reproducible testing).
"""
import datetime
import random
import numpy as np
from models import init_db, SessionLocal, Location, Sensor, SiimNode, SensorReading

random.seed(42)
np.random.seed(42)

SENSORS = [
    ("TEMP", "Temperature", "degC", (24, 30)),
    ("DO", "Dissolved Oxygen", "mg/L", (4, 8)),
    ("PH", "Water Acidity (pH)", "moles/L", (7.8, 8.3)),
    ("SAL", "Salinity", "ppt", (36, 41)),
    ("TURB", "Turbidity", "NTU", (2, 12)),
    ("CHL", "Chlorophyll", "mg/L", (0.1, 2.5)),
    ("SEA", "Sea Level", "m", (0.2, 1.8)),
]

LOCATIONS = [
    ("Arabian Sea", 22.400286, 39.063317),
    ("Red Sea", 25.091540, 66.679709),
]

DAYS = 60
READINGS_PER_DAY = 144  # every 10 minutes, matches paper's SIIM polling interval


def seed():
    init_db()
    db = SessionLocal()

    loc_objs = {}
    for name, lat, lon in LOCATIONS:
        loc = Location(name=name, latitude=lat, longitude=lon)
        db.add(loc)
        db.flush()
        loc_objs[name] = loc

    siim_objs = {}
    for name, loc in loc_objs.items():
        siim = SiimNode(id=f"SIIM-{name.replace(' ', '').upper()}", location_id=loc.id)
        db.add(siim)
        siim_objs[name] = siim

    sensor_objs = {}
    for code, display, unit, _ in SENSORS:
        for name, loc in loc_objs.items():
            s = Sensor(sensor_code=f"{code}_{name[:2].upper()}", display_name=display,
                       unit=unit, location_id=loc.id)
            db.add(s)
            db.flush()
            sensor_objs[(code, name)] = s

    db.commit()

    start = datetime.datetime(2023, 1, 1)
    batch = []
    for code, display, unit, (lo, hi) in SENSORS:
        for loc_name in loc_objs:
            sensor = sensor_objs[(code, loc_name)]
            siim = siim_objs[loc_name]
            base = (lo + hi) / 2
            amp = (hi - lo) / 2
            for day in range(DAYS):
                daily_shift = amp * 0.15 * np.sin(2 * np.pi * day / 30)
                for r in range(READINGS_PER_DAY):
                    ts = start + datetime.timedelta(days=day, minutes=10 * r)
                    noise = np.random.normal(0, amp * 0.08)
                    diurnal = amp * 0.1 * np.sin(2 * np.pi * r / READINGS_PER_DAY)
                    value = round(base + daily_shift + diurnal + noise, 3)
                    batch.append(SensorReading(
                        sensor_id=sensor.id, siim_id=siim.id,
                        recorded_at=ts, value=value
                    ))
                if len(batch) > 5000:
                    db.bulk_save_objects(batch)
                    db.commit()
                    batch = []
    if batch:
        db.bulk_save_objects(batch)
        db.commit()

    total = db.query(SensorReading).count()
    print(f"Seeded {total} sensor readings across {len(LOCATIONS)} locations, "
          f"{len(SENSORS)} sensor types, {DAYS} days.")
    db.close()


if __name__ == "__main__":
    seed()
