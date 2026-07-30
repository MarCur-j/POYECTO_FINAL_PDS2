"""
preprocessing.py
-----------------
Etapa 1 del pipeline: preprocesamiento de la imagen del manometro.

Convierte la imagen BGR a escala de grises, aplica dos filtros Gaussianos
(uno para la deteccion del dial, otro para el mapa de bordes) y calcula el
mapa de bordes Canny que alimenta tanto la Transformada de Hough Circular
como la Transformada de Hough Lineal Probabilistica.
"""

import cv2


def to_grayscale(img_bgr):
    """Convierte una imagen BGR de 3 canales a escala de grises (1 canal)."""
    return cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)


def preprocess(img_bgr, canny_low=40, canny_high=120):
    """
    Ejecuta la cadena completa de preprocesamiento.

    Parametros
    ----------
    img_bgr    : imagen de entrada en formato BGR (NumPy array).
    canny_low  : umbral bajo del detector de bordes Canny.
    canny_high : umbral alto del detector de bordes Canny.

    Retorna
    -------
    dict con:
        gray   -> imagen en escala de grises
        blur5  -> blur Gaussiano 5x5 (usado por Canny y el ajuste LS)
        blur7  -> blur Gaussiano 7x7 (usado por la Hough Circular)
        edges  -> mapa binario de bordes Canny
    """
    gray = to_grayscale(img_bgr)
    blur5 = cv2.GaussianBlur(gray, (5, 5), 0)
    blur7 = cv2.GaussianBlur(gray, (7, 7), 0)
    edges = cv2.Canny(blur5, canny_low, canny_high)
    return {"gray": gray, "blur5": blur5, "blur7": blur7, "edges": edges}


def image_info(img):
    """Imprime tamaño y rango de valores de una imagen (utilidad de depuracion)."""
    import numpy as np
    print("size:   ", img.shape)
    print("max val:", np.max(img))
    print("min val:", np.min(img))
