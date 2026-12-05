import sqlite3

def crear_tabla():
    conexion = sqlite3.connect("tareas.db")
    cursor = conexion.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS tareas(
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            completada BOOLEAN NOT NULL
        )
    """)

    conexion.commit()
    conexion.close()