import threading
import random
import time
import tkinter as tk

# Configuración
META = 500

class Animal(threading.Thread):
    def __init__(self, nombre, canvas, y, emoji, callback):
        super().__init__(name=nombre)
        self.canvas = canvas
        self.y = y
        self.emoji = emoji
        self.callback = callback
        self.x = 10
        
        self.obj = canvas.create_text(self.x, self.y, text=f"{emoji} {nombre}", anchor="w")

    def run(self):
        while self.x < META:
            time.sleep(random.uniform(0.05, 0.2))
            avance = random.randint(5, 15)
            self.x += avance
            
            # mover en GUI (thread-safe usando after)
            self.canvas.after(0, self.canvas.move, self.obj, avance, 0)

        self.callback(self.name)


class Carrera:
    def __init__(self, root):
        self.root = root
        self.canvas = tk.Canvas(root, width=600, height=200)
        self.canvas.pack()

        # línea de meta
        self.canvas.create_line(META, 0, META, 200, fill="red", width=3)

        self.resultados = []

        # crear animales
        self.animales = [
            Animal("Liebre", self.canvas, 50, "🐇", self.llego),
            Animal("Tortuga", self.canvas, 100, "🐢", self.llego),
            Animal("Puma", self.canvas, 150, "🐆", self.llego),
        ]

        # botón start
        self.btn = tk.Button(root, text="Iniciar carrera", command=self.iniciar)
        self.btn.pack()

    def iniciar(self):
        self.resultados = []
        for a in self.animales:
            a.start()

    def llego(self, nombre):
        self.resultados.append(nombre)

        if len(self.resultados) == 3:
            self.mostrar_podio()

    def mostrar_podio(self):
        texto = "🏆 Podio:\n"
        for i, nombre in enumerate(self.resultados):
            texto += f"{i+1}. {nombre}\n"

        self.canvas.create_text(300, 20, text=texto, fill="blue", font=("Arial", 12))


if __name__ == "__main__":
    root = tk.Tk()
    root.title("Carrera de Animales 🏁")

    app = Carrera(root)

    root.mainloop()