"""
Punto de entrada — Sistema de Monitoreo y Gestión Logística de Despacho
Seguro (CABA).

Ensambla el patrón MVC:
    Modelo      → lógica de negocio y llamadas a las APIs externas
    Vista       → interfaz gráfica Tkinter
    Controlador → conecta ambos y coordina los hilos de red

y arranca el bucle principal de Tkinter.
"""

import tkinter as tk

from modelo import Modelo
from vista import Vista
from controlador import Controlador


def main():
    root = tk.Tk()

    modelo = Modelo()
    controlador = Controlador(root, modelo)
    vista = Vista(root, controlador)
    controlador.vista = vista

    root.mainloop()


if __name__ == "__main__":
    main()
