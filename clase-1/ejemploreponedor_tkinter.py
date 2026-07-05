import tkinter as tk
from tkinter import ttk
import threading
import time
import random
import queue


class Repositor(threading.Thread):
    def __init__(self, estante, cola_gui, nombre):
        super().__init__(name=nombre)
        self.estante = estante
        self.cola_gui = cola_gui

    def run(self):
        for i in range(1, 6):
            time.sleep(random.uniform(0.3, 0.8))
            producto = f"Caja-{i} de {self.name}"

            self.estante.put(producto)
            self.cola_gui.put(
                f"[{self.name}] Colocó: {producto}. (Disponibles: {self.estante.qsize()})"
            )


class Consumidor(threading.Thread):
    def __init__(self, estante, cola_gui, nombre):
        super().__init__(name=nombre)
        self.estante = estante
        self.cola_gui = cola_gui

    def run(self):
        for _ in range(5):
            time.sleep(random.uniform(0.5, 1.0))

            producto = self.estante.get()
            self.cola_gui.put(
                f"[{self.name}] Retiró y compró: {producto}. (Disponibles: {self.estante.qsize()})"
            )
            self.estante.task_done()


class App:
    def __init__(self, root):
        self.root = root
        self.root.title("Simulación Supermercado")
        self.root.geometry("700x450")

        self.estante = None
        self.cola_gui = queue.Queue()
        self.hilos = []

        self.frame_top = ttk.Frame(root, padding=10)
        self.frame_top.pack(fill="x")

        self.boton_iniciar = ttk.Button(
            self.frame_top, text="Iniciar simulación", command=self.iniciar_simulacion
        )
        self.boton_iniciar.pack(side="left", padx=5)

        self.label_estado = ttk.Label(self.frame_top, text="Stock actual: 0")
        self.label_estado.pack(side="left", padx=15)

        self.texto = tk.Text(root, height=20, width=80, state="disabled")
        self.texto.pack(fill="both", expand=True, padx=10, pady=10)

        self.root.after(100, self.procesar_cola_gui)

    def escribir_log(self, mensaje):
        self.texto.config(state="normal")
        self.texto.insert("end", mensaje + "\n")
        self.texto.see("end")
        self.texto.config(state="disabled")

    def iniciar_simulacion(self):
        self.texto.config(state="normal")
        self.texto.delete("1.0", "end")
        self.texto.config(state="disabled")

        self.estante = queue.Queue(maxsize=5)
        self.hilos = []

        self.escribir_log("Abriendo el supermercado...")

        repositor_1 = Repositor(self.estante, self.cola_gui, "Repositor-A")
        consumidor_1 = Consumidor(self.estante, self.cola_gui, "Cliente-X")

        self.hilos.extend([repositor_1, consumidor_1])

        self.boton_iniciar.config(state="disabled")

        for hilo in self.hilos:
            hilo.start()

        threading.Thread(target=self.esperar_fin, daemon=True).start()

    def esperar_fin(self):
        for hilo in self.hilos:
            hilo.join()

        self.cola_gui.put("Supermercado cerrado. Todo el stock fue repuesto y vendido.")
        self.cola_gui.put("__FIN__")

    def procesar_cola_gui(self):
        try:
            while True:
                mensaje = self.cola_gui.get_nowait()

                if mensaje == "__FIN__":
                    self.boton_iniciar.config(state="normal")
                else:
                    self.escribir_log(mensaje)
                    if self.estante is not None:
                        self.label_estado.config(
                            text=f"Stock actual: {self.estante.qsize()}"
                        )

        except queue.Empty:
            pass

        self.root.after(100, self.procesar_cola_gui)


if __name__ == "__main__":
    root = tk.Tk()
    app = App(root)
    root.mainloop()