"""
needle_detection.py
--------------------
Etapa 3 del pipeline: deteccion de la aguja indicadora.

Se enmascara el pivote central (tornillo/conexion) para evitar segmentos
espurios, se detectan segmentos de recta con la Transformada de Hough
Lineal Probabilistica (cv2.HoughLinesP) y se selecciona la aguja mediante
un filtro geometrico de distancia punto-linea al centro del dial.
"""

import math
import numpy as np
import cv2

DIST_TOL_FRAC = 0.10   # tolerancia maxima de distancia punto-linea (fraccion de r)
FAR_MIN_FRAC = 0.50    # el extremo lejano debe estar entre 50% y 115% de r
FAR_MAX_FRAC = 1.15


def point_to_line_distance(px, py, x1, y1, x2, y2):
    """Distancia perpendicular del punto (px, py) a la recta infinita (x1,y1)-(x2,y2)."""
    dx, dy = x2 - x1, y2 - y1
    if dx == 0 and dy == 0:
        return math.hypot(px - x1, py - y1)
    return abs(dy * px - dx * py + x2 * y1 - y2 * x1) / math.hypot(dx, dy)


def detect_needle_lines(edges, cx, cy, r):
    """Enmascara el pivote central y detecta segmentos candidatos con HoughLinesP."""
    h_img, w_img = edges.shape[:2]
    mask_no_pivot = np.ones((h_img, w_img), dtype=np.uint8) * 255
    cv2.circle(mask_no_pivot, (cx, cy), max(20, int(0.10 * r)), 0, -1)
    edges_clean = cv2.bitwise_and(edges, edges, mask=mask_no_pivot)

    lines = cv2.HoughLinesP(
        edges_clean, 1, np.pi / 180, threshold=30,
        minLineLength=int(r * 0.35), maxLineGap=10,
    )
    return lines


def select_needle(lines, cx, cy, r):
    """
    Aplica el filtro geometrico de distancia punto-linea para elegir, entre
    todos los segmentos candidatos, el que corresponde a la aguja.

    Retorna (best_angle_deg, best_line) o (None, None) si no se encuentra
    ningun segmento que cumpla el criterio geometrico.
    """
    if lines is None:
        return None, None

    tol = DIST_TOL_FRAC * r
    best_angle, best_line, best_len = None, None, -1

    for line in lines:
        x1, y1, x2, y2 = line[0] if len(line.shape) > 1 else line
        d = point_to_line_distance(cx, cy, x1, y1, x2, y2)
        length = math.hypot(x2 - x1, y2 - y1)
        d1_c = math.hypot(x1 - cx, y1 - cy)
        d2_c = math.hypot(x2 - cx, y2 - cy)
        far = max(d1_c, d2_c)

        if d <= tol and FAR_MIN_FRAC * r <= far <= FAR_MAX_FRAC * r and length > best_len:
            # el extremo mas alejado del centro es siempre la punta de la aguja
            tip_x, tip_y = (x1, y1) if d1_c > d2_c else (x2, y2)
            chosen_angle = math.degrees(math.atan2(-(tip_y - cy), tip_x - cx))

            best_len = length
            best_line = (x1, y1, x2, y2)
            best_angle = chosen_angle

    return best_angle, best_line
