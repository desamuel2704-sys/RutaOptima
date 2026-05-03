# ============================================================
# ARCHIVO: envios.py
# PROPÓSITO: Define la clase Envio, que calcula el costo de
#            despachar un paquete según su peso, tipo y destino.
#            También registra cada envío en la base de datos.
# ============================================================

# ------------------------------------------------------------
# PASO 1: Importar lo necesario
#         - Paquete: para trabajar con objetos paquete
#         - TIPOS_PAQUETE y DESTINOS_INICIALES: para calcular costos
#         - datetime: para registrar la fecha del envío
# ------------------------------------------------------------
from paquetes import Paquete
from datos import TIPOS_PAQUETE, DESTINOS_INICIALES
from datetime import datetime


# ------------------------------------------------------------
# PASO 2: Crear un índice de destinos para búsqueda rápida.
#         Convierte la lista de destinos en un diccionario
#         donde la clave es el nombre de la ciudad.
#         Ejemplo: {"Bogotá": {"tarifa_base": 8000, ...}, ...}
# ------------------------------------------------------------
INDICE_DESTINOS = {d["nombre"]: d for d in DESTINOS_INICIALES}


# ------------------------------------------------------------
# PASO 3: Definir la clase Envio
# ------------------------------------------------------------
class Envio:
    """
    Representa el despacho de un paquete hacia su destino.
    Calcula automáticamente el costo al ser creado.

    Atributos:
        paquete     (Paquete): El paquete a enviar.
        costo_total (float):   Costo calculado en pesos COP.
        fecha       (str):     Fecha y hora del registro.
        id_envio    (int):     ID en la base de datos (opcional).
    """

    # ----------------------------------------------------------
    # PASO 4: Constructor
    #         Al crear un Envio, calcula el costo automáticamente.
    # ----------------------------------------------------------
    def __init__(self, paquete: Paquete, id_envio=None):
        self.paquete     = paquete
        self.id_envio    = id_envio
        self.fecha       = datetime.now().strftime("%Y-%m-%d %H:%M")
        self.costo_total = self._calcular_costo()  # Se calcula al instanciar

    # ----------------------------------------------------------
    # PASO 5: Método privado _calcular_costo
    #         Fórmula:
    #         costo = (tarifa_base + peso_kg × tarifa_kg) × multiplicador_tipo
    #
    #         El guión bajo (_) al inicio indica que es "privado",
    #         es decir, solo se usa dentro de esta clase.
    # ----------------------------------------------------------
    def _calcular_costo(self):
        """Calcula el costo del envío usando la fórmula de tarifas."""

        destino_nombre = self.paquete.destino

        # Verificar que el destino exista en el índice
        if destino_nombre not in INDICE_DESTINOS:
            raise ValueError(f"Destino '{destino_nombre}' no encontrado en el sistema.")

        # Obtener las tarifas del destino
        tarifa_base = INDICE_DESTINOS[destino_nombre]["tarifa_base"]
        tarifa_kg   = INDICE_DESTINOS[destino_nombre]["tarifa_kg"]

        # Obtener el multiplicador según el tipo de paquete
        multiplicador = TIPOS_PAQUETE[self.paquete.tipo]["multiplicador"]

        # Aplicar la fórmula de costo
        costo = (tarifa_base + self.paquete.peso_kg * tarifa_kg) * multiplicador

        # Redondear a 2 decimales para evitar errores de punto flotante
        return round(costo, 2)

    # ----------------------------------------------------------
    # PASO 6: Método __str__
    #         Muestra el resumen del envío de forma legible.
    # ----------------------------------------------------------
    def __str__(self):
        return (
            f"Envío #{self.id_envio or 'NUEVO'} | "
            f"{self.paquete.destino:<15} | "
            f"{self.paquete.peso_kg:>6.2f} kg | "
            f"${self.costo_total:>10,.0f} COP | "
            f"{self.fecha}"
        )

    # ----------------------------------------------------------
    # PASO 7: Método estático calcular_costo_estimado
    #         Permite calcular un costo SIN crear un objeto Envio.
    #         Útil para mostrar precios antes de confirmar.
    #         @staticmethod significa que no necesita self.
    # ----------------------------------------------------------
    @staticmethod
    def calcular_costo_estimado(peso_kg, tipo, destino):
        """
        Calcula y retorna el costo estimado sin crear un objeto Envio.
        
        Args:
            peso_kg (float): Peso del paquete.
            tipo    (str):   Tipo del paquete.
            destino (str):   Ciudad de destino.
        
        Returns:
            float: Costo estimado en COP.
        """
        if destino not in INDICE_DESTINOS:
            raise ValueError(f"Destino '{destino}' no existe.")
        if tipo not in TIPOS_PAQUETE:
            raise ValueError(f"Tipo '{tipo}' no válido.")

        tarifa_base   = INDICE_DESTINOS[destino]["tarifa_base"]
        tarifa_kg     = INDICE_DESTINOS[destino]["tarifa_kg"]
        multiplicador = TIPOS_PAQUETE[tipo]["multiplicador"]

        return round((tarifa_base + peso_kg * tarifa_kg) * multiplicador, 2)
