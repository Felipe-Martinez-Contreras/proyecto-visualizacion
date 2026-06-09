# charts/heatmap_contaminacion.py
# Indicador 4: Contaminación por país → Heatmap (país × mes)
# Pregunta: ¿Qué países tienen mayor contaminación promedio?

import plotly.graph_objects as go
from sqlalchemy import func, extract
from models import Sensor, Ciudad, Pais

def generar(session):
    resultados = (
        session.query(
            Pais.nombre,
            extract("month", Sensor.fecha).label("mes"),
            func.avg(Sensor.contaminacion).label("cont_avg")
        )
        .join(Ciudad, Ciudad.id     == Sensor.ciudad_id)
        .join(Pais,   Pais.id       == Ciudad.pais_id)
        .group_by(Pais.nombre, extract("month", Sensor.fecha))
        .order_by(Pais.nombre)
        .all()
    )

    # Construir matriz: filas = países, columnas = meses
    paises_unicos = sorted(set(r.nombre for r in resultados))
    meses_labels  = ["Ene","Feb","Mar","Abr","May","Jun",
                     "Jul","Ago","Sep","Oct","Nov","Dic"]

    # Inicializar matriz con ceros
    matriz = {p: [0.0] * 12 for p in paises_unicos}
    for r in resultados:
        mes_idx = int(r.mes) - 1
        matriz[r.nombre][mes_idx] = round(float(r.cont_avg), 2)

    z_values = [matriz[p] for p in paises_unicos]

    fig = go.Figure(go.Heatmap(
        z              = z_values,
        x              = meses_labels,
        y              = paises_unicos,
        colorscale     = "YlOrRd",
        colorbar_title = "Contaminación",
        hovertemplate  = (
            "País: <b>%{y}</b><br>"
            "Mes: %{x}<br>"
            "Contaminación promedio: %{z:.2f}<extra></extra>"
        )
    ))

    fig.update_layout(
        title         = "4. Contaminación Promedio por País y Mes (Heatmap)",
        xaxis_title   = "Mes",
        yaxis_title   = "País",
        margin        = dict(l=0, r=0, t=40, b=40),
        paper_bgcolor = "rgba(0,0,0,0)",
        plot_bgcolor  = "rgba(0,0,0,0)",
    )

    return fig