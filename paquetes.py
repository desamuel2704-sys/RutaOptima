# ============================================================
# ARCHIVO: paquetes.py
# PROPÓSITO: Define la clase Paquete usando Programación
#            Orientada a Objetos (POO). Representa cada
#            paquete físico que entra al sistema de logística.
# ============================================================

# ------------------------------------------------------------
# PASO 1: Importar los tipos válidos desde datos.py
#         para poder validar que el tipo ingresado sea correcto.
# ------------------------------------------------------------
from datos import TIPOS_PAQUETE


# ------------------------------------------------------------
# PASO 2: Definir la clase Paquete
#         Una clase es un "molde" para crear objetos.
#         Cada paquete creado con esta clase tendrá sus
#         propios atributos: peso, tipo, destino, remitente.
# ------------------------------------------------------------
class Paquete:
    """
    Representa un paquete físico dentro del sistema de logística.
    
    Atributos:
        id_paquete (int): Identificador único en la base de datos.
        peso_kg    (float): Peso del paquete en kilogramos.
        tipo       (str): 'Documento', 'Paquetería' o 'Carga'.
        destino    (str): Ciudad de destino del paquete.
        remitente  (str): Nombre de quien envía el paquete.
    """

    # ----------------------------------------------------------
    # PASO 3: Constructor __init__
    #         Se ejecuta automáticamente al crear un paquete.
    #         Recibe los datos y los guarda como atributos.
    # ----------------------------------------------------------
    def __init__(self, peso_kg, tipo, destino, remitente, id_paquete=None):
        self.id_paquete = id_paquete  # None si aún no está en la BD
        self.peso_kg    = peso_kg
        self.tipo       = tipo
        self.destino    = destino
        self.remitente  = remitente

    # ----------------------------------------------------------
    # PASO 4: Método de validación
    #         Verifica que los datos sean correctos antes
    #         de guardar en la base de datos.
    #         Lanza ValueError si algo está mal.
    # ----------------------------------------------------------
    def validar(self):
        """Valida los atributos del paquete. Lanza ValueError si hay error."""

        # Validar que el peso sea un número positivo
        if not isinstance(self.peso_kg, (int, float)) or self.peso_kg <= 0:
            raise ValueError("El peso debe ser un número mayor a 0.")

        # Validar que el tipo sea uno de los permitidos
        if self.tipo not in TIPOS_PAQUETE:
            tipos_validos = ", ".join(TIPOS_PAQUETE.keys())
            raise ValueError(f"Tipo inválido. Debe ser: {tipos_validos}")

        # Validar que el peso no supere el máximo para ese tipo
        peso_max = TIPOS_PAQUETE[self.tipo]["peso_max_kg"]
        if self.peso_kg > peso_max:
            raise ValueError(
                f"El tipo '{self.tipo}' acepta máximo {peso_max} kg. "
                f"Tu paquete pesa {self.peso_kg} kg."
            )

        # Validar que el remitente no esté vacío
        if not self.remitente or not self.remitente.strip():
            raise ValueError("El nombre del remitente no puede estar vacío.")

        return True  # Si pasa todas las validaciones, retorna True

    # ----------------------------------------------------------
    # PASO 5: Método __str__
    #         Define cómo se ve el paquete cuando lo imprimimos
    #         con print(). Es útil para mostrar en el menú.
    # ----------------------------------------------------------
    def __str__(self):
        id_str = f"ID:{self.id_paquete:>4}" if self.id_paquete else "ID: N/A"
        return (
            f"[{id_str}] {self.peso_kg:>6.2f} kg | "
            f"{self.tipo:<12} | {self.destino:<15} | {self.remitente}"
        )

    # ----------------------------------------------------------
    # PASO 6: Método to_dict
    #         Convierte el paquete a diccionario.
    #         Útil para insertarlo en la base de datos SQLite.
    # ----------------------------------------------------------
    def to_dict(self):
        """Retorna los atributos del paquete como diccionario."""
        return {
            "id_paquete": self.id_paquete,
            "peso_kg":    self.peso_kg,
            "tipo":       self.tipo,
            "destino":    self.destino,
            "remitente":  self.remitente,
        }
