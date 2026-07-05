import tkinter as tk
import threading
import random
import time

# CONFIG
SIZE = 1000
WIDTH = 350
HEIGHT = 250

COLORES = [
    "#00f5ff", "#39ff14", "#ff073a", "#faff00", "#ff6ec7",
    "#00ff9f", "#ff9f00", "#9d00ff", "#00bfff", "#ffffff"
]

vector_base = [random.randint(0, 9) for _ in range(SIZE)]


# ================= PANEL =================
class Panel:
    def __init__(self, root, titulo, x):
        self.canvas = tk.Canvas(root, width=WIDTH, height=HEIGHT, bg="black", highlightthickness=0)
        self.canvas.place(x=x, y=50)

        self.label = tk.Label(root, text=titulo, fg="white", bg="black", font=("Arial", 12, "bold"))
        self.label.place(x=x + 100, y=15)

    def dibujar(self, vector):
        self.canvas.delete("all")
        w = WIDTH / len(vector)

        for i, val in enumerate(vector):
            x0 = i * w
            x1 = x0 + w

            altura = (val + 1) * (HEIGHT / 10)

            self.canvas.create_rectangle(
                x0, HEIGHT - altura, x1, HEIGHT,
                fill=COLORES[val],
                outline=""
            )


# ================= ORDENAMIENTOS =================

def burbuja(arr, panel):
    n = len(arr)
    for i in range(n):
        for j in range(n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]

            if j % 10 == 0:
                panel.canvas.after(0, panel.dibujar, arr.copy())
                time.sleep(0.001)


def seleccion(arr, panel):
    n = len(arr)
    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if arr[j] < arr[min_idx]:
                min_idx = j

        arr[i], arr[min_idx] = arr[min_idx], arr[i]

        if i % 5 == 0:
            panel.canvas.after(0, panel.dibujar, arr.copy())
            time.sleep(0.001)


def insercion(arr, panel):
    for i in range(1, len(arr)):
        key = arr[i]
        j = i - 1

        while j >= 0 and arr[j] > key:
            arr[j + 1] = arr[j]
            j -= 1

        arr[j + 1] = key

        if i % 5 == 0:
            panel.canvas.after(0, panel.dibujar, arr.copy())
            time.sleep(0.001)


def quicksort(arr, panel, low, high):
    if low < high:
        pi = partition(arr, panel, low, high)
        quicksort(arr, panel, low, pi - 1)
        quicksort(arr, panel, pi + 1, high)


def partition(arr, panel, low, high):
    pivot = arr[high]
    i = low - 1

    for j in range(low, high):
        if arr[j] < pivot:
            i += 1
            arr[i], arr[j] = arr[j], arr[i]

        if j % 10 == 0:
            panel.canvas.after(0, panel.dibujar, arr.copy())
            time.sleep(0.001)

    arr[i + 1], arr[high] = arr[high], arr[i + 1]
    return i + 1


# ================= APP =================

class App:
    def __init__(self, root):
        self.root = root
        root.geometry("1500x350")
        root.configure(bg="black")

        self.paneles = [
            Panel(root, "Burbuja", 10),
            Panel(root, "Selección", 380),
            Panel(root, "Inserción", 750),
            Panel(root, "QuickSort", 1120),
        ]
        

        self.btn = tk.Button(
            root,
            text="INICIAR",
            command=self.iniciar,
            bg="#111",
            fg="white",
            font=("Arial", 12, "bold")
        )
        self.btn.pack(side="bottom", pady=10)

    def iniciar(self):
        vectores = [vector_base.copy() for _ in range(4)]

        for i in range(4):
            self.paneles[i].dibujar(vectores[i])

        threading.Thread(target=burbuja, args=(vectores[0], self.paneles[0])).start()
        threading.Thread(target=seleccion, args=(vectores[1], self.paneles[1])).start()
        threading.Thread(target=insercion, args=(vectores[2], self.paneles[2])).start()
        threading.Thread(target=quicksort, args=(vectores[3], self.paneles[3], 0, SIZE - 1)).start()


# ================= MAIN =================

root = tk.Tk()
root.title("Métodos de Ordenamiento - Visual")

app = App(root)

root.mainloop()