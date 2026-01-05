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
-- Description : Stocke les comptes utilisateurs de l'application
-- Clé primaire : user_id
-- BCNF : OUI - user_id détermine tous les autres attributs

CREATE TABLE Users (
    user_id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    password VARCHAR(255) NOT NULL,  -- En production, sera hashé
    email VARCHAR(100) UNIQUE NOT NULL,
    date_inscription TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- ============================================
-- TABLE 2 : Voitures (Catalogue de voitures)
-- ============================================
-- Description : Stocke toutes les voitures disponibles à la location
-- Clé primaire : voiture_id
-- BCNF : OUI - voiture_id détermine tous les autres attributs

CREATE TABLE Voitures (
    voiture_id SERIAL PRIMARY KEY,
    make VARCHAR(50) NOT NULL,           -- Marque (ex: Tesla, Toyota)
    model VARCHAR(50) NOT NULL,          -- Modèle (ex: Model X, Prius)
    vehicle_type VARCHAR(30) NOT NULL,   -- Type (ex: suv, car)
    year INTEGER NOT NULL,               -- Année
    fuel_type VARCHAR(20) NOT NULL,      -- Type carburant (ELECTRIC, HYBRID, GASOLINE)
    daily_rate DECIMAL(10,2) NOT NULL,   -- Prix par jour
    owner_id INTEGER NOT NULL,           -- ID du propriétaire (du dataset)
    city VARCHAR(100) NOT NULL,          -- Ville
    state VARCHAR(50) NOT NULL,          -- État
    country VARCHAR(50) NOT NULL,        -- Pays
    latitude DECIMAL(10,8),              -- Latitude
    longitude DECIMAL(11,8),             -- Longitude
    rating DECIMAL(3,2),                 -- Note moyenne
    review_count INTEGER DEFAULT 0,      -- Nombre d'avis
    disponible BOOLEAN DEFAULT TRUE,     -- Disponibilité
    
    -- Contraintes
    CONSTRAINT check_year CHECK (year >= 1990 AND year <= 2025),
    CONSTRAINT check_daily_rate CHECK (daily_rate > 0),
    CONSTRAINT check_rating CHECK (rating >= 0 AND rating <= 5)
);

-- Index pour accélérer les recherches fréquentes
CREATE INDEX idx_voitures_city ON Voitures(city);
CREATE INDEX idx_voitures_type ON Voitures(vehicle_type);
CREATE INDEX idx_voitures_make ON Voitures(make);
CREATE INDEX idx_voitures_disponible ON Voitures(disponible);

-- ============================================
-- TABLE 3 : Locations (Réservations)
-- ============================================
-- Description : Stocke toutes les réservations de voitures
-- Clé primaire : location_id
-- Clés étrangères : user_id, voiture_id
-- BCNF : OUI - location_id détermine tous les autres attributs

CREATE TABLE Locations (
    location_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    voiture_id INTEGER NOT NULL,
    date_debut DATE NOT NULL,
    date_fin DATE NOT NULL,
    prix_total DECIMAL(10,2) NOT NULL,
    statut VARCHAR(20) DEFAULT 'en_cours',  -- en_cours, terminee, annulee
    date_reservation TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    -- Clés étrangères
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE,
    FOREIGN KEY (voiture_id) REFERENCES Voitures(voiture_id) ON DELETE CASCADE,
    
    -- Contraintes
    CONSTRAINT check_dates CHECK (date_fin > date_debut),
    CONSTRAINT check_prix_total CHECK (prix_total > 0),
    CONSTRAINT check_statut CHECK (statut IN ('en_cours', 'terminee', 'annulee'))
);

-- Index pour recherches fréquentes
CREATE INDEX idx_locations_user ON Locations(user_id);
CREATE INDEX idx_locations_voiture ON Locations(voiture_id);
CREATE INDEX idx_locations_dates ON Locations(date_debut, date_fin);

-- ============================================
-- TABLE 4 : Historique_Recherches
-- ============================================
-- Description : Stocke l'historique des recherches pour suggestions futures
-- Clé primaire : recherche_id
-- Clé étrangère : user_id
-- BCNF : OUI - recherche_id détermine tous les autres attributs

CREATE TABLE Historique_Recherches (
    recherche_id SERIAL PRIMARY KEY,
    user_id INTEGER NOT NULL,
    date_recherche TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    make_recherche VARCHAR(50),          -- Marque recherchée
    type_recherche VARCHAR(30),          -- Type recherché
    prix_max DECIMAL(10,2),              -- Prix maximum
    city_recherche VARCHAR(100),         -- Ville recherchée
    
    -- Clé étrangère
    FOREIGN KEY (user_id) REFERENCES Users(user_id) ON DELETE CASCADE
);

-- Index pour analyser les recherches fréquentes
CREATE INDEX idx_historique_user ON Historique_Recherches(user_id);
CREATE INDEX idx_historique_date ON Historique_Recherches(date_recherche);

-- ============================================
-- Vues utiles pour l'application
-- ============================================

-- Vue : Voitures disponibles avec leurs informations complètes
CREATE VIEW voitures_disponibles AS
SELECT 
    voiture_id, make, model, vehicle_type, year, 
    fuel_type, daily_rate, city, state, rating, disponible
FROM Voitures
WHERE disponible = TRUE;

-- Vue : Statistiques des recherches les plus fréquentes (pour suggestions)
CREATE VIEW recherches_frequentes AS
SELECT 
    make_recherche,
    type_recherche,
    city_recherche,
    COUNT(*) as frequence
FROM Historique_Recherches
WHERE make_recherche IS NOT NULL 
   OR type_recherche IS NOT NULL
GROUP BY make_recherche, type_recherche, city_recherche
ORDER BY frequence DESC
LIMIT 10;

-- ============================================
-- Affichage des tables créées
-- ============================================
\dt
