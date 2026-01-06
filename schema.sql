-- ============================================
-- Projet : Application de Location de Voitures
-- Base de données : PostgreSQL
-- Auteur : l3info_77
-- Date : Janvier 2026
-- ============================================

-- Suppression des tables si elles existent déjà
DROP TABLE IF EXISTS Historique_Recherches CASCADE;
DROP TABLE IF EXISTS Locations CASCADE;
DROP TABLE IF EXISTS Voitures CASCADE;
DROP TABLE IF EXISTS Users CASCADE;

-- ============================================
-- TABLE 1 : Users (Utilisateurs)
-- ============================================
CREATE TABLE Users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLE 2 : Voitures (Catalogue de voitures)
-- ============================================
CREATE TABLE Voitures (
    voiture_id SERIAL PRIMARY KEY,
    make VARCHAR(50) NOT NULL,
    model VARCHAR(50) NOT NULL,
    vehicle_type VARCHAR(30) NOT NULL,
    year INTEGER NOT NULL,
    fuel_type VARCHAR(20) NOT NULL,
    daily_rate DECIMAL(10,2) NOT NULL,
    city VARCHAR(100) NOT NULL,
    state VARCHAR(50) NOT NULL,
    rating DECIMAL(3,2),
    image_path VARCHAR(255),
    disponible BOOLEAN DEFAULT TRUE,
    
    CONSTRAINT check_daily_rate CHECK (daily_rate > 0),
    CONSTRAINT check_rating CHECK (rating >= 0 AND rating <= 5)
);

CREATE INDEX idx_voitures_city ON Voitures(city);
CREATE INDEX idx_voitures_type ON Voitures(vehicle_type);
CREATE INDEX idx_voitures_make ON Voitures(make);
CREATE INDEX idx_voitures_fuel ON Voitures(fuel_type);
CREATE INDEX idx_voitures_disponible ON Voitures(disponible);

-- ============================================
-- TABLE 3 : Locations (Réservations)
-- ============================================
CREATE TABLE Locations (
    location_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    voiture_id INTEGER NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    prix_total DECIMAL(10,2) NOT NULL,
    statut VARCHAR(20) DEFAULT 'en_cours',
    date_reservation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (voiture_id) REFERENCES Voitures(voiture_id) ON DELETE CASCADE,
    
    CONSTRAINT check_dates CHECK (date_fin > date_debut),
    CONSTRAINT check_prix_total CHECK (prix_total > 0),
    CONSTRAINT check_statut CHECK (statut IN ('en_cours', 'terminee', 'annulee'))
);

CREATE INDEX idx_locations_user ON Locations(user_id);
CREATE INDEX idx_locations_voiture ON Locations(voiture_id);

-- ============================================
-- TABLE 4 : Historique_Recherches
-- ============================================
CREATE TABLE Historique_Recherches (
    recherche_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    date_recherche TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    make_recherche VARCHAR(50),
    type_recherche VARCHAR(30),
    prix_max DECIMAL(10,2),
    city_recherche VARCHAR(100),
    
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

CREATE INDEX idx_historique_user ON Historique_Recherches(user_id);

-- ============================================
-- Vues
-- ============================================
CREATE VIEW voitures_disponibles AS
SELECT voiture_id, make, model, vehicle_type, year, 
       fuel_type, daily_rate, city, state, rating, image_path, disponible
FROM Voitures WHERE disponible = TRUE;

CREATE VIEW recherches_frequentes AS
SELECT make_recherche, type_recherche, city_recherche, COUNT(*) as frequence
FROM Historique_Recherches
WHERE make_recherche IS NOT NULL OR type_recherche IS NOT NULL
GROUP BY make_recherche, type_recherche, city_recherche
ORDER BY frequence DESC LIMIT 10;

\dt
