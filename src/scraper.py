import csv
import os
import unicodedata
from urllib.parse import urlparse
from OpenSSL import SSL
import scrapy
from scrapy.core.downloader.contextfactory import BrowserLikeContextFactory


class GovMxContextFactory(BrowserLikeContextFactory):
    def getContext(self, hostname=None, port=None):
        ctx = super().getContext(hostname, port)
        ctx.set_options(SSL.OP_NO_SSLv2)
        try:
            ctx.set_cipher_list(b"DEFAULT:@SECLEVEL=1")
        except Exception:
            pass
        return ctx


class MetroEstacionesSpider(scrapy.Spider):
    name = "metro_estaciones"
    lineas = [
        "linea-1", "linea-2", "linea-3", "linea-4",
        "linea-5", "linea-6", "linea-7", "linea-8",
        "linea-9", "linea-a", "linea-b", "linea-12",
    ]
    start_urls = [
        f"https://www.metro.cdmx.gob.mx/la-red/{linea}" for linea in lineas
    ]
    custom_settings = {
        "USER_AGENT": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 Chrome/131.0.0.0 Safari/537.36",
        "ROBOTSTXT_OBEY": False,
        "CONCURRENT_REQUESTS": 2,
        "DOWNLOAD_DELAY": 0.5,
        "DOWNLOAD_TIMEOUT": 30,
        "RETRY_ENABLED": True,
        "RETRY_TIMES": 3,
        "LOG_LEVEL": "ERROR",
        "DOWNLOADER_CLIENTCONTEXTFACTORY": "src.scraper.GovMxContextFactory",
    }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.estaciones_lineas = {}

    @staticmethod
    def _normalizar(texto):
        limpio = "".join(
            c for c in unicodedata.normalize("NFD", texto.strip().upper())
            if unicodedata.category(c) != "Mn"
        )
        return " ".join(limpio.split())

    def parse(self, response):
        slug_linea = urlparse(response.url).path.rstrip("/").split("/")[-1]
        nombre_linea = self._normalizar(slug_linea.replace("-", " "))
        excluir = {"mapa-de-la-red", "horarios-de-servicio", "tarifas", "accesibilidad"}

        for enlace in response.css("a[href]"):
            ruta = urlparse(enlace.attrib.get("href", "")).path.strip("/")
            partes = ruta.split("/")
            if len(partes) != 3 or partes[0] != "la-red" or partes[2] in excluir:
                continue

            texto = " ".join(enlace.css("::text").getall())
            estacion = self._normalizar(texto)
            if not estacion:
                estacion = self._normalizar(partes[2].replace("-", " "))

            if estacion not in self.estaciones_lineas:
                self.estaciones_lineas[estacion] = set()
            self.estaciones_lineas[estacion].add(nombre_linea)

    def closed(self, reason):
        os.makedirs("data", exist_ok=True)
        ruta = "data/estaciones_meta.csv"
        with open(ruta, "w", encoding="utf-8", newline="") as archivo:
            escritor = csv.DictWriter(
                archivo,
                fieldnames=["estacion", "num_lineas", "es_transbordo", "lineas"],
            )
            escritor.writeheader()
            for estacion, lineas in sorted(self.estaciones_lineas.items()):
                num = len(lineas)
                escritor.writerow({
                    "estacion": estacion,
                    "num_lineas": num,
                    "es_transbordo": 1 if num > 1 else 0,
                    "lineas": "|".join(sorted(lineas)),
                })
        print(f"Estaciones extraidas: {len(self.estaciones_lineas)}")