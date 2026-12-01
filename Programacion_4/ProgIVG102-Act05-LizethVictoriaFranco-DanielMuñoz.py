"""
Práctica 5 - Unidad 5: UML, principios de diseño y excepciones.
Sistema de préstamo de la biblioteca universitaria (quinta iteración).

Qué cambia respecto a la Práctica 4:
    D -> Refactorización (SOLID):
         - la multa sale de Usuario y pasa a una jerarquía de políticas
           intercambiables (PoliticaMulta)           -> abierto/cerrado
         - el catálogo deja de ser un diccionario suelto y se vuelve la clase
           Catalogo                                  -> responsabilidad única
         - Biblioteca recibe catálogo, canal y políticas desde afuera
                                                     -> inversión de dependencias
    E -> Excepciones propias: BibliotecaError y una por cada flujo alterno del
         caso de uso "Solicitar préstamo" (raise ... from, try/except/else/finally)

Se conservan sin cambios Material, LibroFisico, RecursoDigital, LibroHibrido,
Prestamo, ComprobantePrestamo y los notificadores.
(Las Partes A, B, C y F son diagramas y respuestas: están en el documento.)
"""

from abc import ABC, abstractmethod
from datetime import date, timedelta


# ----------------------------------------------------------------------
# [Parte E] Excepciones del dominio de la biblioteca
# ----------------------------------------------------------------------
class BibliotecaError(Exception):
    """Base de todos los errores del dominio de la biblioteca."""


class MaterialNoEncontradoError(BibliotecaError):
    """El ISBN pedido no está en el catálogo."""

    def __init__(self, isbn):
        super().__init__(f"ISBN {isbn} no esta en el catalogo")
        self.isbn = isbn


class SinEjemplaresError(BibliotecaError):
    """No quedan ejemplares (o licencias) disponibles del material."""

    def __init__(self, titulo):
        super().__init__(f"No hay ejemplares disponibles de {titulo}")
        self.titulo = titulo


class LimitePrestamosError(BibliotecaError):
    """El usuario ya tiene el máximo de préstamos activos que le corresponde."""

    def __init__(self, usuario, limite):
        super().__init__(f"{usuario.nombre} alcanzo su limite de prestamos ({limite})")
        self.usuario = usuario
        self.limite = limite


class PrestamoYaDevueltoError(BibliotecaError):
    """Se intentó devolver un préstamo que ya estaba cerrado."""

    def __init__(self, prestamo):
        super().__init__(f"El prestamo de {prestamo.libro.titulo} ya fue devuelto")
        self.prestamo = prestamo


# ----------------------------------------------------------------------
# [Parte B] Clase base abstracta
# ----------------------------------------------------------------------
class Material(ABC):
    """
    Material de la biblioteca (libro físico, recurso digital, etc.).

    Es la antigua clase Libro con otro nombre. Contiene todo lo que es común
    a cualquier material y declara como abstracto lo que cada tipo debe
    resolver por su cuenta: cuántos días se puede prestar.
    Al heredar de ABC, no se pueden crear objetos Material "a secas".
    """

    def __init__(self, titulo, autor, isbn, ejemplares_totales, **detalles):
        """
        Parámetros:
            titulo (str): título del material.
            autor (str): nombre del autor.
            isbn (str): código único del material.
            ejemplares_totales (int): copias (o licencias) totales.
            **detalles: datos opcionales con nombre (editorial, anio, categoria...).
        """
        self.titulo = titulo
        self.autor = autor
        self.isbn = isbn
        self.ejemplares_totales = ejemplares_totales
        # Atributo protegido: solo se modifica vía la propiedad `disponibles`.
        self._ejemplares_disponibles = ejemplares_totales
        self.detalles = detalles

    # ---- Propiedad con validación (sin cambios respecto a la Práctica 2) ----
    @property
    def disponibles(self):
        """Getter: devuelve los ejemplares disponibles."""
        return self._ejemplares_disponibles

    @disponibles.setter
    def disponibles(self, valor):
        """Setter: rechaza valores negativos o mayores a ejemplares_totales."""
        if valor < 0 or valor > self.ejemplares_totales:
            raise ValueError(
                f"Valor inválido: debe estar entre 0 y {self.ejemplares_totales}"
            )
        self._ejemplares_disponibles = valor

    # ---- Métodos que usan self (sin cambios respecto a la Práctica 2) ----
    def esta_disponible(self):
        """Devuelve True si queda al menos un ejemplar."""
        return self.disponibles > 0

    def prestar(self):
        """Reduce en 1 los ejemplares disponibles (la validación la hace el setter)."""
        if not self.esta_disponible():
            raise SinEjemplaresError(self.titulo)   # [Parte E] error del dominio
        self.disponibles = self.disponibles - 1

    def devolver(self):
        """Aumenta en 1 los ejemplares disponibles (el setter evita pasarse del total)."""
        self.disponibles = self.disponibles + 1

    # ---- Método abstracto: cada subclase está obligada a definirlo ----
    @abstractmethod
    def dias_prestamo(self):
        """Cantidad de días que puede prestarse este material."""

    # ---- [Parte D] Presentación del objeto ----
    def __str__(self):
        """Para personas (lo que usa print)."""
        return f"{self.titulo} - {self.autor}"

    def __repr__(self):
        """Para programadores: muestra cómo volver a construir el objeto."""
        return (f"{type(self).__name__}(titulo={self.titulo!r}, "
                f"autor={self.autor!r}, isbn={self.isbn!r}, "
                f"ejemplares_totales={self.ejemplares_totales!r})")


# ----------------------------------------------------------------------
# [Parte C] Subclases concretas
# ----------------------------------------------------------------------
class LibroFisico(Material):
    """Libro de papel: tiene una ubicación en el estante y se presta 14 días."""

    def __init__(self, titulo, autor, isbn, ejemplares_totales,
                 ubicacion="Sin asignar", **detalles):
        # super() reutiliza el constructor del padre sin copiarlo.
        super().__init__(titulo, autor, isbn, ejemplares_totales, **detalles)
        self.ubicacion = ubicacion

    def dias_prestamo(self):
        """Un libro físico se presta por 14 días."""
        return 14

    # [Parte D] __str__ extiende el del padre en lugar de reescribirlo.
    def __str__(self):
        return f"{super().__str__()} [Fisico, estante {self.ubicacion}]"

    def __repr__(self):
        return (f"{type(self).__name__}(titulo={self.titulo!r}, "
                f"autor={self.autor!r}, isbn={self.isbn!r}, "
                f"ejemplares_totales={self.ejemplares_totales!r}, "
                f"ubicacion={self.ubicacion!r})")


class RecursoDigital(Material):
    """Recurso en línea (e-book): tiene formato y enlace, y se presta 7 días."""

    def __init__(self, titulo, autor, isbn, ejemplares_totales,
                 formato="PDF", url="", **detalles):
        super().__init__(titulo, autor, isbn, ejemplares_totales, **detalles)
        self.formato = formato
        self.url = url

    def dias_prestamo(self):
        """Un recurso digital se presta por 7 días."""
        return 7

    # [Parte D] "Por tu cuenta": __str__ y __repr__ de RecursoDigital.
    def __str__(self):
        return f"{super().__str__()} [Digital, {self.formato}]"

    def __repr__(self):
        return (f"{type(self).__name__}(titulo={self.titulo!r}, "
                f"autor={self.autor!r}, isbn={self.isbn!r}, "
                f"ejemplares_totales={self.ejemplares_totales!r}, "
                f"formato={self.formato!r}, url={self.url!r})")


# ----------------------------------------------------------------------
# [Parte E] Herencia múltiple
# ----------------------------------------------------------------------
class LibroHibrido(LibroFisico, RecursoDigital):
    """Título que llega en papel y en digital a la vez."""

    def dias_prestamo(self):
        """Se aplica el plazo más corto de los dos padres (7 días)."""
        return min(LibroFisico.dias_prestamo(self),
                   RecursoDigital.dias_prestamo(self))

    def __repr__(self):
        return (f"{type(self).__name__}(titulo={self.titulo!r}, "
                f"autor={self.autor!r}, isbn={self.isbn!r}, "
                f"ejemplares_totales={self.ejemplares_totales!r}, "
                f"ubicacion={self.ubicacion!r}, formato={self.formato!r})")


# ----------------------------------------------------------------------
# Jerarquía de usuarios (Práctica 4) - [Parte D] sin la multa
# ----------------------------------------------------------------------
class Usuario(ABC):
    """
    Persona que puede solicitar materiales en préstamo.

    [Parte D] Ya no sabe nada de multas: esa responsabilidad pasó a las
    políticas (PoliticaMulta). Solo conserva lo que le es propio: quién es y
    cuántos préstamos puede tener a la vez.
    """

    def __init__(self, nombre, codigo_estudiantil):
        # Un código mal formado es un error de datos (ValueError), no del dominio.
        if not self.es_codigo_valido(codigo_estudiantil):
            raise ValueError(f"Codigo estudiantil invalido: {codigo_estudiantil!r}")
        self.nombre = nombre
        self.codigo_estudiantil = codigo_estudiantil

    @property
    def tipo(self):
        """Nombre de la clase en minúscula: 'estudiante', 'docente', ..."""
        return type(self).__name__.lower()

    @staticmethod
    def es_codigo_valido(codigo):
        """True si el código son solo dígitos y tiene 10 caracteres (Práctica 2)."""
        return codigo.isdigit() and len(codigo) == 10

    @abstractmethod
    def limite_prestamos(self):
        """Cantidad máxima de préstamos activos al mismo tiempo."""

    def __str__(self):
        return f"{self.nombre} ({self.tipo})"

    def __repr__(self):
        return (f"{type(self).__name__}(nombre={self.nombre!r}, "
                f"codigo_estudiantil={self.codigo_estudiantil!r})")


class Estudiante(Usuario):
    """Estudiante: 3 préstamos a la vez."""

    def limite_prestamos(self):
        return 3


class Docente(Usuario):
    """Docente: 5 préstamos a la vez."""

    def limite_prestamos(self):
        return 5


class Externo(Usuario):
    """Persona externa a la universidad: 1 préstamo a la vez."""

    def limite_prestamos(self):
        return 1


class Investigador(Usuario):
    """Investigador: 10 préstamos a la vez (sin política de multa propia)."""

    def limite_prestamos(self):
        return 10


class Prestamo:
    """Relaciona un material con un usuario en un periodo de tiempo."""

    def __init__(self, libro, usuario, fecha_prestamo, fecha_devolucion_esperada):
        self.libro = libro
        self.usuario = usuario
        self.fecha_prestamo = fecha_prestamo
        self.fecha_devolucion_esperada = fecha_devolucion_esperada
        self.fecha_devolucion_real = None

    @property
    def activo(self):
        """True mientras el préstamo no se haya devuelto."""
        return self.fecha_devolucion_real is None

    def dias_retraso(self, fecha_real):
        """Días de retraso respecto a la fecha esperada (0 si llegó a tiempo)."""
        return max(0, (fecha_real - self.fecha_devolucion_esperada).days)

    def registrar_devolucion(self, fecha_real):
        """Guarda la fecha en que realmente se devolvió el material."""
        self.fecha_devolucion_real = fecha_real

    @classmethod
    def registrar_hoy(cls, libro, usuario, dias_prestamo=None):
        """Crea un Prestamo con la fecha de hoy.
        [Parte F] Si no se indica plazo, se lo pregunta al material."""
        hoy = date.today()
        if dias_prestamo is None:
            dias_prestamo = libro.dias_prestamo()
        return cls(libro, usuario, hoy, hoy + timedelta(days=dias_prestamo))

    # [Parte D] "Por tu cuenta"
    def __str__(self):
        return (f"Préstamo de '{self.libro.titulo}' a {self.usuario.nombre}: "
                f"del {self.fecha_prestamo} al {self.fecha_devolucion_esperada}")

    def __repr__(self):
        return (f"{type(self).__name__}(libro={self.libro!r}, "
                f"usuario={self.usuario!r}, "
                f"fecha_prestamo={self.fecha_prestamo!r}, "
                f"fecha_devolucion_esperada={self.fecha_devolucion_esperada!r})")


class ComprobantePrestamo:
    """Comprobante inmutable (__slots__ + propiedades sin setter), sin cambios."""

    __slots__ = ("_libro_titulo", "_usuario_nombre",
                 "_fecha_prestamo", "_fecha_devolucion_esperada")

    def __init__(self, prestamo):
        self._libro_titulo = prestamo.libro.titulo
        self._usuario_nombre = prestamo.usuario.nombre
        self._fecha_prestamo = prestamo.fecha_prestamo
        self._fecha_devolucion_esperada = prestamo.fecha_devolucion_esperada

    @property
    def libro_titulo(self):
        return self._libro_titulo

    @property
    def usuario_nombre(self):
        return self._usuario_nombre

    @property
    def fecha_prestamo(self):
        return self._fecha_prestamo

    @property
    def fecha_devolucion_esperada(self):
        return self._fecha_devolucion_esperada


# ----------------------------------------------------------------------
# [Parte D] Interfaz para notificar
# ----------------------------------------------------------------------
class Notificador(ABC):
    """Interfaz: solo declara qué se puede hacer, no cómo."""

    @abstractmethod
    def enviar(self, destinatario, mensaje):
        """Envía el mensaje al destinatario."""


class NotificadorConsola(Notificador):
    """Muestra el aviso en la consola."""

    def enviar(self, destinatario, mensaje):
        print(f"[consola] Para {destinatario}: {mensaje}")


class NotificadorCorreo(Notificador):
    """Simula un correo: guarda los mensajes en una bandeja de salida."""

    def __init__(self):
        self.bandeja_salida = []

    def enviar(self, destinatario, mensaje):
        self.bandeja_salida.append((destinatario, mensaje))


# ----------------------------------------------------------------------
# [Parte D - Paso 1] Políticas de multa intercambiables (abierto/cerrado)
# ----------------------------------------------------------------------
class PoliticaMulta(ABC):
    """Interfaz: cómo se calcula la multa. Cada política es una clase."""

    @abstractmethod
    def calcular(self, dias_retraso):
        """Valor de la multa, en pesos, para los días de retraso dados."""


class MultaPorDia(PoliticaMulta):
    """Se cobra un valor fijo por cada día de retraso."""

    def __init__(self, valor_dia):
        self.valor_dia = valor_dia

    def calcular(self, dias_retraso):
        return max(0, dias_retraso) * self.valor_dia


class MultaConGracia(PoliticaMulta):
    """Los primeros `dias_gracia` días de retraso no se cobran."""

    def __init__(self, valor_dia, dias_gracia):
        self.valor_dia = valor_dia
        self.dias_gracia = dias_gracia

    def calcular(self, dias_retraso):
        return max(0, dias_retraso - self.dias_gracia) * self.valor_dia


class SinMulta(PoliticaMulta):
    """No cobra nada."""

    def calcular(self, dias_retraso):
        return 0


SIN_MULTA = SinMulta()


# ----------------------------------------------------------------------
# [Parte D - Paso 2] El catálogo como clase propia (responsabilidad única)
# ----------------------------------------------------------------------
class Catalogo:
    """Guarda los materiales de la biblioteca y los busca por ISBN."""

    def __init__(self):
        self._materiales = {}

    def agregar(self, material):
        self._materiales[material.isbn] = material

    def buscar(self, isbn):
        """Devuelve el material o lanza MaterialNoEncontradoError (Parte E)."""
        try:
            return self._materiales[isbn]
        except KeyError as error:
            # Se traduce el error técnico a uno del dominio sin perder la causa.
            raise MaterialNoEncontradoError(isbn) from error


# ----------------------------------------------------------------------
# [Parte D - Paso 3] Biblioteca: recibe todo desde afuera (inversión de dependencias)
# ----------------------------------------------------------------------
class Biblioteca:
    """Coordina préstamos y devoluciones; no guarda ni calcula nada que no sea suyo."""

    def __init__(self, nombre, catalogo, canal, politicas):
        self.nombre = nombre
        self._catalogo = catalogo       
        self._canal = canal          
        self._politicas = politicas    
        self._prestamos = []

    def prestamos_activos_de(self, usuario):
        return [p for p in self._prestamos
                if p.usuario is usuario and p.activo]

    def prestar(self, isbn, usuario):
        material = self._catalogo.buscar(isbn)           
        limite = usuario.limite_prestamos()
        if len(self.prestamos_activos_de(usuario)) >= limite:
            raise LimitePrestamosError(usuario, limite)
        material.prestar()                                
        prestamo = Prestamo.registrar_hoy(material, usuario)
        self._prestamos.append(prestamo)
        self._canal.enviar(usuario.nombre,
                           f"Prestamo de {material.titulo}: devolver el "
                           f"{prestamo.fecha_devolucion_esperada}")
        return prestamo

    def devolver(self, prestamo, fecha_real=None):
        if not prestamo.activo:
            raise PrestamoYaDevueltoError(prestamo)
        fecha_real = fecha_real or date.today()
        prestamo.registrar_devolucion(fecha_real)
        prestamo.libro.devolver()
        politica = self._politicas.get(prestamo.usuario.tipo, SIN_MULTA)
        multa = politica.calcular(prestamo.dias_retraso(fecha_real))
        if multa > 0:
            self._canal.enviar(prestamo.usuario.nombre,
                               f"Multa por {prestamo.libro.titulo}: ${multa}")
        return multa


# ----------------------------------------------------------------------
# [Parte E] Procesar una lista de solicitudes sin detenerse en el primer rechazo
# ----------------------------------------------------------------------
def procesar_solicitudes(biblioteca, solicitudes):
    resumen = {"intentos": 0, "prestados": 0, "rechazadas": []}
    for isbn, usuario in solicitudes:
        try:
            biblioteca.prestar(isbn, usuario)
        except (MaterialNoEncontradoError, SinEjemplaresError, LimitePrestamosError) as error:
            resumen["rechazadas"].append((usuario.nombre, str(error)))
        else:
            resumen["prestados"] += 1   
        finally:
            resumen["intentos"] += 1       
    return resumen


# ----------------------------------------------------------------------
# Pruebas rápidas
# ----------------------------------------------------------------------
if __name__ == "__main__":
    # ================= Parte D =================
    politicas = {"estudiante": MultaPorDia(500),
                 "docente": MultaConGracia(300, 3),
                 "externo": MultaPorDia(1000)}

    for tipo, politica in politicas.items():
        print(tipo, politica.calcular(5))      

    # Una política nueva, sin tocar Biblioteca ni Usuario:
    class MultaConTope(PoliticaMulta):
        def calcular(self, dias_retraso):
            return min(max(0, dias_retraso) * 400, 4000)

    politicas["externo"] = MultaConTope()
    print(politicas["externo"].calcular(30))   

    # Biblioteca recibiendo todo desde afuera
    fisico = LibroFisico("Clean Code", "Robert C. Martin",
                         "978-0132350884", 2, ubicacion="B-12")
    digital = RecursoDigital("Fluent Python", "Luciano Ramalho",
                             "978-1492056355", 5, formato="EPUB")
    catalogo = Catalogo()
    catalogo.agregar(fisico)
    catalogo.agregar(digital)

    camila = Estudiante("Camila Ruiz", "1093812345")
    luis = Docente("Luis Mora", "1093800001")
    ana = Externo("Ana Gil", "1093800002")

    bib = Biblioteca("Biblioteca Jorge Roa Martinez", catalogo,
                     NotificadorConsola(), politicas)

    p1 = bib.prestar(fisico.isbn, camila)
    p2 = bib.prestar(digital.isbn, ana)

    tarde = p1.fecha_devolucion_esperada + timedelta(days=5)
    print(bib.devolver(p1, tarde))
    print(bib.devolver(p2))                   

    p3 = bib.prestar(fisico.isbn, luis)
    tarde = p3.fecha_devolucion_esperada + timedelta(days=5)
    print(bib.devolver(p3, tarde))             
    print(hasattr(camila, "calcular_multa"))   

    # ================= Parte E =================
    print("--- Parte E ---")
    solicitudes = [("978-1492056355", ana), ("978-1492056355", ana), ("999", luis)]
    print(procesar_solicitudes(bib, solicitudes))

    # La causa original se conserva con "raise ... from"
    try:
        catalogo.buscar("999")
    except MaterialNoEncontradoError as error:
        print(type(error).__name__, error.isbn, repr(error.__cause__))

    # Sin ejemplares
    raro = LibroFisico("Libro raro", "Anonimo", "111-1", 1)
    catalogo.agregar(raro)
    bib.prestar("111-1", luis)
    try:
        bib.prestar("111-1", camila)
    except SinEjemplaresError as error:
        print(type(error).__name__, "->", error.titulo)

    # Préstamo ya devuelto
    try:
        bib.devolver(p1)
    except PrestamoYaDevueltoError as error:
        print(type(error).__name__, "->", error)

    # Un error de datos sigue siendo ValueError (no es del dominio)
    try:
        Estudiante("Pedro", "123")           
    except ValueError as error:
        print("ValueError:", error)

    # Con la base se capturan todos los errores del dominio de una vez
    try:
        bib.prestar("999", camila)
    except BibliotecaError as error:
        print("BibliotecaError atrapa:", type(error).__name__)
