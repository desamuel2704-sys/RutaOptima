# ============================================================
# ARCHIVO: reportes.py
# PROPÓSITO: Define la clase Reporte que genera el manifiesto
#            de carga: lista de todos los paquetes ordenados
#            por peso, con sus costos y totales.
#            También genera estadísticas por tipo y destino.
# ============================================================

# ------------------------------------------------------------
# PASO 1: Importaciones necesarias
# ------------------------------------------------------------
from datetime import datetime


# ------------------------------------------------------------
# PASO 2: Definir la clase Reporte
# ------------------------------------------------------------
class Reporte:
    """
    Genera reportes y manifiestos del sistema de logística.
    
    Recibe una lista de paquetes (como diccionarios o tuplas
    provenientes de la base de datos) y produce:
      - Manifiesto ordenado por peso
      - Resumen por tipo de paquete
      - Resumen por destino
      - Estadísticas generales
    """

    # ----------------------------------------------------------
    # PASO 3: Constructor
    #         Recibe la lista de registros (filas de la BD)
    #         y los guarda para procesarlos.
    # ----------------------------------------------------------
    def __init__(self, registros: list):
        """
        Args:
            registros (list): Lista de diccionarios con columnas:
                              id, peso_kg, tipo, destino, remitente, costo_total, fecha
        """
        self.registros   = registros
        self.generado_en = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    # ----------------------------------------------------------
    # PASO 4: Propiedad total_paquetes
    #         Las @property permiten acceder a un método
    #         como si fuera un atributo: reporte.total_paquetes
    # ----------------------------------------------------------
    @property
    def total_paquetes(self):
        """Retorna el número total de paquetes."""
        return len(self.registros)

    @property
    def peso_total(self):
        """Retorna la suma de todos los pesos en kg."""
        return round(sum(r["peso_kg"] for r in self.registros), 2)

    @property
    def costo_total_general(self):
        """Retorna el costo total de todos los envíos en COP."""
        return round(sum(r["costo_total"] for r in self.registros), 2)

    # ----------------------------------------------------------
    # PASO 5: Método manifiesto_ordenado
    #         Ordena los paquetes por peso (de mayor a menor)
    #         y los imprime como manifiesto de carga oficial.
    # ----------------------------------------------------------
    def manifiesto_ordenado(self):
        """
        Imprime el manifiesto de carga ordenado por peso descendente.
        El manifiesto muestra los paquetes más pesados primero,
        ya que se cargan primero al camión.
        """
        # Ordenar de mayor a menor peso usando sorted() con key
        ordenados = sorted(self.registros, key=lambda r: r["peso_kg"], reverse=True)

        # Encabezado del manifiesto
        print("\n" + "═" * 80)
        print(f"  MANIFIESTO DE CARGA — Ruta-Óptima")
        print(f"  Generado: {self.generado_en}")
        print(f"  Total paquetes: {self.total_paquetes} | "
              f"Peso total: {self.peso_total} kg | "
              f"Costo total: ${self.costo_total_general:,.0f} COP")
        print("═" * 80)
        print(f"  {'#':<4} {'ID':<5} {'PESO':>7} {'TIPO':<13} {'DESTINO':<15} {'REMITENTE':<18} {'COSTO':>12}")
        print("─" * 80)

        # Imprimir cada paquete ordenado
        for i, r in enumerate(ordenados, 1):
            print(
                f"  {i:<4} "
                f"{r['id']:<5} "
                f"{r['peso_kg']:>6.2f}kg "
                f"{r['tipo']:<13} "
                f"{r['destino']:<15} "
                f"{r['remitente']:<18} "
                f"${r['costo_total']:>10,.0f}"
            )

        print("─" * 80)
        print(f"  {'TOTALES':>50} ${self.costo_total_general:>10,.0f} COP")
        print("═" * 80)

        return ordenados  # Retorna la lista ordenada por si se necesita

    # ----------------------------------------------------------
    # PASO 6: Método resumen_por_tipo
    #         Agrupa los paquetes por tipo y muestra cuántos
    #         hay de cada tipo, peso total y costo total.
    # ----------------------------------------------------------
    def resumen_por_tipo(self):
        """Muestra un resumen agrupado por tipo de paquete."""
        # Crear diccionario de agrupación
        grupos = {}
        for r in self.registros:
            tipo = r["tipo"]
            if tipo not in grupos:
                grupos[tipo] = {"cantidad": 0, "peso_total": 0, "costo_total": 0}
            grupos[tipo]["cantidad"]   += 1
            grupos[tipo]["peso_total"] += r["peso_kg"]
            grupos[tipo]["costo_total"] += r["costo_total"]

        print("\n" + "=" * 60)
        print("  RESUMEN POR TIPO DE PAQUETE")
        print("=" * 60)
        print(f"  {'TIPO':<14} {'CANTIDAD':>9} {'PESO TOTAL':>11} {'COSTO TOTAL':>14}")
        print("-" * 60)
        for tipo, datos in sorted(grupos.items()):
            print(
                f"  {tipo:<14} "
                f"{datos['cantidad']:>9} "
                f"{datos['peso_total']:>10.2f}kg "
                f"${datos['costo_total']:>12,.0f}"
            )
        print("=" * 60)

    # ----------------------------------------------------------
    # PASO 7: Método resumen_por_destino
    #         Agrupa los paquetes por ciudad destino.
    # ----------------------------------------------------------
    def resumen_por_destino(self):
        """Muestra un resumen agrupado por ciudad de destino."""
        grupos = {}
        for r in self.registros:
            dest = r["destino"]
            if dest not in grupos:
                grupos[dest] = {"cantidad": 0, "peso_total": 0, "costo_total": 0}
            grupos[dest]["cantidad"]    += 1
            grupos[dest]["peso_total"]  += r["peso_kg"]
            grupos[dest]["costo_total"] += r["costo_total"]

        print("\n" + "=" * 65)
        print("  RESUMEN POR DESTINO")
        print("=" * 65)
        print(f"  {'DESTINO':<16} {'PAQUETES':>9} {'PESO TOTAL':>11} {'COSTO TOTAL':>14}")
        print("-" * 65)
        for dest, datos in sorted(grupos.items(), key=lambda x: x[1]["costo_total"], reverse=True):
            print(
                f"  {dest:<16} "
                f"{datos['cantidad']:>9} "
                f"{datos['peso_total']:>10.2f}kg "
                f"${datos['costo_total']:>12,.0f}"
            )
        print("=" * 65)
