import psycopg2
import csv
import json
from config import *

def get_connection():
    return psycopg2.connect(host=host, database=database, user=user, password=password, port=port)

def export_to_json():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT p.username, p.email, p.birthday, g.name, ARRAY_AGG(ph.phone)
        FROM phonebook p
        LEFT JOIN groups g ON p.group_id = g.id
        LEFT JOIN phones ph ON p.id = ph.contact_id
        GROUP BY p.id, g.name
    """)
    rows = cur.fetchall()
    data = [{"name": r[0], "email": r[1], "birthday": str(r[2]), "group": r[3], "phones": r[4]} for r in rows]
    with open('contacts.json', 'w') as f:
        json.dump(data, f, indent=4)
    print("Exported to contacts.json")
    cur.close()
    conn.close()

def paginated_view():
    conn = get_connection()
    cur = conn.cursor()
    limit = 2
    offset = 0
    while True:
        cur.execute("SELECT username, email FROM phonebook LIMIT %s OFFSET %s", (limit, offset))
        rows = cur.fetchall()
        for r in rows: print(f"Name: {r[0]}, Email: {r[1]}")
        cmd = input("\n[n] Next, [p] Prev, [q] Quit: ").lower()
        if cmd == 'n': offset += limit
        elif cmd == 'p' and offset > 0: offset -= limit
        elif cmd == 'q': break
    cur.close()
    conn.close()

def main():
    while True:
        print("\n--- PHONEBOOK ULTIMATE (Practice 9) ---")
        print("1 - Search (Global)")
        print("2 - Add Phone to Contact")
        print("3 - View Paginated (N/P)")
        print("4 - Export to JSON")
        print("5 - Exit")
        
        choice = input("Option: ")
        
        if choice == "1":
            q = input("Query: ")
            conn = get_connection()
            cur = conn.cursor()
            cur.execute("SELECT * FROM search_contacts(%s)", (q,))
            for r in cur.fetchall(): print(r)
            cur.close()
            conn.close()
        elif choice == "2":
            name = input("Name: "); num = input("Phone: "); t = input("Type (work/home/mobile): ")
            conn = get_connection(); cur = conn.cursor()
            cur.execute("CALL add_phone(%s, %s, %s)", (name, num, t))
            conn.commit(); cur.close(); conn.close()
            print("Added!")
        elif choice == "3":
            paginated_view()
        elif choice == "4":
            export_to_json()
        elif choice == "5":
            break

if __name__ == "__main__":
    main()