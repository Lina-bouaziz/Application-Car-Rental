#!/bin/bash
# Script to rename and setup car brand logos

cd ~/projet-bdd

# Create images directory if it doesn't exist
mkdir -p images

# Copy and rename the PNG files (you'll need to put the original files in images/ first)
# Then run this to rename them properly

echo "Renaming logo files..."

# Map of original filename -> new filename
# bmw-svgrepo-com.png -> BMW.png
# tesla-9-logo-svgrepo-com.png -> Tesla.png
# etc.

if [ -f "images/bmw-svgrepo-com.png" ]; then
    mv images/bmw-svgrepo-com.png images/BMW.png
    echo "✅ BMW.png"
fi

if [ -f "images/chevrolet-svgrepo-com.png" ]; then
    mv images/chevrolet-svgrepo-com.png images/Chevrolet.png
    echo "✅ Chevrolet.png"
fi

if [ -f "images/ford-svgrepo-com.png" ]; then
    mv images/ford-svgrepo-com.png images/Ford.png
    echo "✅ Ford.png"
fi

if [ -f "images/honda-svgrepo-com.png" ]; then
    mv images/honda-svgrepo-com.png images/Honda.png
    echo "✅ Honda.png"
fi

if [ -f "images/jeep-alt-svgrepo-com.png" ]; then
    mv images/jeep-alt-svgrepo-com.png images/Jeep.png
    echo "✅ Jeep.png"
fi

if [ -f "images/mercedes-benz-svgrepo-com.png" ]; then
    mv images/mercedes-benz-svgrepo-com.png images/Mercedes-Benz.png
    echo "✅ Mercedes-Benz.png"
fi

if [ -f "images/nissan-svgrepo-com.png" ]; then
    mv images/nissan-svgrepo-com.png images/Nissan.png
    echo "✅ Nissan.png"
fi

if [ -f "images/porsche-svgrepo-com.png" ]; then
    mv images/porsche-svgrepo-com.png images/Porsche.png
    echo "✅ Porsche.png"
fi

if [ -f "images/tesla-9-logo-svgrepo-com.png" ]; then
    mv images/tesla-9-logo-svgrepo-com.png images/Tesla.png
    echo "✅ Tesla.png"
fi

if [ -f "images/toyota-svgrepo-com.png" ]; then
    mv images/toyota-svgrepo-com.png images/Toyota.png
    echo "✅ Toyota.png"
fi

echo ""
echo "Now updating database with image paths..."

# Update database to point to these logos
psql -h postgres -U l3info_77 << 'ENDSQL'
UPDATE Voitures SET image_path = 'images/BMW.png' WHERE make = 'BMW';
UPDATE Voitures SET image_path = 'images/Chevrolet.png' WHERE make = 'Chevrolet';
UPDATE Voitures SET image_path = 'images/Ford.png' WHERE make = 'Ford';
UPDATE Voitures SET image_path = 'images/Honda.png' WHERE make = 'Honda';
UPDATE Voitures SET image_path = 'images/Jeep.png' WHERE make = 'Jeep';
UPDATE Voitures SET image_path = 'images/Mercedes-Benz.png' WHERE make = 'Mercedes-Benz';
UPDATE Voitures SET image_path = 'images/Nissan.png' WHERE make = 'Nissan';
UPDATE Voitures SET image_path = 'images/Porsche.png' WHERE make = 'Porsche';
UPDATE Voitures SET image_path = 'images/Tesla.png' WHERE make = 'Tesla';
UPDATE Voitures SET image_path = 'images/Toyota.png' WHERE make = 'Toyota';

-- Check how many were updated
SELECT make, COUNT(*) FROM Voitures GROUP BY make ORDER BY make;
ENDSQL

echo "✅ Database updated!"
echo ""
echo "Now you can run: python3 app_location.py"
