# charts/rutas_logisticas.py
# Indicador 8: Principales rutas logísticas → Líneas sobre mapa (Scattergeo)
# Pregunta: ¿Cuáles son los principales corredores logísticos?

import plotly.graph_objects as go
from sqlalchemy import func
from models import Envio, Ciudad

def generar(session):
    resultados = (
        session.query(
            Ciudad.nombre.label("origen_nombre"),
            Ciudad.lat.label("origen_lat"),
            Ciudad.lon.label("origen_lon"),
        )
        .join(Envio, Envio.origen_id == Ciudad.id)
        .group_by(Ciudad.id)
        .all()
    )

    # Top 20 rutas por volumen
    rutas = (
        session.query(
            Envio.origen_id,
            Envio.destino_id,
            func.sum(Envio.cantidad).label("total")
        )
        .group_by(Envio.origen_id, Envio.destino_id)
        .order_by(func.sum(Envio.cantidad).desc())
        .limit(20)
        .all()
    )

    # Mapa de ciudad_id → datos geográficos
    ciudades = session.query(Ciudad).all()
    ciudad_map = {c.id: c for c in ciudades}

    fig = go.Figure()

    max_total = max(r.total for r in rutas)

    for ruta in rutas:
        origen  = ciudad_map[ruta.origen_id]
        destino = ciudad_map[ruta.destino_id]

        # Grosor de línea proporcional al volumen
        ancho = 1 + 5 * (int(ruta.total) / int(max_total))

        fig.add_trace(go.Scattergeo(
            lon  = [float(origen.lon), float(destino.lon)],
            lat  = [float(origen.lat), float(destino.lat)],
            mode = "lines",
            line = dict(width=ancho, color="#EF553B"),
            opacity = 0.6,
            name = f"{origen.nombre} → {destino.nombre}",
            hovertemplate = (
                f"<b>{origen.nombre} → {destino.nombre}</b><br>"
                f"Volumen: {int(ruta.total):,} unidades<extra></extra>"
            )
        ))

    # Puntos en cada ciudad
    lats   = [float(c.lat)    for c in ciudades]
    lons   = [float(c.lon)    for c in ciudades]
    nombres = [c.nombre       for c in ciudades]

    fig.add_trace(go.Scattergeo(
        lat  = lats,
        lon  = lons,
        mode = "markers+text",
        text = nombres,
        textposition = "top right",
        marker = dict(size=6, color="#636EFA"),
        name   = "Ciudades",
        hovertemplate = "<b>%{text}</b><extra></extra>",
    ))

    fig.update_layout(
        title = "8. Principales Rutas Logísticas",
        geo   = dict(
            showland      = True,
            landcolor     = "#e8e8e8",
            showocean     = True,
            oceancolor    = "#cce5ff",
            showframe     = False,
            projection_type = "natural earth",
        ),
        showlegend    = False,
        margin        = dict(l=0, r=0, t=40, b=0),
        paper_bgcolor = "rgba(0,0,0,0)",
    )

    return fig