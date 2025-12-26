import psycopg2
import csv

# Connect to PostgreSQL database
conn = psycopg2.connect(
    dbname="projetdb",
    user="projet",
    password="aramis04052003",
    host="localhost",
    port="5432"
)
cur = conn.cursor()

# SQL query to insert data into utilisateurs table
query = """
INSERT INTO utilisateurs (
    id_utilisateur, prenom, nom, email, mot_de_passe, telephone, date_creation
)
VALUES (%s, %s, %s, %s, %s, %s, %s)
"""

# Open and read the CSV file
try:
    with open("utilisateurs.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        
        row_count = 0
        error_count = 0
        
        for row in reader:
            try:
                # Extract columns from CSV
                id_utilisateur = int(row['id_utilisateur'])
                prenom = row['prenom'].strip()
                nom = row['nom'].strip()
                email = row['email'].strip().lower()
                mot_de_passe = row['mot_de_passe'].strip()
                telephone = row['telephone'].strip() if row['telephone'] else None
                date_creation = row['date_creation'].strip() if row['date_creation'] else None
                
                # Validate required fields
                if not prenom or not nom or not email or not mot_de_passe:
                    print(f"❌ Skipping row {id_utilisateur}: Missing required fields")
                    error_count += 1
                    continue
                
                if row_count < 5:  # Show details for first 5 rows
                    print(f"✓ Inserting user {id_utilisateur}: {prenom} {nom} ({email})")
                
                cur.execute(query, [id_utilisateur, prenom, nom, email, mot_de_passe, telephone, date_creation])
                row_count += 1
                
                # Commit every 100 rows
                if row_count % 100 == 0:
                    conn.commit()
                    print(f"  ... {row_count} users inserted so far")
                
            except psycopg2.IntegrityError as e:
                conn.rollback()
                print(f"❌ Integrity error for user {row.get('id_utilisateur', 'unknown')}: {e}")
                error_count += 1
                continue
            except Exception as e:
                conn.rollback()
                print(f"❌ Error inserting row {row.get('id_utilisateur', 'unknown')}: {e}")
                print(f"   Row data: {row}")
                error_count += 1
                continue

    # Final commit
    conn.commit()

    print(f"\n{'='*50}")
    print(f"✓ Successfully inserted {row_count} users into the database!")
    if error_count > 0:
        print(f"❌ {error_count} rows failed due to errors")
    print(f"{'='*50}")

    # Verify the data
    cur.execute("SELECT COUNT(*) FROM utilisateurs")
    total = cur.fetchone()[0]
    print(f"\nTotal users in database: {total}")

    # Show sample data
    if total > 0:
        cur.execute("SELECT id_utilisateur, prenom, nom, email, telephone, date_creation FROM utilisateurs LIMIT 5")
        print("\nSample users:")
        for user in cur.fetchall():
            print(f"  ID {user[0]}: {user[1]} {user[2]} - {user[3]} - {user[4]} - Created: {user[5]}")
    else:
        print("\n⚠️  No users found in database!")

except FileNotFoundError:
    print("❌ Error: utilisateurs.csv file not found!")
except Exception as e:
    print(f"❌ Fatal error: {e}")
    conn.rollback()
finally:
    # Close the cursor and connection
    cur.close()
    conn.close()
