"""
angle_conversion.py
--------------------
Etapa 4 del pipeline: conversion del angulo detectado de la aguja a un
valor numerico de presion mediante un modelo de geometria espacial.

Se asume que el manometro tiene un barrido de 270 grados en sentido
horario entre la marca minima (ANG_MIN) y la marca maxima (ANG_MAX), y que
la escala es lineal entre P_min y P_max.
"""

SWEEP_DEG = 270.0


def angle_to_pressure(angle_deg, ang_min, p_min, p_max):
    """
    Convierte el angulo de la aguja (convencion matematica, antihorario
    desde el eje Este) en un valor de presion interpolado linealmente.

    Parametros
    ----------
    angle_deg : angulo detectado de la punta de la aguja, en grados.
    ang_min   : angulo (grados) donde se ubica la marca de presion minima,
                determinado con el diagnostico visual de calibracion.
    p_min     : valor de presion en la marca minima del dial.
    p_max     : valor de presion en la marca maxima del dial.

    Retorna
    -------
    pressure : valor de presion interpolado (float), acotado a [p_min, p_max].
    """
    angle_norm = angle_deg % 360
    fraction = (ang_min - angle_norm) % 360 / SWEEP_DEG
    fraction = max(0.0, min(1.0, fraction))
    return p_min + fraction * (p_max - p_min)


def ang_max(ang_min):
    """Angulo de la marca maxima, a 270 grados en sentido horario de ANG_MIN."""
    return (ang_min + SWEEP_DEG) % 360
