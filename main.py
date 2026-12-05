import sqlite3
import logging
from fastapi import FastAPI, Depends, HTTPException, Header
from pydantic import BaseModel
from database import crear_tabla

app = FastAPI()
crear_tabla()

logging.basicConfig(
    filename = "logs.txt",
    level = logging.INFO,
    format = "%(asctime)s - %(levelname)s - %(message)s"
)

secret_token = "my_secret_token"

def verificar_token(token: str = Header(None)):
    if token != secret_token:
        logging.warning(f"Intento de acceso con token erróneo")
        raise HTTPException(status_code = 401, detail = "Token no válido")
    
    return token


class Tarea(BaseModel):
    titulo: str
    completada: bool = False



@app.get("/")
def inicio():
    return {"mensaje": "¡Bienvenido a la lista de tareas!"}



@app.get("/tareas/")
def obtener_tareas():
    conexion = sqlite3.connect("tareas.db")
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM tareas")
    tareas = cursor.fetchall()

    conexion.close()

    return tareas



@app.post("/tareas/")
def crear_tarea(tarea: Tarea):
    conexion = sqlite3.connect("tareas.db")
    cursor = conexion.cursor()

    cursor.execute(
        "INSERT INTO tareas (titulo, completada) VALUES (?, ?)",
        (tarea.titulo, tarea.completada)
    )

    conexion.commit()

    id_tarea = cursor.lastrowid

    conexion.close()

    logging.info(f"Tarea creada: {tarea.titulo}")

    return {
        "id": id_tarea,
        "titulo": tarea.titulo,
        "completada": tarea.completada
    }

    

@app.delete("/tareas/{tarea_id}")
def eliminar_tarea(tarea_id: int, token: str = Depends(verificar_token)):
    conexion = sqlite3.connect("tareas.db")
    cursor = conexion.cursor()

    cursor.execute("SELECT * FROM tareas WHERE id = ?", (tarea_id,))
    tarea = cursor.fetchone()

    if tarea is None:
        conexion.close()
        return {"mensaje": "Tarea no encontrada"}
    
    cursor.execute("DELETE FROM tareas WHERE id = ?", (tarea_id,))
    
    conexion.commit()
    conexion.close()

    logging.info(f"Tarea eliminada: {tarea_id}")

    return {"mensaje": "La tarea ha sido eliminada correctamente"}