import psycopg2
import csv

conn = psycopg2.connect(
    dbname="projetdb",
    user="projet",
    password="aramis04052003",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

query = """
INSERT INTO cars (
    fuel_type, rating, renter_trips_taken, review_count,
    location_city, location_country, location_latitude, location_longitude,
    location_state, owner_id, rate_daily, vehicle_make,
    vehicle_model, vehicle_type, vehicle_year
)
VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
"""

with open("CarRentalData.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)  # sauter l'entête
    for row in reader:
        row = [None if x == "" else x for x in row]

        # Si fuel_type vide, mettre "UNKNOWN"
        row[0] = row[0] if row[0] is not None else "UNKNOWN"

        # Convertir les colonnes numériques
        row[1] = int(float(row[1])) if row[1] is not None else None  # rating
        row[2] = int(row[2]) if row[2] is not None else None          # renter_trips_taken
        row[3] = int(row[3]) if row[3] is not None else None          # review_count
        row[6] = float(row[6]) if row[6] is not None else None        # location_latitude
        row[7] = float(row[7]) if row[7] is not None else None        # location_longitude
        row[9] = int(row[9]) if row[9] is not None else None          # owner_id
        row[10] = int(row[10]) if row[10] is not None else None       # rate_daily
        row[14] = int(row[14]) if row[14] is not None else None       # vehicle_year

        cur.execute(query, row[:15])

conn.commit()
cur.close()
conn.close()

