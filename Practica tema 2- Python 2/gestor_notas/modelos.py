from gestor_notas.excepciones import AlumnoDuplicadoError, CalificacionInvalidaError


class Persona:
    def __init__(self, nombre: str, email: str):
        self.nombre = nombre
        self.email = email

    def __str__(self) -> str:
        return f"{self.nombre} ({self.email})"


class Alumno(Persona):
    def __init__(self, nombre: str, email: str, expediente: str):
        super().__init__(nombre, email)
        self.expediente = expediente
        self.notas = []

    def agregar_nota(self, nota: float):
        # La nota tiene que ser un número entre 0 y 10
        if not isinstance(nota, (int, float)):
            raise CalificacionInvalidaError(f"La nota '{nota}' no es un número.")
        if not 0 <= nota <= 10:
            raise CalificacionInvalidaError(f"La nota {nota} no está entre 0 y 10.")
        self.notas.append(nota)

    def media(self) -> float:
        # Si no tiene notas se devuelve 0 para no dividir entre cero
        if len(self.notas) == 0:
            return 0.0
        return round(sum(self.notas) / len(self.notas), 2)

    def __str__(self) -> str:
        return f"[{self.expediente}] {super().__str__()} - Media: {self.media()}"

    def __eq__(self, otro: object) -> bool:
        if not isinstance(otro, Alumno):
            return NotImplemented
        return self.expediente == otro.expediente


class Grupo:
    def __init__(self, nombre_grupo: str):
        self.nombre_grupo = nombre_grupo
        self.alumnos = []

    def agregar_alumno(self, alumno: Alumno):
        # Este "in" usa el método __contains__ de la clase
        if alumno in self:
            raise AlumnoDuplicadoError(
                f"Ya hay un alumno con el expediente {alumno.expediente}."
            )
        self.alumnos.append(alumno)

    def __str__(self) -> str:
        return f"Grupo {self.nombre_grupo}: {len(self)} alumnos"

    def __len__(self) -> int:
        return len(self.alumnos)

    def __contains__(self, alumno: Alumno) -> bool:
        return alumno in self.alumnos
