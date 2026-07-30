"""
scripts/calibrate.py
---------------------
Herramienta de linea de comandos para calibrar ANG_MIN de un modelo de
manometro nuevo. Detecta el dial y genera una imagen de diagnostico con
puntos de color en los angulos candidatos {210,215,220,225,230,235}.

Uso:
    python scripts/calibrate.py images/mi_manometro.jpg
"""

import sys
import os
import cv2

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gauge_reader.preprocessing import preprocess
from gauge_reader.dial_detection import detect_dial
from gauge_reader.calibration import diagnose_ang_min


def main():
    if len(sys.argv) != 2:
        print("Uso: python scripts/calibrate.py <ruta_imagen>")
        sys.exit(1)

    path = sys.argv[1]
    img = cv2.imread(path)
    if img is None:
        print(f"No se pudo cargar la imagen: {path}")
        sys.exit(1)

    pre = preprocess(img)
    (cx, cy, r), _ = detect_dial(pre["blur7"], pre["edges"], img.shape)

    diag_img = diagnose_ang_min(img, cx, cy, r)

    out_path = "output/diagnostico_ang_min.png"
    os.makedirs("output", exist_ok=True)
    cv2.imwrite(out_path, diag_img)

    print(f"Dial detectado en cx={cx}, cy={cy}, r={r}")
    print(f"Imagen de diagnostico guardada en: {out_path}")
    print("Observa cual punto coloreado coincide con la marca de presion")
    print("minima del manometro y usa ese numero como ANG_MIN.")


if __name__ == "__main__":
    main()
