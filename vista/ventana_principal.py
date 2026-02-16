import tkinter as tk
from datetime import date
from tkinter import ttk, messagebox
from controlador.controlador_libros import ControladorLibros


class VentanaPrincipal:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Biblioteca MVC - Examen SGE")
        self.controlador = ControladorLibros()
        self._setup_ui()
        self.actualizar_tabla()

    def _setup_ui(self) -> None:
        # Menú
        menubar = tk.Menu(self.root)
        self.root.config(menu=menubar)
        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Salir", command=self.root.quit)
        menubar.add_cascade(label="Archivo", menu=file_menu)

        # Buscador
        frame_top = tk.Frame(self.root)
        frame_top.pack(side="top", fill="x", padx=10, pady=5)
        tk.Label(frame_top, text="Buscar título:").pack(side="left")
        self.ent_busqueda = tk.Entry(frame_top)
        self.ent_busqueda.pack(side="left", padx=5)
        tk.Button(frame_top, text="Buscar", command=self.actualizar_tabla).pack(side="left")

        # Treeview y Scrollbar
        frame_mid = tk.Frame(self.root)
        frame_mid.pack(fill="both", expand=True, padx=10)
        self.tree = ttk.Treeview(frame_mid, columns=("ISBN", "Título", "Año", "Estado"), show='headings')
        for col in ("ISBN", "Título", "Año", "Estado"):
            self.tree.heading(col, text=col)
        self.tree.pack(side="left", fill="both", expand=True)

        # Botonera lateral
        frame_right = tk.Frame(self.root)
        frame_right.pack(side="right", fill="y", padx=10, pady=10)

        tk.Button(frame_right, text="Añadir libro", command=self.ventana_crear, width=15).pack(pady=5)
        tk.Button(frame_right, text="Editar libro", command=self.ventana_editar, width=15).pack(pady=5)
        tk.Button(frame_right, text="Eliminar", command=self.eliminar, width=15, fg="red").pack(pady=5)
        tk.Button(frame_right, text="Prestar", command=self.prestar, width=15, bg="lightblue").pack(pady=5)
        tk.Button(frame_right, text="Devolver", command=self.devolver, width=15, bg="lightblue").pack(pady=5)
        tk.Button(frame_right, text="Exportar vencidos", command=self.exportar, width=15).pack(side="bottom", pady=10)

    def actualizar_tabla(self) -> None:
        for i in self.tree.get_children(): self.tree.delete(i)
        for l in self.controlador.buscar_items(titulo=self.ent_busqueda.get()):
            est = "Prestado" if l.prestado else "Disponible"
            self.tree.insert("", "end", values=(l.isbn_10, l.titulo, l.anio, est))

    # --- FUNCIONALIDADES ---

    def eliminar(self) -> None:
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Aviso", "Selecciona un libro")
        isbn = self.tree.item(sel[0])['values'][0]
        if messagebox.askyesno("Confirmar", f"¿Eliminar ISBN {isbn}?"):
            if self.controlador.eliminar_libro(isbn):
                messagebox.showinfo("Éxito", "Libro eliminado")
                self.actualizar_tabla()

    def prestar(self) -> None:
        sel = self.tree.selection()
        if not sel: return

        isbn = self.tree.item(sel[0])['values'][0]

        # Ventana rápida para pedir fecha y usuario
        win_p = tk.Toplevel(self.root)
        win_p.title("Configurar préstamo")

        tk.Label(win_p, text="ID Usuario:").pack()
        ent_user = tk.Entry(win_p)
        ent_user.insert(0, "1001")
        ent_user.pack()

        tk.Label(win_p, text="Fecha (YYYY-MM-DD):").pack()
        ent_fecha = tk.Entry(win_p)
        ent_fecha.insert(0, date.today().strftime('%Y-%m-%d'))
        ent_fecha.pack()

        def confirmar():
            if self.controlador.prestar_libro(isbn, ent_user.get(), ent_fecha.get()):
                messagebox.showinfo("Éxito", "Libro prestado (puedes verificar si vence con el CSV)")
                win_p.destroy()
                self.actualizar_tabla()
            else:
                messagebox.showerror("Error", "No se pudo prestar (¿Ya está prestado?)")

        tk.Button(win_p, text="Confirmar préstamo", command=confirmar).pack(pady=10)

    def devolver(self) -> None:
        sel = self.tree.selection()
        if not sel: return
        isbn = self.tree.item(sel[0])['values'][0]
        if self.controlador.devolver_libro(isbn):
            messagebox.showinfo("Éxito", "Devolución registrada")
            self.actualizar_tabla()
        else:
            messagebox.showerror("Error", "El libro no está prestado")

    def exportar(self) -> None:
        res = self.controlador.exportar_vencidos()
        messagebox.showinfo("CSV", res)

    # --- VENTANAS SECUNDARIAS (Crear / Editar) ---

    def ventana_crear(self) -> None:
        win = tk.Toplevel(self.root)
        win.title("Nuevo Libro")
        fields = ["ISBN10", "Título", "Año", "Fecha Adq (YYYY-MM-DD)"]
        entries = []
        for i, f in enumerate(fields):
            tk.Label(win, text=f).grid(row=i, column=0)
            e = tk.Entry(win)
            e.grid(row=i, column=1)
            entries.append(e)

        def guardar():
            if self.controlador.crear_libro(entries[0].get(), entries[1].get(), entries[2].get(), entries[3].get()):
                messagebox.showinfo("OK", "Guardado")
                win.destroy()
                self.actualizar_tabla()
            else:
                messagebox.showerror("Error", "Datos inválidos (ISBN o Año)")

        tk.Button(win, text="Guardar", command=guardar).grid(row=4, columnspan=2)

    def ventana_editar(self) -> None:
        sel = self.tree.selection()
        if not sel: return messagebox.showwarning("Aviso", "Selecciona un libro")
        item = self.tree.item(sel[0])['values']

        win = tk.Toplevel(self.root)
        win.title("Editar Libro")
        tk.Label(win, text="Título:").pack()
        e_t = tk.Entry(win)
        e_t.insert(0, item[1])
        e_t.pack()
        tk.Label(win, text="Año:").pack()
        e_a = tk.Entry(win)
        e_a.insert(0, item[2])
        e_a.pack()

        def guardar():
            if self.controlador.editar_libro(item[0], e_t.get(), e_a.get()):
                messagebox.showinfo("OK", "Actualizado")
                win.destroy()
                self.actualizar_tabla()

        tk.Button(win, text="Actualizar", command=guardar).pack()