"""
calibration.py
---------------
Herramienta de calibracion angular: para un modelo de manometro nuevo,
genera una imagen de diagnostico con puntos de color en angulos candidatos
sobre el borde del dial. El usuario identifica visualmente cual punto
coincide con la marca de presion minima y usa ese valor como ANG_MIN en
read_gauge().

Uso tipico (una sola vez por modelo de manometro):

    from gauge_reader.preprocessing import preprocess
    from gauge_reader.dial_detection import detect_dial
    from gauge_reader.calibration import diagnose_ang_min

    pre = preprocess(img)
    (cx, cy, r), _ = detect_dial(pre["blur7"], pre["edges"], img.shape)
    diag_img = diagnose_ang_min(img, cx, cy, r)
    cv2.imwrite("diagnostico_ang_min.png", diag_img)
"""

from .visualization import draw_dial_calibration_diagnostic


def diagnose_ang_min(img_bgr, cx, cy, r,
                      candidates=(210, 215, 220, 225, 230, 235)):
    """Genera la imagen de diagnostico visual para determinar ANG_MIN."""
    return draw_dial_calibration_diagnostic(img_bgr, cx, cy, r, candidates)
