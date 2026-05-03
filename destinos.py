# ============================================================
# ARCHIVO: destinos.py
# PROPÓSITO: Define la clase Destino que encapsula toda la
#            información de una ciudad de destino: nombre,
#            tarifas y distancia. También ofrece métodos de
#            búsqueda y comparación entre destinos.
# ============================================================

# ------------------------------------------------------------
# PASO 1: Importar los datos iniciales de destinos
# ------------------------------------------------------------
from datos import DESTINOS_INICIALES


# ------------------------------------------------------------
# PASO 2: Definir la clase Destino
# ------------------------------------------------------------
class Destino:
    """
    Representa una ciudad de destino con sus tarifas de envío.

    Atributos:
        nombre      (str):   Nombre de la ciudad.
        tarifa_base (float): Costo fijo por cualquier envío (COP).
        tarifa_kg   (float): Costo adicional por kilogramo (COP).
    """

    # ----------------------------------------------------------
    # PASO 3: Constructor
    # ----------------------------------------------------------
    def __init__(self, nombre, tarifa_base, tarifa_kg):
        self.nombre      = nombre
        self.tarifa_base = tarifa_base
        self.tarifa_kg   = tarifa_kg

    # ----------------------------------------------------------
    # PASO 4: Método de clase (classmethod) desde_dict
    #         Permite crear un Destino directamente desde un
    #         diccionario. Útil para trabajar con los datos
    #         de DESTINOS_INICIALES.
    #         @classmethod recibe 'cls' (la clase) en vez de 'self'.
    # ----------------------------------------------------------
    @classmethod
    def desde_dict(cls, datos: dict):
        """Crea un objeto Destino a partir de un diccionario."""
        return cls(
            nombre      = datos["nombre"],
            tarifa_base = datos["tarifa_base"],
            tarifa_kg   = datos["tarifa_kg"],
        )

    # ----------------------------------------------------------
    # PASO 5: Método estático obtener_todos
    #         Retorna todos los destinos disponibles como lista
    #         de objetos Destino. No necesita una instancia.
    # ----------------------------------------------------------
    @staticmethod
    def obtener_todos():
        """Retorna una lista de todos los destinos disponibles."""
        return [Destino.desde_dict(d) for d in DESTINOS_INICIALES]

    # ----------------------------------------------------------
    # PASO 6: Método estático buscar
    #         Busca un destino por nombre (sin importar mayúsculas).
    #         Retorna el objeto Destino o None si no existe.
    # ----------------------------------------------------------
    @staticmethod
    def buscar(nombre: str):
        """
        Busca un destino por nombre.
        
        Args:
            nombre (str): Nombre de la ciudad a buscar.
        
        Returns:
            Destino | None: El objeto Destino encontrado, o None.
        """
        for d in DESTINOS_INICIALES:
            if d["nombre"].lower() == nombre.strip().lower():
                return Destino.desde_dict(d)
        return None

    # ----------------------------------------------------------
    # PASO 7: Método costo_envio
    #         Calcula cuánto costaría enviar 'peso_kg' kg
    #         a este destino (sin multiplicador de tipo).
    # ----------------------------------------------------------
    def costo_envio(self, peso_kg: float) -> float:
        """Calcula el costo base de envío para un peso dado."""
        return round(self.tarifa_base + peso_kg * self.tarifa_kg, 2)

    # ----------------------------------------------------------
    # PASO 8: Método __str__ para mostrar el destino
    # ----------------------------------------------------------
    def __str__(self):
        return (
            f"{self.nombre:<15} | "
            f"Base: ${self.tarifa_base:>7,.0f} | "
            f"Por kg: ${self.tarifa_kg:>6,.0f}"
        )

    # ----------------------------------------------------------
    # PASO 9: Método mostrar_tabla
    #         Método de clase que imprime todos los destinos
    #         en formato de tabla. Útil para el menú.
    # ----------------------------------------------------------
    @classmethod
    def mostrar_tabla(cls):
        """Imprime todos los destinos disponibles como tabla."""
        todos = cls.obtener_todos()
        print("\n" + "=" * 52)
        print(f"  {'CIUDAD':<15} | {'TARIFA BASE':>11} | {'POR KG':>9}")
        print("=" * 52)
        for i, d in enumerate(todos, 1):
            print(f"  {i}. {d}")
        print("=" * 52)
        return todos  # Retorna la lista para poder usarla después
