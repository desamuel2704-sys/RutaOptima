# ============================================================
# ARCHIVO: datos.py
# PROPÓSITO: Contiene todos los datos iniciales del sistema.
#            Los demás módulos importan estos datos para
#            poblar la base de datos al arrancar por primera vez.
# ============================================================

# ------------------------------------------------------------
# PASO 1: Definir los destinos disponibles con sus tarifas base
#         Cada destino tiene:
#           - nombre: ciudad de destino
#           - tarifa_base: precio fijo por cualquier envío (COP)
#           - tarifa_kg: precio adicional por cada kilogramo
# ------------------------------------------------------------
DESTINOS_INICIALES = [
    {"nombre": "Bogotá",       "tarifa_base": 8000,  "tarifa_kg": 1200},
    {"nombre": "Medellín",     "tarifa_base": 10000, "tarifa_kg": 1500},
    {"nombre": "Cali",         "tarifa_base": 11000, "tarifa_kg": 1400},
    {"nombre": "Barranquilla", "tarifa_base": 13000, "tarifa_kg": 1800},
    {"nombre": "Cartagena",    "tarifa_base": 14000, "tarifa_kg": 2000},
    {"nombre": "Bucaramanga",  "tarifa_base": 9000,  "tarifa_kg": 1300},
    {"nombre": "Cúcuta",       "tarifa_base": 7000,  "tarifa_kg": 1100},
    {"nombre": "Manizales",    "tarifa_base": 10500, "tarifa_kg": 1600},
]

# ------------------------------------------------------------
# PASO 2: Definir los tipos de paquete válidos y sus
#         multiplicadores de precio.
#         - Documento: paquetes livianos, precio base
#         - Paquetería: paquetes medianos, 20% más caro
#         - Carga: paquetes pesados, 50% más caro
# ------------------------------------------------------------
TIPOS_PAQUETE = {
    "Documento":   {"multiplicador": 1.0,  "peso_max_kg": 1.0},
    "Paquetería":  {"multiplicador": 1.2,  "peso_max_kg": 30.0},
    "Carga":       {"multiplicador": 1.5,  "peso_max_kg": 1000.0},
}

# ------------------------------------------------------------
# PASO 3: Paquetes de ejemplo para precargar la base de datos
#         y poder hacer pruebas desde el primer arranque.
#         Formato: peso_kg, tipo, destino, remitente
# ------------------------------------------------------------
PAQUETES_INICIALES = [
    {"peso_kg": 0.5,  "tipo": "Documento",  "destino": "Bogotá",       "remitente": "Ana Torres"},
    {"peso_kg": 3.2,  "tipo": "Paquetería", "destino": "Medellín",     "remitente": "Luis Pérez"},
    {"peso_kg": 12.0, "tipo": "Carga",      "destino": "Cali",         "remitente": "Cargo S.A."},
    {"peso_kg": 0.3,  "tipo": "Documento",  "destino": "Bucaramanga",  "remitente": "María Gómez"},
    {"peso_kg": 7.5,  "tipo": "Paquetería", "destino": "Barranquilla", "remitente": "Pedro Ruiz"},
    {"peso_kg": 25.0, "tipo": "Carga",      "destino": "Cartagena",    "remitente": "Industrias XY"},
    {"peso_kg": 1.8,  "tipo": "Paquetería", "destino": "Cúcuta",       "remitente": "Sofía León"},
    {"peso_kg": 0.8,  "tipo": "Documento",  "destino": "Manizales",    "remitente": "Jorge Castro"},
]
