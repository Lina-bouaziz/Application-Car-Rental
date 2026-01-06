#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application de Location de Voitures
Interface graphique avec PyQt6 et PostgreSQL
"""

import sys
import psycopg2
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QComboBox, QDateEdit, QTabWidget, QHeaderView,
    QDialog, QFormLayout, QTextEdit, QGroupBox
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont

# ============================================
# Configuration de la base de données
# ============================================
DB_CONFIG = {
    'host': 'postgres',
    'database': 'l3info_77',
    'user': 'l3info_77',
    'password': 'L3INFO_77'  # À MODIFIER
}

# ============================================
# Classe de connexion à la base de données
# ============================================
class Database:
    @staticmethod
    def get_connection():
        """Retourne une connexion à la base de données"""
        try:
            return psycopg2.connect(**DB_CONFIG)
        except Exception as e:
            QMessageBox.critical(None, "Erreur", f"Erreur de connexion à la base de données:\n{e}")
            return None

# ============================================
# Fenêtre de Login/Inscription
# ============================================
class LoginWindow(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Location de Voitures - Connexion")
        self.setGeometry(100, 100, 400, 300)
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Titre
        title = QLabel("🚗 Application de Location de Voitures")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # Formulaire
        form_layout = QFormLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Nom d'utilisateur")
        form_layout.addRow("Username:", self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Mot de passe")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form_layout.addRow("Password:", self.password_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email (pour inscription)")
        form_layout.addRow("Email:", self.email_input)
        
        layout.addLayout(form_layout)
        layout.addSpacing(20)
        
        # Boutons
        btn_layout = QHBoxLayout()
        
        login_btn = QPushButton("Se connecter")
        login_btn.clicked.connect(self.login)
        btn_layout.addWidget(login_btn)
        
        register_btn = QPushButton("S'inscrire")
        register_btn.clicked.connect(self.register)
        btn_layout.addWidget(register_btn)
        
        layout.addLayout(btn_layout)
        
        self.setLayout(layout)
    
    def login(self):
        """Connexion d'un utilisateur"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs")
            return
        
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, username FROM Users WHERE username = %s AND password = %s",
            (username, password)
        )
        result = cursor.fetchone()
        conn.close()
        
        if result:
            user_id, username = result
            QMessageBox.information(self, "Succès", f"Bienvenue {username} !")
            self.open_main_window(user_id, username)
        else:
            QMessageBox.warning(self, "Erreur", "Identifiants incorrects")
    
    def register(self):
        """Inscription d'un nouvel utilisateur"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        email = self.email_input.text().strip()
        
        if not username or not password or not email:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs")
            return
        
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        try:
            cursor.execute(
                "INSERT INTO Users (username, password, email) VALUES (%s, %s, %s)",
                (username, password, email)
            )
            conn.commit()
            QMessageBox.information(self, "Succès", "Compte créé avec succès !")
            self.username_input.clear()
            self.password_input.clear()
            self.email_input.clear()
        except Exception as e:
            QMessageBox.warning(self, "Erreur", f"Erreur lors de l'inscription:\n{e}")
        finally:
            conn.close()
    
    def open_main_window(self, user_id, username):
        """Ouvre la fenêtre principale"""
        self.main_window = MainWindow(user_id, username)
        self.main_window.show()
        self.close()

# ============================================
# Fenêtre Principale (après connexion)
# ============================================
class MainWindow(QMainWindow):
    def __init__(self, user_id, username):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.setWindowTitle(f"Location de Voitures - {username}")
        self.setGeometry(100, 100, 1000, 700)
        self.init_ui()
    
    def init_ui(self):
        # Widget central avec onglets
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout()
        
        # Titre
        title = QLabel(f"Bienvenue {self.username} ! 🚗")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Tabs
        tabs = QTabWidget()
        
        # Onglet 1: Recherche de voitures
        self.search_tab = SearchTab(self.user_id)
        tabs.addTab(self.search_tab, "🔍 Rechercher une voiture")
        
        # Onglet 2: Mes locations
        self.locations_tab = LocationsTab(self.user_id)
        tabs.addTab(self.locations_tab, "📋 Mes locations")
        
        # Onglet 3: Recherches fréquentes
        self.suggestions_tab = SuggestionsTab(self.user_id)
        tabs.addTab(self.suggestions_tab, "💡 Suggestions")
        
        layout.addWidget(tabs)
        
        # Bouton déconnexion
        logout_btn = QPushButton("Déconnexion")
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        central_widget.setLayout(layout)
    
    def logout(self):
        """Déconnexion"""
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()

# ============================================
# Onglet de Recherche de Voitures
# ============================================
class SearchTab(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Formulaire de recherche
        search_group = QGroupBox("Critères de recherche")
        search_layout = QFormLayout()
        
        # Marque
        self.make_combo = QComboBox()
        self.make_combo.addItem("Toutes")
        self.load_makes()
        search_layout.addRow("Marque:", self.make_combo)
        
        # Type de voiture
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Tous", "car", "suv", "truck", "van"])
        search_layout.addRow("Type:", self.type_combo)
        
        # Ville
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Ex: Seattle, Albuquerque...")
        search_layout.addRow("Ville:", self.city_input)
        
        # Prix maximum
        self.price_input = QLineEdit()
        self.price_input.setPlaceholderText("Ex: 100")
        search_layout.addRow("Prix max/jour ($):", self.price_input)
        
        # Dates
        self.date_debut = QDateEdit()
        self.date_debut.setDate(QDate.currentDate())
        self.date_debut.setCalendarPopup(True)
        search_layout.addRow("Date début:", self.date_debut)
        
        self.date_fin = QDateEdit()
        self.date_fin.setDate(QDate.currentDate().addDays(7))
        self.date_fin.setCalendarPopup(True)
        search_layout.addRow("Date fin:", self.date_fin)
        
        search_group.setLayout(search_layout)
        layout.addWidget(search_group)
        
        # Boutons
        btn_layout = QHBoxLayout()
        search_btn = QPushButton("🔍 Rechercher")
        search_btn.clicked.connect(self.search_cars)
        btn_layout.addWidget(search_btn)
        
        reset_btn = QPushButton("🔄 Réinitialiser")
        reset_btn.clicked.connect(self.reset_search)
        btn_layout.addWidget(reset_btn)
        
        layout.addLayout(btn_layout)
        
        # Tri
        sort_layout = QHBoxLayout()
        sort_layout.addWidget(QLabel("Trier par:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Prix croissant", "Prix décroissant", "Note", "Année"])
        self.sort_combo.currentIndexChanged.connect(self.sort_results)
        sort_layout.addWidget(self.sort_combo)
        sort_layout.addStretch()
        layout.addLayout(sort_layout)
        
        # Table des résultats
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(8)
        self.results_table.setHorizontalHeaderLabels([
            "ID", "Marque", "Modèle", "Type", "Année", "Prix/jour", "Ville", "Note"
        ])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        layout.addWidget(self.results_table)
        
        # Bouton réserver
        reserve_btn = QPushButton("📅 Réserver la voiture sélectionnée")
        reserve_btn.clicked.connect(self.reserve_car)
        layout.addWidget(reserve_btn)
        
        self.setLayout(layout)
        
        # Charger toutes les voitures au démarrage
        self.search_cars()
    
    def load_makes(self):
        """Charge toutes les marques disponibles"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        cursor.execute("SELECT DISTINCT make FROM Voitures ORDER BY make")
        makes = cursor.fetchall()
        conn.close()
        
        for make in makes:
            self.make_combo.addItem(make[0])
    
    def search_cars(self):
        """Recherche des voitures selon les critères"""
        # Construire la requête SQL
        query = "SELECT voiture_id, make, model, vehicle_type, year, daily_rate, city, rating FROM Voitures WHERE disponible = TRUE"
        params = []
        
        # Filtres
        if self.make_combo.currentText() != "Toutes":
            query += " AND make = %s"
            params.append(self.make_combo.currentText())
        
        if self.type_combo.currentText() != "Tous":
            query += " AND vehicle_type = %s"
            params.append(self.type_combo.currentText())
        
        if self.city_input.text().strip():
            query += " AND LOWER(city) LIKE LOWER(%s)"
            params.append(f"%{self.city_input.text().strip()}%")
        
        if self.price_input.text().strip():
            try:
                max_price = float(self.price_input.text().strip())
                query += " AND daily_rate <= %s"
                params.append(max_price)
            except:
                pass
        
        # Sauvegarder la recherche dans l'historique
        self.save_search_history()
        
        # Exécuter la recherche
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        cursor.execute(query, params)
        self.search_results = cursor.fetchall()
        conn.close()
        
        # Afficher les résultats
        self.display_results(self.search_results)
    
    def save_search_history(self):
        """Sauvegarde la recherche dans l'historique"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        make = None if self.make_combo.currentText() == "Toutes" else self.make_combo.currentText()
        vtype = None if self.type_combo.currentText() == "Tous" else self.type_combo.currentText()
        prix = None
        if self.price_input.text().strip():
            try:
                prix = float(self.price_input.text().strip())
            except:
                pass
        city = self.city_input.text().strip() or None
        
        cursor.execute(
            """INSERT INTO Historique_Recherches 
               (user_id, make_recherche, type_recherche, prix_max, city_recherche)
               VALUES (%s, %s, %s, %s, %s)""",
            (self.user_id, make, vtype, prix, city)
        )
        conn.commit()
        conn.close()
    
    def display_results(self, results):
        """Affiche les résultats dans la table"""
        self.results_table.setRowCount(len(results))
        
        for row_idx, row_data in enumerate(results):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value) if value is not None else "")
                self.results_table.setItem(row_idx, col_idx, item)
    
    def sort_results(self):
        """Trie les résultats"""
        if not hasattr(self, 'search_results') or not self.search_results:
            return
        
        sort_option = self.sort_combo.currentText()
        
        if sort_option == "Prix croissant":
            sorted_results = sorted(self.search_results, key=lambda x: x[5])
        elif sort_option == "Prix décroissant":
            sorted_results = sorted(self.search_results, key=lambda x: x[5], reverse=True)
        elif sort_option == "Note":
            sorted_results = sorted(self.search_results, key=lambda x: x[7] or 0, reverse=True)
        elif sort_option == "Année":
            sorted_results = sorted(self.search_results, key=lambda x: x[4], reverse=True)
        else:
            sorted_results = self.search_results
        
        self.display_results(sorted_results)
    
    def reset_search(self):
        """Réinitialise le formulaire de recherche"""
        self.make_combo.setCurrentIndex(0)
        self.type_combo.setCurrentIndex(0)
        self.city_input.clear()
        self.price_input.clear()
        self.date_debut.setDate(QDate.currentDate())
        self.date_fin.setDate(QDate.currentDate().addDays(7))
        self.search_cars()
    
    def reserve_car(self):
        """Réserve la voiture sélectionnée"""
        selected_rows = self.results_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "Erreur", "Veuillez sélectionner une voiture")
            return
        
        row = self.results_table.currentRow()
        voiture_id = int(self.results_table.item(row, 0).text())
        daily_rate = float(self.results_table.item(row, 5).text())
        
        # Calculer le prix total
        date_debut = self.date_debut.date().toPyDate()
        date_fin = self.date_fin.date().toPyDate()
        nb_jours = (date_fin - date_debut).days
        
        if nb_jours <= 0:
            QMessageBox.warning(self, "Erreur", "La date de fin doit être après la date de début")
            return
        
        prix_total = daily_rate * nb_jours
        
        # Confirmation
        reply = QMessageBox.question(
            self,
            "Confirmation",
            f"Réserver cette voiture pour {nb_jours} jours ?\nPrix total: ${prix_total:.2f}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            conn = Database.get_connection()
            if not conn:
                return
            
            cursor = conn.cursor()
            try:
                cursor.execute(
                    """INSERT INTO Locations 
                       (user_id, voiture_id, date_debut, date_fin, prix_total, statut)
                       VALUES (%s, %s, %s, %s, %s, 'en_cours')""",
                    (self.user_id, voiture_id, date_debut, date_fin, prix_total)
                )
                conn.commit()
                QMessageBox.information(self, "Succès", "Réservation effectuée avec succès !")
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur lors de la réservation:\n{e}")
            finally:
                conn.close()

# ============================================
# Onglet Mes Locations
# ============================================
class LocationsTab(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Titre
        title = QLabel("Historique de vos locations")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Table
        self.locations_table = QTableWidget()
        self.locations_table.setColumnCount(7)
        self.locations_table.setHorizontalHeaderLabels([
            "ID", "Voiture", "Date début", "Date fin", "Prix total", "Statut", "Date réservation"
        ])
        self.locations_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.locations_table)
        
        # Bouton rafraîchir
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self.load_locations)
        layout.addWidget(refresh_btn)
        
        self.setLayout(layout)
        
        # Charger les locations
        self.load_locations()
    
    def load_locations(self):
        """Charge l'historique des locations"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        cursor.execute(
            """SELECT l.location_id, 
                      CONCAT(v.make, ' ', v.model),
                      l.date_debut, l.date_fin, l.prix_total, l.statut, l.date_reservation
               FROM Locations l
               JOIN Voitures v ON l.voiture_id = v.voiture_id
               WHERE l.user_id = %s
               ORDER BY l.date_reservation DESC""",
            (self.user_id,)
        )
        locations = cursor.fetchall()
        conn.close()
        
        self.locations_table.setRowCount(len(locations))
        
        for row_idx, row_data in enumerate(locations):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                self.locations_table.setItem(row_idx, col_idx, item)

# ============================================
# Onglet Suggestions (Recherches fréquentes)
# ============================================
class SuggestionsTab(QWidget):
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()
    
    def init_ui(self):
        layout = QVBoxLayout()
        
        # Titre
        title = QLabel("Recherches les plus fréquentes (tous utilisateurs)")
        title.setFont(QFont("Arial", 12, QFont.Weight.Bold))
        layout.addWidget(title)
        
        # Table
        self.suggestions_table = QTableWidget()
        self.suggestions_table.setColumnCount(4)
        self.suggestions_table.setHorizontalHeaderLabels([
            "Marque", "Type", "Ville", "Fréquence"
        ])
        self.suggestions_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        layout.addWidget(self.suggestions_table)
        
        # Bouton rafraîchir
        refresh_btn = QPushButton("🔄 Rafraîchir")
        refresh_btn.clicked.connect(self.load_suggestions)
        layout.addWidget(refresh_btn)
        
        self.setLayout(layout)
        
        # Charger les suggestions
        self.load_suggestions()
    
    def load_suggestions(self):
        """Charge les recherches les plus fréquentes"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM recherches_frequentes")
        suggestions = cursor.fetchall()
        conn.close()
        
        self.suggestions_table.setRowCount(len(suggestions))
        
        for row_idx, row_data in enumerate(suggestions):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value) if value else "-")
                self.suggestions_table.setItem(row_idx, col_idx, item)

# ============================================
# Programme principal
# ============================================
def main():
    app = QApplication(sys.argv)
    
    # Fenêtre de login
    login_window = LoginWindow()
    login_window.show()
    
    sys.exit(app.exec())

if __name__ == "__main__":
    main()
