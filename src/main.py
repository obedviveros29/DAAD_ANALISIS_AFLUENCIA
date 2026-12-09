import os
from pathlib import Path
from scrapy.crawler import CrawlerProcess
from model import AfluenciaModel
from processor import DataProcessor
from scraper import MetroEstacionesSpider
from visualizer import Visualizer

BASE_DIR = Path(__file__).resolve().parent.parent


class AnalyticsPipeline:
    def __init__(
        self,
        ruta_afluencia=None,
        ruta_meta=None,
    ):
        self.ruta_afluencia = str(ruta_afluencia or (BASE_DIR / "data" / "afluenciastc_simple_10_2026.csv"))
        self.ruta_meta = str(ruta_meta or (BASE_DIR / "data" / "estaciones_meta.csv"))
        self.processor = DataProcessor(self.ruta_afluencia, self.ruta_meta)
        self.model = AfluenciaModel()
        self.visualizer = Visualizer(directorio_salida=str(BASE_DIR / "capturas"))

    def ejecutar_scraping(self, forzar=False):
        if forzar or not os.path.exists(self.ruta_meta):
            proceso = CrawlerProcess()
            proceso.crawl(MetroEstacionesSpider)
            proceso.start()

    def ejecutar_analisis(self):
        self.processor.cargar_y_unir()
        df_limpio = self.processor.limpiar_y_transformar()
        df_ml, features = self.processor.obtener_matrices_ml()

        anio_corte = df_ml["anio"].max()
        train = df_ml[df_ml["anio"] < anio_corte]
        test = df_ml[df_ml["anio"] == anio_corte]

        if train.empty:
            corte = int(len(df_ml) * 0.8)
            train, test = df_ml.iloc[:corte], df_ml.iloc[corte:]

        self.model.entrenar_regresor(train, train["afluencia"], features)
        metricas = self.model.evaluar_regresor(test, test["afluencia"])
        predicciones = self.model.predecir(test)
        clusters = self.model.segmentar_estaciones(df_limpio)

        self.visualizer.graficar_afluencia_semanal(df_limpio)
        self.visualizer.graficar_importancia_variables(self.model.regresor, features)
        self.visualizer.graficar_prediccion_vs_real(test["afluencia"].values, predicciones)
        self.visualizer.graficar_clusters_estaciones(df_limpio, clusters)

        print(f"Registros procesados: {len(df_limpio)}")
        print(f"Anio de prueba: {anio_corte}")
        print(f"Metricas Random Forest -> RMSE: {metricas['rmse']} | R2: {metricas['r2']}")
        print("Distribucion de clusters:", clusters["cluster"].value_counts().sort_index().to_dict())
        return metricas, clusters


if __name__ == "__main__":
    pipeline = AnalyticsPipeline()
    pipeline.ejecutar_scraping(forzar=False)
    pipeline.ejecutar_analisis()