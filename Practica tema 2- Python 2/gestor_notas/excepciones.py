class ErrorNotas(Exception):
    """Excepción base para los errores de la aplicación."""
    pass


class CalificacionInvalidaError(ErrorNotas):
    """Se lanza cuando una nota no está entre 0 y 10."""
    pass


class AlumnoDuplicadoError(ErrorNotas):
    """Se lanza cuando ya existe un alumno con el mismo expediente."""
    pass


class AlumnoNoEncontradoError(ErrorNotas):
    """Se lanza cuando no existe ningún alumno con ese expediente."""
    pass
