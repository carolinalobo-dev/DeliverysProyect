from tkinter import *
from tkinter import messagebox    # por ahora no lo usás, pero está bien importado


def clk_aceptar():
    # toma el contenido del Entry y lo agrega al Text
    txa_noms.insert(END, txt_nom.get() + '\n')


# programa principal
app = Tk()
app.title("ejemplo tkinter")
app.geometry("400x400")

lbl_nom = Label(app, text="Nombre:")            # Label con L mayúscula, parámetro text
txt_nom = Entry(app, width=20)
btn_aceptar = Button(app, text="Aceptar", command=clk_aceptar)  # Button con B mayúscula
txa_noms = Text(app, width=20, height=10)

lbl_nom.pack()
txt_nom.pack()
btn_aceptar.pack()
txa_noms.pack()     # mismo nombre de variable que arriba

app.mainloop()