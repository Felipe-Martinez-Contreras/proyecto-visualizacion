# charts/scatter_sensores.py
# Indicador 7: Sensores por ciudad y país → Scatter (temperatura vs humedad)
# Pregunta: ¿Hay patrones ambientales según el país?

import plotly.graph_objects as go
from models import Sensor, Ciudad, Pais

def generar(session):
    resultados = (
        session.query(
            Pais.nombre.label("pais"),
            Ciudad.nombre.label("ciudad"),
            Sensor.temperatura,
            Sensor.humedad,
            Sensor.contaminacion,
        )
        .join(Ciudad, Ciudad.id  == Sensor.ciudad_id)
        .join(Pais,   Pais.id    == Ciudad.pais_id)
        .all()
    )

    # Agrupar por país
    paises_dict = {}
    for r in resultados:
        if r.pais not in paises_dict:
            paises_dict[r.pais] = {
                "ciudad": [], "temp": [], "hum": [], "cont": []
            }
        paises_dict[r.pais]["ciudad"].append(r.ciudad)
        paises_dict[r.pais]["temp"].append(float(r.temperatura))
        paises_dict[r.pais]["hum"].append(float(r.humedad))
        paises_dict[r.pais]["cont"].append(float(r.contaminacion))

    colores = ["#636EFA","#EF553B","#00CC96","#AB63FA",
               "#FFA15A","#19D3F3","#FF6692","#B6E880"]

    fig = go.Figure()
    for i, (pais, datos) in enumerate(paises_dict.items()):
        fig.add_trace(go.Scatter(
            x    = datos["temp"],
            y    = datos["hum"],
            mode = "markers",
            name = pais,
            marker = dict(
                size  = [c / 3 for c in datos["cont"]],  # tamaño = contaminación
                color = colores[i % len(colores)],
                opacity = 0.7,
                line    = dict(width=1, color="white"),
            ),
            text = datos["ciudad"],
            hovertemplate = (
                "<b>%{text}</b> (%{fullData.name})<br>"
                "Temperatura: %{x:.1f}°C<br>"
                "Humedad:     %{y:.1f}%<extra></extra>"
            )
        ))

    fig.update_layout(
        title         = "7. Temperatura vs Humedad por País (tamaño = contaminación)",
        xaxis_title   = "Temperatura (°C)",
        yaxis_title   = "Humedad (%)",
        margin        = dict(l=0, r=0, t=40, b=40),
        paper_bgcolor = "rgba(0,0,0,0)",
        plot_bgcolor  = "rgba(0,0,0,0)",
        legend        = dict(orientation="h", y=-0.2),
    )

    return fig