# Análisis, Segmentación y Predicción de Afluencia — STC Metro CDMX

![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-ETL%20%26%20Analysis-150458?logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-Vectorized%20Math-013243?logo=numpy&logoColor=white)
![Scikit-Learn](https://img.shields.io/badge/Scikit--Learn-ML%20%26%20Clustering-F7931E?logo=scikitlearn&logoColor=white)
![Scrapy](https://img.shields.io/badge/Scrapy-Web%20Scraping-60A839?logo=scrapy&logoColor=white)

Pipeline integral de ciencia de datos desarrollado en **Python** bajo el paradigma de **Programación Orientada a Objetos (POO)** para extraer metadatos de infraestructura, depurar registros históricos, segmentar estaciones por patrones de demanda y predecir la afluencia diaria en el Sistema de Transporte Colectivo (STC) Metro de la Ciudad de México.

---

## Descripción del Proyecto

El STC Metro constituye la columna vertebral de la movilidad en la Zona Metropolitana del Valle de México. Este proyecto combina datos abiertos gubernamentales con extracción automatizada en la web para resolver dos objetivos analíticos:

1. **Predicción supervisada (`RandomForestRegressor`):** Estimar la afluencia diaria por estación considerando estacionalidad semanal, efectos de quincena, línea de pertenencia, número de correspondencias e inercia operativa reciente (media móvil de 7 días sin fuga de datos).
2. **Segmentación no supervisada (`KMeans`):** Clasificar las estaciones de la red en perfiles operativos según su huella normalizada de demanda de lunes a domingo.

---

## Estructura del Repositorio

```text
DAAD_ANALISIS_AFLUENCIA/
├── data/
│   ├── afluenciastc_simple_10_2026.csv   # Dataset histórico oficial (Portal Datos Abiertos CDMX)
│   └── estaciones_meta.csv               # Catálogo de correspondencias extraído con Scrapy
├── src/
│   ├── scraper.py                        # Extracción web desde el portal oficial del Metro CDMX
│   ├── processor.py                      # Limpieza, reparación de encoding e ingeniería de variables
│   ├── model.py                          # Regresión con Random Forest y clustering con K-Means
│   ├── visualizer.py                     # Generación automatizada de gráficas estadísticas
│   └── main.py                           # Orquestador principal del pipeline
├── capturas/                             # Salida local de gráficas en alta resolución (excluida en .gitignore)
│   ├── figura-01.png
│   ├── figura-02.png
│   ├── figura-03.png
│   └── figura-04.png
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Arquitectura Orientada a Objetos (POO)

El sistema está diseñado mediante composición y separación de responsabilidades en cinco módulos independientes:

| Módulo | Clase(s) | Responsabilidad |
|---|---|---|
| `src/scraper.py` | `MetroEstacionesSpider`<br>`GovMxContextFactory` | Recorre las 12 rutas oficiales de líneas en `metro.cdmx.gob.mx`, gestiona compatibilidad TLS/SSL, consolida 141 estaciones únicas y calcula `num_lineas` y `es_transbordo`. |
| `src/processor.py` | `DataProcessor` | Repara doble codificación (`latin1` $\rightarrow$ `utf-8`), normaliza nombres Unicode, cruza ambas fuentes, filtra valores atípicos mediante puntaje $Z$ con NumPy y construye variables temporales. |
| `src/model.py` | `AfluenciaModel` | Entrena y evalúa el modelo `RandomForestRegressor` ($RMSE$ y $R^2$) y ejecuta el agrupamiento `KMeans` ($k=4$) sobre perfiles semanales estandarizados con `StandardScaler`. |
| `src/visualizer.py` | `Visualizer` | Exporta automáticamente 4 visualizaciones diagnósticas en formato PNG a 200 DPI dentro del directorio `capturas/`. |
| `src/main.py` | `AnalyticsPipeline` | Coordina el ciclo completo de ejecución: verifica/ejecuta el scraping, procesa matrices, realiza partición cronológica (*train/test*) y dispara el modelado y graficación. |

---

## Fuentes de Datos y Metodología ETL

* **Datos históricos (`data/afluenciastc_simple_10_2026.csv`):** Registros diarios de afluencia por línea y estación provenientes del Portal de Datos Abiertos de la CDMX (`382,253` registros válidos tras depuración).
* **Metadatos enriquecidos (`data/estaciones_meta.csv`):** Catálogo obtenido mediante *web scraping* sobre el portal institucional del Metro CDMX (`101,970` registros vinculados a estaciones de correspondencia).
* **Ingeniería de características clave:**
  * Reparación de caracteres corruptos y homologación de nombres compuestos (ej. `ZOCALO/TENOCHTITLAN`, `GARIBALDI/LAGUNILLA`).
  * Filtrado de registros nulos, días con cierre total (`afluencia <= 0`) y anomalías extremas ($\vert{}Z\vert{} \ge 4.5$).
  * Creación de indicadores `dia_semana`, `es_fin_semana`, `es_quincena` y `media_movil_7d` desplazada un día (`shift(1)`) para evitar *data leakage*.

---

## Instalación y Ejecución

1. **Clonar el repositorio:**
   ```bash
   git clone [https://github.com/obedviveros29/DAAD_ANALISIS_AFLUENCIA.git](https://github.com/obedviveros29/DAAD_ANALISIS_AFLUENCIA.git)
   cd DAAD_ANALISIS_AFLUENCIA
   ```

2. **Crear y activar un entorno virtual:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate
   ```

3. **Instalar dependencias:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Ejecutar el pipeline completo:**
   ```bash
   python src/main.py
   ```
   > **Nota:** Si `data/estaciones_meta.csv` ya existe, el pipeline omite las peticiones HTTP para acelerar la ejecución. Para refrescar el catálogo desde la web, invoca `pipeline.ejecutar_scraping(forzar=True)` en `src/main.py`.

---

## Resultados y Visualizaciones

Al finalizar `src/main.py`, se imprimen en consola las métricas de evaluación sobre el año más reciente y se exportan las siguientes gráficas en `capturas/`:

* **`figura-01.png` — Afluencia promedio diaria por día de la semana:** Evidencia una meseta laboral constante de lunes a viernes (~16,500 a ~17,800 pasajeros promedio por estación-día), con descensos aproximados de **18 % en sábado** y **45 % en domingo**.
* **`figura-02.png` — Importancia relativa de variables:** Muestra el peso predictivo de la inercia semanal (`media_movil_7d`) junto con el componente calendario (`dia_semana`, `es_fin_semana`).
* **`figura-03.png` — Afluencia real vs. predicción del modelo:** Contrasta las predicciones del bosque aleatorio frente a los valores reales del conjunto de prueba respecto a la identidad $y = x$.
* **`figura-04.png` — Perfiles semanales normalizados por clúster:** Distingue cuatro tipologías de estaciones: corporativas/universitarias (caída pronunciada en domingo), residenciales/transferencia, comerciales/turísticas (repunte en sábado) y nodos de abasto (pico en lunes).

---

## Autor

* **Obed Viveros Guzmán**
**Sara Marmolejo Tellez**
 — Escuela Superior de Cómputo (ESCOM), Instituto Politécnico Nacional (IPN).