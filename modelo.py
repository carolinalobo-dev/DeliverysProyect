"""
Modelo — Sistema de Monitoreo y Gestión Logística de Despacho Seguro (CABA)

Contiene toda la lógica de negocio y el acceso a las APIs externas:
Nominatim (geocodificación), OSRM (ruteo), Open-Meteo (clima) y la API
de Transporte GCBA (alertas de subte y EcoBici).

Este módulo no depende de Tkinter ni de ningún elemento de interfaz:
solo hace cálculos y peticiones HTTP, y devuelve datos simples (dicts,
tuplas, listas) para que el Controlador se los pase a la Vista.
"""

import requests
from datetime import datetime

# ── Credenciales / endpoints API GCBA ────────────────────────────────
GCBA_CLIENT_ID = "09d5119087564abe95e0b062200f32ae"
GCBA_CLIENT_SECRET = "3Cb1AD4CFCd34100B2F7e4a3143A2a3C"
GCBA_BASE_URL = "https://apitransporte.buenosaires.gob.ar"

NOMINATIM_URL = "https://nominatim.openstreetmap.org/search"
OSRM_URL = "https://router.project-osrm.org/route/v1/driving"
OPEN_METEO_URL = "https://api.open-meteo.com/v1/forecast"

USER_AGENT = {"User-Agent": "LogisticaDespacho/2.0"}


class Modelo:
    """Encapsula el estado de datos y la lógica de negocio de la aplicación."""

    def __init__(self):
        self.despachos_log = []
        self.ecobici_datos = None  # caché: None = aún no se descargó

    # ── Tráfico ───────────────────────────────────────────────────
    @staticmethod
    def factor_trafico(hora_texto):
        """Devuelve (factor, estado_texto, nivel) según la hora HH:MM."""
        h = datetime.strptime(hora_texto, "%H:%M")
        d = h.hour + h.minute / 60.0
        if 7.0 <= d < 10.0:
            return 2.0, "Hora pico mañana", "alto"
        elif 16.0 <= d < 19.0:
            return 2.5, "Hora pico tarde", "critico"
        elif 10.0 <= d < 16.0:
            return 1.2, "Tráfico normal", "medio"
        else:
            return 1.0, "Tráfico fluido", "bajo"

    # ── Geocodificación (Nominatim) ─────────────────────────────────
    @staticmethod
    def geocodificar(direccion):
        """Convierte una dirección de texto en (lat, lon) dentro de CABA."""
        r = requests.get(
            NOMINATIM_URL,
            params={"format": "json", "q": f"{direccion}, CABA, Argentina"},
            headers=USER_AGENT, timeout=10).json()
        if not r:
            raise Exception(
                f"No se encontró la dirección: {direccion}.\n"
                "Verificá que sea una dirección dentro de CABA.")
        return float(r[0]["lat"]), float(r[0]["lon"])

    # ── Ruteo (OSRM) ─────────────────────────────────────────────────
    @staticmethod
    def calcular_rutas(ls, lo, ld, lo_d, factor, estado_tr):
        """Consulta OSRM y arma hasta 3 rutas alternativas etiquetadas."""
        resp = requests.get(
            f"{OSRM_URL}/{lo},{ls};{lo_d},{ld}"
            f"?overview=full&geometries=geojson&alternatives=3",
            timeout=15).json()
        if "routes" not in resp or not resp["routes"]:
            raise Exception("El servicio de rutas no devolvió un resultado válido.")

        raw_routes = resp["routes"]
        by_time = sorted(raw_routes, key=lambda r: r["duration"])
        by_dist = sorted(raw_routes, key=lambda r: r["distance"])

        def _build_ruta(r, etiqueta, lbl_extra=""):
            return {
                "etiqueta": etiqueta,
                "extra": lbl_extra,
                "dist_km": r["distance"] / 1000,
                "dur_min": int((r["duration"] / 60) * factor),
                "coords": r["geometry"]["coordinates"],
            }

        rutas = [_build_ruta(by_time[0], "Más rápida",
                              f"menor tiempo · tráfico {estado_tr.lower()}")]

        # Más corta: distinta a la más rápida si existe alternativa
        if len(by_dist) > 1 and by_dist[0]["distance"] == by_time[0]["distance"]:
            corta_r = by_dist[1]
        else:
            corta_r = by_dist[0]
        rutas.append(_build_ruta(corta_r, "Más corta", "menor distancia"))

        # Menos incidencias: la ruta restante, o la 3ª si existe
        usadas = {id(by_time[0]), id(corta_r)}
        tercera = next((r for r in raw_routes if id(r) not in usadas), None)
        if tercera is None:
            tercera = raw_routes[0]
            lbl3 = "Alternativa (única disponible)"
        else:
            lbl3 = "menos semáforos y giros"
        rutas.append(_build_ruta(tercera, "Menos incidencias", lbl3))

        return rutas

    # ── Clima (Open-Meteo) ───────────────────────────────────────────
    @staticmethod
    def consultar_clima(lat, lon):
        """Devuelve (temp, cielo, riesgo_climatico) para una coordenada."""
        cl = requests.get(
            OPEN_METEO_URL,
            params={"latitude": lat, "longitude": lon,
                    "current": "temperature_2m,weather_code"},
            timeout=10).json()
        temp = cl["current"]["temperature_2m"]
        wcode = cl["current"]["weather_code"]

        if 51 <= wcode <= 67:
            cielo, riesgo_c = "Lluvioso", "medio"
        elif wcode >= 95:
            cielo, riesgo_c = "Tormenta", "alto"
        else:
            cielo, riesgo_c = "Despejado", "bajo"
        return temp, cielo, riesgo_c

    # ── Evaluación de riesgo combinado (tráfico + clima) ─────────────
    @staticmethod
    def evaluar_riesgo(cielo, nivel_tr):
        """Devuelve (clave_color, mensaje) según clima y tráfico combinados."""
        if cielo == "Tormenta" or nivel_tr == "critico":
            return "riesgo_alto", "RIESGO ALTO — Tormenta o tráfico crítico"
        elif cielo == "Lluvioso" or nivel_tr == "alto":
            return "precaucion", "PRECAUCIÓN — Condiciones adversas"
        else:
            return "seguro", "RUTA SEGURA — Condiciones favorables"

    # ── EcoBici (GCBA GBFS) ──────────────────────────────────────────
    def obtener_ecobici(self):
        """Descarga (con caché en memoria) la info + estado de estaciones EcoBici."""
        if self.ecobici_datos is None:
            params = {"client_id": GCBA_CLIENT_ID, "client_secret": GCBA_CLIENT_SECRET}
            r_info = requests.get(
                f"{GCBA_BASE_URL}/ecobici/gbfs/stationInformation",
                params=params, timeout=12).json()
            r_stat = requests.get(
                f"{GCBA_BASE_URL}/ecobici/gbfs/stationStatus",
                params=params, timeout=12).json()

            info_map = {s["station_id"]: s for s in r_info["data"]["stations"]}
            status_map = {s["station_id"]: s for s in r_stat["data"]["stations"]}

            self.ecobici_datos = [
                {
                    "nombre": info.get("name", sid),
                    "lat": info.get("lat"),
                    "lon": info.get("lon"),
                    "bikes": status_map.get(sid, {}).get("num_bikes_available", 0),
                    "docks": status_map.get(sid, {}).get("num_docks_available", 0),
                }
                for sid, info in info_map.items()
            ]
        return self.ecobici_datos

    # ── Alertas GCBA (subtes, GTFS-RT) ────────────────────────────────
    @staticmethod
    def obtener_alertas_gcba():
        """Consulta las alertas activas de servicio de subtes (respuesta cruda)."""
        resp = requests.get(
            f"{GCBA_BASE_URL}/subtes/serviceAlerts",
            params={"client_id": GCBA_CLIENT_ID,
                    "client_secret": GCBA_CLIENT_SECRET,
                    "json": 1},
            timeout=12)
        resp.raise_for_status()
        return resp.json()

    @staticmethod
    def parsear_alertas(data):
        """Convierte la respuesta cruda de GCBA en una lista de dicts simples."""
        entidades = data.get("entity", [])
        alertas = []
        for ent in entidades:
            al = ent.get("alert", {})
            trad = al.get("header_text", {}).get("translation", [])
            hdr = trad[0].get("text", "Sin descripción") if trad else "Sin descripción"
            d_tr = al.get("description_text", {}).get("translation", [])
            desc = d_tr[0].get("text", "") if d_tr else ""
            afect = al.get("informed_entity", [])
            lineas = list({str(a["route_id"]) for a in afect if a.get("route_id")})
            alertas.append({"header": hdr, "descripcion": desc, "lineas": lineas})
        return alertas

    # ── Historial de despachos ─────────────────────────────────────
    def registrar_despacho(self, ts, salida, destino, dist_km, dur_min, cielo):
        """Arma la línea de historial, la guarda en memoria y la devuelve."""
        registro = (f"[{ts}]  {salida[:20]}… → {destino[:20]}…  "
                    f"|  {dist_km:.1f}km  {dur_min}min  {cielo}")
        self.despachos_log.insert(0, registro)
        return registro
