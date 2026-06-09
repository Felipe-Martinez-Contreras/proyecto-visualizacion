# app.py
# Backend Flask: configura rutas y genera los gráficos Plotly en JSON
# para ser consumidos directamente por Plotly.js en el frontend.

import plotly.io as pio
from flask import Flask, render_template

from database import SessionLocal, engine, Base
from models import *  # noqa: asegura que los modelos estén registrados

# Importar cada módulo de gráfico
from charts.mapa_ventas          import generar as mapa_ventas
from charts.sankey_flujo         import generar as sankey_flujo
from charts.scatter_precio_vol   import generar as scatter_precio_vol
from charts.heatmap_contaminacion import generar as heatmap_contaminacion
from charts.boxplot_temperatura  import generar as boxplot_temperatura
from charts.candlestick_precios  import generar as candlestick_precios
from charts.scatter_sensores     import generar as scatter_sensores
from charts.rutas_logisticas     import generar as rutas_logisticas

# ── Configuración Flask ───────────────────────────────────────────────────────
app = Flask(__name__)

# ── Ruta principal ────────────────────────────────────────────────────────────
@app.route("/")
def dashboard():
    """
    Genera todos los gráficos Plotly, los serializa a JSON
    y los pasa al template index.html para renderizado con Plotly.js.
    """
    session = SessionLocal()

    try:
        # Generar cada figura Plotly
        figuras = {
            "mapa_ventas"          : mapa_ventas(session),
            "sankey_flujo"         : sankey_flujo(session),
            "scatter_precio_vol"   : scatter_precio_vol(session),
            "heatmap_contaminacion": heatmap_contaminacion(session),
            "boxplot_temperatura"  : boxplot_temperatura(session),
            "candlestick_precios"  : candlestick_precios(session),
            "scatter_sensores"     : scatter_sensores(session),
            "rutas_logisticas"     : rutas_logisticas(session),
        }

        # Serializar cada figura a JSON usando plotly.io
        # Esto evita procesamiento pesado en el cliente
        graficos_json = {
            nombre: pio.to_json(fig)
            for nombre, fig in figuras.items()
        }

    finally:
        session.close()

    return render_template("index.html", graficos=graficos_json)


# ── Punto de entrada ──────────────────────────────────────────────────────────
if __name__ == "__main__":
    # Crear tablas si no existen (por si se omitió seed.py)
    Base.metadata.create_all(engine)
    app.run(debug=True)