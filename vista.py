"""
Vista — Interfaz gráfica (Tkinter) del Sistema de Monitoreo y Gestión
Logística de Despacho Seguro (CABA).

Este módulo solo construye widgets y expone métodos para que el
Controlador actualice lo que se muestra en pantalla. No contiene
lógica de negocio ni llamadas de red: los botones invocan métodos
del Controlador, nunca hacen requests directamente.
"""

import tkinter as tk
from tkinter import messagebox, ttk
import tkintermapview

# ── Paleta de colores ────────────────────────────────────────────────
C_BG = "#1e2a3a"
C_PANEL = "#2c3e50"
C_DARK = "#1a252f"
C_ENTRY = "#34495e"
C_BTN = "#2980b9"
C_GREEN = "#16a085"
C_RED = "#e74c3c"
C_ORANGE = "#e67e22"
C_VIOLET = "#8e44ad"
C_TEXT = "#ecf0f1"
C_MUTED = "#7f8c8d"

RUTA_COLORES = ["deepskyblue", "#2ecc71", "#e67e22"]
RUTA_COLORES_DIM = ["#1a6680", "#1a7a43", "#8a4a0f"]

# Mapeo entre la clave de riesgo que devuelve el Modelo y el color a mostrar
COLOR_RIESGO = {
    "riesgo_alto": C_RED,
    "precaucion": C_ORANGE,
    "seguro": C_GREEN,
}


class Vista:
    """Construye y administra todos los widgets de la aplicación."""

    def __init__(self, root, controlador):
        self.root = root
        self.controlador = controlador
        self._paths_mapa = []

        self._construir_ventana()
        self._construir_barra_estado()
        self._construir_panel_izquierdo()
        self._construir_panel_mapa()

    # ── Construcción de la ventana principal ────────────────────────
    def _construir_ventana(self):
        self.root.title("Sistema de Monitoreo y Gestión Logística de Despacho Seguro — CABA")
        self.root.geometry("1140x700")
        self.root.minsize(900, 580)
        self.root.configure(bg=C_BG)

        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TNotebook", background=C_PANEL, borderwidth=0, tabmargins=0)
        style.configure("TNotebook.Tab", background=C_DARK, foreground=C_MUTED,
                        padding=[12, 5], font=("Arial", 9))
        style.map("TNotebook.Tab",
                  background=[("selected", C_BTN)],
                  foreground=[("selected", "white")])
        style.configure("TFrame", background=C_PANEL)

    def _construir_barra_estado(self):
        bar_estado = tk.Frame(self.root, bg=C_DARK, height=22)
        bar_estado.pack(side=tk.BOTTOM, fill=tk.X)
        bar_estado.pack_propagate(False)
        self.lbl_estado = tk.Label(bar_estado, text="  Sistema listo", bg=C_DARK, fg=C_MUTED,
                                   font=("Arial", 8), anchor="w")
        self.lbl_estado.pack(side=tk.LEFT, fill=tk.X, expand=True)
        tk.Label(bar_estado, text="GCBA API  |  OSRM  |  Nominatim  |  Open-Meteo  ",
                bg=C_DARK, fg="#3d5166", font=("Arial", 8)).pack(side=tk.RIGHT)

    def _construir_panel_izquierdo(self):
        fr_izq = tk.Frame(self.root, bg=C_PANEL, width=380)
        fr_izq.pack(side=tk.LEFT, fill=tk.Y)
        fr_izq.pack_propagate(False)

        tk.Label(fr_izq, text="DESPACHO SEGURO", bg=C_PANEL, fg=C_TEXT,
                 font=("Arial", 13, "bold")).pack(pady=(14, 1))
        tk.Label(fr_izq, text="Sistema Logístico · Ciudad de Buenos Aires",
                 bg=C_PANEL, fg=C_MUTED, font=("Arial", 8)).pack()
        tk.Frame(fr_izq, height=1, bg=C_ENTRY).pack(fill=tk.X, padx=10, pady=8)

        notebook = ttk.Notebook(fr_izq)
        notebook.pack(fill=tk.BOTH, expand=True, padx=6)

        self._construir_tab_planificador(notebook)
        self._construir_tab_alertas(notebook)

    # ── Helpers de creación de widgets ──────────────────────────────
    def _lbl(self, p, texto):
        tk.Label(p, text=texto, bg=C_PANEL, fg="#bdc3c7",
                 font=("Arial", 9, "bold"), anchor="w").pack(fill=tk.X, padx=14, pady=(8, 1))

    def _entry(self, p):
        e = tk.Entry(p, font=("Arial", 10), bg=C_ENTRY, fg=C_TEXT,
                     insertbackground=C_TEXT, relief="flat", bd=4)
        e.pack(fill=tk.X, padx=14, pady=(0, 2))
        return e

    # ── Tab 1 · Planificador ─────────────────────────────────────────
    def _construir_tab_planificador(self, notebook):
        tab1 = ttk.Frame(notebook, style="TFrame")
        notebook.add(tab1, text="  Planificador  ")

        self._lbl(tab1, "Punto de salida:")
        self.entrada_salida = self._entry(tab1)
        self._lbl(tab1, "Punto de destino:")
        self.entrada_destino = self._entry(tab1)
        self._lbl(tab1, "Hora de salida (HH:MM):")
        self.entrada_hora = self._entry(tab1)
        self.entrada_hora.insert(0, "12:00")

        self.btn_calcular = tk.Button(
            tab1, text="Calcular Recorrido",
            bg=C_BTN, fg="white", font=("Arial", 10, "bold"),
            relief="flat", cursor="hand2", pady=6,
            command=self.controlador.calcular_recorrido)
        self.btn_calcular.pack(fill=tk.X, padx=14, pady=(10, 4))

        # Cuadro de resultados
        fr_res = tk.Frame(tab1, bg=C_DARK)
        fr_res.pack(fill=tk.X, padx=14, pady=6)
        kw = dict(bg=C_DARK, fg=C_TEXT, font=("Courier", 9), anchor="w")
        self.lbl_dist = tk.Label(fr_res, text="  Distancia:  —", **kw)
        self.lbl_tiempo = tk.Label(fr_res, text="  Tiempo est: —", **kw)
        self.lbl_clima = tk.Label(fr_res, text="  Clima:  —", **kw)
        self.lbl_trafico = tk.Label(fr_res, text="  Tráfico:  —", **kw)
        for w in (self.lbl_dist, self.lbl_tiempo, self.lbl_clima, self.lbl_trafico):
            w.pack(fill=tk.X, pady=1)

        # Selector de rutas alternativas
        tk.Label(tab1, text="Rutas alternativas:", bg=C_PANEL, fg="#bdc3c7",
                 font=("Arial", 9, "bold"), anchor="w").pack(fill=tk.X, padx=14, pady=(6, 2))

        fr_rutas = tk.Frame(tab1, bg=C_PANEL)
        fr_rutas.pack(fill=tk.X, padx=14, pady=(0, 4))

        self.btns_rutas = []
        etiquetas_init = ["  Más rápida", "  Más corta", "  Menos incidencias"]
        for i, etq in enumerate(etiquetas_init):
            b = tk.Button(fr_rutas, text=etq, bg=C_DARK, fg=C_MUTED,
                          font=("Courier", 7), relief="flat", anchor="w",
                          justify="left", state="disabled", pady=3,
                          highlightbackground=RUTA_COLORES[i], highlightthickness=2)
            b.pack(fill=tk.X, pady=2)
            self.btns_rutas.append(b)

        self.lbl_alerta = tk.Label(
            tab1, text="Ingrese origen y destino para calcular",
            bg=C_PANEL, fg=C_MUTED, font=("Arial", 9, "bold"),
            wraplength=340, justify="center")
        self.lbl_alerta.pack(pady=4, padx=14)

        tk.Frame(tab1, height=1, bg=C_ENTRY).pack(fill=tk.X, padx=10, pady=4)

        tk.Label(tab1, text="Historial de despachos:", bg=C_PANEL, fg="#bdc3c7",
                 font=("Arial", 9, "bold")).pack(anchor="w", padx=14)

        fr_hist = tk.Frame(tab1, bg=C_PANEL)
        fr_hist.pack(fill=tk.X, padx=14, pady=(2, 10))
        scr_hist = tk.Scrollbar(fr_hist, orient="vertical")
        scr_hist.pack(side=tk.RIGHT, fill=tk.Y)
        self.lb_historial = tk.Listbox(
            fr_hist, yscrollcommand=scr_hist.set, height=5,
            bg=C_DARK, fg="#8899aa", font=("Courier", 7),
            relief="flat", bd=0, selectbackground=C_BTN, activestyle="none")
        self.lb_historial.pack(side=tk.LEFT, fill=tk.X, expand=True)
        scr_hist.config(command=self.lb_historial.yview)

    # ── Tab 2 · Alertas GCBA ─────────────────────────────────────────
    def _construir_tab_alertas(self, notebook):
        tab2 = ttk.Frame(notebook, style="TFrame")
        notebook.add(tab2, text="  Alertas GCBA  ")

        tk.Label(tab2, text="Alertas de Servicio en Tiempo Real",
                 bg=C_PANEL, fg=C_TEXT, font=("Arial", 10, "bold")).pack(pady=(12, 2))
        tk.Label(tab2, text="Fuente: API Transporte — Ciudad de Buenos Aires",
                 bg=C_PANEL, fg=C_MUTED, font=("Arial", 8)).pack()

        self.btn_gcba = tk.Button(
            tab2, text="Actualizar alertas GCBA",
            bg=C_GREEN, fg="white", font=("Arial", 9, "bold"),
            relief="flat", cursor="hand2", pady=5,
            command=self.controlador.cargar_alertas)
        self.btn_gcba.pack(fill=tk.X, padx=14, pady=10)

        fr_lb = tk.Frame(tab2, bg=C_PANEL)
        fr_lb.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0, 10))
        scr_a = tk.Scrollbar(fr_lb)
        scr_a.pack(side=tk.RIGHT, fill=tk.Y)
        self.lb_alertas = tk.Listbox(
            fr_lb, yscrollcommand=scr_a.set,
            bg=C_DARK, fg=C_TEXT, font=("Arial", 8),
            relief="flat", bd=0, selectbackground=C_BTN, activestyle="none")
        self.lb_alertas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scr_a.config(command=self.lb_alertas.yview)
        self.lb_alertas.insert(tk.END, "")
        self.lb_alertas.insert(tk.END, "  Presione 'Actualizar alertas GCBA' para consultar")
        self.lb_alertas.insert(tk.END, "  las alertas activas de la red de subtes de CABA.")

    # ── Panel derecho · Mapa ─────────────────────────────────────────
    def _construir_panel_mapa(self):
        fr_der = tk.Frame(self.root, bg=C_BG)
        fr_der.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True)

        fr_ctrl = tk.Frame(fr_der, bg=C_DARK, height=36)
        fr_ctrl.pack(side=tk.TOP, fill=tk.X)
        fr_ctrl.pack_propagate(False)

        tk.Label(fr_ctrl, text="  MAPA EN VIVO", bg=C_DARK, fg=C_MUTED,
                 font=("Arial", 8, "bold")).pack(side=tk.LEFT, padx=(10, 20))

        self.btn_ecobici = tk.Button(
            fr_ctrl, text="Mostrar estaciones EcoBici",
            bg=C_VIOLET, fg="white", font=("Arial", 8, "bold"),
            relief="flat", cursor="hand2", padx=10,
            command=self.controlador.toggle_ecobici)
        self.btn_ecobici.pack(side=tk.LEFT, pady=5)

        # Leyenda de colores EcoBici
        fr_ley = tk.Frame(fr_ctrl, bg=C_DARK)
        fr_ley.pack(side=tk.LEFT, padx=16)
        for color, texto in [("#27ae60", "4+ bicis"), ("#e67e22", "1–3 bicis"), ("#e74c3c", "Sin bicis")]:
            tk.Label(fr_ley, text="■", bg=C_DARK, fg=color, font=("Arial", 11)).pack(side=tk.LEFT)
            tk.Label(fr_ley, text=f" {texto}   ", bg=C_DARK, fg=C_MUTED, font=("Arial", 7)).pack(side=tk.LEFT)

        self.mapa = tkintermapview.TkinterMapView(fr_der, corner_radius=0)
        self.mapa.pack(fill=tk.BOTH, expand=True)
        self.mapa.set_position(-34.6037, -58.3816)
        self.mapa.set_zoom(12)

    # ── Utilidades genéricas (llamadas por el Controlador) ───────────
    def set_estado(self, msg):
        self.lbl_estado.config(text=f"  {msg}")

    def mostrar_error(self, titulo, msg):
        messagebox.showerror(titulo, msg)

    def mostrar_advertencia(self, titulo, msg):
        messagebox.showwarning(titulo, msg)

    # ── Planificador ─────────────────────────────────────────────────
    def set_calculando(self, activo):
        if activo:
            self.btn_calcular.config(state="disabled", text="Calculando…")
        else:
            self.btn_calcular.config(state="normal", text="Calcular Recorrido")

    def actualizar_resultados(self, dist_km, dur_min, temp, cielo, estado_tr):
        self.lbl_dist.config(text=f"  Distancia:  {dist_km:.2f} km")
        self.lbl_tiempo.config(text=f"  Tiempo est: {dur_min} min")
        self.lbl_clima.config(text=f"  Clima:  {temp}°C  —  {cielo}")
        self.lbl_trafico.config(text=f"  Tráfico:  {estado_tr}")

    def actualizar_distancia_tiempo(self, dist_km, dur_min):
        self.lbl_dist.config(text=f"  Distancia:  {dist_km:.2f} km")
        self.lbl_tiempo.config(text=f"  Tiempo est: {dur_min} min")

    def actualizar_alerta_riesgo(self, clave_color, msg):
        self.lbl_alerta.config(text=msg, fg=COLOR_RIESGO.get(clave_color, C_MUTED))

    def actualizar_botones_rutas(self, rutas, idx_activa, on_click):
        """on_click(idx) es el callback del Controlador al pulsar un botón de ruta."""
        for i, btn in enumerate(self.btns_rutas):
            if i < len(rutas):
                rt = rutas[i]
                btn.config(
                    text=f"  {'●' if i == idx_activa else '○'} {rt['etiqueta']}\n"
                         f"     {rt['dist_km']:.1f} km · {rt['dur_min']} min\n"
                         f"     {rt['extra']}",
                    state="normal",
                    bg=RUTA_COLORES[i] if i == idx_activa else C_DARK,
                    relief="sunken" if i == idx_activa else "flat",
                    fg="black" if i == idx_activa else C_TEXT,
                    command=lambda idx=i: on_click(idx),
                )
            else:
                btn.config(text="  —", state="disabled", bg=C_DARK)

    def marcar_ruta_seleccionada(self, idx):
        for i, btn in enumerate(self.btns_rutas):
            if i == idx:
                btn.config(relief="sunken", bg=RUTA_COLORES[i], fg="black")
            else:
                btn.config(relief="flat", bg=C_DARK, fg=C_TEXT)

    def agregar_historial(self, registro):
        self.lb_historial.insert(0, registro)

    # ── Mapa ─────────────────────────────────────────────────────────
    def limpiar_mapa(self):
        self.mapa.delete_all_marker()
        self.mapa.delete_all_path()
        self._paths_mapa.clear()

    def dibujar_rutas(self, rutas, idx_activa, ls, lo, ld, lo_d):
        for p in self._paths_mapa:
            try:
                p.delete()
            except Exception:
                pass
        self._paths_mapa = []

        # Dibujar primero las no activas (quedan debajo)
        for i, rt in enumerate(rutas):
            if i == idx_activa:
                continue
            p = self.mapa.set_path([(c[1], c[0]) for c in rt["coords"]],
                                   color=RUTA_COLORES_DIM[i], width=2)
            self._paths_mapa.append(p)

        # Dibujar la activa encima
        rt = rutas[idx_activa]
        p = self.mapa.set_path([(c[1], c[0]) for c in rt["coords"]],
                               color=RUTA_COLORES[idx_activa], width=5)
        self._paths_mapa.append(p)

        self.mapa.set_marker(ls, lo, text="Salida")
        self.mapa.set_marker(ld, lo_d, text="Destino")
        self.mapa.set_position((ls + ld) / 2, (lo + lo_d) / 2)
        self.mapa.set_zoom(13)

    # ── EcoBici ──────────────────────────────────────────────────────
    def set_ecobici_cargando(self, cargando):
        if cargando:
            self.btn_ecobici.config(state="disabled", text="Cargando EcoBici…")
        else:
            self.btn_ecobici.config(state="normal")

    def set_ecobici_boton(self, visible):
        self.btn_ecobici.config(
            text="Ocultar estaciones EcoBici" if visible else "Mostrar estaciones EcoBici")

    def renderizar_ecobici(self, estaciones):
        """Dibuja los marcadores de EcoBici y devuelve la lista de marcadores creados."""
        marcadores = []
        for est in estaciones:
            if est["lat"] is None or est["lon"] is None:
                continue
            bikes = est["bikes"]
            if bikes >= 4:
                c_in, c_out = "#27ae60", "#1e8449"
            elif bikes >= 1:
                c_in, c_out = "#e67e22", "#d35400"
            else:
                c_in, c_out = "#e74c3c", "#c0392b"

            texto = f"{est['nombre']} ({bikes} {'bicis' if bikes != 1 else 'bici'})"
            m = self.mapa.set_marker(est["lat"], est["lon"], text=texto,
                                     marker_color_circle=c_in,
                                     marker_color_outside=c_out)
            marcadores.append(m)
        return marcadores

    # ── Alertas GCBA ─────────────────────────────────────────────────
    def iniciar_carga_alertas(self):
        self.btn_gcba.config(state="disabled", text="Consultando…")
        self.lb_alertas.delete(0, tk.END)
        self.lb_alertas.insert(tk.END, "Conectando con la API de Transporte GCBA…")

    def mostrar_alertas(self, alertas, error=None):
        self.lb_alertas.delete(0, tk.END)
        self.btn_gcba.config(state="normal", text="Actualizar alertas GCBA")

        if error:
            self.lb_alertas.insert(tk.END, f"  {error}")
            return

        if not alertas:
            self.lb_alertas.insert(tk.END, "  Sin alertas activas en este momento.")
            return

        for al in alertas:
            sufijo = f"  [Líneas: {', '.join(al['lineas'][:4])}]" if al["lineas"] else ""
            self.lb_alertas.insert(tk.END, f"  {al['header']}{sufijo}")
            desc = al["descripcion"]
            if desc and desc.strip() != al["header"].strip():
                self.lb_alertas.insert(tk.END, f"    {desc[:90]}{'…' if len(desc) > 90 else ''}")
            self.lb_alertas.insert(tk.END, "")
