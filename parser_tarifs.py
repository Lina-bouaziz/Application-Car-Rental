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

# SQL query to insert data into tarifs table
query = """
INSERT INTO tarifs (
    id_tarif, id_voiture, prix_jour
)
VALUES (%s, %s, %s)
"""

# Open and read the CSV file
try:
    with open("tarifs.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        
        row_count = 0
        error_count = 0
        
        for row in reader:
            try:
                # Extract columns from CSV
                id_tarif = int(row['id_tarif'])
                id_voiture = int(row['id_voiture'])
                prix_jour = float(row['prix_jour'])
                
                # Validate required fields
                if prix_jour <= 0:
                    print(f"❌ Skipping row {id_tarif}: Invalid price")
                    error_count += 1
                    continue
                
                if row_count < 10:  # Show details for first 10 rows
                    print(f"✓ Inserting tarif {id_tarif}: Car {id_voiture} - €{prix_jour}/day")
                
                cur.execute(query, [id_tarif, id_voiture, prix_jour])
                row_count += 1
                
                # Commit every 1000 rows
                if row_count % 1000 == 0:
                    conn.commit()
                    print(f"  ... {row_count} tarifs inserted so far")
                
            except psycopg2.IntegrityError as e:
                conn.rollback()
                error_detail = str(e).split('\n')[0]  # Get first line of error
                if row_count < 5:  # Show first few errors in detail
                    print(f"❌ Integrity error for tarif {row.get('id_tarif', 'unknown')}: {error_detail}")
                error_count += 1
                continue
            except Exception as e:
                conn.rollback()
                if row_count < 5:  # Show first few errors in detail
                    print(f"❌ Error inserting row {row.get('id_tarif', 'unknown')}: {e}")
                    print(f"   Data: id_voiture={id_voiture}, prix_jour={prix_jour}")
                error_count += 1
                continue

    # Final commit
    conn.commit()

    print(f"\n{'='*50}")
    print(f"✓ Successfully inserted {row_count} tarifs into the database!")
    if error_count > 0:
        print(f"❌ {error_count} rows failed due to errors")
    print(f"{'='*50}")

    # Verify the data
    cur.execute("SELECT COUNT(*) FROM tarifs")
    total = cur.fetchone()[0]
    print(f"\nTotal tarifs in database: {total}")
    
    if total > 0:
        cur.execute("SELECT MIN(prix_jour), MAX(prix_jour), AVG(prix_jour) FROM tarifs")
        min_p, max_p, avg_p = cur.fetchone()
        print(f"Price range: €{min_p:.2f} - €{max_p:.2f} (avg: €{avg_p:.2f})")
    else:
        print("\n⚠️ No tarifs were inserted! Check the errors above.")
        print("\nDebugging info:")
        cur.execute("SELECT column_name FROM information_schema.columns WHERE table_name = 'cars' AND column_name LIKE '%id%'")
        print(f"ID columns in cars table: {[row[0] for row in cur.fetchall()]}")
        cur.execute("SELECT COUNT(*) FROM cars")
        print(f"Total cars in database: {cur.fetchone()[0]}")

    # Show sample data
    if total > 0:
        cur.execute("""
            SELECT t.id_tarif, t.id_voiture, c.make, c.model, c.type, t.prix_jour
            FROM tarifs t
            JOIN cars c ON t.id_voiture = c.id
            LIMIT 10
        """)
        print("\nSample tarifs:")
        for tarif in cur.fetchall():
            print(f"  Tarif {tarif[0]}: {tarif[2]} {tarif[3]} ({tarif[4]}) - €{tarif[5]}/day")

except FileNotFoundError:
    print("❌ Error: tarifs.csv file not found!")
    print("   Run generate_tarifs.py first to create the CSV file.")
except Exception as e:
    print(f"❌ Fatal error: {e}")
    import traceback
    traceback.print_exc()
    conn.rollback()
finally:
    # Close the cursor and connection
    cur.close()
    conn.close()
