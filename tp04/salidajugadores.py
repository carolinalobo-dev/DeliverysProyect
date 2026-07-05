import random
import tkinter as tk
import threading


class Jugador(threading.Thread):
    _lock_contador = threading.Lock()
    _contador = 0
    COLORES = ['green', 'blue', 'orange', 'purple', 'red',
               'cyan', 'magenta', 'yellow', 'pink', 'lime']

    def __init__(self, fila_inicio, col_inicio, buscador, barrera):
        super().__init__(daemon=True)
        with Jugador._lock_contador:
            Jugador._contador += 1
            self.id = Jugador._contador

        self.fila = fila_inicio
        self.col = col_inicio
        self.llego = False
        self.color = Jugador.COLORES[(self.id - 1) % len(Jugador.COLORES)]
        self.buscador = buscador
        self.barrera = barrera

    def actualizar_posicion(self, f, c):
        self.fila, self.col = f, c

    def run(self):
        self.barrera.wait()
        self.buscador.buscar_camino(self.fila, self.col, self)
        print(f"Jugador {self.id} terminó. Llegó: {self.llego}")

    def __repr__(self):
        return f"Jugador(id={self.id}, color={self.color}, pos=({self.fila},{self.col}), llego={self.llego})"


class BuscadorLaberinto:
    def __init__(self, root, max_fil=40, max_col=40):
        self.root = root
        self.max_fil = max_fil
        self.max_col = max_col
        self.mat_lab = []
        self.mat_lbl = []
        self.jugadores = []
        self.lock = threading.Lock()

        self.root.geometry('900x900')
        self.root.title("Laberinto — Jugadores en Paralelo Real")
        self.generar_matrices()

    def generar_matrices(self):
        for f in range(self.max_fil):
            fila_num, fila_lbl = [], []
            for c in range(self.max_col):
                valor = random.randint(0, 1)
                fila_num.append(valor)
                bg = 'white' if valor == 0 else 'black'
                fg = 'black' if valor == 0 else 'white'
                lbl = tk.Label(self.root, text=str(valor), bg=bg, fg=fg)
                lbl.place(x=(c * 20) + 10, y=(f * 20) + 10, height=20, width=20)
                fila_lbl.append(lbl)
            self.mat_lab.append(fila_num)
            self.mat_lbl.append(fila_lbl)

    def instanciar_jugadores(self, barrera):
        Jugador._contador = 0
        self.jugadores.clear()
        for c in range(self.max_col):
            if self.mat_lab[0][c] == 0:
                self.jugadores.append(Jugador(0, c, self, barrera))
        print(f"Jugadores creados: {len(self.jugadores)}")

    def buscar_camino(self, f, c, jugador):
        with self.lock:
            if self.mat_lab[f][c] != 0:
                return
            self.mat_lab[f][c] = jugador.id

        jugador.actualizar_posicion(f, c)
        self.root.after(0, self.mat_lbl[f][c].configure, {'bg': jugador.color})

        threading.Event().wait(0.05)

        if f == self.max_fil - 1:
            jugador.llego = True
            print(f"¡Jugador {jugador.id} ({jugador.color}) llegó!")
        else:
            for nf, nc in [
                (f+1, c), (f+1, c+1), (f+1, c-1),
                (f, c+1), (f, c-1),
                (f-1, c), (f-1, c+1), (f-1, c-1),
            ]:
                if 0 <= nf < self.max_fil and 0 <= nc < self.max_col:
                    self.buscar_camino(nf, nc, jugador)

        with self.lock:
            self.mat_lab[f][c] = 0
        self.root.after(0, self.mat_lbl[f][c].configure, {'bg': 'white'})

    def iniciar_resolucion(self):
        entradas = sum(1 for c in range(self.max_col) if self.mat_lab[0][c] == 0)

        if entradas == 0:
            print("No hay entradas disponibles en la fila 0.")
            return

        barrera = threading.Barrier(entradas)
        self.instanciar_jugadores(barrera)

        for jugador in self.jugadores:
            jugador.start()

        def esperar_todos():
            for jugador in self.jugadores:
                jugador.join()
            print("\n=== Todos terminaron ===")
            for j in self.jugadores:
                print(j)

        threading.Thread(target=esperar_todos, daemon=True).start()


if __name__ == "__main__":
    app = tk.Tk()
    sim = BuscadorLaberinto(app, max_fil=40, max_col=40)
    app.after(500, sim.iniciar_resolucion)
    app.mainloop()