import tkinter as tk
import threading
import random
import time

FILAS = 50
COLS = 50
CELDA = 12  # px por celda

COLORES_HILOS = [
    "#FF4136", "#60E06F", "#4383BC", "#FF69B4", "#FFDC00",
    "#7FDBFF", "#EC9B54", "#CB2AE4", "#01FFA6", "#F012BE",
]

# ─────────────────────────────────────────
# 1. GENERAR LABERINTO
# ─────────────────────────────────────────
def generar_laberinto():
    mat = [[random.randint(0, 1) for _ in range(COLS)] for _ in range(FILAS)]

    # Abrir ~8 entradas en fila 0 y ~8 salidas en fila 49
    entradas, salidas = [], []

    intentos = 0
    while len(entradas) < 8 and intentos < 200:
        c = random.randint(0, COLS - 1)
        if mat[0][c] != 0 and c not in entradas:
            mat[0][c] = 0
            entradas.append(c)
        intentos += 1

    intentos = 0
    while len(salidas) < 8 and intentos < 200:
        c = random.randint(0, COLS - 1)
        if mat[FILAS - 1][c] != 0 and c not in salidas:
            mat[FILAS - 1][c] = 0
            salidas.append(c)
        intentos += 1

    return mat, entradas, salidas


# ─────────────────────────────────────────
# 2. HILO EXPLORADOR
# ─────────────────────────────────────────
class HiloExploracion(threading.Thread):
    def __init__(self, mat, entrada_col, color, canvas, cell_ids, lock):
        super().__init__(daemon=True)
        self.mat = mat
        self.inicio = (0, entrada_col)
        self.color = color
        self.canvas = canvas
        self.cell_ids = cell_ids  # dict (f,c) -> canvas item id
        self.lock = lock
        self.visitados = set()

    def run(self):
        # BFS con pausa para efecto visual
        from collections import deque
        cola = deque()
        cola.append(self.inicio)
        self.visitados.add(self.inicio)

        while cola:
            f, c = cola.popleft()

            # Pintar celda
            with self.lock:
                item = self.cell_ids.get((f, c))
                if item:
                    self.canvas.itemconfig(item, fill=self.color)

            time.sleep(0.01)

            # Vecinos (4 direcciones)
            for df, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                nf, nc = f + df, c + dc
                if (0 <= nf < FILAS and 0 <= nc < COLS
                        and (nf, nc) not in self.visitados
                        and self.mat[nf][nc] == 0):
                    self.visitados.add((nf, nc))
                    cola.append((nf, nc))


# ─────────────────────────────────────────
# 3. INTERFAZ GRÁFICA
# ─────────────────────────────────────────
class AppLaberinto:
    def __init__(self, root):
        self.root = root
        self.root.title("Laberinto Multihilo 50×50")
        self.root.configure(bg="#0d0d0d")
        self.root.resizable(False, False)

        self.mat = None
        self.entradas = []
        self.salidas = []
        self.cell_ids = {}
        self.hilos = []
        self.lock = threading.Lock()

        self._build_ui()
        self.nuevo_laberinto()

    def _build_ui(self):
        # ── Título
        tk.Label(
            self.root, text="LABERINTO MULTIHILO",
            font=("Courier New", 16, "bold"),
            bg="#0d0d0d", fg="#00ff99"
        ).pack(pady=(14, 2))

        tk.Label(
            self.root,
            text="Cada hilo (color) parte de una entrada distinta y busca camino en BFS",
            font=("Courier New", 9),
            bg="#0d0d0d", fg="#555555"
        ).pack(pady=(0, 8))

        # ── Canvas
        ancho = COLS * CELDA + 2
        alto  = FILAS * CELDA + 2
        frame = tk.Frame(self.root, bg="#222222", bd=2, relief="sunken")
        frame.pack(padx=20, pady=4)

        self.canvas = tk.Canvas(
            frame, width=ancho, height=alto,
            bg="#111111", highlightthickness=0
        )
        self.canvas.pack()

        # ── Leyenda dinámica
        self.leyenda_frame = tk.Frame(self.root, bg="#0d0d0d")
        self.leyenda_frame.pack(pady=6)

        # ── Botones
        btn_frame = tk.Frame(self.root, bg="#0d0d0d")
        btn_frame.pack(pady=(4, 14))

        tk.Button(
            btn_frame, text="▶  INICIAR",
            command=self.iniciar,
            font=("Courier New", 10, "bold"),
            bg="#00ff99", fg="#0d0d0d",
            relief="flat", padx=14, pady=6,
            cursor="hand2"
        ).pack(side="left", padx=8)

        tk.Button(
            btn_frame, text="↺  NUEVO",
            command=self.nuevo_laberinto,
            font=("Courier New", 10, "bold"),
            bg="#222222", fg="#aaaaaa",
            relief="flat", padx=14, pady=6,
            cursor="hand2"
        ).pack(side="left", padx=8)

    def nuevo_laberinto(self):
        """Genera un laberinto nuevo y lo dibuja."""
        # Detener hilos anteriores (son daemon, mueren solos)
        self.hilos = []

        self.mat, self.entradas, self.salidas = generar_laberinto()
        self._dibujar_laberinto()
        self._actualizar_leyenda()

    def _dibujar_laberinto(self):
        self.canvas.delete("all")
        self.cell_ids.clear()

        for f in range(FILAS):
            for c in range(COLS):
                x1 = c * CELDA + 1
                y1 = f * CELDA + 1
                x2 = x1 + CELDA - 1
                y2 = y1 + CELDA - 1

                if self.mat[f][c] == 1:
                    color = "#2a2a2a"   # pared
                else:
                    color = "#444444"   # pasillo libre

                # Marcar entradas/salidas
                if f == 0 and c in self.entradas:
                    color = "#00ff99"
                elif f == FILAS - 1 and c in self.salidas:
                    color = "#ff6600"

                item = self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=color, outline="", tags="celda"
                )
                self.cell_ids[(f, c)] = item

    def _actualizar_leyenda(self):
        for w in self.leyenda_frame.winfo_children():
            w.destroy()

        tk.Label(
            self.leyenda_frame,
            text=f"Entradas: {len(self.entradas)}   Salidas (naranja): {len(self.salidas)}",
            font=("Courier New", 9), bg="#0d0d0d", fg="#888888"
        ).pack()

        fila = tk.Frame(self.leyenda_frame, bg="#0d0d0d")
        fila.pack()
        for i, col in enumerate(COLORES_HILOS[:len(self.entradas)]):
            tk.Label(
                fila, text=f"  Hilo {i+1}",
                font=("Courier New", 9, "bold"),
                bg=col, fg="#0d0d0d",
                padx=6, pady=2
            ).pack(side="left", padx=3, pady=2)

    def iniciar(self):
        """Lanza un hilo por cada entrada."""
        # Redibujar para resetear colores
        self._dibujar_laberinto()
        self.hilos = []

        for i, col_entrada in enumerate(self.entradas):
            color = COLORES_HILOS[i % len(COLORES_HILOS)]
            hilo = HiloExploracion(
                self.mat, col_entrada, color,
                self.canvas, self.cell_ids, self.lock
            )
            self.hilos.append(hilo)

        for h in self.hilos:
            h.start()


# ─────────────────────────────────────────
# 4. MAIN
# ─────────────────────────────────────────
if __name__ == "__main__":
    root = tk.Tk()
    app = AppLaberinto(root)
    root.mainloop()