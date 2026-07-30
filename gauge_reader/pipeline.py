"""
pipeline.py
-----------
Orquesta las etapas 1-5 (preprocesamiento, deteccion del dial, deteccion de
la aguja, conversion angular y anotacion) en una unica funcion reutilizable:
read_gauge().
"""

from .preprocessing import preprocess
from .dial_detection import detect_dial
from .needle_detection import detect_needle_lines, select_needle
from .angle_conversion import angle_to_pressure
from .visualization import draw_result


def read_gauge(img_bgr, P_min=0, P_max=160, unit="PSI", ANG_MIN=225.0):
    """
    Pipeline completo: imagen BGR -> lectura de presion.

    Parametros
    ----------
    img_bgr        : imagen BGR de entrada (NumPy array).
    P_min / P_max  : presion en las marcas extremas del dial.
    unit           : etiqueta de la unidad de presion (str).
    ANG_MIN        : angulo (grados) de la marca minima, obtenido con el
                      diagnostico visual de calibracion (ver calibration.py).

    Retorna
    -------
    (out_img, pressure) : imagen BGR anotada y presion (float), o
                           (None, None) si la aguja no pudo detectarse.
    """
    pre = preprocess(img_bgr)

    (cx, cy, r), _ = detect_dial(pre["blur7"], pre["edges"], img_bgr.shape)

    lines = detect_needle_lines(pre["edges"], cx, cy, r)
    best_angle, best_line = select_needle(lines, cx, cy, r)

    if best_angle is None:
        return None, None

    pressure = angle_to_pressure(best_angle, ANG_MIN, P_min, P_max)
    out_img = draw_result(img_bgr, cx, cy, r, best_angle, pressure, unit)

    return out_img, round(pressure, 2)
