import os
import unittest

from gestor_notas import (
    Alumno,
    AlumnoDuplicadoError,
    AlumnoNoEncontradoError,
    CalificacionInvalidaError,
    Grupo,
    conectar,
    crear_tabla,
    eliminar_alumno,
    exportar_csv,
    guardar_alumnos,
    insertar_alumno,
    leer_csv,
    obtener_aprobados,
    obtener_calificaciones,
    resumen_notas,
)


class TestNotas(unittest.TestCase):

    def setUp(self):
        # Se ejecuta antes de cada prueba
        self.alumno = Alumno("Ana López", "ana@correo.com", "EXP100")
        self.alumno.agregar_nota(6)
        self.alumno.agregar_nota(8)

    def test_media(self):
        self.assertEqual(self.alumno.media(), 7)

    def test_media_sin_notas(self):
        alumno = Alumno("Luis Gil", "luis@correo.com", "EXP101")
        self.assertEqual(alumno.media(), 0)

    def test_notas_limite(self):
        self.alumno.agregar_nota(0)
        self.alumno.agregar_nota(10)
        self.assertIn(0, self.alumno.notas)
        self.assertIn(10, self.alumno.notas)

    def test_nota_invalida(self):
        with self.assertRaises(CalificacionInvalidaError):
            self.alumno.agregar_nota(11)
        with self.assertRaises(CalificacionInvalidaError):
            self.alumno.agregar_nota(-1)
        with self.assertRaises(CalificacionInvalidaError):
            self.alumno.agregar_nota("siete")
        # Las notas no válidas no se han guardado
        self.assertEqual(self.alumno.notas, [6, 8])

    def test_alumnos_iguales(self):
        otro = Alumno("Otro nombre", "otro@correo.com", "EXP100")
        self.assertEqual(self.alumno, otro)

    def test_grupo(self):
        grupo = Grupo("2º DAW")
        grupo.agregar_alumno(self.alumno)
        self.assertEqual(len(grupo), 1)
        self.assertIn(self.alumno, grupo)
        with self.assertRaises(AlumnoDuplicadoError):
            grupo.agregar_alumno(self.alumno)

    def test_resumen_notas(self):
        resumen = resumen_notas(5, 7, 8, decimales=1, modulo="Python")
        self.assertEqual(resumen["media"], 6.7)
        self.assertEqual(resumen["maxima"], 8)
        self.assertEqual(resumen["minima"], 5)
        self.assertIn("modulo", resumen)

    def test_resumen_sin_notas(self):
        with self.assertRaises(ValueError):
            resumen_notas()

    def test_aprobados(self):
        suspenso = Alumno("Luis Gil", "luis@correo.com", "EXP101")
        suspenso.agregar_nota(4.9)
        justo = Alumno("Eva Sanz", "eva@correo.com", "EXP102")
        justo.agregar_nota(5)
        aprobados = obtener_aprobados([self.alumno, suspenso, justo])
        self.assertEqual(aprobados, [self.alumno, justo])

    def test_csv(self):
        exportar_csv([self.alumno], "prueba.csv")
        alumnos = leer_csv("prueba.csv")
        os.remove("prueba.csv")
        self.assertEqual(alumnos[0].nombre, "Ana López")
        self.assertEqual(alumnos[0].notas, [6, 8])


class TestBaseDatos(unittest.TestCase):

    def setUp(self):
        # Base de datos en memoria para no tocar notas_alumnos.db
        self.conexion = conectar(":memory:")
        crear_tabla(self.conexion)
        self.alumno = Alumno("Ana López", "ana@correo.com", "EXP100")
        insertar_alumno(self.conexion, self.alumno)

    def tearDown(self):
        self.conexion.close()

    def test_insertar_duplicado(self):
        with self.assertRaises(AlumnoDuplicadoError):
            insertar_alumno(self.conexion, self.alumno)

    def test_eliminar_no_existe(self):
        with self.assertRaises(AlumnoNoEncontradoError):
            eliminar_alumno(self.conexion, "EXP999")

    def test_rollback(self):
        nuevo = Alumno("Luis Gil", "luis@correo.com", "EXP101")
        antes = obtener_calificaciones(self.conexion)
        self.assertEqual(guardar_alumnos(self.conexion, [nuevo, nuevo]), False)
        self.assertEqual(obtener_calificaciones(self.conexion), antes)


if __name__ == "__main__":
    unittest.main()
