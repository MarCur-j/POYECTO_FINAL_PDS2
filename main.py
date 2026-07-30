"""
main.py
-------
Punto de entrada del proyecto. Procesa un lote de imagenes de manometros
definido en `gauge_list`, ejecuta el pipeline completo (gauge_reader.read_gauge)
sobre cada una, guarda la imagen anotada en output/ e imprime la lectura.

Uso:
    python main.py

Para agregar un manometro nuevo:
    1. Coloca la imagen en la carpeta images/.
    2. Ejecuta scripts/calibrate.py sobre esa imagen para determinar ANG_MIN
       (ver README.md, seccion "Calibracion de un manometro nuevo").
    3. Agrega la tupla (ruta, P_min, P_max, unidad, ANG_MIN) a gauge_list.
"""

import os
import cv2

from gauge_reader import read_gauge

# (ruta, P_min, P_max, unidad, ANG_MIN)
#
# NOTA sobre imagen9.jpeg: esta muestra fue reconstruida a partir de una
# captura de pantalla del notebook (no es el archivo original de la camara),
# por lo que perdio algo de nitidez en la recompresion. Esa perdida desplazo
# el angulo detectado de la aguja justo al otro lado del limite de
# calibracion (~215 grados), lo que exige ANG_MIN=216 en vez de 215 para
# esta copia en particular. Si usas tu foto original, vuelve a calibrar con
# scripts/calibrate.py: lo mas probable es que el valor correcto sea 215.
gauge_list = [
    ("images/imagen9.jpeg", 0, 250, "PSI", 216.0),
    ("images/imagen4.jpg", 0, 100, "PSI", 225.0),
    ("images/imagen3.jpg", 0, 100, "bar", 225.0),
]

OUTPUT_DIR = "output"


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for path, pmin, pmax, unit, ang in gauge_list:
        gauge_img = cv2.imread(path)
        if gauge_img is None:
            print(f"[AVISO] No se pudo cargar: {path}")
            continue

        out_img, pressure = read_gauge(
            gauge_img, P_min=pmin, P_max=pmax, unit=unit, ANG_MIN=ang
        )

        if out_img is None:
            print(f"[AVISO] Aguja no detectada en: {path}")
            continue

        out_name = os.path.join(
            OUTPUT_DIR, "resultado_" + os.path.basename(path)
        )
        cv2.imwrite(out_name, out_img)
        print(f"Archivo: {os.path.basename(path):20s}  Lectura: {pressure} {unit}"
              f"  ->  guardado en {out_name}")


if __name__ == "__main__":
    main()
