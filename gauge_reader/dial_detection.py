"""
dial_detection.py
------------------
Etapa 2 del pipeline: deteccion del dial del manometro.

Estrategia de dos etapas:
  1. Transformada de Hough Circular (cv2.HoughCircles) sobre la imagen con
     blur 7x7 para obtener un estimado inicial (cx0, cy0, r0).
  2. Refinamiento por Minimos Cuadrados algebraicos sobre los puntos de
     borde en la banda anular [r0-band, r0+band], con una red de seguridad
     que descarta el ajuste si se desplaza mas de lo fisicamente plausible
     (posible contaminacion por texto, brillos o la propia aguja).
"""

import math
import numpy as np
import cv2

MAX_SHIFT_FRAC = 0.08  # desplazamiento maximo tolerado del LS respecto al Hough (fraccion de r0)


def fit_circle_least_squares(edge_img, cx0, cy0, r0, band=25):
    """
    Ajusta el circulo del dial por minimos cuadrados algebraicos.

    Resuelve el sistema lineal 2*cx*xi + 2*cy*yi + c = xi^2 + yi^2 usando los
    puntos de borde dentro de la banda anular alrededor del estimado Hough.

    Retorna (cx, cy, r) refinados; si hay muy pocos puntos, retorna el
    estimado original sin modificar.
    """
    hh, ww = edge_img.shape
    Y, X = np.ogrid[:hh, :ww]
    dist = np.sqrt((X - cx0) ** 2 + (Y - cy0) ** 2)
    mask = np.zeros((hh, ww), dtype=np.uint8)
    mask[(dist >= r0 - band) & (dist <= r0 + band)] = 255

    e2 = cv2.bitwise_and(edge_img, edge_img, mask=mask)
    ys, xs = np.where(e2 > 0)
    pts = np.column_stack([xs.astype(float), ys.astype(float)])

    if len(pts) < 20:
        return cx0, cy0, r0

    A = np.column_stack([2 * pts[:, 0], 2 * pts[:, 1], np.ones(len(pts))])
    b = pts[:, 0] ** 2 + pts[:, 1] ** 2
    res, _, _, _ = np.linalg.lstsq(A, b, rcond=None)
    cx_ls, cy_ls = res[0], res[1]
    r_ls = math.sqrt(abs(res[2] + cx_ls ** 2 + cy_ls ** 2))
    return int(round(cx_ls)), int(round(cy_ls)), int(round(r_ls))


def detect_dial(blur7, edges, img_shape):
    """
    Ejecuta la deteccion completa del dial (Hough + refinamiento LS + safety-net).

    Parametros
    ----------
    blur7     : imagen con blur Gaussiano 7x7 (para HoughCircles).
    edges     : mapa de bordes Canny (para el refinamiento LS).
    img_shape : shape (alto, ancho) de la imagen original.

    Retorna
    -------
    (cx, cy, r), (cx0, cy0, r0) : circulo final y estimado inicial Hough.
    """
    h_img, w_img = img_shape[:2]

    circles = cv2.HoughCircles(
        blur7, cv2.HOUGH_GRADIENT,
        dp=1.0, minDist=200,
        param1=50, param2=20,
        minRadius=int(min(h_img, w_img) * 0.25),
        maxRadius=int(min(h_img, w_img) * 0.60),
    )

    if circles is not None:
        cx0, cy0, r0 = np.round(circles[0][0]).astype(int)
    else:
        cx0, cy0 = w_img // 2, h_img // 2
        r0 = int(min(h_img, w_img) * 0.40)

    cx_ls, cy_ls, r_ls = fit_circle_least_squares(
        edges, cx0, cy0, r0, band=max(15, int(0.10 * r0))
    )

    delta_c = math.hypot(cx_ls - cx0, cy_ls - cy0)
    delta_r = abs(r_ls - r0)

    if delta_c > MAX_SHIFT_FRAC * r0 or delta_r > MAX_SHIFT_FRAC * r0:
        cx, cy, r = cx0, cy0, r0  # LS descartado, se conserva el estimado Hough
    else:
        cx, cy, r = cx_ls, cy_ls, r_ls

    return (cx, cy, r), (cx0, cy0, r0)
