# charts/scatter_precio_vol.py
# Indicador 3: Precio vs Volumen de envíos → Scatter 3D
# Pregunta: ¿Los productos más caros se envían menos?

import plotly.graph_objects as go
from sqlalchemy import func
from models import Envio, Producto, PrecioHistorico

def generar(session):
    # Precio promedio de cierre por producto
    precios = (
        session.query(
            PrecioHistorico.producto_id,
            func.avg(PrecioHistorico.close).label("precio_avg")
        )
        .group_by(PrecioHistorico.producto_id)
        .all()
    )

    # Volumen total de envíos por producto
    volumenes = (
        session.query(
            Envio.producto_id,
            func.sum(Envio.cantidad).label("volumen"),
            func.count(Envio.id).label("num_envios")
        )
        .group_by(Envio.producto_id)
        .all()
    )

    precio_map  = {r.producto_id: float(r.precio_avg)  for r in precios}
    volumen_map = {r.producto_id: int(r.volumen)        for r in volumenes}
    envios_map  = {r.producto_id: int(r.num_envios)     for r in volumenes}

    productos = session.query(Producto).all()

    nombres    = []
    categorias = []
    x_precio   = []
    y_volumen  = []
    z_envios   = []

    for p in productos:
        if p.id in precio_map and p.id in volumen_map:
            nombres.append(p.nombre)
            categorias.append(p.categoria)
            x_precio.append(precio_map[p.id])
            y_volumen.append(volumen_map[p.id])
            z_envios.append(envios_map[p.id])

    fig = go.Figure(go.Scatter3d(
        x    = x_precio,
        y    = y_volumen,
        z    = z_envios,
        mode = "markers+text",
        text = nombres,
        textposition = "top center",
        marker = dict(
            size  = 10,
            color = x_precio,
            colorscale   = "Viridis",
            colorbar     = dict(title="Precio USD"),
            showscale    = True,
        ),
        hovertemplate = (
            "<b>%{text}</b><br>"
            "Precio promedio: $%{x:,.2f}<br>"
            "Volumen total:   %{y:,}<br>"
            "Nº envíos:       %{z}<extra></extra>"
        )
    ))

    fig.update_layout(
        title  = "3. Precio vs Volumen de Envíos (Scatter 3D)",
        scene  = dict(
            xaxis_title = "Precio Promedio (USD)",
            yaxis_title = "Volumen Total",
            zaxis_title = "Nº de Envíos",
        ),
        margin        = dict(l=0, r=0, t=40, b=0),
        paper_bgcolor = "rgba(0,0,0,0)",
    )

    return fig