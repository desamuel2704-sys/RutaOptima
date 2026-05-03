
# ------------------------------------------------------------
# PASO 1: Importar las librerías necesarias
#         - sqlite3:     para leer la base de datos
#         - matplotlib:  para crear las gráficas
#         - os:          para verificar que la BD exista
# ------------------------------------------------------------
import sqlite3
import os
import sys

try:
    import matplotlib.pyplot as plt
    import matplotlib.patches as mpatches
    from matplotlib.gridspec import GridSpec
except ImportError:
    print("❌ matplotlib no está instalado.")
    print("   Ejecuta en la terminal: pip install matplotlib")
    sys.exit(1)


# ------------------------------------------------------------
# PASO 2: Verificar que la base de datos exista
#         Si no existe, el usuario debe correr main.py primero.
# ------------------------------------------------------------
DB_PATH = "logistica.db"

if not os.path.exists(DB_PATH):
    print(f"❌ No se encontró '{DB_PATH}'.")
    print("   Primero ejecuta 'python main.py' para crear la base de datos.")
    sys.exit(1)


# ------------------------------------------------------------
# PASO 3: Función para conectar a la BD y ejecutar consultas.
#         Encapsulamos la conexión en una función para no
#         repetir el mismo código en cada gráfica.
# ------------------------------------------------------------
def consultar(sql: str) -> list:
    """
    Ejecuta una consulta SQL en logistica.db y retorna los resultados.
    
    Args:
        sql (str): Consulta SQL a ejecutar.
    
    Returns:
        list: Lista de tuplas con los resultados.
    """
    con = sqlite3.connect(DB_PATH)
    cur = con.cursor()
    cur.execute(sql)
    resultados = cur.fetchall()
    con.close()
    return resultados


# ------------------------------------------------------------
# PASO 4: Obtener los datos necesarios para cada gráfica.
#         Cada consulta SQL agrupa o suma los datos de la BD.
# ------------------------------------------------------------

# --- Datos para GRÁFICA 1: Cantidad de paquetes por tipo ---
datos_tipo = consultar("""
    SELECT tipo, COUNT(*) AS cantidad
    FROM paquetes
    GROUP BY tipo
    ORDER BY cantidad DESC
""")

# --- Datos para GRÁFICA 2: Costo total por destino ---
datos_destino = consultar("""
    SELECT p.destino, ROUND(SUM(e.costo_total), 0) AS total
    FROM envios e
    JOIN paquetes p ON e.id_paquete = p.id
    GROUP BY p.destino
    ORDER BY total DESC
""")

# --- Datos para GRÁFICA 3: Peso promedio por tipo ---
datos_peso_tipo = consultar("""
    SELECT tipo, ROUND(AVG(peso_kg), 2) AS promedio_kg
    FROM paquetes
    GROUP BY tipo
    ORDER BY promedio_kg DESC
""")

# --- Datos para GRÁFICA 4: Cantidad de paquetes por destino ---
datos_destino_cantidad = consultar("""
    SELECT destino, COUNT(*) AS total
    FROM paquetes
    GROUP BY destino
    ORDER BY total DESC
""")

# Verificar que haya datos antes de graficar
if not datos_tipo:
    print("⚠️  La base de datos está vacía. Registra paquetes en main.py primero.")
    sys.exit(0)


# ------------------------------------------------------------
# PASO 5: Configurar el estilo visual del dashboard.
#         Usamos una paleta de colores moderna y coherente.
# ------------------------------------------------------------
COLORES_TIPO    = ["#4C72B0", "#DD8452", "#55A868"]   # Azul, naranja, verde
COLORES_BARRA   = ["#4C72B0", "#55A868", "#DD8452", "#C44E52",
                   "#8172B2", "#937860", "#DA8BC3", "#8C8C8C"]
FONDO           = "#F8F9FA"
COLOR_TEXTO     = "#2D3436"

plt.rcParams.update({
    "font.family":    "DejaVu Sans",
    "font.size":      10,
    "axes.titlesize": 12,
    "axes.titleweight": "bold",
    "axes.facecolor": FONDO,
    "figure.facecolor": "white",
    "axes.spines.top":    False,
    "axes.spines.right":  False,
    "axes.grid":      True,
    "grid.alpha":     0.4,
    "grid.linestyle": "--",
})


# ------------------------------------------------------------
# PASO 6: Crear el lienzo principal con 4 subgráficas.
#         GridSpec divide la figura en una cuadrícula 2×2.
# ------------------------------------------------------------
fig = plt.figure(figsize=(14, 9))
fig.suptitle(
    "📦 Dashboard Analítico — Ruta-Óptima Logística",
    fontsize=16, fontweight="bold", color=COLOR_TEXTO, y=0.98
)

gs = GridSpec(2, 2, figure=fig, hspace=0.45, wspace=0.35)

ax1 = fig.add_subplot(gs[0, 0])   # Arriba izquierda
ax2 = fig.add_subplot(gs[0, 1])   # Arriba derecha
ax3 = fig.add_subplot(gs[1, 0])   # Abajo izquierda
ax4 = fig.add_subplot(gs[1, 1])   # Abajo derecha


# ------------------------------------------------------------
# PASO 7 — GRÁFICA 1: Dona — Cantidad de paquetes por tipo
#          Muestra la proporción de cada tipo de paquete.
#          Incluye filtro visual: los wedges se separan
#          ligeramente para destacar cada segmento.
# ------------------------------------------------------------
tipos_g1    = [row[0] for row in datos_tipo]
cantidades  = [row[1] for row in datos_tipo]
explotar    = [0.05] * len(tipos_g1)   # Separa cada sector 5%

wedges, texts, autotexts = ax1.pie(
    cantidades,
    labels=tipos_g1,
    autopct="%1.1f%%",
    colors=COLORES_TIPO[:len(tipos_g1)],
    explode=explotar,
    startangle=90,
    wedgeprops={"edgecolor": "white", "linewidth": 2},
)
for at in autotexts:
    at.set_fontsize(9)
    at.set_color("white")
    at.set_fontweight("bold")

ax1.set_title("Gráfica 1 — Paquetes por tipo")
# Añadir leyenda con cantidades reales
leyenda = [
    mpatches.Patch(color=COLORES_TIPO[i], label=f"{tipos_g1[i]}: {cantidades[i]}")
    for i in range(len(tipos_g1))
]
ax1.legend(handles=leyenda, loc="lower center",
           bbox_to_anchor=(0.5, -0.12), ncol=len(tipos_g1), fontsize=8)


# ------------------------------------------------------------
# PASO 8 — GRÁFICA 2: Barras horizontales — Costo total por destino
#          Las barras horizontales son mejores para nombres largos.
#          Incluye los valores en pesos al final de cada barra.
# ------------------------------------------------------------
if datos_destino:
    destinos_g2 = [row[0] for row in datos_destino]
    costos_g2   = [row[1] for row in datos_destino]

    bars = ax2.barh(
        destinos_g2, costos_g2,
        color=COLORES_BARRA[:len(destinos_g2)],
        edgecolor="white", linewidth=0.8, height=0.65
    )
    # Poner el valor al final de cada barra
    for bar, costo in zip(bars, costos_g2):
        ax2.text(
            bar.get_width() + max(costos_g2) * 0.01,
            bar.get_y() + bar.get_height() / 2,
            f"${costo:,.0f}",
            va="center", fontsize=8, color=COLOR_TEXTO
        )
    ax2.set_xlabel("Costo total (COP)")
    ax2.set_title("Gráfica 2 — Costo total por destino")
    ax2.invert_yaxis()  # El destino más costoso queda arriba
    ax2.xaxis.set_major_formatter(
        plt.FuncFormatter(lambda x, _: f"${x/1000:.0f}K")
    )
else:
    ax2.text(0.5, 0.5, "Sin datos de envíos", ha="center", va="center",
             transform=ax2.transAxes, color="gray")
    ax2.set_title("Gráfica 2 — Costo total por destino")


# ------------------------------------------------------------
# PASO 9 — GRÁFICA 3: Barras verticales — Peso promedio por tipo
#          Muestra el promedio de kg según el tipo de paquete.
#          Las líneas horizontales de la grilla ayudan a leer
#          los valores exactos.
# ------------------------------------------------------------
tipos_g3  = [row[0] for row in datos_peso_tipo]
promedios = [row[1] for row in datos_peso_tipo]

bars3 = ax3.bar(
    tipos_g3, promedios,
    color=COLORES_TIPO[:len(tipos_g3)],
    edgecolor="white", linewidth=0.8, width=0.5
)
# Mostrar el valor encima de cada barra
for bar, prom in zip(bars3, promedios):
    ax3.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.3,
        f"{prom} kg",
        ha="center", va="bottom", fontsize=9, fontweight="bold"
    )
ax3.set_ylabel("Promedio kg")
ax3.set_title("Gráfica 3 — Peso promedio por tipo")
ax3.set_ylim(0, max(promedios) * 1.25)


# ------------------------------------------------------------
# PASO 10 — GRÁFICA 4: Barras — Cantidad de paquetes por destino
#           Muestra cuántos paquetes van a cada ciudad.
#           El eje x muestra los destinos; el eje y la cantidad.
# ------------------------------------------------------------
destinos_g4 = [row[0] for row in datos_destino_cantidad]
cantidad_g4 = [row[1] for row in datos_destino_cantidad]

bars4 = ax4.bar(
    destinos_g4, cantidad_g4,
    color=COLORES_BARRA[:len(destinos_g4)],
    edgecolor="white", linewidth=0.8, width=0.6
)
for bar, cant in zip(bars4, cantidad_g4):
    ax4.text(
        bar.get_x() + bar.get_width() / 2,
        bar.get_height() + 0.05,
        str(cant),
        ha="center", va="bottom", fontsize=9, fontweight="bold"
    )
ax4.set_ylabel("Cantidad de paquetes")
ax4.set_title("Gráfica 4 — Paquetes por destino")
ax4.tick_params(axis="x", rotation=35)
ax4.set_ylim(0, max(cantidad_g4) * 1.25)


# ------------------------------------------------------------
# PASO 11: Guardar el dashboard como imagen PNG y mostrarlo.
#          Se guarda en la misma carpeta del proyecto.
# ------------------------------------------------------------
RUTA_IMAGEN = "dashboard_ruta_optima.png"
plt.savefig(RUTA_IMAGEN, dpi=150, bbox_inches="tight")
print(f"\n✅ Dashboard guardado como '{RUTA_IMAGEN}'")
print("   Abriendo ventana de visualización...\n")

plt.show()  # Abre la ventana interactiva con las 4 gráficas
