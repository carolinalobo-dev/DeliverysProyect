"""
TA-TE-TI - CLIENTE
===================
Uso: python cliente_tateti.py
"""

import socket
import threading
import json
import tkinter as tk
from tkinter import messagebox

HOST = '127.0.0.1'
PORT = 5050


class ClienteTaTeTi:

    def __init__(self, root):
        self.root = root
        self.root.title('Ta-Te-Ti')
        self.root.resizable(False, False)

        self.simbolo  = ''
        self.mi_turno = False
        self.partida  = False
        self.sock     = None

        self._build_ui()
        self._conectar()

    def _build_ui(self):
        tk.Label(self.root, text='Ta-Te-Ti', font=('Arial', 16, 'bold')).pack(pady=(12, 2))

        self.lbl_info = tk.Label(self.root, text='Conectando...', font=('Arial', 10))
        self.lbl_info.pack()

        self.lbl_turno = tk.Label(self.root, text='', font=('Arial', 10))
        self.lbl_turno.pack(pady=(0, 8))

        frame = tk.Frame(self.root)
        frame.pack(padx=16, pady=(0, 12))

        self.btns = [[None]*3 for _ in range(3)]
        for f in range(3):
            for c in range(3):
                btn = tk.Button(
                    frame,
                    text='', width=4, height=2,
                    font=('Arial', 24, 'bold'),
                    command=lambda fila=f, col=c: self._click(fila, col)
                )
                btn.grid(row=f, column=c, padx=2, pady=2)
                self.btns[f][c] = btn

    def _conectar(self):
        try:
            self.sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            self.sock.connect((HOST, PORT))
            threading.Thread(target=self._escuchar, daemon=True).start()
        except Exception as e:
            messagebox.showerror('Error', f'No se pudo conectar:\n{e}')
            self.root.destroy()

    def _escuchar(self):
        buffer = ''
        try:
            while True:
                chunk = self.sock.recv(4096).decode('utf-8')
                if not chunk:
                    break
                buffer += chunk
                while '\n' in buffer:
                    linea, buffer = buffer.split('\n', 1)
                    linea = linea.strip()
                    if not linea:
                        continue
                    datos = json.loads(linea)
                    self.root.after(0, self._procesar, datos)
        except Exception:
            pass

    def _enviar(self, datos):
        try:
            self.sock.sendall((json.dumps(datos) + '\n').encode('utf-8'))
        except Exception as e:
            messagebox.showerror('Error', str(e))

    def _procesar(self, datos):
        tipo = datos.get('tipo')

        if tipo == 'bienvenida':
            self.simbolo = datos['simbolo']
            self.lbl_info.configure(text=f'Sos el jugador {self.simbolo}')
            self.lbl_turno.configure(text='Esperando al otro jugador...')

        elif tipo == 'inicio':
            self.partida = True
            self._refrescar(datos['tablero'])
            self._actualizar_turno(datos['turno'])

        elif tipo == 'actualizar':
            self._refrescar(datos['tablero'])
            self._actualizar_turno(datos['turno'])

        elif tipo == 'fin':
            if datos['resultado'] == 'gano':
                if datos['ganador'] == self.simbolo:
                    messagebox.showinfo('Resultado', '¡Ganaste!')
                else:
                    messagebox.showinfo('Resultado', f'Ganó el jugador {datos["ganador"]}')
            else:
                messagebox.showinfo('Resultado', 'Empate')

        elif tipo == 'error':
            messagebox.showwarning('Aviso', datos['msg'])

    def _refrescar(self, tablero):
        for f in range(3):
            for c in range(3):
                val = tablero[f][c]
                btn = self.btns[f][c]
                if val == '':
                    btn.configure(text='', state='normal')
                else:
                    btn.configure(text=val, state='disabled')

    def _actualizar_turno(self, turno):
        if turno == self.simbolo:
            self.mi_turno = True
            self.lbl_turno.configure(text='Tu turno')
        else:
            self.mi_turno = False
            self.lbl_turno.configure(text=f'Turno del jugador {turno}')

    def _click(self, fila, col):
        if not self.partida:
            return
        if not self.mi_turno:
            messagebox.showwarning('Espera', 'No es tu turno')
            return
        self._enviar({'tipo': 'movimiento', 'fila': fila, 'col': col})


if __name__ == '__main__':
    root = tk.Tk()
    ClienteTaTeTi(root)
    root.mainloop()