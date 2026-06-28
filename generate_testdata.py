"""Generiert realistische Testdaten für das Migration Dashboard."""
import csv
import random
from datetime import datetime, timedelta
from pathlib import Path
from collections import Counter

random.seed(42)
DATA_DIR = Path(__file__).parent / "data"
DATA_DIR.mkdir(exist_ok=True)

TOTAL_GOAL = 1500
IMPORTED = 407

# --- Hotel-Namensteile ---
prefixes = [
    "Hotel", "Landhotel", "Berghotel", "Seehotel", "Parkhotel", "Wellness-Hotel",
    "Romantik Hotel", "Sporthotel", "Ferienhotel", "Naturhotel", "Schlosshotel",
    "Kurhotel", "Waldhotel", "Strandhotel", "Gasthof", "Pension",
]
names = [
    "Sonnenhof", "Waldblick", "Alpenrose", "Seeblick", "Bergfried", "Tannenhof",
    "Lindenhof", "Rosengarten", "Edelweiss", "Alpenhof", "Seehof", "Berghof",
    "Lärchenhof", "Grüner Baum", "Goldener Hirsch", "Schwarzer Adler",
    "Weißes Rössl", "Zum Löwen", "Zur Post", "Am Park", "Am See",
    "Hubertus", "Königshof", "Kaiserhof", "Fürstenhof", "Burghotel",
    "Moselblick", "Rheinblick", "Elbblick", "Harzblick", "Ammersee",
    "Vier Jahreszeiten", "Krone", "Adler", "Bären", "Engel", "Stern",
]
cities = [
    "Bad Harzburg", "Wernigerode", "Goslar", "Quedlinburg", "Thale",
    "Boltenhagen", "Kühlungsborn", "Binz", "Sellin", "Heringsdorf",
    "Bad Sachsa", "Braunlage", "Sankt Andreasberg", "Hahnenklee", "Altenau",
    "Oberhof", "Friedrichroda", "Tabarz", "Bad Liebenstein", "Schmalkalden",
    "Winterberg", "Willingen", "Brilon", "Schmallenberg", "Bestwig",
    "Bad Honnef", "Königswinter", "Cochem", "Bernkastel-Kues", "Traben-Trarbach",
    "Waren (Müritz)", "Plau am See", "Röbel", "Malchow", "Klink",
    "Bad Doberan", "Zingst", "Prerow", "Ahrenshoop", "Graal-Müritz",
    "Timmendorfer Strand", "Travemünde", "Grömitz", "Dahme", "Kellenhusen",
]


def random_hotel_name():
    return f"{random.choice(prefixes)} {random.choice(names)}"


def random_datetime(start, end):
    delta = end - start
    random_seconds = random.randint(0, int(delta.total_seconds()))
    return start + timedelta(seconds=random_seconds)


now = datetime.now()
queue_start = datetime(2025, 9, 1)

hotels = []
for i in range(IMPORTED):
    extranet_id = 10000 + i
    created = random_datetime(queue_start, datetime(2026, 1, 31))
    city = random.choice(cities)
    name = random_hotel_name()

    # Alle 407 sind vollständig importiert (Cluster 0 ist live)
    hotel_imp = random_datetime(created + timedelta(hours=1), min(created + timedelta(days=3), now))
    offers_imp = random_datetime(hotel_imp + timedelta(minutes=30), min(hotel_imp + timedelta(days=2), now))
    avail_imp = random_datetime(offers_imp + timedelta(minutes=15), min(offers_imp + timedelta(days=1), now))
    status = "Vollständig"

    updated = avail_imp
    # Mache viele Imports "frisch" (laufende Sync)
    if random.random() > 0.25:
        hotel_imp = random_datetime(now - timedelta(hours=20), now)
        offers_imp = random_datetime(now - timedelta(hours=10), now)
        avail_imp = random_datetime(now - timedelta(hours=5), now)
        updated = avail_imp

    hotels.append({
        "extranet_hotel_id": extranet_id,
        "hotel_name": name,
        "ort": city,
        "hotel_imported_at": hotel_imp.strftime("%Y-%m-%d %H:%M:%S"),
        "offers_imported_at": offers_imp.strftime("%Y-%m-%d %H:%M:%S"),
        "availability_imported_at": avail_imp.strftime("%Y-%m-%d %H:%M:%S"),
        "updated_at": updated.strftime("%Y-%m-%d %H:%M:%S"),
        "import_status": status,
        "created_at": created,
    })

# --- overview.csv ---
with open(DATA_DIR / "overview.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["total_goal", "imported", "remaining"])
    w.writerow([TOTAL_GOAL, IMPORTED, TOTAL_GOAL - IMPORTED])

# --- ku_links.csv ---
with open(DATA_DIR / "ku_links.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["verknuepft", "nicht_verknuepft"])
    w.writerow([IMPORTED, TOTAL_GOAL - IMPORTED])

# --- detail.csv ---
hotels_sorted = sorted(hotels, key=lambda h: h["updated_at"], reverse=True)
with open(DATA_DIR / "detail.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["extranet_hotel_id", "hotel_name", "ort", "hotel_imported_at",
                "offers_imported_at", "availability_imported_at", "updated_at", "import_status"])
    for h in hotels_sorted:
        w.writerow([h["extranet_hotel_id"], h["hotel_name"], h["ort"],
                    h["hotel_imported_at"], h["offers_imported_at"],
                    h["availability_imported_at"], h["updated_at"], h["import_status"]])

# --- freshness.csv ---
hotels_fresh = sum(1 for h in hotels if
                   datetime.strptime(h["hotel_imported_at"], "%Y-%m-%d %H:%M:%S") > now - timedelta(hours=24))
offers_fresh = sum(1 for h in hotels if
                   datetime.strptime(h["offers_imported_at"], "%Y-%m-%d %H:%M:%S") > now - timedelta(hours=12))
avail_fresh = sum(1 for h in hotels if
                  datetime.strptime(h["availability_imported_at"], "%Y-%m-%d %H:%M:%S") > now - timedelta(hours=6))

with open(DATA_DIR / "freshness.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["hotels_fresh", "offers_fresh", "availability_fresh", "total_active"])
    w.writerow([hotels_fresh, offers_fresh, avail_fresh, IMPORTED])

# --- timeline.csv ---
dates = Counter(h["created_at"].strftime("%Y-%m-%d") for h in hotels)
with open(DATA_DIR / "timeline.csv", "w", newline="") as f:
    w = csv.writer(f)
    w.writerow(["datum", "neue_hotels"])
    for date in sorted(dates.keys()):
        w.writerow([date, dates[date]])

print(f"Testdaten generiert: {IMPORTED} von {TOTAL_GOAL} Hotels importiert")
print(f"  Frisch (Hotel <24h): {hotels_fresh}")
print(f"  Frisch (Offers <12h): {offers_fresh}")
print(f"  Frisch (Avail <6h): {avail_fresh}")
