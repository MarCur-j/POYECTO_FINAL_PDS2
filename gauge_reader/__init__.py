"""
gauge_reader
------------
Paquete para la lectura automatica de manometros analogicos mediante la
Transformada de Hough (circular y lineal probabilistica) y geometria
espacial.

Modulos:
    preprocessing     -> escala de grises, filtros Gaussianos, Canny
    dial_detection    -> Hough Circular + refinamiento por Minimos Cuadrados
    needle_detection  -> Hough Lineal Probabilistica + filtro geometrico
    angle_conversion  -> conversion de angulo a presion
    visualization      -> anotacion de resultados sobre la imagen
    calibration        -> diagnostico visual para determinar ANG_MIN
    pipeline           -> funcion read_gauge() que integra todo el pipeline
"""

from .pipeline import read_gauge

__all__ = ["read_gauge"]
__version__ = "1.0.0"
