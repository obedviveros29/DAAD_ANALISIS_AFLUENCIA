import unicodedata
import numpy as np
import pandas as pd


class DataProcessor:
    def __init__(self, ruta_afluencia="data/afluenciastc_simple_10_2026.csv", ruta_meta="data/estaciones_meta.csv"):
        self.ruta_afluencia = ruta_afluencia
        self.ruta_meta = ruta_meta
        self.df = None

    @staticmethod
    def _reparar_codificacion(texto):
        s = str(texto).strip()
        try:
            return s.encode("latin1").decode("utf-8")
        except (UnicodeEncodeError, UnicodeDecodeError):
            return s

    @classmethod
    def _normalizar_texto(cls, serie):
        reemplazos = {
            "ZOCALO/TENOCHTITLAN": "ZOCALO",
            "GARIBALDI/LAGUNILLA": "GARIBALDI",
            "FERRERIA/ARENA CIUDAD DE MEXICO": "FERRERIA",
            "UAM-I": "UAM I",
            "ETIQUETA": "ETIOPIA",
            "ETIOPIA/PLAZA DE LA TRANSPARENCIA": "ETIOPIA",
            "VIVEROS/DERECHOS HUMANOS": "VIVEROS",
            "MIGUEL ANGEL DE QUEVEDO": "M. A. DE QUEVEDO",
            "NIÑOS HEROES": "NINOS HEROES",
            "NINOS HEROES/PODER JUDICIAL CDMX": "NINOS HEROES",
            "BOULEVARD PUERTO AEREO": "BLVD. PUERTO AEREO",
        }
        normalizada = (
            serie.apply(cls._reparar_codificacion)
            .str.upper()
            .apply(
                lambda s: "".join(
                    c for c in unicodedata.normalize("NFD", s)
                    if unicodedata.category(c) != "Mn"
                )
            )
            .apply(lambda s: " ".join(s.split()))
        )
        return normalizada.replace(reemplazos)

    def cargar_y_unir(self):
        df_afl = pd.read_csv(self.ruta_afluencia, encoding="utf-8")
        df_meta = pd.read_csv(self.ruta_meta, encoding="utf-8")

        df_afl.columns = [c.strip().lower() for c in df_afl.columns]
        df_afl["linea_norm"] = self._normalizar_texto(df_afl["linea"])
        df_afl["estacion_norm"] = self._normalizar_texto(df_afl["estacion"])

        df_meta["estacion_norm"] = self._normalizar_texto(df_meta["estacion"])
        df_meta = df_meta.drop_duplicates(subset=["estacion_norm"])

        self.df = pd.merge(
            df_afl,
            df_meta[["estacion_norm", "num_lineas", "es_transbordo"]],
            on="estacion_norm",
            how="left",
        )
        self.df["num_lineas"] = self.df["num_lineas"].fillna(1).astype(int)
        self.df["es_transbordo"] = self.df["es_transbordo"].fillna(0).astype(int)
        return self.df

    def limpiar_y_transformar(self):
        self.df["fecha"] = pd.to_datetime(self.df["fecha"], errors="coerce")
        self.df["afluencia"] = pd.to_numeric(self.df["afluencia"], errors="coerce")
        self.df = self.df.dropna(subset=["fecha", "afluencia", "estacion_norm", "linea_norm"])
        self.df = self.df[self.df["afluencia"] > 0].copy()

        valores = self.df["afluencia"].values
        z_scores = np.abs((valores - np.mean(valores)) / np.std(valores))
        self.df = self.df[z_scores < 4.5].copy()

        self.df["anio"] = self.df["fecha"].dt.year
        self.df["mes"] = self.df["fecha"].dt.month
        self.df["dia_semana"] = self.df["fecha"].dt.dayofweek
        self.df["es_fin_semana"] = (self.df["dia_semana"] >= 5).astype(int)
        self.df["es_quincena"] = self.df["fecha"].dt.day.isin([14, 15, 16, 29, 30, 31, 1]).astype(int)
        self.df["log_afluencia"] = np.log1p(self.df["afluencia"].values)

        self.df = self.df.sort_values(["linea_norm", "estacion_norm", "fecha"]).reset_index(drop=True)
        self.df["media_movil_7d"] = (
            self.df.groupby(["linea_norm", "estacion_norm"])["afluencia"]
            .transform(lambda s: s.shift(1).rolling(7, min_periods=1).mean())
        )
        self.df["media_movil_7d"] = self.df["media_movil_7d"].fillna(self.df["afluencia"].median())
        return self.df

    def obtener_matrices_ml(self):
        columnas_num = [
            "mes",
            "dia_semana",
            "es_fin_semana",
            "es_quincena",
            "num_lineas",
            "es_transbordo",
            "media_movil_7d",
        ]
        df_encoded = pd.get_dummies(
            self.df[columnas_num + ["linea_norm", "anio", "afluencia", "estacion_norm"]],
            columns=["linea_norm"],
            drop_first=True,
        )
        features = [c for c in df_encoded.columns if c not in ["anio", "afluencia", "estacion_norm"]]
        return df_encoded, features