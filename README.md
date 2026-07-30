# Lectura Automática de Manómetros Analógicos mediante la Transformada de Hough

Proyecto Final — Curso de Procesamiento Digital de Señales II
Universidad Nacional de Piura — Facultad de Ciencias, Escuela Profesional de Ingeniería Electrónica y Telecomunicaciones

**Integrantes:**
- Curo Jacinto Mario Alberto
- Jimenez Castillo Yacson Joel
- Quevedo Saldarriaga Leonardo Caleb
- Naira Huaman Joselito
- Mondragón Morales Ronaldo Aldair
- Ruiz Farfán Osval Abimel
- Reyes Jimenez Alex Kalin

**Docente:** Mag. Ing. Yonatan Aguirre

---

## 1. Descripción general del proyecto

Este proyecto implementa un sistema de visión por computador que **digitaliza automáticamente la lectura de presión de un manómetro analógico** a partir de una fotografía ordinaria, sin necesidad de modificar el instrumento ni instalar sensores adicionales. El sistema combina la **Transformada de Hough Circular** (para localizar el dial), un **refinamiento por Mínimos Cuadrados algebraicos**, la **Transformada de Hough Lineal Probabilística** (para localizar la aguja indicadora) y un modelo de **geometría espacial** que convierte el ángulo detectado de la aguja en un valor numérico de presión.

## 2. Problema que aborda

En la industria de petróleo, gas, manufactura y generación eléctrica, millones de manómetros analógicos siguen en servicio porque su costo de reemplazo por transmisores digitales supera ampliamente el de mantenerlos. La lectura manual de estos instrumentos es una fuente de errores humanos, ineficiencia operativa y riesgo de seguridad cuando el operador debe acercarse físicamente a zonas de alta presión o de difícil acceso.

## 3. Solución propuesta

Un pipeline de procesamiento digital de imágenes compuesto por cinco etapas secuenciales y modulares:

1. **Preprocesamiento**: escala de grises, filtrado Gaussiano y detección de bordes Canny.
2. **Detección del dial**: Hough Circular (estimado inicial) + Mínimos Cuadrados (refinamiento sub-píxel) con una red de seguridad que descarta ajustes físicamente implausibles.
3. **Detección de la aguja**: Hough Lineal Probabilística + filtro geométrico de distancia punto-línea al centro del dial.
4. **Conversión angular**: interpolación lineal del ángulo de la aguja sobre el arco de 270° del instrumento.
5. **Visualización**: anotación de la imagen original con el dial, la aguja y el valor de presión detectado.

Todo el pipeline está encapsulado en la función `read_gauge()` del paquete `gauge_reader`, reutilizable para cualquier manómetro analógico circular con una calibración angular previa de un único parámetro (`ANG_MIN`).

## 4. Objetivos

**Objetivo general:** Implementar un sistema automático de lectura de presión en manómetros industriales analógicos mediante técnicas de Procesamiento Digital de Imágenes, con énfasis en la Transformada de Hough Circular y Lineal Probabilística.

**Objetivos específicos:**
- Aplicar preprocesamiento de imagen (grises, filtrado Gaussiano, Canny) adecuado para las transformadas de Hough.
- Detectar el contorno circular del dial combinando Hough Circular con refinamiento por Mínimos Cuadrados.
- Localizar la aguja mediante Hough Lineal Probabilística y un filtro geométrico de distancia punto-línea.
- Convertir el ángulo detectado en un valor numérico de presión mediante un modelo de geometría espacial calibrado.
- Encapsular el pipeline en una función reutilizable capaz de procesar múltiples manómetros con distintos rangos de escala.

## 5. Limitaciones

- Requiere una **calibración angular manual** (`ANG_MIN`) por cada modelo/diseño de manómetro; no es completamente automático de punta a punta.
- Asume un **dial circular con esfera visible completa** (sin oclusiones severas) y una **toma frontal** de la cámara; ángulos de perspectiva pronunciados degradan la detección del círculo (limitación compartida por los métodos basados en Hough Circular reportados en la literatura, ver `INFORME_PROYECTO-FINAL-PDS2.docx`).
- Asume una **escala lineal de 270°** entre las marcas mínima y máxima, típica de manómetros industriales estándar; no cubre diales con escalas no lineales o de rango angular distinto.
- No incluye una etapa de OCR para leer automáticamente el rango impreso en la esfera: `P_min`, `P_max` y `UNIT` se configuran manualmente.
- Validado sobre un conjunto reducido de imágenes de prueba (ver `INFORME_PROYECTO-FINAL-PDS2.docx`, sección de Pruebas); no se ha evaluado aún sobre un dataset a gran escala.

## 6. Estructura del repositorio

```
.
├── gauge_reader/            # Paquete principal (código fuente modular)
│   ├── __init__.py
│   ├── preprocessing.py     # Etapa 1 — grises, Gaussiano, Canny
│   ├── dial_detection.py    # Etapa 2 — Hough Circular + Mínimos Cuadrados
│   ├── needle_detection.py  # Etapa 3 — Hough Lineal Probabilística + filtro geométrico
│   ├── angle_conversion.py  # Etapa 4 — ángulo -> presión
│   ├── visualization.py     # Anotación de resultados
│   ├── calibration.py       # Diagnóstico visual de ANG_MIN
│   └── pipeline.py          # read_gauge() — integra todas las etapas
├── scripts/
│   └── calibrate.py         # CLI para calibrar ANG_MIN de un manómetro nuevo
├── notebooks/
│   └── POYECTO_FINAL_PDS2.ipynb   # Notebook de desarrollo (celdas ejecutadas)
├── images/                  # Imágenes de entrada (manómetros a leer)
├── output/                  # Imágenes anotadas generadas por el pipeline
├── main.py                  # Punto de entrada — procesa el lote de gauge_list
├── requirements.txt
└── README.md
```

## 7. Instalación y ejecución

```bash
git clone https://github.com/MarCur-j/POYECTO_FINAL_PDS2
cd POYECTO_FINAL_PDS2
pip install -r requirements.txt

# Procesar el lote de imágenes definido en main.py
python main.py

# Calibrar ANG_MIN para un manómetro nuevo
python scripts/calibrate.py images/mi_manometro.jpg
```

También puede usarse el paquete directamente desde Python:

```python
import cv2
from gauge_reader import read_gauge

img = cv2.imread("images/imagen4.jpg")
out_img, pressure = read_gauge(img, P_min=0, P_max=100, unit="PSI", ANG_MIN=225.0)
cv2.imwrite("output/resultado.jpg", out_img)
print(f"Lectura: {pressure} PSI")
```

## 8. Dataset

Este proyecto **no utiliza un dataset público**. Las imágenes de prueba fueron fotografías propias de manómetros industriales, tomadas por el equipo y almacenadas originalmente en Google Drive (`/content/drive/MyDrive/PDS2/`) para su uso en Google Colab. Se recomienda colocar las imágenes propias en la carpeta `images/` de este repositorio (ver `images/README.md`).

## 9. Versiones de paquetes y entorno de desarrollo

| Componente | Versión / detalle |
|---|---|
| Sistema operativo (desarrollo) | Ubuntu 22.04 LTS (entorno del contenedor de Google Colab) |
| Entorno de trabajo | Google Colab (Python 3.11) |
| Python | 3.11 |
| NumPy | 1.26.4 |
| OpenCV (`opencv-python`) | 4.10.0.84 |
| Matplotlib | 3.9.0 |

Ver `requirements.txt` para la lista exacta utilizada en la reproducción local (fuera de Colab).

## 10. Licencia

Proyecto académico desarrollado para el curso de Procesamiento Digital de Señales II, Universidad Nacional de Piura. Uso educativo.
