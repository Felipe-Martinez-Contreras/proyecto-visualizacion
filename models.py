# models.py
# Modelos ORM que representan exactamente el diagrama relacional del enunciado.

from sqlalchemy import Column, Integer, String, Numeric, Date, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Pais(Base):
    __tablename__ = "paises"

    id      = Column(Integer, primary_key=True)
    nombre  = Column(String, nullable=False)
    iso3    = Column(String(3), nullable=False)

    # Relación: un país tiene muchas ciudades
    ciudades = relationship("Ciudad", back_populates="pais")


class Ciudad(Base):
    __tablename__ = "ciudades"

    id       = Column(Integer, primary_key=True)
    nombre   = Column(String, nullable=False)
    pais_id  = Column(Integer, ForeignKey("paises.id"), nullable=False)
    lat      = Column(Numeric, nullable=False)
    lon      = Column(Numeric, nullable=False)

    # Relaciones
    pais     = relationship("Pais", back_populates="ciudades")
    sensores = relationship("Sensor", back_populates="ciudad")

    # Envíos donde esta ciudad es origen o destino
    envios_origen  = relationship("Envio", foreign_keys="Envio.origen_id",  back_populates="origen")
    envios_destino = relationship("Envio", foreign_keys="Envio.destino_id", back_populates="destino")


class Producto(Base):
    __tablename__ = "productos"

    id        = Column(Integer, primary_key=True)
    nombre    = Column(String, nullable=False)
    categoria = Column(String, nullable=False)

    # Relaciones
    envios           = relationship("Envio",            back_populates="producto")
    precios_historicos = relationship("PrecioHistorico", back_populates="producto")


class Sensor(Base):
    __tablename__ = "sensores"

    id            = Column(Integer, primary_key=True)
    ciudad_id     = Column(Integer, ForeignKey("ciudades.id"), nullable=False)
    fecha         = Column(Date, nullable=False)
    temperatura   = Column(Numeric, nullable=False)
    humedad       = Column(Numeric, nullable=False)
    contaminacion = Column(Numeric, nullable=False)

    ciudad = relationship("Ciudad", back_populates="sensores")


class Envio(Base):
    __tablename__ = "envios"

    id          = Column(Integer, primary_key=True)
    origen_id   = Column(Integer, ForeignKey("ciudades.id"), nullable=False)
    destino_id  = Column(Integer, ForeignKey("ciudades.id"), nullable=False)
    producto_id = Column(Integer, ForeignKey("productos.id"), nullable=False)
    cantidad    = Column(Integer, nullable=False)

    origen   = relationship("Ciudad",   foreign_keys=[origen_id],  back_populates="envios_origen")
    destino  = relationship("Ciudad",   foreign_keys=[destino_id], back_populates="envios_destino")
    producto = relationship("Producto", back_populates="envios")


class PrecioHistorico(Base):
    __tablename__ = "precios_historicos"

    id          = Column(Integer, primary_key=True)
    producto_id = Column(Integer, ForeignKey("productos.id"), nullable=False)
    fecha       = Column(Date, nullable=False)
    open        = Column(Numeric, nullable=False)
    high        = Column(Numeric, nullable=False)
    low         = Column(Numeric, nullable=False)
    close       = Column(Numeric, nullable=False)

    producto = relationship("Producto", back_populates="precios_historicos")