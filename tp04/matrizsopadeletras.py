import tkinter as tk
from tkinter import messagebox

class SopaDeLetras:
    def __init__(self, root):
        self.root = root
        self.root.title("Sopa de Letras")

        self.matriz = [
            ['I', 'N', 'S', 'T', 'I'],
            ['T', 'U', 'C', 'I', 'O'],
            ['N', 'A', 'L', 'E', 'S']
        ]

        self.filas = len(self.matriz)
        self.columnas = len(self.matriz[0])

        self.entrada = tk.Entry(root, font=("Arial", 14))
        self.entrada.pack(pady=10)

        self.boton = tk.Button(root, text="Buscar", command=self.buscar_palabra)
        self.boton.pack(pady=5)

        self.resultado = tk.Label(root, text="", font=("Arial", 14))
        self.resultado.pack(pady=10)

        self.frame = tk.Frame(root)
        self.frame.pack(pady=10)

        self.labels = []
        self.dibujar()

    def dibujar(self):
        for f in range(self.filas):
            fila_labels = []
            for c in range(self.columnas):
                lbl = tk.Label(
                    self.frame,
                    text=self.matriz[f][c],
                    width=4,
                    height=2,
                    font=("Arial", 16, "bold"),
                    relief="solid",
                    borderwidth=1,
                    bg="white"
                )
                lbl.grid(row=f, column=c)
                fila_labels.append(lbl)
            self.labels.append(fila_labels)

    def limpiar(self):
        for fila in self.labels:
            for lbl in fila:
                lbl.config(bg="white")

    def buscar_palabra(self):
        palabra = self.entrada.get().strip().upper()

        if not palabra:
            messagebox.showwarning("Aviso", "Ingresá una palabra")
            return

        self.limpiar()

        encontrada, camino = self.buscar_camino(palabra)

        if encontrada:
            for f, c in camino:
                self.labels[f][c].config(bg="yellow")
            self.resultado.config(text=f"Encontrada: {palabra}", fg="green")
        else:
            self.resultado.config(text=f"No encontrada: {palabra}", fg="red")

    def buscar_camino(self, palabra):
        for f in range(self.filas):
            for c in range(self.columnas):
                if self.matriz[f][c] == palabra[0]:
                    visitados = set()
                    camino = []
                    if self.backtrack(f, c, palabra, 0, visitados, camino):
                        return True, camino
        return False, []

    def backtrack(self, f, c, palabra, indice, visitados, camino):
        f = f % self.filas
        c = c % self.columnas

        if (f, c) in visitados:
            return False

        if self.matriz[f][c] != palabra[indice]:
            return False

        visitados.add((f, c))
        camino.append((f, c))

        if indice == len(palabra) - 1:
            return True

        direcciones = [
            (-1, -1), (-1, 0), (-1, 1),
            (0, -1),           (0, 1),
            (1, -1),  (1, 0),  (1, 1)
        ]

        for df, dc in direcciones:
            nf = (f + df) % self.filas
            nc = (c + dc) % self.columnas

            if self.backtrack(nf, nc, palabra, indice + 1, visitados, camino):
                return True

        visitados.remove((f, c))
        camino.pop()
        return False


if __name__ == "__main__":
    root = tk.Tk()
    app = SopaDeLetras(root)
    root.mainloop()