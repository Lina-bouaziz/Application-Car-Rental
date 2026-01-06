# MonAuto - Système de Location de Voitures

**Projet de Base de Données - L3 Informatique**  
Université Sorbonne Paris Nord - Année 2025/2026

---

## Équipe de développement

| Nom | Numéro étudiant | Email |
|-----|-----------------|-------|
| Salima Lounnas | 12312873 | salima.lounnas@edu.univ-paris13.fr |
| Lina Bouaziz | 12309752 | lina.bouaziz@edu.univ-paris13.fr |
| Aramis Khireche | 12308491 | aramis.khireche@edu.univ-paris13.fr |

**Compte PostgreSQL :** `l3info_77`

---

## Table des matières

1. [Présentation du projet](#présentation-du-projet)
2. [Architecture de la base de données](#architecture-de-la-base-de-données)
3. [Fonctionnalités](#fonctionnalités)
4. [Technologies utilisées](#technologies-utilisées)
5. [Installation](#installation)
6. [Structure du projet](#structure-du-projet)
7. [Utilisation](#utilisation)
8. [Requêtes SQL](#requêtes-sql)
9. [Interface utilisateur](#interface-utilisateur)
10. [Tests](#tests)
11. [Limitations et améliorations](#limitations-et-améliorations)

---

## Présentation du projet

MonAuto est une application de gestion de location de voitures développée dans le cadre du projet de base de données de L3 Informatique. Le système permet aux utilisateurs de rechercher et réserver des véhicules selon différents critères.

### Objectifs du projet

- Concevoir et implémenter une base de données relationnelle normalisée
- Développer une interface graphique fonctionnelle avec PyQt6
- Gérer les interactions complexes entre les tables (réservations, historique, suggestions)
- Assurer l'intégrité des données et éviter les conflits de réservation

### Contexte

Le dataset utilisé contient 5851 véhicules provenant de différentes agences de location aux États-Unis. Nous avons sélectionné 200 voitures représentant 10 marques principales pour assurer un équilibre dans les données.

---

## Architecture de la base de données

### Modèle conceptuel

Notre base de données suit les principes de normalisation et respecte la Forme Normale de Boyce-Codd (BCNF). Le schéma comprend quatre tables principales reliées par des clés étrangères.

### Schéma relationnel

#### Table Users

Stocke les informations des utilisateurs du système.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| user_id | SERIAL | PRIMARY KEY | Identifiant unique |
| username | VARCHAR(50) | UNIQUE, NOT NULL | Nom d'utilisateur |
| password | VARCHAR(255) | NOT NULL | Mot de passe |
| email | VARCHAR(100) | UNIQUE, NOT NULL | Adresse email |
| date_inscription | TIMESTAMP | DEFAULT NOW() | Date de création du compte |

#### Table Voitures

Contient l'inventaire des véhicules disponibles à la location.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| voiture_id | SERIAL | PRIMARY KEY | Identifiant unique |
| make | VARCHAR(50) | NOT NULL | Marque du véhicule |
| model | VARCHAR(50) | NOT NULL | Modèle du véhicule |
| vehicle_type | VARCHAR(20) | NOT NULL | Type (car, suv, truck, van) |
| year | INTEGER | NOT NULL | Année de fabrication |
| fuel_type | VARCHAR(20) | | Type de carburant |
| daily_rate | DECIMAL(10,2) | NOT NULL | Prix journalier |
| city | VARCHAR(50) | | Ville de disponibilité |
| state | VARCHAR(50) | | État de disponibilité |
| rating | DECIMAL(3,2) | | Note moyenne |
| disponible | BOOLEAN | DEFAULT TRUE | Disponibilité actuelle |
| image_path | VARCHAR(255) | | Chemin vers le logo de la marque |

#### Table Locations

Enregistre toutes les réservations effectuées par les utilisateurs.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| location_id | SERIAL | PRIMARY KEY | Identifiant unique |
| user_id | INTEGER | FOREIGN KEY | Référence vers Users |
| voiture_id | INTEGER | FOREIGN KEY | Référence vers Voitures |
| date_debut | DATE | NOT NULL | Date de début de location |
| date_fin | DATE | NOT NULL | Date de fin de location |
| prix_total | DECIMAL(10,2) | NOT NULL | Prix total calculé |
| statut | VARCHAR(20) | DEFAULT 'en_cours' | Statut de la réservation |
| date_reservation | TIMESTAMP | DEFAULT NOW() | Date de la réservation |

#### Table Historique_Recherches

Mémorise les critères de recherche des utilisateurs pour générer des suggestions.

| Colonne | Type | Contraintes | Description |
|---------|------|-------------|-------------|
| recherche_id | SERIAL | PRIMARY KEY | Identifiant unique |
| user_id | INTEGER | FOREIGN KEY | Référence vers Users |
| make_recherche | VARCHAR(50) | | Marque recherchée |
| type_recherche | VARCHAR(20) | | Type recherché |
| prix_max | DECIMAL(10,2) | | Prix maximum |
| city_recherche | VARCHAR(50) | | Ville recherchée |
| date_recherche | TIMESTAMP | DEFAULT NOW() | Date de la recherche |

### Vue SQL : recherches_frequentes

Cette vue agrège les recherches pour identifier les tendances et générer des suggestions personnalisées.

```sql
CREATE VIEW recherches_frequentes AS
SELECT 
    make_recherche, 
    type_recherche, 
    city_recherche, 
    COUNT(*) AS frequence
FROM Historique_Recherches
WHERE make_recherche IS NOT NULL 
   OR type_recherche IS NOT NULL 
   OR city_recherche IS NOT NULL
GROUP BY make_recherche, type_recherche, city_recherche
HAVING COUNT(*) > 1
ORDER BY frequence DESC
LIMIT 10;
```

### Diagramme de dépendances

```
Users (1) ----< (N) Locations (N) >---- (1) Voitures
   |
   |
   v
Historique_Recherches (N)
```

---

## Fonctionnalités

### Module d'authentification

- Création de compte utilisateur avec validation des champs
- Connexion sécurisée avec vérification username/password
- Gestion des erreurs (utilisateur déjà existant, identifiants incorrects)

### Module de recherche

Le système offre plusieurs critères de filtrage combinables :

| Critère | Type | Description |
|---------|------|-------------|
| Marque | Liste déroulante | Filtrage par constructeur automobile |
| Type de véhicule | Liste déroulante | car, suv, truck, van |
| Carburant | Liste déroulante | ELECTRIC, GASOLINE, HYBRID |
| Ville | Champ texte | Recherche partielle sur la ville |
| Prix maximum | Numérique | Limite supérieure du prix journalier |
| Date début | Calendrier | Date de prise en charge |
| Date fin | Calendrier | Date de restitution |

### Options de tri

Les résultats peuvent être triés selon quatre critères :

1. Prix croissant
2. Prix décroissant
3. Note (meilleure note en premier)
4. Année (plus récente en premier)

### Système de réservation intelligent

Le système implémente une vérification avancée des conflits de dates pour éviter la double réservation :

- Réservation englobant complètement la période demandée
- Chevauchement partiel au début ou à la fin
- Période demandée englobant une réservation existante

### Historique et suggestions

- Affichage complet de toutes les réservations de l'utilisateur
- Analyse des tendances de recherche
- Suggestions basées sur les recherches fréquentes de tous les utilisateurs

---

## Technologies utilisées

### Backend

| Technologie | Version | Usage |
|-------------|---------|-------|
| Python | 3.11.2 | Langage principal |
| PostgreSQL | 15.4 | Système de gestion de base de données |
| psycopg2 | 2.9.10 | Connecteur Python-PostgreSQL |
| pandas | 1.5.3 | Manipulation et import des données CSV |

### Frontend

| Technologie | Version | Usage |
|-------------|---------|-------|
| PyQt6 | 6.4.2 | Framework d'interface graphique |
| QtWidgets | 6.4.2 | Composants d'interface (tables, formulaires) |
| QtCore | 6.4.2 | Fonctionnalités de base (dates, signaux) |
| QtGui | 6.4.2 | Gestion des images et polices |

### Outils de développement

- Git pour le versionnement
- GitLab pour l'hébergement du code 

---

## Installation

### Prérequis système

Assurez-vous que les logiciels suivants sont installés sur votre machine :

```bash
python3 --version  # Doit afficher 3.11 ou supérieur
psql --version     # Doit afficher PostgreSQL 15 ou supérieur
```

### Étape 1 : Récupération du projet

```bash
git clone https://gitlab.sorbonne-paris-nord.fr/groupe-bdd/projet-bdd
cd projet-bdd
```

### Étape 2 : Configuration de la base de données

Connectez-vous à PostgreSQL et créez le schéma : (Salle TP)

```bash
psql -h postgres -U l3info_77
```

Puis dans le terminal psql :

```sql
\i schema.sql
\q
```

### Étape 3 : Import des données

Le script d'import sélectionne automatiquement 200 voitures parmi les 5851 disponibles dans le CSV, en équilibrant les marques représentées.

```bash
python3 import_data.py
```

Le script crée également trois utilisateurs de test :

| Username | Password | Email |
|----------|----------|-------|
| admin | admin123 | admin@location.com |
| alice | alice123 | alice@example.com |
| bob | bob123 | bob@example.com |

### Étape 4 : Configuration des images

Les logos des marques automobiles doivent être placés dans le dossier `images/` :

```bash
# Exécuter le script de configuration
chmod +x setup_logos.sh
./setup_logos.sh
```

Ce script effectue automatiquement :

- La mise à jour des chemins dans la base de données
- La vérification de la cohérence

### Étape 5 : Lancement de l'application

```bash
python3 app_location.py
```

L'interface de connexion devrait s'afficher. Vous pouvez utiliser l'un des comptes de test ou créer un nouveau compte.

---

## Structure du projet

```
projet-bdd/
│
├── schema.sql                  # Définition complète du schéma de la BD
├── import_data.py              # Script d'importation du dataset
├── app_location.py             # Application principale (PyQt6)
├── setup_logos.sh              # Configuration automatique des logos
│
├── images/                     # Logos des marques automobiles (PNG)
│   ├── BMW.png
│   ├── Tesla.png
│   ├── Ford.png
│   ├── Toyota.png
│   ├── Mercedes-Benz.png
│   ├── Chevrolet.png
│   ├── Honda.png
│   ├── Nissan.png
│   ├── Porsche.png
│   └── Jeep.png
│
├── CarRentalData.csv           # Dataset source (5851 entrées)
├── rapport.pdf                 # Documentation du projet
└── README.md                   # Documentation technique (ce fichier)
```

---

## Utilisation

### Connexion

Au lancement de l'application, vous arrivez sur l'écran de connexion. Deux options sont disponibles :

1. **Se connecter** : Si vous avez déjà un compte
2. **S'inscrire** : Pour créer un nouveau compte

### Interface principale

Après connexion, l'interface s'organise en trois onglets :

#### 1. Onglet "Rechercher"

Cet onglet permet de rechercher et réserver des véhicules.

**Workflow de recherche :**

1. Définir les critères de recherche (optionnels, tous les champs sont combinables)
2. Sélectionner les dates de location
3. Cliquer sur "Rechercher"
4. Examiner les résultats affichés dans le tableau
5. Trier les résultats selon vos préférences
6. Sélectionner une voiture en cliquant sur la ligne
7. Cliquer sur "Réserver la voiture sélectionnée"
8. Confirmer la réservation

**Note importante :** Le système vérifie automatiquement les conflits de dates. Si la voiture est déjà réservée pour la période choisie, un message d'erreur s'affichera.

#### 2. Onglet "Mes locations"

Affiche l'historique complet de vos réservations avec les informations suivantes :

- ID de la location
- Véhicule (marque et modèle)
- Date de début et de fin
- Prix total
- Statut de la réservation
- Date à laquelle la réservation a été effectuée

#### 3. Onglet "Suggestions"

Présente les tendances de recherche basées sur l'analyse de l'historique de tous les utilisateurs. Cela peut vous donner des idées pour votre prochaine location.

---

## Requêtes SQL

### Exemples de requêtes utilisées dans l'application

#### Recherche avec filtres multiples

Cette requête est construite dynamiquement selon les critères sélectionnés par l'utilisateur :

```sql
SELECT voiture_id, make, model, vehicle_type, year, 
       daily_rate, city, rating, image_path 
FROM Voitures 
WHERE disponible = TRUE
  AND make = 'Tesla'
  AND vehicle_type = 'car'
  AND fuel_type = 'ELECTRIC'
  AND LOWER(city) LIKE LOWER('%seattle%')
  AND daily_rate <= 100;
```

#### Vérification des conflits de réservation

Cette requête utilise la logique inverse pour détecter les chevauchements :

```sql
SELECT COUNT(*) 
FROM Locations 
WHERE voiture_id = 42 
  AND statut = 'en_cours'
  AND NOT (date_fin <= '2026-01-10' OR date_debut >= '2026-01-15');
```

**Explication :** Deux périodes ne se chevauchent PAS si l'une se termine avant le début de l'autre OU l'une commence après la fin de l'autre. En inversant cette logique avec NOT, on détecte tous les chevauchements.

#### Insertion d'une réservation

```sql
INSERT INTO Locations 
  (user_id, voiture_id, date_debut, date_fin, prix_total, statut)
VALUES 
  (1, 42, '2026-01-10', '2026-01-15', 250.00, 'en_cours');
```

#### Récupération de l'historique utilisateur

```sql
SELECT l.location_id, 
       CONCAT(v.make, ' ', v.model) AS voiture,
       l.date_debut, 
       l.date_fin, 
       l.prix_total, 
       l.statut, 
       l.date_reservation
FROM Locations l
JOIN Voitures v ON l.voiture_id = v.voiture_id
WHERE l.user_id = 1
ORDER BY l.date_reservation DESC;
```

#### Vue des suggestions

```sql
SELECT * FROM recherches_frequentes;
```

Cette vue est définie comme suit :

```sql
SELECT 
    make_recherche, 
    type_recherche, 
    city_recherche, 
    COUNT(*) AS frequence
FROM Historique_Recherches
WHERE make_recherche IS NOT NULL 
   OR type_recherche IS NOT NULL 
   OR city_recherche IS NOT NULL
GROUP BY make_recherche, type_recherche, city_recherche
HAVING COUNT(*) > 1
ORDER BY frequence DESC
LIMIT 10;
```

---

## Interface utilisateur

### Design et ergonomie

L'interface a été conçue avec une attention particulière portée à l'expérience utilisateur et à l'esthétique moderne.

#### Écran de connexion

- Dégradé de couleurs moderne (violet vers bleu)
- Formulaire centré avec trois champs : username, password, email
- Deux boutons d'action clairement différenciés par la couleur

#### Fenêtre principale

Organisation en onglets pour une navigation claire et intuitive. Chaque onglet a une couleur distinctive lorsqu'il est actif.

#### Palette de couleurs

La palette a été choisie pour être à la fois moderne et professionnelle :

| Élément | Couleur (Hex) | Usage |
|---------|---------------|-------|
| Bouton Connexion | #10B981 (Vert) | Action positive principale |
| Bouton Inscription | #F59E0B (Orange) | Action secondaire |
| Bouton Rechercher | #3B82F6 (Bleu) | Action de recherche |
| Bouton Réinitialiser | #F59E0B (Orange) | Action de réinitialisation |
| Bouton Réserver | #10B981 (Vert) | Action de confirmation |
| Bouton Déconnexion | #EF4444 (Rouge) | Action destructive |
| Onglet actif | #667eea → #764ba2 (Gradient) | État actif |
| Onglet inactif | #cbd5e0 (Gris clair) | État inactif |

#### Affichage des véhicules

Le tableau de résultats présente les informations essentielles :

| Colonne | Contenu | Largeur |
|---------|---------|---------|
| ID | Identifiant unique | Auto |
| Marque | Constructeur | Auto |
| Modèle | Nom du modèle | Auto |
| Type | car/suv/truck/van | Auto |
| Année | Année de fabrication | Auto |
| Prix/jour | Tarif journalier | Auto |
| Ville | Localisation | Auto |
| Note | Évaluation | Auto |
| Image | Logo de la marque | 70x70 px |

Les logos des marques sont affichés sous forme d'images PNG redimensionnées automatiquement. En cas d'absence d'image, un emoji représentant le type de véhicule s'affiche en fallback.

---

## Tests

### Méthodologie de test

Nous avons adopté une approche de tests manuels systématiques couvrant tous les cas d'usage.

### Cas de test - Authentification

| Test | Entrée | Résultat attendu | Statut |
|------|--------|------------------|--------|
| Connexion valide | admin / admin123 | Accès à l'interface principale | ✓ Validé |
| Connexion invalide | admin / wrongpass | Message d'erreur | ✓ Validé |
| Inscription nouveau compte | newuser / pass / email | Compte créé avec succès | ✓ Validé |
| Inscription username existant | admin / pass / email2 | Erreur username déjà pris | ✓ Validé |
| Champs vides | "" / "" / "" | Message d'erreur | ✓ Validé |

### Cas de test - Recherche

| Test | Critères | Résultat attendu | Statut |
|------|----------|------------------|--------|
| Sans filtres | Aucun | Affichage de toutes les voitures | ✓ Validé |
| Par marque | Tesla | Seulement les Tesla | ✓ Validé |
| Par type | SUV | Seulement les SUV | ✓ Validé |
| Par prix | Max 50$ | Voitures ≤ 50$/jour | ✓ Validé |
| Combinaison | Tesla + ELECTRIC | Tesla électriques uniquement | ✓ Validé |
| Ville partielle | "sea" | Villes contenant "sea" (Seattle) | ✓ Validé |

### Cas de test - Réservation

| Test | Scénario | Résultat attendu | Statut |
|------|----------|------------------|--------|
| Réservation simple | Voiture libre, dates valides | Réservation créée | ✓ Validé |
| Dates invalides | Date fin avant date début | Message d'erreur | ✓ Validé |
| Conflit de dates | Voiture déjà réservée | Message d'erreur explicite | ✓ Validé |
| Calcul prix | 5 jours à 50$/jour | Prix total = 250$ | ✓ Validé |
| Même voiture, dates différentes | Après fin 1ère réservation | Réservation acceptée | ✓ Validé |

### Cas de test - Intégrité des données

| Test | Action | Résultat attendu | Statut |
|------|--------|------------------|--------|
| Clé étrangère user_id | Suppression utilisateur avec locations | Erreur d'intégrité | ✓ Validé |
| Clé étrangère voiture_id | Suppression voiture réservée | Erreur d'intégrité | ✓ Validé |
| Contrainte UNIQUE username | Insertion doublon | Erreur | ✓ Validé |
| Contrainte NOT NULL | Insertion sans champ requis | Erreur | ✓ Validé |

---

## Limitations

### Limitations actuelles

#### Sécurité

- **Mots de passe en clair** : Les mots de passe sont actuellement stockés sans hashage dans la base de données. Cela représente un risque de sécurité majeur en production.
  
- **Pas d'authentification à deux facteurs** : Le système ne propose pas de couche de sécurité supplémentaire.

#### Gestion des réservations

- **Pas de système de retour** : Une fois une voiture réservée, il n'existe pas de mécanisme pour marquer le retour du véhicule et le rendre à nouveau disponible.

- **Pas de gestion des dates passées** : Le système n'empêche pas la sélection de dates dans le passé.

- **Statut unique** : Toutes les réservations ont le statut "en_cours", sans distinction entre réservation future, en cours, ou terminée.

#### Interface


- **Pas de responsive design** : L'interface est conçue pour une taille d'écran fixe.

- **Pagination absente** : Tous les résultats sont chargés en une fois, ce qui pourrait poser problème avec un grand volume de données.



## Statistiques du dataset

### Répartition des données

| Métrique | Valeur |
|----------|--------|
| Voitures dans le CSV original | 5 851 |
| Voitures importées | 200 |
| Marques différentes | 10 |
| Types de véhicules | 4 |
| Types de carburant | 3 |
| Utilisateurs de test créés | 3 |

### Distribution par marque (sur les 200 voitures)

| Marque | Nombre de véhicules | Pourcentage |
|--------|---------------------|-------------|
| Tesla | 25 | 12.5% |
| BMW | 25 | 12.5% |
| Ford | 25 | 12.5% |
| Toyota | 25 | 12.5% |
| Mercedes-Benz | 20 | 10% |
| Chevrolet | 20 | 10% |
| Honda | 20 | 10% |
| Nissan | 20 | 10% |
| Porsche | 10 | 5% |
| Jeep | 10 | 5% |

### Distribution par type de véhicule

| Type | Nombre | Pourcentage |
|------|--------|-------------|
| car | 80 | 40% |
| suv | 70 | 35% |
| truck | 30 | 15% |
| van | 20 | 10% |

### Distribution par type de carburant

| Carburant | Nombre | Pourcentage |
|-----------|--------|-------------|
| GASOLINE | 110 | 55% |
| ELECTRIC | 60 | 30% |
| HYBRID | 30 | 15% |

---



## Ressources et références

### Documentation technique

- [PostgreSQL 15 Documentation](https://www.postgresql.org/docs/15/)
- [PyQt6 Documentation](https://www.riverbankcomputing.com/static/Docs/PyQt6/)
- [psycopg2 Documentation](https://www.psycopg.org/docs/)

### Sources des données

- Dataset : CarRentalData.csv (https://gitlab.sorbonne-paris-nord.fr/groupe-bdd/projet-bdd)
- Logos automobiles : SVGRepo.com (https://gitlab.sorbonne-paris-nord.fr/groupe-bdd/projet-bdd)


---

*Dernière mise à jour : Janvier 2026*

