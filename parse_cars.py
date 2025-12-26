import psycopg2
import csv

# Connect to PostgreSQL database
conn = psycopg2.connect(
    dbname="projetdb",
    user="projet",
    password="aramis04052003",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# SQL query to insert data into cars table
query = """
INSERT INTO cars (
    id, fuel_type, make, model, type, year, status
)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

# Open and read the CSV file with status column
# Use 'cars_with_status.csv' if you've already added the status column
with open("cars_with_status.csv", newline="", encoding="utf-8") as f:
    reader = csv.reader(f)
    next(reader)  # skip header row
    
    row_count = 0
    for row in reader:
        # Extract columns from CSV
        # Assuming CSV structure: id, fuelType, vehicle.make, vehicle.model, vehicle.type, vehicle.year, status
        
        try:
            car_id = int(row[0])
        except (ValueError, TypeError):
            print(f"Skipping row with invalid id: {row}")
            continue
        
        fuel_type = row[1] if row[1] else "UNKNOWN"
        vehicle_make = row[2] if row[2] else "UNKNOWN"
        vehicle_model = row[3] if row[3] else "UNKNOWN"
        vehicle_type = row[4] if row[4] else "UNKNOWN"
        
        # Convert year safely
        try:
            vehicle_year = int(row[5]) if row[5] else None
        except (ValueError, TypeError):
            vehicle_year = None
        
        # Get status from the CSV
        status = row[6] if len(row) > 6 and row[6] else "available"
        
        # Validate status
        if status not in ['available', 'rented', 'maintenance']:
            status = 'available'
        
        print(f"Inserting ID {car_id}: {fuel_type}, {vehicle_make}, {vehicle_model}, {vehicle_type}, {vehicle_year}, {status}")
        
        cur.execute(query, [car_id, fuel_type, vehicle_make, vehicle_model, vehicle_type, vehicle_year, status])
        row_count += 1

# Commit the transaction
conn.commit()

print(f"\nSuccessfully inserted {row_count} cars into the database!")

# Close the cursor and connection
cur.close()
conn.close()
