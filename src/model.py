import numpy as np
from sklearn.cluster import KMeans
from sklearn.ensemble import RandomForestRegressor
from sklearn.metrics import mean_squared_error, r2_score
from sklearn.preprocessing import StandardScaler


class AfluenciaModel:
    def __init__(self, n_estimators=120, max_depth=14, n_clusters=4, random_state=42):
        self.regresor = RandomForestRegressor(
            n_estimators=n_estimators,
            max_depth=max_depth,
            random_state=random_state,
            n_jobs=-1,
        )
        self.clusterizador = KMeans(
            n_clusters=n_clusters,
            random_state=random_state,
            n_init=10,
        )
        self.scaler = StandardScaler()
        self.features = []

    def entrenar_regresor(self, X_train, y_train, features):
        self.features = features
        self.regresor.fit(X_train[self.features], y_train)

    def evaluar_regresor(self, X_test, y_test):
        predicciones = self.regresor.predict(X_test[self.features])
        rmse = float(np.sqrt(mean_squared_error(y_test, predicciones)))
        r2 = float(r2_score(y_test, predicciones))
        return {"rmse": round(rmse, 2), "r2": round(r2, 4)}

    def predecir(self, X):
        return self.regresor.predict(X[self.features])

    def segmentar_estaciones(self, df):
        perfil = (
            df.pivot_table(
                index="estacion_norm",
                columns="dia_semana",
                values="afluencia",
                aggfunc="mean",
            )
            .fillna(0)
        )
        perfil_norm = perfil.div(perfil.sum(axis=1).replace(0, 1), axis=0)
        X_scaled = self.scaler.fit_transform(perfil_norm)
        perfil["cluster"] = self.clusterizador.fit_predict(X_scaled)
        return perfil[["cluster"]]