#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script d'importation - 200 voitures avec images SVG
"""

import psycopg2
import pandas as pd
import sys
import os

DB_CONFIG = {
    'host': 'postgres',
    'database': 'l3info_77',
    'user': 'l3info_77',
    'password': 'L3INFO_77'  # À MODIFIER
}

def connect_db():
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Connexion PostgreSQL réussie")
        return conn
    except Exception as e:
        print(f"❌ Erreur connexion : {e}")
        sys.exit(1)

def parse_csv(filename):
    try:
        df = pd.read_csv(filename)
        print(f"✅ CSV chargé : {len(df)} lignes")
        return df
    except Exception as e:
        print(f"❌ Erreur CSV : {e}")
        sys.exit(1)

def select_200_cars(df):
    """Sélectionne 200 voitures équilibrées"""
    df = df.dropna(subset=['vehicle.make', 'vehicle.model', 'rate.daily'])
    df['rating'] = df['rating'].fillna(0)
    df['vehicle.year'] = df['vehicle.year'].astype(int)
    
    # Top 10 marques
    top_makes = df['vehicle.make'].value_counts().head(10).index.tolist()
    
    selected = []
    for make in top_makes:
        make_df = df[df['vehicle.make'] == make].sort_values('rating', ascending=False).head(20)
        selected.append(make_df)
    
    result = pd.concat(selected).head(200)
    print(f"✅ 200 voitures sélectionnées")
    return result

def generate_svg(make, model, vehicle_type, path):
    """Génère une image SVG colorée selon le type"""
    colors = {
        'car': '#3498db',    # Bleu
        'suv': '#e74c3c',    # Rouge  
        'truck': '#f39c12',  # Orange
        'van': '#9b59b6'     # Violet
    }
    color = colors.get(vehicle_type, '#95a5a6')
    
    svg = f'''<?xml version="1.0" encoding="UTF-8"?>
<svg width="120" height="80" xmlns="http://www.w3.org/2000/svg">
  <rect width="120" height="80" fill="#ffffff"/>
  <rect x="15" y="35" width="90" height="25" fill="{color}" rx="4"/>
  <path d="M 32 35 L 40 22 L 80 22 L 88 35 Z" fill="{color}"/>
  <rect x="42" y="25" width="16" height="8" fill="#e3f2fd" opacity="0.8"/>
  <rect x="62" y="25" width="16" height="8" fill="#e3f2fd" opacity="0.8"/>
  <circle cx="32" cy="60" r="7" fill="#34495e"/>
  <circle cx="88" cy="60" r="7" fill="#34495e"/>
  <circle cx="32" cy="60" r="3" fill="#7f8c8d"/>
  <circle cx="88" cy="60" r="3" fill="#7f8c8d"/>
  <rect x="100" y="42" width="3" height="5" fill="#ffd700" rx="1"/>
  <text x="60" y="72" font-family="Arial" font-size="8" font-weight="bold" fill="#2c3e50" text-anchor="middle">{make[:10]}</text>
  <text x="60" y="78" font-family="Arial" font-size="6" fill="#7f8c8d" text-anchor="middle">{model[:15]}</text>
</svg>'''
    
    with open(path, 'w', encoding='utf-8') as f:
        f.write(svg)

def insert_voitures(conn, df, images_dir):
    cursor = conn.cursor()
    
    query = """
    INSERT INTO Voitures 
    (make, model, vehicle_type, year, fuel_type, daily_rate, 
     city, state, rating, image_path)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    inserted = 0
    
    for idx, row in df.iterrows():
        try:
            safe_make = row['vehicle.make'].replace(' ', '_').replace('/', '_')
            safe_model = row['vehicle.model'].replace(' ', '_').replace('/', '_')
            img_file = f"{safe_make}_{safe_model}_{idx}.svg"
            img_path = os.path.join(images_dir, img_file)
            
            generate_svg(row['vehicle.make'], row['vehicle.model'], 
                        row['vehicle.type'], img_path)
            
            cursor.execute(query, (
                row['vehicle.make'], row['vehicle.model'], row['vehicle.type'],
                row['vehicle.year'], row['fuelType'], row['rate.daily'],
                row['location.city'], row['location.state'],
                row['rating'], img_path
            ))
            inserted += 1
            
            if inserted % 50 == 0:
                print(f"  ⏳ {inserted} voitures insérées...")
        except Exception as e:
            print(f"  ⚠️ Erreur ligne {idx}: {e}")
    
    conn.commit()
    cursor.close()
    print(f"✅ {inserted} voitures + images créées")
    return inserted

def create_users(conn):
    cursor = conn.cursor()
    users = [
        ('admin', 'admin123', 'admin@location.com'),
        ('alice', 'alice123', 'alice@example.com'),
        ('bob', 'bob123', 'bob@example.com')
    ]
    
    for user in users:
        cursor.execute(
            "INSERT INTO Users (username, password, email) VALUES (%s, %s, %s) ON CONFLICT DO NOTHING",
            user
        )
    
    conn.commit()
    cursor.close()
    print(f"✅ {len(users)} utilisateurs créés")

def stats(conn):
    cursor = conn.cursor()
    cursor.execute("SELECT COUNT(*) FROM Voitures")
    nb_cars = cursor.fetchone()[0]
    cursor.execute("SELECT make, COUNT(*) FROM Voitures GROUP BY make ORDER BY COUNT(*) DESC LIMIT 5")
    top_makes = cursor.fetchall()
    cursor.execute("SELECT AVG(daily_rate) FROM Voitures")
    avg_price = cursor.fetchone()[0]
    cursor.close()
    
    print("\n" + "="*50)
    print("📊 STATISTIQUES")
    print("="*50)
    print(f"🚗 Voitures : {nb_cars}")
    print(f"💰 Prix moyen : ${avg_price:.2f}/jour")
    print(f"🏆 Top marques :")
    for make, count in top_makes:
        print(f"   - {make}: {count}")
    print("="*50 + "\n")

def main():
    print("\n" + "="*50)
    print("🚗 IMPORTATION 200 VOITURES + IMAGES")
    print("="*50 + "\n")
    
    images_dir = 'images'
    if not os.path.exists(images_dir):
        os.makedirs(images_dir)
        print(f"✅ Dossier '{images_dir}/' créé")
    
    conn = connect_db()
    df = parse_csv('CarRentalData.csv')
    df = select_200_cars(df)
    insert_voitures(conn, df, images_dir)
    create_users(conn)
    stats(conn)
    conn.close()
    
    print("✅ Import terminé !\n")

if __name__ == "__main__":
    main()
