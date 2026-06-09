# seed.py
# Genera datos coherentes para los años 2024 y 2025.
# Ejecutar UNA sola vez: python seed.py

import random
from datetime import date, timedelta
from database import engine, SessionLocal, Base
from models import Pais, Ciudad, Producto, Sensor, Envio, PrecioHistorico

# ── Recrear todas las tablas ──────────────────────────────────────────────────
Base.metadata.drop_all(engine)
Base.metadata.create_all(engine)

session = SessionLocal()
random.seed(42)

# ── 1. PAÍSES ─────────────────────────────────────────────────────────────────
paises_data = [
    ("Chile",      "CHL"),
    ("Argentina",  "ARG"),
    ("Brasil",     "BRA"),
    ("Colombia",   "COL"),
    ("Perú",       "PER"),
    ("México",     "MEX"),
    ("España",     "ESP"),
    ("Alemania",   "DEU"),
]
paises = [Pais(nombre=n, iso3=c) for n, c in paises_data]
session.add_all(paises)
session.flush()  # genera los IDs sin hacer commit

# ── 2. CIUDADES (2 por país) ───────────────────────────────────────────────────
ciudades_data = [
    # (nombre,          pais_idx, lat,     lon)
    ("Santiago",        0, -33.45, -70.67),
    ("Valparaíso",      0, -33.05, -71.62),
    ("Buenos Aires",    1, -34.61, -58.38),
    ("Córdoba",         1, -31.42, -64.18),
    ("São Paulo",       2, -23.55, -46.63),
    ("Río de Janeiro",  2, -22.91, -43.17),
    ("Bogotá",          3,   4.71, -74.07),
    ("Medellín",        3,   6.25, -75.56),
    ("Lima",            4, -12.05, -77.04),
    ("Arequipa",        4, -16.40, -71.54),
    ("Ciudad de México",5,  19.43, -99.13),
    ("Guadalajara",     5,  20.66,-103.35),
    ("Madrid",          6,  40.42,  -3.70),
    ("Barcelona",       6,  41.39,   2.15),
    ("Berlín",          7,  52.52,  13.40),
    ("Múnich",          7,  48.14,  11.58),
]
ciudades = []
for nombre, pais_idx, lat, lon in ciudades_data:
    c = Ciudad(nombre=nombre, pais_id=paises[pais_idx].id, lat=lat, lon=lon)
    ciudades.append(c)
session.add_all(ciudades)
session.flush()

# ── 3. PRODUCTOS ──────────────────────────────────────────────────────────────
productos_data = [
    ("Laptop Pro",      "Electrónica"),
    ("Smartphone X",    "Electrónica"),
    ("Camiseta Algodón","Textil"),
    ("Jeans Premium",   "Textil"),
    ("Silla Ergonómica","Muebles"),
    ("Escritorio OAK",  "Muebles"),
    ("Arroz Integral",  "Alimentos"),
    ("Aceite de Oliva", "Alimentos"),
    ("Paracetamol 500", "Farmacia"),
    ("Vitamina C 1g",   "Farmacia"),
]
productos = [Producto(nombre=n, categoria=c) for n, c in productos_data]
session.add_all(productos)
session.flush()

# ── 4. SENSORES (lecturas mensuales 2024-2025 por ciudad) ─────────────────────
# Cada ciudad tiene una lectura por mes → 24 meses × 16 ciudades = 384 registros

# Parámetros base por país para coherencia geográfica
params_pais = {
    #          temp_base  hum_base  cont_base
    "CHL":    (15,        60,       25),
    "ARG":    (18,        55,       30),
    "BRA":    (27,        75,       45),
    "COL":    (22,        70,       40),
    "PER":    (20,        65,       35),
    "MEX":    (24,        60,       50),
    "ESP":    (17,        50,       20),
    "DEU":    (10,        65,       15),
}

sensores = []
for ciudad in ciudades:
    iso3 = next(p.iso3 for p in paises if p.id == ciudad.pais_id)
    t_base, h_base, c_base = params_pais[iso3]

    for anio in [2024, 2025]:
        for mes in range(1, 13):
            # Variación estacional simple
            variacion_temp = 5 * (1 if mes in [12, 1, 2] else -1)
            s = Sensor(
                ciudad_id     = ciudad.id,
                fecha         = date(anio, mes, 15),
                temperatura   = round(t_base + variacion_temp + random.uniform(-3, 3), 2),
                humedad       = round(h_base + random.uniform(-10, 10), 2),
                contaminacion = round(c_base + random.uniform(-8, 8), 2),
            )
            sensores.append(s)

session.add_all(sensores)
session.flush()

# ── 5. ENVÍOS (2024-2025) ─────────────────────────────────────────────────────
# ~400 envíos distribuidos aleatoriamente entre ciudades y productos
envios = []
ciudad_ids   = [c.id for c in ciudades]
producto_ids = [p.id for p in productos]

for _ in range(400):
    origen_id  = random.choice(ciudad_ids)
    destino_id = random.choice([cid for cid in ciudad_ids if cid != origen_id])
    e = Envio(
        origen_id   = origen_id,
        destino_id  = destino_id,
        producto_id = random.choice(producto_ids),
        cantidad    = random.randint(10, 500),
    )
    envios.append(e)

session.add_all(envios)
session.flush()

# ── 6. PRECIOS HISTÓRICOS (mensual por producto, 2024-2025) ───────────────────
# Simula movimiento de precios tipo candlestick coherente

precios_base = {
    "Laptop Pro":       1200, "Smartphone X":    800,
    "Camiseta Algodón":   25, "Jeans Premium":    80,
    "Silla Ergonómica":  250, "Escritorio OAK":  350,
    "Arroz Integral":      3, "Aceite de Oliva":   8,
    "Paracetamol 500":     5, "Vitamina C 1g":     7,
}

precios = []
for producto in productos:
    precio_actual = precios_base[producto.nombre]

    for anio in [2024, 2025]:
        for mes in range(1, 13):
            # Movimiento aleatorio del precio mensual
            variacion = random.uniform(-0.05, 0.07)  # ±5-7%
            open_p  = round(precio_actual, 2)
            close_p = round(precio_actual * (1 + variacion), 2)
            high_p  = round(max(open_p, close_p) * random.uniform(1.01, 1.05), 2)
            low_p   = round(min(open_p, close_p) * random.uniform(0.95, 0.99), 2)

            ph = PrecioHistorico(
                producto_id = producto.id,
                fecha       = date(anio, mes, 1),
                open        = open_p,
                high        = high_p,
                low         = low_p,
                close       = close_p,
            )
            precios.append(ph)
            precio_actual = close_p  # el precio siguiente parte desde el cierre

session.add_all(precios)
session.commit()
session.close()

print("✅ Base de datos creada con datos 2024-2025.")
print(f"   Países:             {len(paises)}")
print(f"   Ciudades:           {len(ciudades)}")
print(f"   Productos:          {len(productos)}")
print(f"   Sensores:           {len(sensores)}")
print(f"   Envíos:             {len(envios)}")
print(f"   Precios históricos: {len(precios)}")