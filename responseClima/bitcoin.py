import tkinter as tk
from tkinter import messagebox
import requests

def consultar_bitcoin():
    url_api = "https://api.coingecko.com/api/v3/simple/price"
    
    parametros = {
        "ids": "bitcoin",
        "vs_currencies": "usd,ars,eur,brl,gbp"
    }
    
    boton_consultar.config(text="Buscando datos...", state="disabled")
    root.update_idletasks()

    try:
        response = requests.get(url_api, params=parametros)
        
        if response.status_code == 200:
            datos = response.json()
            prices = datos["bitcoin"]
            
            label_usd.config(text=f"Dólar (USD): US$ {prices['usd']:,.2f}")
            label_ars.config(text=f"Peso (ARS): $ {prices['ars']:,.2f}")
            label_eur.config(text=f"Euro (EUR): € {prices['eur']:,.2f}")
            label_brl.config(text=f"Real (BRL): R$ {prices['brl']:,.2f}")
            label_gbp.config(text=f"Libra (GBP): £ {prices['gbp']:,.2f}")
        else:
            messagebox.showerror("Error", f"Código de estado de la API: {response.status_code}")
            
    except requests.exceptions.RequestException as e:
        messagebox.showerror("Error de Red", f"No se pudo conectar:\n{e}")
        
    finally:
        boton_consultar.config(text="Actualizar Lista", state="normal")

root = tk.Tk()
root.title("Precios Bitcoin")
root.geometry("380x380")
root.resizable(False, False)
root.configure(bg="#1e1e1e")

titulo = tk.Label(root, text="VALOR ACTUAL DEL BITCOIN", font=("Arial", 13, "bold"), fg="#f2a900", bg="#1e1e1e")
titulo.pack(pady=15)

label_usd = tk.Label(root, text="Dólar (USD): -", font=("Arial", 11, "bold"), fg="#2ecc71", bg="#1e1e1e")
label_usd.pack(pady=6)

label_ars = tk.Label(root, text="Peso (ARS): -", font=("Arial", 11, "bold"), fg="#3498db", bg="#1e1e1e")
label_ars.pack(pady=6)

label_eur = tk.Label(root, text="Euro (EUR): -", font=("Arial", 11, "bold"), fg="#9b59b6", bg="#1e1e1e")
label_eur.pack(pady=6)

label_brl = tk.Label(root, text="Real (BRL): -", font=("Arial", 11, "bold"), fg="#e67e22", bg="#1e1e1e")
label_brl.pack(pady=6)

label_gbp = tk.Label(root, text="Libra (GBP): -", font=("Arial", 11, "bold"), fg="#1abc9c", bg="#1e1e1e")
label_gbp.pack(pady=6)

boton_consultar = tk.Button(
    root, 
    text="Actualizar Lista", 
    font=("Arial", 11, "bold"), 
    bg="#f2a900", 
    fg="#000000", 
    activebackground="#e09d00", 
    command=consultar_bitcoin, 
    width=18
)
boton_consultar.pack(pady=25)

root.mainloop()