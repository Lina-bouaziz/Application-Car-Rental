#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Script de parsing et d'importation des données de voitures
depuis CarRentalData.csv vers PostgreSQL
"""

import psycopg2
import pandas as pd
import sys

# ============================================
# Configuration de la base de données
# ============================================
DB_CONFIG = {
    'host': 'postgres',
    'database': 'l3info_77',
    'user': 'l3info_77',
    'password': 'L3INFO_77'
    }   

def connect_db():
    """Connexion à la base de données PostgreSQL"""
    try:
        conn = psycopg2.connect(**DB_CONFIG)
        print("✅ Connexion à PostgreSQL réussie")
        return conn
    except Exception as e:
        print(f"❌ Erreur de connexion : {e}")
        sys.exit(1)

def parse_csv(filename):
    """Parse le fichier CSV et retourne un DataFrame pandas"""
    try:
        df = pd.read_csv(filename)
        print(f"✅ Fichier CSV chargé : {len(df)} lignes")
        return df
    except Exception as e:
        print(f"❌ Erreur lors du chargement du CSV : {e}")
        sys.exit(1)

def clean_data(df):
    """Nettoie les données avant insertion"""
    # Supprimer les lignes avec des valeurs manquantes essentielles
    df = df.dropna(subset=['vehicle.make', 'vehicle.model', 'rate.daily'])
    
    # Remplacer les valeurs manquantes
    df['rating'] = df['rating'].fillna(0)
    df['reviewCount'] = df['reviewCount'].fillna(0)
    df['location.latitude'] = df['location.latitude'].fillna(0)
    df['location.longitude'] = df['location.longitude'].fillna(0)
    
    # Convertir les types
    df['vehicle.year'] = df['vehicle.year'].astype(int)
    df['owner.id'] = df['owner.id'].astype(int)
    df['reviewCount'] = df['reviewCount'].astype(int)
    
    print(f"✅ Données nettoyées : {len(df)} lignes valides")
    return df

def insert_voitures(conn, df):
    """Insère les voitures dans la table Voitures"""
    cursor = conn.cursor()
    
    insert_query = """
    INSERT INTO Voitures 
    (make, model, vehicle_type, year, fuel_type, daily_rate, owner_id, 
     city, state, country, latitude, longitude, rating, review_count)
    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
    """
    
    inserted = 0
    errors = 0
    
    for index, row in df.iterrows():
        try:
            cursor.execute(insert_query, (
                row['vehicle.make'],
                row['vehicle.model'],
                row['vehicle.type'],
                row['vehicle.year'],
                row['fuelType'],
                row['rate.daily'],
                row['owner.id'],
                row['location.city'],
                row['location.state'],
                row['location.country'],
                row['location.latitude'],
                row['location.longitude'],
                row['rating'],
                row['reviewCount']
            ))
            inserted += 1 
            
            # Afficher la progression tous les 500 enregistrements
            if inserted % 500 == 0:
                print(f"  ⏳ {inserted} voitures insérées...")
                
        except Exception as e:
            errors += 1
            if errors <= 5:  # Afficher seulement les 5 premières erreurs
                print(f"  ⚠️ Erreur ligne {index}: {e}")
    
    conn.commit()
    cursor.close()
    
    print(f"✅ Insertion terminée : {inserted} voitures insérées, {errors} erreurs")
    return inserted

def create_sample_users(conn):
    """Crée quelques utilisateurs de test"""
    cursor = conn.cursor()
    
    users = [
        ('admin', 'admin123', 'admin@location.com'),
        ('alice', 'alice123', 'alice@example.com'),
        ('bob', 'bob123', 'bob@example.com'),
        ('charlie', 'charlie123', 'charlie@example.com')
    ]
    
    insert_query = """
    INSERT INTO Users (username, password, email)
    VALUES (%s, %s, %s)
    ON CONFLICT (username) DO NOTHING
    """
    
    for user in users:
        cursor.execute(insert_query, user)
    
    conn.commit()
    cursor.close()
    print(f"✅ {len(users)} utilisateurs de test créés")

def display_stats(conn):
    """Affiche des statistiques sur les données importées"""
    cursor = conn.cursor()
    
    # Nombre de voitures
    cursor.execute("SELECT COUNT(*) FROM Voitures")
    nb_voitures = cursor.fetchone()[0]
    
    # Nombre d'utilisateurs
    cursor.execute("SELECT COUNT(*) FROM Users")
    nb_users = cursor.fetchone()[0]
    
    # Marques les plus représentées
    cursor.execute("""
        SELECT make, COUNT(*) as count 
        FROM Voitures 
        GROUP BY make 
        ORDER BY count DESC 
        LIMIT 5
    """)
    top_makes = cursor.fetchall()
    
    # Prix moyen
    cursor.execute("SELECT AVG(daily_rate) FROM Voitures")
    avg_price = cursor.fetchone()[0]
    
    cursor.close()
    
    print("\n" + "="*50)
    print("📊 STATISTIQUES DE LA BASE DE DONNÉES")
    print("="*50)
    print(f"🚗 Nombre de voitures : {nb_voitures}")
    print(f"👥 Nombre d'utilisateurs : {nb_users}")
    print(f"💰 Prix moyen par jour : ${avg_price:.2f}")
    print(f"\n🏆 Top 5 des marques :")
    for make, count in top_makes:
        print(f"   - {make}: {count} voitures")
    print("="*50 + "\n")

def main():
    """Fonction principale"""
    print("\n" + "="*50)
    print("🚗 IMPORTATION DES DONNÉES DE LOCATION DE VOITURES")
    print("="*50 + "\n")
    
    # 1. Connexion à la base de données
    conn = connect_db()
    
    # 2. Parser le fichier CSV
    df = parse_csv('CarRentalData.csv')
    
    # 3. Nettoyer les données
    df = clean_data(df)
    
    # 4. Insérer les voitures
    insert_voitures(conn, df)
    
    # 5. Créer des utilisateurs de test
    create_sample_users(conn)
    
    # 6. Afficher les statistiques
    display_stats(conn)
    
    # 7. Fermer la connexion
    conn.close()
    print("✅ Importation terminée avec succès !\n")

if __name__ == "__main__":
    main()
