# charts/candlestick_precios.py
# Indicador 6: Evolución de precios por producto → Candlestick
# Pregunta: ¿Cómo evolucionan los precios a lo largo del tiempo?

import plotly.graph_objects as go
from models import PrecioHistorico, Producto

def generar(session):
    productos = session.query(Producto).all()

    fig = go.Figure()

    for producto in productos:
        registros = (
            session.query(PrecioHistorico)
            .filter(PrecioHistorico.producto_id == producto.id)
            .order_by(PrecioHistorico.fecha)
            .all()
        )

        if not registros:
            continue

        fechas  = [r.fecha.strftime("%Y-%m-%d") for r in registros]
        opens   = [float(r.open)  for r in registros]
        highs   = [float(r.high)  for r in registros]
        lows    = [float(r.low)   for r in registros]
        closes  = [float(r.close) for r in registros]

        fig.add_trace(go.Candlestick(
            x          = fechas,
            open       = opens,
            high       = highs,
            low        = lows,
            close      = closes,
            name       = producto.nombre,
            visible    = "legendonly",   # evita saturar, activa desde leyenda
        ))

    # Activar el primer producto por defecto
    if fig.data:
        fig.data[0].visible = True

    fig.update_layout(
        title         = "6. Evolución de Precios por Producto (Candlestick)",
        xaxis_title   = "Fecha",
        yaxis_title   = "Precio (USD)",
        xaxis_rangeslider_visible = False,
        margin        = dict(l=0, r=0, t=40, b=40),
        paper_bgcolor = "rgba(0,0,0,0)",
        plot_bgcolor  = "rgba(0,0,0,0)",
        legend        = dict(orientation="h", y=-0.2),
    )

    return fig