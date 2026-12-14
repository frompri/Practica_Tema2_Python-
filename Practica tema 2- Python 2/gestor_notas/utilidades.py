import csv
import json

from gestor_notas.modelos import Alumno


# --- Funciones flexibles e iteración funcional ---

def resumen_notas(*notas, decimales=2, **etiquetas):
    """Devuelve un diccionario con la media, la máxima, la mínima y las etiquetas."""
    if len(notas) == 0:
        raise ValueError("Hace falta al menos una nota para hacer el resumen.")

    resumen = {
        "media": round(sum(notas) / len(notas), decimales),
        "maxima": max(notas),
        "minima": min(notas),
    }
    resumen.update(etiquetas)
    return resumen


def mostrar_listado(alumnos):
    """Muestra los alumnos numerados con su nota media."""
    nombres = [alumno.nombre for alumno in alumnos]
    medias = [alumno.media() for alumno in alumnos]

    for posicion, (nombre, media) in enumerate(zip(nombres, medias), start=1):
        print(f"{posicion}. {nombre} - Media: {media}")


def crear_diccionario_notas(alumnos):
    """Crea un diccionario con el expediente como clave y la media como valor."""
    expedientes = [alumno.expediente for alumno in alumnos]
    medias = [alumno.media() for alumno in alumnos]
    return dict(zip(expedientes, medias))


def esta_aprobado(alumno):
    return alumno.media() >= 5


def obtener_aprobados(alumnos):
    """Devuelve la lista de alumnos con media mayor o igual que 5."""
    return list(filter(esta_aprobado, alumnos))


# --- Fichero de texto ---

def exportar_informe_txt(grupo, ruta):
    lineas = [f"{alumno}\n" for alumno in grupo.alumnos]

    with open(ruta, mode="w", encoding="utf-8") as fichero:
        fichero.write(f"INFORME DEL GRUPO {grupo.nombre_grupo}\n")
        fichero.write(f"Número de alumnos: {len(grupo)}\n")
        fichero.writelines(lineas)
        fichero.write(f"Aprobados: {len(obtener_aprobados(grupo.alumnos))}\n")


# --- Fichero CSV ---

def exportar_csv(alumnos, ruta):
    columnas = ["expediente", "nombre", "email", "notas"]
    # Las notas se guardan en una sola columna separadas por guiones: 7.5-8-6
    filas = [
        {
            "expediente": alumno.expediente,
            "nombre": alumno.nombre,
            "email": alumno.email,
            "notas": "-".join(map(str, alumno.notas)),
        }
        for alumno in alumnos
    ]

    with open(ruta, mode="w", newline="", encoding="utf-8") as fichero:
        escritor = csv.DictWriter(fichero, fieldnames=columnas, delimiter=";")
        escritor.writeheader()
        escritor.writerows(filas)


def leer_csv(ruta):
    """Lee el CSV y devuelve una lista de objetos Alumno."""
    alumnos = []

    with open(ruta, mode="r", newline="", encoding="utf-8") as fichero:
        lector = csv.DictReader(fichero, delimiter=";")
        for fila in lector:
            alumno = Alumno(fila["nombre"], fila["email"], fila["expediente"])
            # Del CSV todo llega como texto, hay que pasar las notas a float
            if fila["notas"] != "":
                for nota in map(float, fila["notas"].split("-")):
                    alumno.agregar_nota(nota)
            alumnos.append(alumno)

    return alumnos


# --- Fichero JSON ---

def guardar_json(datos, ruta):
    with open(ruta, mode="w", encoding="utf-8") as fichero:
        json.dump(datos, fichero, indent=4, ensure_ascii=False)


def cargar_json(ruta):
    with open(ruta, mode="r", encoding="utf-8") as fichero:
        return json.load(fichero)
