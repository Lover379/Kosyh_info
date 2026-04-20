import sqlite3

with sqlite3.connect("agency.db") as db:
    cursor = db.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS positions (
            p_id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS staff (
            s_id INTEGER PRIMARY KEY AUTOINCREMENT,
            l_name TEXT NOT NULL,
            f_name TEXT NOT NULL,
            pos_id INTEGER NOT NULL,
            FOREIGN KEY (pos_id) REFERENCES positions (p_id)
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS partners (
            id_part INTEGER PRIMARY KEY AUTOINCREMENT,
            brand TEXT NOT NULL,
            contact_info TEXT
        )
    """)

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tasks (
            t_id INTEGER PRIMARY KEY AUTOINCREMENT,
            id_part INTEGER NOT NULL,
            id_staff INTEGER NOT NULL,
            cost REAL NOT NULL,
            deadline TEXT,
            status INTEGER NOT NULL,
            FOREIGN KEY (id_part) REFERENCES partners (id_part),
            FOREIGN KEY (id_staff) REFERENCES staff (s_id)
        )
    """)

    roles = [('Art Director',), ('Lead Designer',), ('Copywriter',), ('3D Artist',)]
    cursor.executemany("INSERT OR IGNORE INTO positions (title) VALUES (?)", roles)

    team = [
        ('Belov', 'Dmitry', 2),
        ('Sokolova', 'Anna', 1),
        ('Morozov', 'Ilya', 3),
        ('Volkova', 'Elena', 2),
        ('Chernov', 'Artem', 4)
    ]
    cursor.executemany("INSERT OR IGNORE INTO staff (l_name, f_name, pos_id) VALUES (?, ?, ?)", team)

    brands = [('Ozon', '777-11'), ('Sber', '777-22')]
    cursor.executemany("INSERT OR IGNORE INTO partners (brand, contact_info) VALUES (?, ?)", brands)

    projects = [
        (1, 1, 9500.0, '2026-05-10', 1),
        (1, 2, 15000.0, '2026-05-15', 1),
        (2, 4, 4200.0, '2026-06-01', 0)
    ]
    cursor.executemany("INSERT OR IGNORE INTO tasks (id_part, id_staff, cost, deadline, status) VALUES (?, ?, ?, ?, ?)", projects)

    db.commit()

    cursor.execute("SELECT COUNT(*) FROM tasks")
    print(f"Total: {cursor.fetchone()[0]}")

    cursor.execute("SELECT MAX(cost), MIN(cost), SUM(cost), AVG(cost) FROM tasks")
    res = cursor.fetchone()
    print(f"Max: {res[0]}, Min: {res[1]}, Sum: {res[2]}, Avg: {res[3]}")

    cursor.execute("SELECT pos_id, COUNT(*) FROM staff GROUP BY pos_id")
    print("Staffing:", cursor.fetchall())

    cursor.execute("SELECT id_part, SUM(cost) FROM tasks GROUP BY id_part")
    print("Revenue by partner:", cursor.fetchall())

    cursor.execute("""
        SELECT s.l_name, s.f_name 
        FROM staff s
        JOIN positions p ON s.pos_id = p.p_id
        WHERE p.title = 'Lead Designer'
    """)
    print("Designers list:", cursor.fetchall())

    cursor.execute("""
        SELECT p.brand, t.cost
        FROM tasks t
        INNER JOIN partners p ON t.id_part = p.id_part
        WHERE t.cost > 5000
    """)
    print("Major projects:", cursor.fetchall())

    cursor.execute("""
        SELECT DISTINCT s.l_name, t.cost
        FROM staff s
        JOIN tasks t ON s.s_id = t.id_staff
        WHERE t.status = 0
    """)
    print("Pending tasks:", cursor.fetchall())