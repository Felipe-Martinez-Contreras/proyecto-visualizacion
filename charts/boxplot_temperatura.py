# charts/boxplot_temperatura.py
# Indicador 5: Distribución de temperatura por categoría → Boxplot
# Pregunta: ¿Qué categorías de productos están expuestas a condiciones más extremas?

import plotly.graph_objects as go
from models import Sensor, Ciudad, Envio, Producto

def generar(session):
    # Relacionar temperaturas de sensores con categorías de productos
    # a través de la ciudad donde se realizaron envíos
    resultados = (
        session.query(
            Producto.categoria,
            Sensor.temperatura
        )
        .join(Ciudad,   Ciudad.id   == Sensor.ciudad_id)
        .join(Envio,    Envio.origen_id == Ciudad.id)
        .join(Producto, Producto.id == Envio.producto_id)
        .all()
    )

    # Agrupar temperaturas por categoría
    categorias_dict = {}
    for r in resultados:
        cat = r.categoria
        if cat not in categorias_dict:
            categorias_dict[cat] = []
        categorias_dict[cat].append(float(r.temperatura))

    # Paleta de colores por categoría
    colores = ["#636EFA","#EF553B","#00CC96","#AB63FA","#FFA15A"]

    fig = go.Figure()
    for i, (categoria, temps) in enumerate(categorias_dict.items()):
        fig.add_trace(go.Box(
            y              = temps,
            name           = categoria,
            marker_color   = colores[i % len(colores)],
            boxmean        = True,   # muestra la media además de la mediana
            hovertemplate  = (
                "Categoría: <b>" + categoria + "</b><br>"
                "Temperatura: %{y:.1f}°C<extra></extra>"
            )
        ))

    fig.update_layout(
        title         = "5. Distribución de Temperatura por Categoría (Boxplot)",
        yaxis_title   = "Temperatura (°C)",
        xaxis_title   = "Categoría de Producto",
        showlegend    = False,
        margin        = dict(l=0, r=0, t=40, b=40),
        paper_bgcolor = "rgba(0,0,0,0)",
        plot_bgcolor  = "rgba(0,0,0,0)",
    )

    return fig