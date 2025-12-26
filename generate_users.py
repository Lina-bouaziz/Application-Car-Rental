import csv
import random
import hashlib
from datetime import datetime, timedelta

# French first names
prenoms = [
    "Jean", "Marie", "Pierre", "Sophie", "Luc", "Emma", "Antoine", "Camille",
    "Nicolas", "Julie", "Thomas", "Laura", "Alexandre", "Manon", "Julien",
    "Sarah", "Maxime", "Léa", "Mathieu", "Chloé", "David", "Clara", "Lucas",
    "Anaïs", "Paul", "Marine", "Louis", "Elisa", "Hugo", "Alice", "Arthur",
    "Lucie", "Nathan", "Charlotte", "Gabriel", "Margaux", "Raphaël", "Pauline",
    "Olivier", "Océane", "Simon", "Valentine", "Benjamin", "Lisa", "Victor",
    "Mathilde", "François", "Justine", "Clément", "Inès"
]

# French last names
noms = [
    "Martin", "Bernard", "Dubois", "Thomas", "Robert", "Richard", "Petit",
    "Durand", "Leroy", "Moreau", "Simon", "Laurent", "Lefebvre", "Michel",
    "Garcia", "David", "Bertrand", "Roux", "Vincent", "Fournier", "Morel",
    "Girard", "André", "Lefèvre", "Mercier", "Dupont", "Lambert", "Bonnet",
    "François", "Martinez", "Legrand", "Garnier", "Faure", "Rousseau", "Blanc",
    "Guerin", "Muller", "Henry", "Roussel", "Nicolas", "Perrin", "Morin",
    "Mathieu", "Clement", "Gauthier", "Dumont", "Lopez", "Fontaine", "Chevalier",
    "Robin"
]

# Email domains
domains = ["gmail.com", "yahoo.fr", "outlook.fr", "hotmail.fr", "orange.fr", "free.fr"]

def generate_random_date():
    """Generate a random date within the last 3 years"""
    end_date = datetime.now()
    start_date = end_date - timedelta(days=365*3)  # 3 years ago
    
    time_between = end_date - start_date
    random_days = random.randint(0, time_between.days)
    random_seconds = random.randint(0, 86400)  # Random time of day
    
    random_date = start_date + timedelta(days=random_days, seconds=random_seconds)
    return random_date.strftime('%Y-%m-%d %H:%M:%S')

# Generate users
users = []
used_emails = set()
used_ids = set()

# Generate 1000 unique IDs starting from a random base (not 1)
base_id = random.randint(10000, 50000)

for i in range(1000):  # Generate 1000 users
    # Generate unique ID (non-sequential)
    id_utilisateur = base_id + random.randint(0, 5000)
    while id_utilisateur in used_ids:
        id_utilisateur = base_id + random.randint(0, 5000)
    used_ids.add(id_utilisateur)
    
    prenom = random.choice(prenoms)
    nom = random.choice(noms)
    
    # Generate unique email
    email_base = f"{prenom.lower()}.{nom.lower()}{random.randint(1, 999)}"
    email = f"{email_base}@{random.choice(domains)}"
    
    # Ensure email is unique
    counter = 1
    while email in used_emails:
        email = f"{email_base}{counter}@{random.choice(domains)}"
        counter += 1
    used_emails.add(email)
    
    # Generate hashed password (default password: "password123")
    password = f"password{random.randint(100, 999)}"
    hashed_password = hashlib.sha256(password.encode()).hexdigest()
    
    # Generate French phone number (format: 0XXXXXXXXX - 10 digits, no spaces)
    telephone = f"0{random.randint(1, 9)}{random.randint(10000000, 99999999)}"
    
    # Generate random creation date
    date_creation = generate_random_date()
    
    users.append({
        'id_utilisateur': id_utilisateur,
        'prenom': prenom,
        'nom': nom,
        'email': email,
        'mot_de_passe': hashed_password,
        'telephone': telephone,
        'date_creation': date_creation
    })

# Sort by creation date to make it more realistic
users.sort(key=lambda x: x['date_creation'])

# Write to CSV
with open('utilisateurs.csv', 'w', newline='', encoding='utf-8') as csvfile:
    fieldnames = ['id_utilisateur', 'prenom', 'nom', 'email', 'mot_de_passe', 'telephone', 'date_creation']
    writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
    
    writer.writeheader()
    for user in users:
        writer.writerow(user)

print(f"✓ Successfully generated {len(users)} users!")
print(f"✓ File saved as: utilisateurs.csv")
print(f"✓ ID range: {min(used_ids)} - {max(used_ids)}")
print(f"✓ Date range: {users[0]['date_creation']} to {users[-1]['date_creation']}")
print(f"\nSample users:")
for user in users[:5]:
    print(f"  ID {user['id_utilisateur']}: {user['prenom']} {user['nom']} - {user['email']} - {user['telephone']} - Created: {user['date_creation']}")
