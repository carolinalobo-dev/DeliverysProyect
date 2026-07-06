"""
Controlador — conecta la Vista (Tkinter) con el Modelo (lógica de negocio
y APIs externas). Coordina los hilos de red (threading) y actualiza la
interfaz mediante root.after(), para no bloquear el hilo principal de
Tkinter mientras se hacen las peticiones HTTP.
"""

import threading
from datetime import datetime

import requests


class Controlador:
    """Orquesta las acciones del usuario: llama al Modelo y actualiza la Vista."""

    def __init__(self, root, modelo):
        self.root = root
        self.modelo = modelo
        self.vista = None  # se asigna después de crear la Vista (ver main.py)

        # Estado de la última consulta de rutas
        self.rutas_actuales = []
        self.ruta_seleccionada = 0
        self.ultima_geo = None  # (ls, lo, ld, lo_d) del último cálculo

        # Estado de EcoBici
        self.ecobici_visible = False
        self.ecobici_markers = []

    # ── Planificador de ruta ─────────────────────────────────────────
    def calcular_recorrido(self):
        salida = self.vista.entrada_salida.get().strip()
        destino = self.vista.entrada_destino.get().strip()
        hora_txt = self.vista.entrada_hora.get().strip()

        if not salida or not destino or not hora_txt:
            self.vista.mostrar_advertencia("Datos incompletos", "Complete todos los campos.")
            return
        try:
            factor, estado_tr, nivel_tr = self.modelo.factor_trafico(hora_txt)
        except ValueError:
            self.vista.mostrar_advertencia(
                "Formato inválido", "Ingrese la hora como HH:MM  (ej: 08:30).")
            return

        self.vista.set_calculando(True)
        self.vista.set_estado("Geocodificando origen…")

        def _work():
            try:
                ls, lo = self.modelo.geocodificar(salida)

                self.vista.set_estado("Geocodificando destino…")
                ld, lo_d = self.modelo.geocodificar(destino)

                self.vista.set_estado("Calculando rutas alternativas (OSRM)…")
                rutas = self.modelo.calcular_rutas(ls, lo, ld, lo_d, factor, estado_tr)

                self.vista.set_estado("Consultando clima (Open-Meteo)…")
                temp, cielo, _riesgo_c = self.modelo.consultar_clima(ld, lo_d)

                self.root.after(0, lambda: self._on_calculo_ok(
                    rutas, temp, cielo, estado_tr, nivel_tr,
                    ls, lo, ld, lo_d, salida, destino))

            except requests.exceptions.ConnectionError:
                self.root.after(0, lambda: self._on_calculo_error(
                    "Sin conexión a internet.\nVerificá tu red e intentá de nuevo."))
            except requests.exceptions.Timeout:
                self.root.after(0, lambda: self._on_calculo_error(
                    "Tiempo de espera agotado.\nEl servidor tardó demasiado en responder."))
            except Exception as exc:
                self.root.after(0, lambda: self._on_calculo_error(str(exc)))

        threading.Thread(target=_work, daemon=True).start()

    def _on_calculo_error(self, msg):
        self.vista.mostrar_error("Error", msg)
        self.vista.set_calculando(False)
        self.vista.set_estado("Error al calcular")

    def _on_calculo_ok(self, rutas, temp, cielo, estado_tr, nivel_tr,
                       ls, lo, ld, lo_d, salida, destino):
        dist_km = rutas[0]["dist_km"]
        dur_min = rutas[0]["dur_min"]

        self.rutas_actuales = rutas
        self.ruta_seleccionada = 0
        self.ultima_geo = (ls, lo, ld, lo_d)

        self.vista.actualizar_resultados(dist_km, dur_min, temp, cielo, estado_tr)

        clave_color, msg = self.modelo.evaluar_riesgo(cielo, nivel_tr)
        self.vista.actualizar_alerta_riesgo(clave_color, msg)

        self.vista.actualizar_botones_rutas(rutas, 0, self._on_click_ruta)

        # delete_all_marker borra todo, incluyendo EcoBici, por eso se limpia el registro
        self.vista.limpiar_mapa()
        self.ecobici_markers.clear()
        self.vista.dibujar_rutas(rutas, 0, ls, lo, ld, lo_d)

        # Si EcoBici estaba visible, volver a renderizarlo sobre la nueva vista
        if self.ecobici_visible and self.modelo.ecobici_datos:
            self.ecobici_markers = self.vista.renderizar_ecobici(self.modelo.ecobici_datos)

        ts = datetime.now().strftime("%H:%M:%S")
        registro = self.modelo.registrar_despacho(ts, salida, destino, dist_km, dur_min, cielo)
        self.vista.agregar_historial(registro)

        self.vista.set_calculando(False)
        self.vista.set_estado(f"Último cálculo: {ts}")

    def _on_click_ruta(self, idx):
        if not self.ultima_geo:
            return
        ls, lo, ld, lo_d = self.ultima_geo
        self.seleccionar_ruta(idx, ls, lo, ld, lo_d)

    def seleccionar_ruta(self, idx, ls, lo, ld, lo_d):
        self.ruta_seleccionada = idx
        rt = self.rutas_actuales[idx]
        self.vista.actualizar_distancia_tiempo(rt["dist_km"], rt["dur_min"])
        self.vista.marcar_ruta_seleccionada(idx)

        self.vista.limpiar_mapa()
        self.vista.dibujar_rutas(self.rutas_actuales, idx, ls, lo, ld, lo_d)

        if self.ecobici_visible and self.modelo.ecobici_datos:
            self.ecobici_markers = self.vista.renderizar_ecobici(self.modelo.ecobici_datos)

    # ── EcoBici ──────────────────────────────────────────────────────
    def toggle_ecobici(self):
        if self.ecobici_visible:
            for m in self.ecobici_markers:
                m.delete()
            self.ecobici_markers.clear()
            self.ecobici_visible = False
            self.vista.set_ecobici_boton(False)
            self.vista.set_estado("Estaciones EcoBici ocultadas")
            return

        # Mostrar — si ya hay caché en el Modelo no vuelve a descargar
        self.vista.set_ecobici_cargando(True)
        self.vista.set_estado("Consultando API EcoBici — GCBA…")

        def _fetch():
            try:
                estaciones = self.modelo.obtener_ecobici()
                self.root.after(0, lambda: self._on_ecobici_ok(estaciones))
            except requests.exceptions.ConnectionError:
                self.root.after(0, lambda: self._on_ecobici_error("Sin conexión a internet."))
            except requests.exceptions.Timeout:
                self.root.after(0, lambda: self._on_ecobici_error(
                    "Tiempo de espera agotado (API GCBA EcoBici)."))
            except Exception as e:
                self.root.after(0, lambda: self._on_ecobici_error(str(e)))

        threading.Thread(target=_fetch, daemon=True).start()

    def _on_ecobici_ok(self, estaciones):
        self.ecobici_markers = self.vista.renderizar_ecobici(estaciones)
        self.ecobici_visible = True
        self.vista.set_ecobici_cargando(False)
        self.vista.set_ecobici_boton(True)
        self.vista.set_estado(f"EcoBici: {len(self.ecobici_markers)} estaciones activas en el mapa")

    def _on_ecobici_error(self, msg):
        self.vista.mostrar_error("Error EcoBici", msg)
        self.vista.set_ecobici_cargando(False)
        self.vista.set_ecobici_boton(False)
        self.vista.set_estado("Error al cargar EcoBici")

    # ── Alertas GCBA ─────────────────────────────────────────────────
    def cargar_alertas(self):
        self.vista.iniciar_carga_alertas()
        self.vista.set_estado("Consultando alertas de subtes — API GCBA…")

        def _fetch():
            try:
                data = self.modelo.obtener_alertas_gcba()
                alertas = self.modelo.parsear_alertas(data)
                self.root.after(0, lambda: self._on_alertas_ok(alertas))
            except requests.exceptions.HTTPError as e:
                self.root.after(0, lambda: self._on_alertas_error(
                    f"Error HTTP {e.response.status_code}"))
            except requests.exceptions.ConnectionError:
                self.root.after(0, lambda: self._on_alertas_error("Sin conexión a internet."))
            except requests.exceptions.Timeout:
                self.root.after(0, lambda: self._on_alertas_error("Tiempo de espera agotado."))
            except Exception as e:
                self.root.after(0, lambda: self._on_alertas_error(str(e)))

        threading.Thread(target=_fetch, daemon=True).start()

    def _on_alertas_ok(self, alertas):
        self.vista.mostrar_alertas(alertas)
        self.vista.set_estado(f"GCBA: {len(alertas)} alerta(s) activa(s)")

    def _on_alertas_error(self, msg):
        self.vista.mostrar_alertas([], error=msg)
        self.vista.set_estado(f"Error GCBA: {msg[:50]}")
