#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Application de Location de Voitures
Projet BD - L3 Informatique
Equipe: Salima, Lina, Aramis
"""

import sys
import os
import psycopg2
from datetime import datetime, timedelta
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QLabel, QLineEdit, QPushButton, QTableWidget, QTableWidgetItem,
    QMessageBox, QComboBox, QDateEdit, QTabWidget, QHeaderView,
    QGroupBox, QFormLayout
)
from PyQt6.QtCore import Qt, QDate
from PyQt6.QtGui import QFont, QPixmap

# Configuration de la connexion a la base de donnees
DB_CONFIG = {
    'host': 'postgres',
    'database': 'l3info_77',
    'user': 'l3info_77',
    'password': 'L3INFO_77'  #compte salima
}

class Database:
    """Classe pour gerer les connexions a la base de donnees"""
    
    @staticmethod
    def get_connection():
        """Je cree une connexion a PostgreSQL"""
        try:
            return psycopg2.connect(**DB_CONFIG)
        except Exception as e:
            QMessageBox.critical(None, "Erreur", f"Impossible de se connecter a la BD:\n{e}")
            return None


class LoginWindow(QWidget):
    """ connexion et inscription"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("MonAuto")
        self.setGeometry(100, 100, 450, 350)
        self.init_ui()
    
    def init_ui(self):
        """l'interface de connexion"""
        layout = QVBoxLayout()
        
        # gradient violet/bleu
        self.setStyleSheet("""
            QWidget {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1,
                    stop:0 #667eea, stop:1 #764ba2);
            }
            QLabel {
                color: white;
                font-weight: bold;
            }
            QLineEdit {
                padding: 12px;
                border: none;
                border-radius: 8px;
                background: white;
                font-size: 14px;
            }
        """)
        
        # Titre principal : ne pas oublier cest MonAuto
        title = QLabel("MonAuto")
        title.setFont(QFont("Arial", 22, QFont.Weight.Bold))
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("color: white; padding: 30px;")
        layout.addWidget(title)
        
        layout.addSpacing(20)
        
        # Formulaire de cnx
        form = QFormLayout()
        
        self.username_input = QLineEdit()
        self.username_input.setPlaceholderText("Votre nom d'utilisateur")
        form.addRow("Username:", self.username_input)
        
        self.password_input = QLineEdit()
        self.password_input.setPlaceholderText("Votre mot de passe")
        self.password_input.setEchoMode(QLineEdit.EchoMode.Password)
        form.addRow("Password:", self.password_input)
        
        self.email_input = QLineEdit()
        self.email_input.setPlaceholderText("Email pour inscription")
        form.addRow("Email:", self.email_input)
        
        layout.addLayout(form)
        layout.addSpacing(20)
        
        # Boutons colores
        btn_layout = QHBoxLayout()
        
        #  le vert pour le bouton cnx
        login_btn = QPushButton("Se connecter")
        login_btn.setStyleSheet("""
            QPushButton {
                background-color: #10B981;
                color: white;
                padding: 15px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        login_btn.clicked.connect(self.login)
        btn_layout.addWidget(login_btn)
        
        # inscription en orange
        register_btn = QPushButton("S'inscrire")
        register_btn.setStyleSheet("""
            QPushButton {
                background-color: #F59E0B;
                color: white;
                padding: 15px;
                border-radius: 8px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #D97706;
            }
        """)
        register_btn.clicked.connect(self.register)
        btn_layout.addWidget(register_btn)
        
        layout.addLayout(btn_layout)
        self.setLayout(layout)
    
    def login(self):
        """Je verifie les identifiants de l'utilisateur"""
        username = self.username_input.text().strip()
        password = self.password_input.text().strip()
        
        if not username or not password:
            QMessageBox.warning(self, "Erreur", "Veuillez remplir tous les champs")
            return
        
        conn = Database.get_connection()
        if not conn:
            return
        
        # Je cherche l'utilisateur dans la base
        cursor = conn.cursor()
        cursor.execute(
            "SELECT user_id, username FROM Users WHERE username = %s AND password = %s",
            (username, password)
        )
        result = cursor.fetchone()
        conn.close()
        
        if result:
            user_id, username = result
            # Connexion reussie... j'ouvre la fenetre principale...
            self.main_window = MainWindow(user_id, username)
            self.main_window.show()
            self.close()
        else:
            QMessageBox.warning(self, "Erreur", "Identifiants incorrects")
    
    def register(self):
        """Je cree un nouveau compte utilisateur"""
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
            # J'insere le nouvel utilisateur
            cursor.execute(
                "INSERT INTO Users (username, password, email) VALUES (%s, %s, %s)",
                (username, password, email)
            )
            conn.commit()
            QMessageBox.information(self, "Succes", "Compte cree avec succes !")
            
            # Je vide les champs
            self.username_input.clear()
            self.password_input.clear()
            self.email_input.clear()
        except Exception as e:
            # En cas d'erreur (username deja pris par exemple....)
            QMessageBox.warning(self, "Erreur", f"Impossible de creer le compte:\n{e}")
        finally:
            conn.close()


class MainWindow(QMainWindow):
    """Fenetre principale avec onglets"""
    
    def __init__(self, user_id, username):
        super().__init__()
        self.user_id = user_id
        self.username = username
        self.setWindowTitle(f"MonAuto - {username}")
        self.setGeometry(50, 50, 1200, 750)
        self.init_ui()
    
    def init_ui(self):
        """Je construis l'interface principale avec les onglets"""
        central = QWidget()
        self.setCentralWidget(central)
        
        # style  des onglets
        self.setStyleSheet("""
            QMainWindow {
                background-color: #f0f4f8;
            }
            QTabWidget::pane {
                border: 2px solid #e2e8f0;
                border-radius: 8px;
                background: white;
            }
            QTabBar::tab {
                background: #cbd5e0;
                padding: 12px 20px;
                margin: 2px;
                border-radius: 6px;
                font-weight: bold;
            }
            QTabBar::tab:selected {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:0,
                    stop:0 #667eea, stop:1 #764ba2);
                color: white;
            }
        """)
        
        layout = QVBoxLayout()
        
        # Message de bienvenue
        title = QLabel(f"Bienvenue {self.username} !")
        title.setFont(QFont("Arial", 16, QFont.Weight.Bold))
        title.setStyleSheet("color: #667eea; padding: 15px; background: white; border-radius: 8px;")
        layout.addWidget(title)
        
        # Je cree les 3 onglets de l'application
        tabs = QTabWidget()
        tabs.addTab(SearchTab(self.user_id), "Rechercher")
        tabs.addTab(LocationsTab(self.user_id), "Mes locations")
        tabs.addTab(SuggestionsTab(self.user_id), "Suggestions")
        layout.addWidget(tabs)
        
        # Bouton deconnexion en rouge
        logout_btn = QPushButton("Deconnexion")
        logout_btn.setStyleSheet("""
            QPushButton {
                background-color: #EF4444;
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #DC2626;
            }
        """)
        logout_btn.clicked.connect(self.logout)
        layout.addWidget(logout_btn)
        
        central.setLayout(layout)
    
    def logout(self):
        """Je retourne a la page de connexion"""
        self.login_window = LoginWindow()
        self.login_window.show()
        self.close()


class SearchTab(QWidget):
    """Onglet de recherche de voitures"""
    
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()
    
    def init_ui(self):
        """Je construis l'interface de recherche"""
        layout = QVBoxLayout()
        
        # Groupe de criteres de recherche
        search_group = QGroupBox("Criteres de recherche")
        search_group.setStyleSheet("""
            QGroupBox {
                font-weight: bold;
                border: 2px solid #667eea;
                border-radius: 8px;
                margin-top: 10px;
                padding: 15px;
            }
            QGroupBox::title {
                color: #667eea;
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px;
            }
        """)
        search_layout = QFormLayout()
        
        # Filtre par marque ...
        self.make_combo = QComboBox()
        self.make_combo.addItem("Toutes")
        self.load_makes()
        search_layout.addRow("Marque:", self.make_combo)
        
        # Filtre par type de vehicule..
        self.type_combo = QComboBox()
        self.type_combo.addItems(["Tous", "car", "suv", "truck", "van"])
        search_layout.addRow("Type:", self.type_combo)
        
        # Filtre par type de carburant...
        self.fuel_combo = QComboBox()
        self.fuel_combo.addItems(["Tous", "ELECTRIC", "GASOLINE", "HYBRID"])
        search_layout.addRow("Carburant:", self.fuel_combo)
        
        # Recherche par ville...(on a pas fais de country puisque c'est la meme US)
        self.city_input = QLineEdit()
        self.city_input.setPlaceholderText("Ex: Seattle, Portland...")
        search_layout.addRow("Ville:", self.city_input)
        
        # Prix maximum par jour
        self.price_input = QLineEdit()
        self.price_input.setPlaceholderText("Ex: 100")
        search_layout.addRow("Prix max/jour ($):", self.price_input)
        
        # Date de debut de location
        self.date_debut = QDateEdit()
        self.date_debut.setDate(QDate.currentDate())
        self.date_debut.setCalendarPopup(True)
        search_layout.addRow("Date debut:", self.date_debut)
        
        # Date de fin de location
        self.date_fin = QDateEdit()
        self.date_fin.setDate(QDate.currentDate().addDays(7))
        self.date_fin.setCalendarPopup(True)
        search_layout.addRow("Date fin:", self.date_fin)
        
        search_group.setLayout(search_layout)
        layout.addWidget(search_group)
        
        # Boutons de recherche et reinitialisation
        btn_layout = QHBoxLayout()
        
        search_btn = QPushButton("Rechercher")
        search_btn.setStyleSheet("""
            QPushButton {
                background-color: #3B82F6;
                color: white;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #2563EB;
            }
        """)
        search_btn.clicked.connect(self.search_cars)
        btn_layout.addWidget(search_btn)
        
        reset_btn = QPushButton("Reinitialiser")
        reset_btn.setStyleSheet("""
            QPushButton {
                background-color: #F59E0B;
                color: white;
                padding: 12px 24px;
                border-radius: 6px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #D97706;
            }
        """)
        reset_btn.clicked.connect(self.reset_search)
        btn_layout.addWidget(reset_btn)
        
        layout.addLayout(btn_layout)
        
        # Options de tri de result ...
        sort_layout = QHBoxLayout()
        sort_layout.addWidget(QLabel("Trier par:"))
        self.sort_combo = QComboBox()
        self.sort_combo.addItems(["Prix croissant", "Prix decroissant", "Note", "Annee"])
        self.sort_combo.currentIndexChanged.connect(self.sort_results)
        sort_layout.addWidget(self.sort_combo)
        sort_layout.addStretch()
        layout.addLayout(sort_layout)
        
        # Table des resultats...
        self.results_table = QTableWidget()
        self.results_table.setColumnCount(9)
        self.results_table.setHorizontalHeaderLabels([
            "ID", "Marque", "Modele", "Type", "Annee", "Prix/jour", "Ville", "Note", "Image"
        ])
        self.results_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.results_table.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.results_table.verticalHeader().setVisible(False)  # Cache les numeros de lignes
        layout.addWidget(self.results_table)
        
        # Bouton de reservation pour effectuer une reservation ...
        reserve_btn = QPushButton("Reserver la voiture selectionnee")
        reserve_btn.setStyleSheet("""
            QPushButton {
                background-color: #10B981;
                color: white;
                padding: 15px;
                border-radius: 6px;
                font-weight: bold;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #059669;
            }
        """)
        reserve_btn.clicked.connect(self.reserve_car)
        layout.addWidget(reserve_btn)
        
        self.setLayout(layout)
        
        # Je lance une recherche initiale pour afficher toutes les voitures
        self.search_cars()
    
    def load_makes(self):
        """Je charge toutes les marques disponibles depuis la Base de donnees"""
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
        """Je recherche les voitures selon les criteres"""
        # Je commence par construire ma requete SQL
        query = "SELECT voiture_id, make, model, vehicle_type, year, daily_rate, city, rating, image_path FROM Voitures WHERE disponible = TRUE"
        params = []
        
        # J'ajoute les filtres si ils sont definis
        if self.make_combo.currentText() != "Toutes":
            query += " AND make = %s"
            params.append(self.make_combo.currentText())
        
        if self.type_combo.currentText() != "Tous":
            query += " AND vehicle_type = %s"
            params.append(self.type_combo.currentText())
        
        if self.fuel_combo.currentText() != "Tous":
            query += " AND fuel_type = %s"
            params.append(self.fuel_combo.currentText())
        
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
        
        # Je sauvegarde cette recherche dans l'historique
        self.save_search_history()
        
        # J'execute la requete
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        cursor.execute(query, params)
        self.search_results = cursor.fetchall()
        conn.close()
        
        # J'affiche les resultats
        self.display_results(self.search_results)
    
    def save_search_history(self):
        """Je sauvegarde la recherche dans l'historique pour les suggestions"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        
        # Je prepare les valeurs (None si pas de filtre)
        make = None if self.make_combo.currentText() == "Toutes" else self.make_combo.currentText()
        vtype = None if self.type_combo.currentText() == "Tous" else self.type_combo.currentText()
        prix = None
        if self.price_input.text().strip():
            try:
                prix = float(self.price_input.text().strip())
            except:
                pass
        city = self.city_input.text().strip() or None
        
        # J'insere dans l'historique
        cursor.execute(
            """INSERT INTO Historique_Recherches 
               (user_id, make_recherche, type_recherche, prix_max, city_recherche)
               VALUES (%s, %s, %s, %s, %s)""",
            (self.user_id, make, vtype, prix, city)
        )
        conn.commit()
        conn.close()
    
    def display_results(self, results):
        """J'affiche les resultats dans la table"""
        self.results_table.setRowCount(len(results))
        
        for row_idx, row_data in enumerate(results):
            # Je definis la hauteur de ligne pour les images
            self.results_table.setRowHeight(row_idx, 90)
            
            # J'affiche toutes les colonnes sauf image_path
            for col_idx in range(len(row_data) - 1):
                value = row_data[col_idx]
                item = QTableWidgetItem(str(value) if value is not None else "")
                item.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
                self.results_table.setItem(row_idx, col_idx, item)
            
            # Pour la colonne Image, j'affiche le logo PNG de la marque
            image_path = row_data[-1]  # Dernier element = image_path depuis BD
            vehicle_type = str(row_data[3]).lower() if row_data[3] else 'car'
            
            # Si le chemin d'image existe dans la BD et le fichier existe
            if image_path and os.path.exists(image_path):
                pixmap = QPixmap(image_path)
                if not pixmap.isNull():
                    scaled_pixmap = pixmap.scaled(70, 70, Qt.AspectRatioMode.KeepAspectRatio, 
                                                   Qt.TransformationMode.SmoothTransformation)
                    img_label = QLabel()
                    img_label.setPixmap(scaled_pixmap)
                    img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.results_table.setCellWidget(row_idx, 8, img_label)
                else:
                    # Fallback emoji
                    emoji_map = {'car': '🚗', 'suv': '🚙', 'truck': '🚚', 'van': '🚐'}
                    emoji = emoji_map.get(vehicle_type, '🚗')
                    img_label = QLabel(emoji)
                    img_label.setFont(QFont("Arial", 32))
                    img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                    self.results_table.setCellWidget(row_idx, 8, img_label)
            else:
                # Fallback emoji
                emoji_map = {'car': '🚗', 'suv': '🚙', 'truck': '🚚', 'van': '🚐'}
                emoji = emoji_map.get(vehicle_type, '🚗')
                img_label = QLabel(emoji)
                img_label.setFont(QFont("Arial", 32))
                img_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                self.results_table.setCellWidget(row_idx, 8, img_label)

    
    def sort_results(self):
        """Je trie les resultats selon l'option choisie"""
        if not hasattr(self, 'search_results') or not self.search_results:
            return
        
        option = self.sort_combo.currentText()
        
        # Je trie selon l'option
        if option == "Prix croissant":
            sorted_res = sorted(self.search_results, key=lambda x: float(x[5]) if x[5] else 0)
        elif option == "Prix decroissant":
            sorted_res = sorted(self.search_results, key=lambda x: float(x[5]) if x[5] else 0, reverse=True)
        elif option == "Note":
            sorted_res = sorted(self.search_results, key=lambda x: float(x[7]) if x[7] else 0, reverse=True)
        elif option == "Annee":
            sorted_res = sorted(self.search_results, key=lambda x: int(x[4]) if x[4] else 0, reverse=True)
        else:
            sorted_res = self.search_results
        
        # Je reaffiche avec le nouveau tri
        self.display_results(sorted_res)
    
    def reset_search(self):
        """Je reinitialise tous les filtres"""
        self.make_combo.setCurrentIndex(0)
        self.type_combo.setCurrentIndex(0)
        self.fuel_combo.setCurrentIndex(0)
        self.city_input.clear()
        self.price_input.clear()
        self.date_debut.setDate(QDate.currentDate())
        self.date_fin.setDate(QDate.currentDate().addDays(7))
        self.search_cars()
    
    def reserve_car(self):
        """Je cree une reservation pour la voiture selectionnee"""
        selected_rows = self.results_table.selectedItems()
        if not selected_rows:
            QMessageBox.warning(self, "Erreur", "Veuillez selectionner une voiture")
            return
        
        # Je recupere les infos de la voiture selectionnee
        row = self.results_table.currentRow()
        voiture_id = int(self.results_table.item(row, 0).text())
        daily_rate = float(self.results_table.item(row, 5).text())
        
        # Je calcule le prix total de la reservation ...
        date_debut = self.date_debut.date().toPyDate()
        date_fin = self.date_fin.date().toPyDate()
        nb_jours = (date_fin - date_debut).days
        
        if nb_jours <= 0:
            QMessageBox.warning(self, "Erreur", "La date de fin doit etre apres la date de debut")
            return
        
        # Je verifie si la voiture est deja reservee pour ces dates
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        
        # Je cherche s'il y a un chevauchement de dates pour cette voiture
        cursor.execute(
            """SELECT COUNT(*) FROM Locations 
               WHERE voiture_id = %s 
               AND statut = 'en_cours'
               AND NOT (date_fin <= %s OR date_debut >= %s)""",
            (voiture_id, date_debut, date_fin)
        )
        
        nb_conflits = cursor.fetchone()[0]
        
        if nb_conflits > 0:
            conn.close()
            QMessageBox.warning(
                self, 
                "Voiture deja reservee", 
                "Cette voiture est deja reservee pour ces dates.\nVeuillez choisir d'autres dates ou une autre voiture."
            )
            return
        
        prix_total = daily_rate * nb_jours
        
        # Je demande confirmation
        reply = QMessageBox.question(
            self, "Confirmation",
            f"Reserver cette voiture pour {nb_jours} jours ?\nPrix total: ${prix_total:.2f}",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            try:
                # J'insere la reservation dans la BD ...(on modifie ca aramis)
                cursor.execute(
                    """INSERT INTO Locations 
                       (user_id, voiture_id, date_debut, date_fin, prix_total, statut)
                       VALUES (%s, %s, %s, %s, %s, 'en_cours')""",
                    (self.user_id, voiture_id, date_debut, date_fin, prix_total)
                )
                
                conn.commit()
                QMessageBox.information(self, "Succes", "Reservation effectuee avec succes !")
                
            except Exception as e:
                QMessageBox.warning(self, "Erreur", f"Erreur lors de la reservation:\n{e}")
            finally:
                conn.close()


class LocationsTab(QWidget):
    """Onglet pour voir mes locations"""
    
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()
    
    def init_ui(self):
        """Je construis l'interface de l'historique"""
        layout = QVBoxLayout()
        
        title = QLabel("Historique de vos locations")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #667eea; padding: 10px;")
        layout.addWidget(title)
        
        # Table des locations
        self.locations_table = QTableWidget()
        self.locations_table.setColumnCount(7)
        self.locations_table.setHorizontalHeaderLabels([
            "ID", "Voiture", "Date debut", "Date fin", "Prix", "Statut", "Reserve le"
        ])
        self.locations_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.locations_table.verticalHeader().setVisible(False)  # Cache les numeros de lignes
        layout.addWidget(self.locations_table)
        
        # Bouton rafraichir
        refresh_btn = QPushButton("Rafraichir")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B5CF6;
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }
        """)
        refresh_btn.clicked.connect(self.load_locations)
        layout.addWidget(refresh_btn)
        
        self.setLayout(layout)
        
        # Je charge les locations au demarrage
        self.load_locations()
    
    def load_locations(self):
        """Je charge toutes mes locations depuis la BD"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        # Je fais une jointure pour avoir le nom de la voiture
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
        
        # J'affiche dans la table
        self.locations_table.setRowCount(len(locations))
        
        for row_idx, row_data in enumerate(locations):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value))
                self.locations_table.setItem(row_idx, col_idx, item)


class SuggestionsTab(QWidget):
    """Onglet pour voir les suggestions basees sur les recherches frequentes"""
    
    def __init__(self, user_id):
        super().__init__()
        self.user_id = user_id
        self.init_ui()
    
    def init_ui(self):
        """Je construis l'interface des suggestions"""
        layout = QVBoxLayout()
        
        title = QLabel("Recherches les plus frequentes")
        title.setFont(QFont("Arial", 14, QFont.Weight.Bold))
        title.setStyleSheet("color: #667eea; padding: 10px;")
        layout.addWidget(title)
        
        # Table des suggestions
        self.suggestions_table = QTableWidget()
        self.suggestions_table.setColumnCount(4)
        self.suggestions_table.setHorizontalHeaderLabels([
            "Marque", "Type", "Ville", "Frequence"
        ])
        self.suggestions_table.horizontalHeader().setSectionResizeMode(QHeaderView.ResizeMode.Stretch)
        self.suggestions_table.verticalHeader().setVisible(False)  # Cache les numeros de lignes
        layout.addWidget(self.suggestions_table)
        
        # Bouton rafraichir
        refresh_btn = QPushButton("Rafraichir")
        refresh_btn.setStyleSheet("""
            QPushButton {
                background-color: #EC4899;
                color: white;
                padding: 10px;
                border-radius: 6px;
                font-weight: bold;
            }
        """)
        refresh_btn.clicked.connect(self.load_suggestions)
        layout.addWidget(refresh_btn)
        
        self.setLayout(layout)
        
        # Je charge les suggestions au demarrage
        self.load_suggestions()
    
    def load_suggestions(self):
        """Je charge les recherches les plus frequentes depuis la vue SQL"""
        conn = Database.get_connection()
        if not conn:
            return
        
        cursor = conn.cursor()
        # J'utilise la vue qu'on a cree dans le schema
        cursor.execute("SELECT * FROM recherches_frequentes")
        suggestions = cursor.fetchall()
        conn.close()
        
        # J'affiche dans la table
        self.suggestions_table.setRowCount(len(suggestions))
        
        for row_idx, row_data in enumerate(suggestions):
            for col_idx, value in enumerate(row_data):
                item = QTableWidgetItem(str(value) if value else "-")
                self.suggestions_table.setItem(row_idx, col_idx, item)


def main():
    """Point d'entree de l'application"""
    app = QApplication(sys.argv)
    login_window = LoginWindow()
    login_window.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()
