import tkinter as tk
from vista.ventana_principal import VentanaPrincipal
from modelo.database import Database

def main() -> None:
    # Nos aseguramos de que la bbdd existe y tiene datos
    Database()

    # Lanzamos la interfaz
    root = tk.Tk()
    app = VentanaPrincipal(root)
    root.mainloop()

if __name__ == "__main__":
    main()