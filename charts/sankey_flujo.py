# charts/sankey_flujo.py
# Indicador 2: Flujo logístico por categoría → Diagrama Sankey
# Pregunta: ¿Qué categorías dominan ciertas rutas origen→destino?

import plotly.graph_objects as go
from sqlalchemy import func
from models import Envio, Ciudad, Producto

def generar(session):
    resultados = (
        session.query(
            Ciudad.nombre.label("origen"),
            Producto.categoria,
            func.sum(Envio.cantidad).label("total")
        )
        .join(Ciudad,   Ciudad.id   == Envio.origen_id)
        .join(Producto, Producto.id == Envio.producto_id)
        .group_by(Ciudad.nombre, Producto.categoria)
        .order_by(func.sum(Envio.cantidad).desc())
        .limit(40)   # top 40 flujos para no saturar el diagrama
        .all()
    )

    # Construir nodos únicos
    nodos = []
    for r in resultados:
        if r.origen    not in nodos: nodos.append(r.origen)
        if r.categoria not in nodos: nodos.append(r.categoria)

    idx = {n: i for i, n in enumerate(nodos)}

    sources = [idx[r.origen]    for r in resultados]
    targets = [idx[r.categoria] for r in resultados]
    values  = [int(r.total)     for r in resultados]

    # Paleta de colores por nodo
    colores = ["#636EFA","#EF553B","#00CC96","#AB63FA",
               "#FFA15A","#19D3F3","#FF6692","#B6E880"] * 10

    fig = go.Figure(go.Sankey(
        node = dict(
            pad       = 15,
            thickness = 20,
            label     = nodos,
            color     = colores[:len(nodos)],
        ),
        link = dict(
            source = sources,
            target = targets,
            value  = values,
        )
    ))

    fig.update_layout(
        title         = "2. Flujo Logístico por Categoría (Sankey)",
        margin        = dict(l=0, r=0, t=40, b=0),
        paper_bgcolor = "rgba(0,0,0,0)",
    )

    return fig