import csv
import random

# Pricing logic based on vehicle type and year
pricing_base = {
    'car': (30, 70),
    'suv': (50, 100),
    'truck': (60, 120),
    'van': (45, 85),
    'minivan': (40, 80),
    'default': (35, 75)
}

def get_price_for_vehicle(vehicle_type, vehicle_year):
    """Calculate price based on vehicle type and year"""
    from datetime import datetime
    
    # Normalize vehicle type (lowercase)
    vehicle_type = vehicle_type.strip().lower()
    
    # Get base price range for vehicle type
    price_range = pricing_base.get(vehicle_type, pricing_base['default'])
    base_price = random.uniform(price_range[0], price_range[1])
    
    # Adjust for vehicle age
    current_year = datetime.now().year
    age = current_year - vehicle_year
    
    if age <= 2:
        multiplier = 1.3  # Newer cars cost more
    elif age <= 5:
        multiplier = 1.1
    elif age <= 10:
        multiplier = 1.0
    else:
        multiplier = 0.8  # Older cars cost less
    
    return round(base_price * multiplier, 2)

# Read cars data from cars_with_status.csv
cars_data = []
print("Loading cars from cars_with_status.csv...")

try:
    with open('cars_with_status.csv', 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        for row in reader:
            try:
                car_id = int(row['id'])
                vehicle_type = row['vehicle.type']
                vehicle_year = int(row['vehicle.year'])
                
                cars_data.append({
                    'id': car_id,
                    'type': vehicle_type,
                    'year': vehicle_year
                })
            except (ValueError, KeyError) as e:
                print(f"Warning: Skipping row due to error: {e}")
                continue
    
    print(f"✓ Loaded {len(cars_data)} cars")
    
except FileNotFoundError:
    print("❌ Error: cars_with_status.csv not found!")
    print("   Make sure the file exists in the current directory.")
    exit(1)

# Generate tarifs - one price per car
tarifs = []

for car in cars_data:
    prix_jour = get_price_for_vehicle(car['type'], car['year'])
    
    tarifs.append({
        'id_voiture': car['id'],
        'prix_jour': prix_jour
    })

# Write to CSV
with open('tarifs.csv', 'w', newline='', encoding='utf-8') as csvfile:
    fieldnames = ['id_tarif', 'id_voiture', 'prix_jour']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    writer.writeheader()
    for tarif in tarifs:
        writer.writerow(tarif)

print(f"\n✓ Successfully generated {len(tarifs)} pricing records!")
print(f"✓ File saved as: tarifs.csv")

# Show statistics
prices = [t['prix_jour'] for t in tarifs]
print(f"\n📊 Statistics:")
print(f"  - Total tarifs: {len(tarifs)}")
print(f"  - Price range: €{min(prices):.2f} - €{max(prices):.2f}")
print(f"  - Average price: €{sum(prices)/len(prices):.2f}")

print(f"\n📋 Sample tarifs:")
for tarif in tarifs[:10]:
    print(f"  Tarif {tarif['id_tarif']}: Car {tarif['id_voiture']} - €{tarif['prix_jour']}/day")
