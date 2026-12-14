import sqlite3

import gestor_notas.base_datos as bd
import gestor_notas.utilidades as ut
from gestor_notas import Alumno, ErrorNotas, Grupo


def crear_grupo():
    """Crea el grupo con los alumnos y sus notas."""
    grupo = Grupo("2º DAW")

    datos = [
        ("Lucía Martín", "lucia@correo.com", "EXP001", [8.5, 9, 7.5]),
        ("Marcos Peña", "marcos@correo.com", "EXP002", [4, 3.5, 5]),
        ("Sofía Núñez", "sofia@correo.com", "EXP003", [6, 5.5, 7]),
        ("Javier Gómez", "javier@correo.com", "EXP004", [2.5, 6, 4]),
    ]

    for nombre, email, expediente, notas in datos:
        alumno = Alumno(nombre, email, expediente)
        for nota in notas:
            alumno.agregar_nota(nota)
        grupo.agregar_alumno(alumno)

    return grupo


def probar_excepciones(grupo):
    print("\n--- EXCEPCIONES ---")
    try:
        grupo.alumnos[0].agregar_nota(15)
    except ErrorNotas as error:
        print(f"Nota no añadida: {error}")

    try:
        grupo.agregar_alumno(Alumno("Pedro Ruiz", "pedro@correo.com", "EXP001"))
    except ErrorNotas as error:
        print(f"Alumno no añadido: {error}")


def probar_funciones(grupo):
    print("\n--- LISTADO DE ALUMNOS ---")
    ut.mostrar_listado(grupo.alumnos)

    print("\n--- DICCIONARIO DE CALIFICACIONES ---")
    print(ut.crear_diccionario_notas(grupo.alumnos))

    print("\n--- APROBADOS ---")
    for alumno in ut.obtener_aprobados(grupo.alumnos):
        print(alumno)

    print("\n--- RESUMEN DE NOTAS ---")
    alumno = grupo.alumnos[0]
    print(ut.resumen_notas(*alumno.notas, decimales=1, alumno=alumno.nombre, modulo="Python"))


def probar_ficheros(grupo):
    print("\n--- FICHEROS ---")
    try:
        ut.exportar_informe_txt(grupo, "informe.txt")
        ut.exportar_csv(grupo.alumnos, "alumnos.csv")
        boletin = {
            "grupo": grupo.nombre_grupo,
            "nota_minima": 5,
            "calificaciones": ut.crear_diccionario_notas(grupo.alumnos),
        }
        ut.guardar_json(boletin, "boletin.json")

        alumnos_csv = ut.leer_csv("alumnos.csv")
        boletin_json = ut.cargar_json("boletin.json")
    except OSError as error:
        print(f"Error con los ficheros: {error}")
    else:
        print("Ficheros informe.txt, alumnos.csv y boletin.json creados.")
        print("Alumnos leídos del CSV:")
        for alumno in alumnos_csv:
            print(alumno)
        print(f"Boletín leído del JSON: {boletin_json}")


def mostrar_tabla(conexion):
    for fila in bd.obtener_calificaciones(conexion):
        print(fila)


def probar_base_datos(grupo):
    print("\n--- BASE DE DATOS ---")
    conexion = None
    try:
        conexion = bd.conectar()
        bd.crear_tabla(conexion)

        if bd.guardar_alumnos(conexion, grupo.alumnos):
            print("Alumnos guardados:")
            mostrar_tabla(conexion)

        # Insertar
        nuevo = Alumno("Elena O'Connor", "elena@correo.com", "EXP005")
        nuevo.agregar_nota(7)
        bd.insertar_alumno(conexion, nuevo)
        print(f"Insertado: {bd.buscar_por_expediente(conexion, 'EXP005')}")

        # Actualizar
        nuevo.agregar_nota(10)
        bd.actualizar_media(conexion, nuevo.expediente, nuevo.media())
        print(f"Actualizado: {bd.buscar_por_expediente(conexion, 'EXP005')}")

        # Eliminar
        bd.eliminar_alumno(conexion, "EXP005")
        print(f"Después de eliminar: {bd.buscar_por_expediente(conexion, 'EXP005')}")

        # Se repite un alumno para que falle la transacción y se haga rollback
        print("Transacción con un expediente repetido:")
        bd.guardar_alumnos(conexion, [nuevo, nuevo])
        print("La tabla sigue igual que antes:")
        mostrar_tabla(conexion)
    except ErrorNotas as error:
        print(f"Error de la aplicación: {error}")
    except sqlite3.Error as error:
        print(f"Error de la base de datos: {error}")
    finally:
        if conexion:
            conexion.close()
            print("Conexión cerrada.")


if __name__ == "__main__":
    grupo = crear_grupo()
    print(grupo)
    print(f"¿Está Lucía en el grupo? {grupo.alumnos[0] in grupo}")

    probar_excepciones(grupo)
    probar_funciones(grupo)
    probar_ficheros(grupo)
    probar_base_datos(grupo)
