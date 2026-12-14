import sqlite3

from gestor_notas.excepciones import AlumnoDuplicadoError, AlumnoNoEncontradoError

NOMBRE_BD = "notas_alumnos.db"


def conectar(ruta=NOMBRE_BD):
    return sqlite3.connect(ruta)


def crear_tabla(conexion):
    conexion.execute("""
        CREATE TABLE IF NOT EXISTS calificaciones (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            expediente TEXT NOT NULL UNIQUE,
            nombre TEXT NOT NULL,
            nota_media REAL
        )
    """)
    conexion.commit()


# CREATE
def insertar_alumno(conexion, alumno):
    datos = {
        "expediente": alumno.expediente,
        "nombre": alumno.nombre,
        "nota_media": alumno.media(),
    }
    try:
        with conexion:
            conexion.execute("""
                INSERT INTO calificaciones (expediente, nombre, nota_media)
                VALUES (:expediente, :nombre, :nota_media)
            """, datos)
    except sqlite3.IntegrityError as error:
        # El expediente es UNIQUE, por eso falla si ya existe
        raise AlumnoDuplicadoError(
            f"El expediente {alumno.expediente} ya está en la base de datos."
        ) from error


# READ
def obtener_calificaciones(conexion):
    cursor = conexion.cursor()
    cursor.execute("SELECT id, expediente, nombre, nota_media FROM calificaciones")
    return cursor.fetchall()


def buscar_por_expediente(conexion, expediente):
    cursor = conexion.cursor()
    cursor.execute(
        "SELECT id, expediente, nombre, nota_media FROM calificaciones WHERE expediente = ?",
        (expediente,)
    )
    return cursor.fetchone()


# UPDATE
def actualizar_media(conexion, expediente, nueva_media):
    with conexion:
        cursor = conexion.execute(
            "UPDATE calificaciones SET nota_media = ? WHERE expediente = ?",
            (nueva_media, expediente)
        )
    if cursor.rowcount == 0:
        raise AlumnoNoEncontradoError(f"No existe el expediente {expediente}.")


# DELETE
def eliminar_alumno(conexion, expediente):
    with conexion:
        cursor = conexion.execute(
            "DELETE FROM calificaciones WHERE expediente = ?",
            (expediente,)
        )
    if cursor.rowcount == 0:
        raise AlumnoNoEncontradoError(f"No existe el expediente {expediente}.")


# TRANSACCIÓN
def guardar_alumnos(conexion, alumnos):
    """Sustituye el contenido de la tabla por la lista de alumnos.

    O se guardan todos o no se guarda ninguno.
    """
    try:
        # with conexion hace commit si todo va bien y rollback si hay un error
        with conexion:
            conexion.execute("DELETE FROM calificaciones")
            for alumno in alumnos:
                conexion.execute(
                    "INSERT INTO calificaciones (expediente, nombre, nota_media) VALUES (?, ?, ?)",
                    (alumno.expediente, alumno.nombre, alumno.media())
                )
    except sqlite3.Error as error:
        print(f"Error en la transacción. Cambios revertidos: {error}")
        return False
    else:
        return True
