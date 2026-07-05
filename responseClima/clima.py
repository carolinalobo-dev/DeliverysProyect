import json
import requests

def consultarClima():
    url_api = "https://api.open-meteo.com/v1/forecast"
    parametros = {
        "latitude": -34.61315,
        "longitude": -58.37723,
        "current": "temperature_2m,relative_humidity_2m,surface_pressure,wind_speed_10m",
        "timezone": "America/Argentina/Buenos_Aires"

    }
    print("Consultando clima...")
    try:
        response = requests.get(url_api, params=parametros)
        if response.status_code == 200:
            datos = response.json()

            clima_actual = datos.get("current", {})
            temperatura = clima_actual.get("temperature_2m")
            humedad = clima_actual.get("relative_humidity_2m")
            presion = clima_actual.get("surface_pressure")
            viento = clima_actual.get("wind_speed_10m")

            print(f"""
                REPORTE DEL CLIMA DE HOY
                ============================
                    TEMPERATURA : {temperatura}°C/n
                    HUMEDAD : {humedad} % /n
                    PRESION : {presion} Pa /n
                    VIENTO : {viento} km/h /n
                """)
        else:
            print(f"Hubo un error en la peticion. Codigo de estado: {response.status_code}")
            print(f"detalle de error : {response.text}")
    except requests.exceptions.RequestException as e:
        print(f"Error de red al conectar api: {e}")

if __name__ == "__main__":
    consultarClima()