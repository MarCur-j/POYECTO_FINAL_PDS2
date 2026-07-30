"""
visualization.py
-----------------
Utilidades para anotar visualmente los resultados de cada etapa del
pipeline sobre la imagen original (dial detectado, aguja y lectura final).
"""

import math
import cv2


def draw_dial_calibration_diagnostic(img, cx, cy, r,
                                      candidates=(210, 215, 220, 225, 230, 235)):
    """Dibuja puntos de color en angulos candidatos, usados para identificar
    visualmente ANG_MIN (la marca de presion minima) en un manometro nuevo."""
    out = img.copy()
    cv2.circle(out, (cx, cy), r, (0, 255, 0), 2)
    colors = [(255, 0, 0), (255, 100, 0), (0, 200, 255),
              (0, 0, 255), (200, 0, 255), (0, 255, 100)]
    for ang, color in zip(candidates, colors):
        a_rad = math.radians(ang)
        mx = int(cx + (r - 12) * math.cos(a_rad))
        my = int(cy - (r - 12) * math.sin(a_rad))
        cv2.circle(out, (mx, my), 7, color, -1)
        cv2.putText(out, str(ang), (mx - 40, my + 5),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.45, color, 1)
    return out


def draw_result(img, cx, cy, r, angle_deg, pressure, unit):
    """Dibuja el dial, la aguja detectada y el valor de presion sobre la imagen."""
    out = img.copy()
    cv2.circle(out, (cx, cy), r, (0, 255, 0), 2)
    cv2.circle(out, (cx, cy), 8, (0, 140, 255), -1)

    angle_rad = math.radians(angle_deg)
    nx = int(cx + (r - 25) * math.cos(angle_rad))
    ny = int(cy - (r - 25) * math.sin(angle_rad))
    cv2.arrowedLine(out, (cx, cy), (nx, ny), (0, 0, 255), 3, tipLength=0.15)

    label = f"{round(pressure, 1)} {unit}"
    cv2.putText(out, label, (cx - 60, cy + r + 40),
                cv2.FONT_HERSHEY_SIMPLEX, 1.2, (0, 0, 255), 3)
    return out
