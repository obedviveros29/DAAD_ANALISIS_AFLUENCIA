import os
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns


class Visualizer:
    def __init__(self, directorio_salida="capturas"):
        self.directorio_salida = directorio_salida
        os.makedirs(self.directorio_salida, exist_ok=True)
        sns.set_theme(style="whitegrid")

    def graficar_afluencia_semanal(self, df, nombre_archivo="figura-01.png"):
        dias = ["Lun", "Mar", "Mie", "Jue", "Vie", "Sab", "Dom"]
        resumen = df.groupby("dia_semana", as_index=False)["afluencia"].mean()
        resumen["dia"] = resumen["dia_semana"].map(lambda i: dias[int(i)])

        plt.figure(figsize=(8, 4.5))
        sns.barplot(data=resumen, x="dia", y="afluencia", color="#1F3A68")
        plt.title("Afluencia promedio diaria por dia de la semana")
        plt.xlabel("Dia de la semana")
        plt.ylabel("Afluencia promedio")
        plt.tight_layout()
        plt.savefig(os.path.join(self.directorio_salida, nombre_archivo), dpi=200)
        plt.close()

    def graficar_importancia_variables(self, modelo, features, top_n=10, nombre_archivo="figura-02.png"):
        importancias = (
            pd.DataFrame({
                "variable": features,
                "importancia": modelo.feature_importances_,
            })
            .sort_values("importancia", ascending=False)
            .head(top_n)
        )

        plt.figure(figsize=(8, 4.5))
        sns.barplot(data=importancias, x="importancia", y="variable", color="#1F3A68")
        plt.title("Top 10 variables con mayor importancia en Random Forest")
        plt.xlabel("Importancia relativa")
        plt.ylabel("Variable")
        plt.tight_layout()
        plt.savefig(os.path.join(self.directorio_salida, nombre_archivo), dpi=200)
        plt.close()

    def graficar_prediccion_vs_real(self, y_real, y_pred, nombre_archivo="figura-03.png"):
        y_real_arr = np.asarray(y_real)
        y_pred_arr = np.asarray(y_pred)

        if len(y_real_arr) > 15000:
            rng = np.random.default_rng(42)
            idx = rng.choice(len(y_real_arr), size=15000, replace=False)
            y_real_plot = y_real_arr[idx]
            y_pred_plot = y_pred_arr[idx]
        else:
            y_real_plot = y_real_arr
            y_pred_plot = y_pred_arr

        plt.figure(figsize=(7, 5))
        plt.scatter(y_real_plot, y_pred_plot, alpha=0.25, color="#1F3A68", s=12)
        limite = max(np.max(y_real_arr), np.max(y_pred_arr))
        plt.plot([0, limite], [0, limite], color="#B22222", linestyle="--", linewidth=1.5)
        plt.title("Afluencia real vs. prediccion del modelo")
        plt.xlabel("Afluencia real")
        plt.ylabel("Afluencia predicha")
        plt.tight_layout()
        plt.savefig(os.path.join(self.directorio_salida, nombre_archivo), dpi=200)
        plt.close()

    def graficar_clusters_estaciones(self, df, clusters, nombre_archivo="figura-04.png"):
        df_merged = df.merge(clusters, on="estacion_norm", how="inner")
        perfil = (
            df_merged.groupby(["cluster", "dia_semana"], as_index=False)["afluencia"]
            .mean()
        )
        perfil["afluencia_norm"] = perfil.groupby("cluster")["afluencia"].transform(
            lambda s: s / s.sum()
        )

        plt.figure(figsize=(8, 4.5))
        sns.lineplot(
            data=perfil,
            x="dia_semana",
            y="afluencia_norm",
            hue="cluster",
            marker="o",
            palette="viridis",
        )
        plt.xticks(range(7), ["Lun", "Mar", "Mie", "Jue", "Vie", "Sab", "Dom"])
        plt.title("Perfiles semanales normalizados por cluster de estaciones")
        plt.xlabel("Dia de la semana")
        plt.ylabel("Proporcion de afluencia semanal")
        plt.tight_layout()
        plt.savefig(os.path.join(self.directorio_salida, nombre_archivo), dpi=200)
        plt.close()