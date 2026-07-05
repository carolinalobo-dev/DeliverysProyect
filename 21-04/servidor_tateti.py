"""
TA-TE-TI - SERVIDOR (corregido)
================================
Uso: python servidor_tateti.py
"""

import socket
import threading
import json

HOST = '0.0.0.0'
PORT = 5050

tablero      = [['', '', ''], ['', '', ''], ['', '', '']]
jugadores    = []   # lista de (conn, addr, simbolo)
turno_actual = 0    # índice en jugadores[] de quién juega ahora
lock         = threading.Lock()


def reset_tablero():
    global tablero
    tablero = [['', '', ''], ['', '', ''], ['', '', '']]


def verificar_ganador(mat, simbolo):
    for f in range(3):
        if all(mat[f][c] == simbolo for c in range(3)):
            return True
    for c in range(3):
        if all(mat[f][c] == simbolo for f in range(3)):
            return True
    if all(mat[i][i] == simbolo for i in range(3)):
        return True
    if all(mat[i][2 - i] == simbolo for i in range(3)):
        return True
    return False


def empate(mat):
    return all(mat[f][c] != '' for f in range(3) for c in range(3))


def enviar(conn, datos: dict):
    try:
        msg = json.dumps(datos) + '\n'
        conn.sendall(msg.encode('utf-8'))
    except Exception:
        pass


def manejar_jugador(conn, addr, indice):
    global turno_actual, tablero

    simbolo = jugadores[indice][2]
    print(f"[SERVER] Jugador {simbolo} conectado desde {addr}")

    buffer = ''
    try:
        while True:
            chunk = conn.recv(1024).decode('utf-8')
            if not chunk:
                break
            buffer += chunk

            while '\n' in buffer:
                linea, buffer = buffer.split('\n', 1)
                linea = linea.strip()
                if not linea:
                    continue

                datos = json.loads(linea)

                if datos.get('tipo') != 'movimiento':
                    continue

                with lock:
                    fila = datos['fila']
                    col  = datos['col']

                    if turno_actual != indice:
                        enviar(conn, {'tipo': 'error', 'msg': 'No es tu turno'})
                        continue

                    if tablero[fila][col] != '':
                        enviar(conn, {'tipo': 'error', 'msg': 'Celda ocupada'})
                        continue

                    tablero[fila][col] = simbolo

                    if verificar_ganador(tablero, simbolo):
                        for c, a, s in jugadores:
                            enviar(c, {'tipo': 'fin', 'resultado': 'gano', 'ganador': simbolo})
                        reset_tablero()
                        turno_actual = 0
                        for c, a, s in jugadores:
                            enviar(c, {
                                'tipo':    'actualizar',
                                'tablero': tablero,
                                'turno':   jugadores[0][2]
                            })

                    elif empate(tablero):
                        for c, a, s in jugadores:
                            enviar(c, {'tipo': 'fin', 'resultado': 'empate', 'ganador': ''})
                        reset_tablero()
                        turno_actual = 0
                        for c, a, s in jugadores:
                            enviar(c, {
                                'tipo':    'actualizar',
                                'tablero': tablero,
                                'turno':   jugadores[0][2]
                            })

                    else:
                        # FIX: calcular próximo turno a partir de 'indice', no de turno_actual
                        turno_actual = 1 - indice
                        proximo_simbolo = jugadores[turno_actual][2]
                        for c, a, s in jugadores:
                            enviar(c, {
                                'tipo':    'actualizar',
                                'tablero': tablero,
                                'turno':   proximo_simbolo
                            })

    except Exception as e:
        print(f"[SERVER] Error con jugador {simbolo}: {e}")
    finally:
        print(f"[SERVER] Jugador {simbolo} desconectado")
        conn.close()


def iniciar_servidor():
    global jugadores, turno_actual

    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    servidor.bind((HOST, PORT))
    servidor.listen(2)
    print(f"[SERVER] Escuchando en {HOST}:{PORT} ...")

    while True:
        jugadores    = []
        turno_actual = 0
        reset_tablero()

        simbolos = ['X', 'O']
        for i in range(2):
            conn, addr = servidor.accept()
            jugadores.append((conn, addr, simbolos[i]))
            enviar(conn, {'tipo': 'bienvenida', 'simbolo': simbolos[i]})
            print(f"[SERVER] Jugador {i + 1} ({simbolos[i]}) conectado")

        for conn, addr, sym in jugadores:
            enviar(conn, {
                'tipo':    'inicio',
                'tablero': tablero,
                'turno':   jugadores[0][2]
            })

        hilos = []
        for i in range(2):
            t = threading.Thread(
                target=manejar_jugador,
                args=(jugadores[i][0], jugadores[i][1], i),
                daemon=True
            )
            t.start()
            hilos.append(t)

        print("[SERVER] Partida iniciada. Esperando movimientos...")

        for h in hilos:
            h.join()

        print("[SERVER] Partida terminada. Esperando nuevos jugadores...\n")


if __name__ == '__main__':
    iniciar_servidor()