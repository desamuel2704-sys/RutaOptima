
# ------------------------------------------------------------
# PASO 1: Importar módulos del sistema (os, sqlite3)
#         y los módulos POO del proyecto.
# ------------------------------------------------------------
import os
import sqlite3
from datetime import datetime

# Importar las clases POO de los módulos del proyecto
from paquetes  import Paquete
from envios    import Envio
from destinos  import Destino
from reportes  import Reporte

# Importar los datos iniciales para precargar la BD
from datos import PAQUETES_INICIALES, DESTINOS_INICIALES


# ============================================================
# SECCIÓN A: CONFIGURACIÓN Y CREACIÓN DE LA BASE DE DATOS
# ============================================================

# ------------------------------------------------------------
# PASO 2: Definir la ruta de la base de datos.
#         Usamos os.path para construir la ruta de forma
#         compatible con Mac, Windows y Linux.
# ------------------------------------------------------------
CARPETA_PROYECTO = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(CARPETA_PROYECTO, "logistica.db")


# ------------------------------------------------------------
# PASO 3: Función para crear la base de datos y las tablas.
#         Se llama solo si la BD no existe todavía.
#         Usa os.path.exists() para verificar la existencia.
# ------------------------------------------------------------
def crear_base_de_datos():
    """
    Crea el archivo logistica.db y las tablas necesarias
    si aún no existen. Usa os.path.exists para verificar.
    """
    # os.path.exists() retorna True si el archivo ya existe
    if not os.path.exists(DB_PATH):
        print(f"⚙️  Creando base de datos en: {DB_PATH}")

    # sqlite3.connect crea el archivo si no existe
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    # Crear tabla de paquetes
    # IF NOT EXISTS evita error si ya fue creada antes
    cur.execute("""
        CREATE TABLE IF NOT EXISTS paquetes (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            peso_kg   REAL    NOT NULL,
            tipo      TEXT    NOT NULL,
            destino   TEXT    NOT NULL,
            remitente TEXT    NOT NULL,
            fecha     TEXT    NOT NULL
        )
    """)

    # Crear tabla de envíos (relacionada con paquetes por id_paquete)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS envios (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            id_paquete  INTEGER NOT NULL,
            costo_total REAL    NOT NULL,
            fecha       TEXT    NOT NULL,
            FOREIGN KEY (id_paquete) REFERENCES paquetes(id)
        )
    """)

    con.commit()
    con.close()


# ------------------------------------------------------------
# PASO 4: Función para precargar datos iniciales.
#         Solo inserta datos si la tabla paquetes está vacía.
#         Así evitamos duplicados al reiniciar el programa.
# ------------------------------------------------------------
def precargar_datos_iniciales():
    """
    Inserta los paquetes de ejemplo (de datos.py) en la BD
    solo si la tabla paquetes está vacía.
    """
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()

    # Verificar si ya hay datos en la tabla
    cur.execute("SELECT COUNT(*) FROM paquetes")
    cantidad = cur.fetchone()[0]

    if cantidad == 0:
        print("📦 Precargando datos iniciales de ejemplo...")
        fecha_hoy = datetime.now().strftime("%Y-%m-%d %H:%M")

        for datos in PAQUETES_INICIALES:
            # Crear objeto Paquete para validar los datos
            paquete = Paquete(
                peso_kg   = datos["peso_kg"],
                tipo      = datos["tipo"],
                destino   = datos["destino"],
                remitente = datos["remitente"],
            )
            paquete.validar()

            # Insertar paquete en la tabla
            cur.execute("""
                INSERT INTO paquetes (peso_kg, tipo, destino, remitente, fecha)
                VALUES (?, ?, ?, ?, ?)
            """, (paquete.peso_kg, paquete.tipo, paquete.destino,
                  paquete.remitente, fecha_hoy))

            id_paquete = cur.lastrowid  # ID asignado por AUTOINCREMENT

            # Calcular el costo y crear el registro de envío
            paquete.id_paquete = id_paquete
            envio = Envio(paquete)

            cur.execute("""
                INSERT INTO envios (id_paquete, costo_total, fecha)
                VALUES (?, ?, ?)
            """, (id_paquete, envio.costo_total, fecha_hoy))

        con.commit()
        print(f"   ✅ {len(PAQUETES_INICIALES)} paquetes cargados.\n")

    con.close()


# ============================================================
# SECCIÓN B: FUNCIONES CRUD (Crear, Leer, Actualizar, Eliminar)
# ============================================================

# ------------------------------------------------------------
# PASO 5: CREAR — Registrar un nuevo paquete
# ------------------------------------------------------------
def registrar_paquete():
    """
    Solicita los datos de un nuevo paquete por consola,
    los valida con la clase Paquete y los guarda en la BD.
    Usa try-except para manejar errores de digitación.
    """
    print("\n" + "─" * 50)
    print("  REGISTRAR NUEVO PAQUETE")
    print("─" * 50)

    try:
        # --- Solicitar el peso ---
        peso_str = input("  Peso del paquete (kg): ").strip()
        peso_kg  = float(peso_str)   # Puede lanzar ValueError si no es número

        # --- Mostrar y solicitar el tipo ---
        print("\n  Tipos disponibles:")
        print("    1. Documento  (hasta 1 kg)")
        print("    2. Paquetería (hasta 30 kg)")
        print("    3. Carga      (más de 30 kg)")
        opcion_tipo = input("  Elige el tipo (1/2/3): ").strip()

        # Mapear opción numérica al texto del tipo
        mapa_tipo = {"1": "Documento", "2": "Paquetería", "3": "Carga"}
        if opcion_tipo not in mapa_tipo:
            raise ValueError("Opción de tipo inválida. Escribe 1, 2 o 3.")
        tipo = mapa_tipo[opcion_tipo]

        # --- Mostrar y solicitar el destino ---
        print()
        destinos_lista = Destino.mostrar_tabla()
        opcion_dest = input("  Número del destino: ").strip()
        idx_dest = int(opcion_dest) - 1  # Convertir a índice de lista

        if idx_dest < 0 or idx_dest >= len(destinos_lista):
            raise ValueError("Número de destino fuera de rango.")
        destino = destinos_lista[idx_dest].nombre

        # --- Solicitar el remitente ---
        remitente = input("  Nombre del remitente: ").strip()
        if not remitente:
            raise ValueError("El nombre del remitente no puede estar vacío.")

        # --- Crear el objeto Paquete y validarlo ---
        paquete = Paquete(peso_kg, tipo, destino, remitente)
        paquete.validar()   # Lanza ValueError si algo está mal

        # --- Calcular el costo con la clase Envio ---
        costo = Envio.calcular_costo_estimado(peso_kg, tipo, destino)
        print(f"\n  💰 Costo estimado del envío: ${costo:,.0f} COP")
        confirmar = input("  ¿Confirmar registro? (s/n): ").strip().lower()

        if confirmar != "s":
            print("  ❌ Registro cancelado.")
            return

        # --- Guardar en la base de datos ---
        fecha_ahora = datetime.now().strftime("%Y-%m-%d %H:%M")
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("""
            INSERT INTO paquetes (peso_kg, tipo, destino, remitente, fecha)
            VALUES (?, ?, ?, ?, ?)
        """, (paquete.peso_kg, paquete.tipo, paquete.destino,
              paquete.remitente, fecha_ahora))

        id_nuevo = cur.lastrowid
        paquete.id_paquete = id_nuevo

        # Registrar el envío con el costo calculado
        envio = Envio(paquete)
        cur.execute("""
            INSERT INTO envios (id_paquete, costo_total, fecha)
            VALUES (?, ?, ?)
        """, (id_nuevo, envio.costo_total, fecha_ahora))

        con.commit()
        con.close()

        print(f"\n  ✅ Paquete #{id_nuevo} registrado exitosamente.")
        print(f"     Costo del envío: ${envio.costo_total:,.0f} COP")

    except ValueError as e:
        # Error controlado: dato incorrecto del usuario
        print(f"\n  ⚠️  Error de validación: {e}")
        print("     Volviendo al menú principal...")

    except sqlite3.Error as e:
        # Error de base de datos
        print(f"\n  ❌ Error en la base de datos: {e}")

    except Exception as e:
        # Cualquier otro error inesperado
        print(f"\n  ❌ Error inesperado: {e}")


# ------------------------------------------------------------
# PASO 6: LEER — Consultar todos los paquetes
# ------------------------------------------------------------
def consultar_paquetes():
    """
    Lee todos los paquetes de la base de datos y los muestra
    en formato de tabla. Usa try-except para errores de BD.
    """
    print("\n" + "─" * 50)
    print("  LISTA DE PAQUETES REGISTRADOS")
    print("─" * 50)

    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        # JOIN para obtener el costo del envío junto con los datos del paquete
        cur.execute("""
            SELECT p.id, p.peso_kg, p.tipo, p.destino, p.remitente,
                   COALESCE(e.costo_total, 0), p.fecha
            FROM paquetes p
            LEFT JOIN envios e ON e.id_paquete = p.id
            ORDER BY p.id DESC
        """)
        filas = cur.fetchall()
        con.close()

        if not filas:
            print("  No hay paquetes registrados aún.")
            return

        # Imprimir encabezado de la tabla
        print(f"\n  {'ID':<5} {'KG':>6} {'TIPO':<13} {'DESTINO':<15} {'REMITENTE':<18} {'COSTO':>12}")
        print("  " + "─" * 75)

        for fila in filas:
            id_, peso, tipo, destino, remitente, costo, fecha = fila
            print(
                f"  {id_:<5} {peso:>5.2f}  {tipo:<13} {destino:<15} "
                f"{remitente:<18} ${costo:>10,.0f}"
            )

        print(f"\n  Total: {len(filas)} paquete(s) registrado(s).")

    except sqlite3.Error as e:
        print(f"  ❌ Error al consultar la base de datos: {e}")


# ------------------------------------------------------------
# PASO 7: ACTUALIZAR — Modificar un paquete existente
# ------------------------------------------------------------
def actualizar_paquete():
    """
    Permite modificar el tipo, destino o remitente de un paquete
    existente, buscándolo por su ID. Recalcula el costo del envío.
    """
    print("\n" + "─" * 50)
    print("  ACTUALIZAR PAQUETE")
    print("─" * 50)

    try:
        # Mostrar lista de paquetes para que el usuario elija
        consultar_paquetes()

        id_str = input("\n  ID del paquete a actualizar: ").strip()
        id_paquete = int(id_str)

        # Buscar el paquete en la BD
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()
        cur.execute("SELECT * FROM paquetes WHERE id = ?", (id_paquete,))
        fila = cur.fetchone()

        if not fila:
            print(f"  ⚠️  No existe un paquete con ID {id_paquete}.")
            con.close()
            return

        id_, peso_kg, tipo_actual, destino_actual, remitente_actual, fecha = fila
        print(f"\n  Paquete actual: {peso_kg} kg | {tipo_actual} | {destino_actual} | {remitente_actual}")
        print("  (Presiona Enter para conservar el valor actual)\n")

        # --- Actualizar tipo ---
        print("  Tipos: 1=Documento  2=Paquetería  3=Carga")
        op_tipo = input(f"  Nuevo tipo (actual: {tipo_actual}): ").strip()
        mapa_tipo = {"1": "Documento", "2": "Paquetería", "3": "Carga"}
        nuevo_tipo = mapa_tipo.get(op_tipo, tipo_actual)

        # --- Actualizar destino ---
        destinos_lista = Destino.mostrar_tabla()
        op_dest = input(f"  Nuevo destino - número (actual: {destino_actual}): ").strip()
        if op_dest:
            idx = int(op_dest) - 1
            if idx < 0 or idx >= len(destinos_lista):
                raise ValueError("Número de destino inválido.")
            nuevo_destino = destinos_lista[idx].nombre
        else:
            nuevo_destino = destino_actual

        # --- Actualizar remitente ---
        nuevo_remitente = input(f"  Nuevo remitente (actual: {remitente_actual}): ").strip()
        if not nuevo_remitente:
            nuevo_remitente = remitente_actual

        # Validar con la clase Paquete
        paquete = Paquete(peso_kg, nuevo_tipo, nuevo_destino, nuevo_remitente, id_paquete)
        paquete.validar()

        # Aplicar la actualización en la BD
        cur.execute("""
            UPDATE paquetes
            SET tipo = ?, destino = ?, remitente = ?
            WHERE id = ?
        """, (nuevo_tipo, nuevo_destino, nuevo_remitente, id_paquete))

        # Recalcular el costo del envío con los nuevos datos
        nuevo_costo = Envio.calcular_costo_estimado(peso_kg, nuevo_tipo, nuevo_destino)
        cur.execute("""
            UPDATE envios SET costo_total = ? WHERE id_paquete = ?
        """, (nuevo_costo, id_paquete))

        con.commit()
        con.close()

        print(f"\n  ✅ Paquete #{id_paquete} actualizado.")
        print(f"     Nuevo costo del envío: ${nuevo_costo:,.0f} COP")

    except ValueError as e:
        print(f"\n  ⚠️  Error de validación: {e}")
    except sqlite3.Error as e:
        print(f"\n  ❌ Error en la base de datos: {e}")
    except Exception as e:
        print(f"\n  ❌ Error inesperado: {e}")


# ------------------------------------------------------------
# PASO 8: ELIMINAR — Borrar un paquete de la BD
# ------------------------------------------------------------
def eliminar_paquete():
    """
    Elimina un paquete y su envío asociado de la base de datos
    tras confirmar con el usuario. Usa try-except para seguridad.
    """
    print("\n" + "─" * 50)
    print("  ELIMINAR PAQUETE")
    print("─" * 50)

    try:
        consultar_paquetes()

        id_str = input("\n  ID del paquete a eliminar: ").strip()
        id_paquete = int(id_str)

        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        # Verificar que el paquete existe antes de eliminar
        cur.execute("SELECT remitente, destino FROM paquetes WHERE id = ?", (id_paquete,))
        fila = cur.fetchone()

        if not fila:
            print(f"  ⚠️  No existe un paquete con ID {id_paquete}.")
            con.close()
            return

        remitente, destino = fila
        confirmar = input(
            f"  ¿Eliminar paquete #{id_paquete} de {remitente} → {destino}? (s/n): "
        ).strip().lower()

        if confirmar != "s":
            print("  ❌ Eliminación cancelada.")
            con.close()
            return

        # Eliminar primero el envío (restricción de clave foránea)
        cur.execute("DELETE FROM envios WHERE id_paquete = ?", (id_paquete,))
        # Luego eliminar el paquete
        cur.execute("DELETE FROM paquetes WHERE id = ?", (id_paquete,))

        con.commit()
        con.close()

        print(f"  ✅ Paquete #{id_paquete} eliminado correctamente.")

    except ValueError as e:
        print(f"\n  ⚠️  Error: {e}")
    except sqlite3.Error as e:
        print(f"\n  ❌ Error en la base de datos: {e}")
    except Exception as e:
        print(f"\n  ❌ Error inesperado: {e}")


# ------------------------------------------------------------
# PASO 9: REPORTE — Generar el manifiesto de carga
# ------------------------------------------------------------
def generar_manifiesto():
    """
    Obtiene todos los paquetes de la BD, crea un objeto Reporte
    y muestra el manifiesto ordenado por peso + estadísticas.
    """
    try:
        con = sqlite3.connect(DB_PATH)
        cur = con.cursor()

        cur.execute("""
            SELECT p.id, p.peso_kg, p.tipo, p.destino,
                   p.remitente, COALESCE(e.costo_total, 0), p.fecha
            FROM paquetes p
            LEFT JOIN envios e ON e.id_paquete = p.id
        """)
        filas = cur.fetchall()
        con.close()

        if not filas:
            print("\n  ⚠️  No hay paquetes para generar el manifiesto.")
            return

        # Convertir las filas a lista de diccionarios para la clase Reporte
        registros = [
            {
                "id":          fila[0],
                "peso_kg":     fila[1],
                "tipo":        fila[2],
                "destino":     fila[3],
                "remitente":   fila[4],
                "costo_total": fila[5],
                "fecha":       fila[6],
            }
            for fila in filas
        ]

        # Crear el objeto Reporte y generar las vistas
        reporte = Reporte(registros)
        reporte.manifiesto_ordenado()
        reporte.resumen_por_tipo()
        reporte.resumen_por_destino()

    except sqlite3.Error as e:
        print(f"  ❌ Error al generar el manifiesto: {e}")
    except Exception as e:
        print(f"  ❌ Error inesperado: {e}")


# ------------------------------------------------------------
# PASO 10: Función para mostrar el menú principal
# ------------------------------------------------------------
def mostrar_menu():
    """Imprime el menú principal de opciones."""
    print("\n" + "=" * 50)
    print("  📦  RUTA-ÓPTIMA — Sistema de Logística")
    print("=" * 50)
    print("  1. Registrar nuevo paquete")
    print("  2. Consultar paquetes")
    print("  3. Actualizar paquete")
    print("  4. Eliminar paquete")
    print("  5. Generar manifiesto de carga")
    print("  6. Ver dashboard analítico  (python dashboard.py)")
    print("  0. Salir")
    print("─" * 50)


# ============================================================
# SECCIÓN C: PUNTO DE ENTRADA PRINCIPAL
# ============================================================

# ------------------------------------------------------------
# PASO 11: Bloque principal
#          if __name__ == "__main__" asegura que este código
#          solo se ejecute cuando corremos main.py directamente,
#          no cuando se importa desde otro módulo.
# ------------------------------------------------------------
if __name__ == "__main__":

    # --- Inicializar el sistema ---
    print("\n🚀 Iniciando Sistema Ruta-Óptima...")

    # Crear la BD y las tablas si no existen (usa os internamente)
    crear_base_de_datos()

    # Precargar datos de ejemplo si la BD está vacía
    precargar_datos_iniciales()

    print(f"✅ Base de datos lista: {DB_PATH}\n")

    # --- Bucle principal del menú ---
    # El while True mantiene el menú activo hasta que el usuario
    # elige la opción 0 (Salir).
    while True:
        mostrar_menu()

        try:
            opcion = input("  Elige una opción: ").strip()

            if opcion == "1":
                registrar_paquete()
                input("\n  Presiona Enter para continuar...")

            elif opcion == "2":
                consultar_paquetes()
                input("\n  Presiona Enter para continuar...")

            elif opcion == "3":
                actualizar_paquete()
                input("\n  Presiona Enter para continuar...")

            elif opcion == "4":
                eliminar_paquete()
                input("\n  Presiona Enter para continuar...")

            elif opcion == "5":
                generar_manifiesto()
                input("\n  Presiona Enter para continuar...")

            elif opcion == "6":
                print("\n  Para ver el dashboard, ejecuta en una terminal:")
                print("  → python3 dashboard.py")
                input("\n  Presiona Enter para continuar...")

            elif opcion == "0":
                print("\n  👋 ¡Hasta luego! Sistema Ruta-Óptima cerrado.\n")
                break   # Sale del bucle while y termina el programa

            else:
                print("  ⚠️  Opción no válida. Escribe un número del 0 al 6.")
                input("\n  Presiona Enter para continuar...")

        except KeyboardInterrupt:
            # Ctrl+C no debe cerrar el programa de golpe
            print("\n\n  (Usa la opción 0 para salir correctamente)")

        except Exception as e:
            # Captura cualquier error inesperado sin colapsar el menú
            print(f"  ❌ Error inesperado en el menú: {e}")
            print("     El sistema sigue funcionando. Intenta de nuevo.")
