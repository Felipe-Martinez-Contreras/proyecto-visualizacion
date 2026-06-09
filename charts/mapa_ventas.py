# charts/mapa_ventas.py
# Indicador 1: Ventas totales por país → Choropleth Map
# Pregunta: ¿Qué países concentran más actividad de envíos?

import plotly.graph_objects as go
from sqlalchemy import func
from models import Envio, Ciudad, Pais

def generar(session):
    # Suma de cantidades agrupada por país
    resultados = (
        session.query(
            Pais.nombre,
            Pais.iso3,
            func.sum(Envio.cantidad).label("total")
        )
        .join(Ciudad, Ciudad.pais_id == Pais.id)
        .join(Envio,  Envio.origen_id == Ciudad.id)
        .group_by(Pais.id)
        .all()
    )

    nombres = [r.nombre for r in resultados]
    iso3    = [r.iso3   for r in resultados]
    totales = [r.total  for r in resultados]

    fig = go.Figure(go.Choropleth(
        locations      = iso3,
        z              = totales,
        text           = nombres,
        colorscale     = "Blues",
        colorbar_title = "Unidades enviadas",
        marker_line_color = "white",
    ))

    fig.update_layout(
        title       = "1. Ventas por País (volumen de envíos)",
        geo         = dict(showframe=False, projection_type="natural earth"),
        margin      = dict(l=0, r=0, t=40, b=0),
        paper_bgcolor = "rgba(0,0,0,0)",
        plot_bgcolor  = "rgba(0,0,0,0)",
    )

    return fig