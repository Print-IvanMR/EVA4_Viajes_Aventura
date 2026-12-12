import tkinter as tk
from tkinter import ttk, messagebox, simpledialog
from datetime import date
from decimal import Decimal, InvalidOperation
from services.auth_service import AuthService
from repositories.catalog_repository import CatalogRepository
from repositories.reservation_repository import ReservationRepository
from config.database import Database

class ViajesAventuraApp:
    def __init__(self, root):
        self.root = root
        self.root.title("viajes aventura")
        self.root.geometry("1050x650")
        self.auth = AuthService()
        self.catalog = CatalogRepository()
        self.reservations = ReservationRepository()
        self.user = None
        self.show_login()

    def clear(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def test_connection(self):
        try:
            conn = Database().connect()
            conn.close()
            return True
        except Exception as error:
            messagebox.showerror(
                "error de conexion",
                "no se pudo conectar con mySQL\n\n"
                + str(error)
            )
            return False

    def show_login(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=35)
        frame.pack(expand=True)
        ttk.Label(frame, text="VIAJES AVENTURA", font=("Arial", 22, "bold")).pack(pady=12)
        ttk.Label(frame, text="iniciar sesion").pack()
        email = ttk.Entry(frame, width=35)
        password = ttk.Entry(frame, width=35, show="*")
        ttk.Label(frame, text="correo").pack(anchor="w", pady=(15, 2))
        email.pack()
        ttk.Label(frame, text="contraseña").pack(anchor="w", pady=(10, 2))
        password.pack()

        def login():
            if not self.test_connection():
                return
            try:
                user = self.auth.login(email.get(), password.get())
                if not user:
                    messagebox.showerror("acceso denegado", "correo o contraseña incorrectos")
                    return
                self.user = user
                self.show_main()
            except Exception as error:
                messagebox.showerror("Error", str(error))

        ttk.Button(frame, text="ingresar", command=login).pack(fill="x", pady=15)
        ttk.Button(frame, text="crear cuenta", command=self.show_register).pack(fill="x")

    def show_register(self):
        self.clear()
        frame = ttk.Frame(self.root, padding=35)
        frame.pack(expand=True)
        ttk.Label(frame, text="crear cuenta", font=("Arial", 20, "bold")).pack(pady=12)
        fields = {}
        for label in ("Nombre", "Correo", "Contraseña"):
            ttk.Label(frame, text=label).pack(anchor="w", pady=(8, 2))
            entry = ttk.Entry(frame, width=38, show="*" if label == "Contraseña" else "")
            entry.pack()
            fields[label] = entry

        def register():
            try:
                self.auth.register(fields["Nombre"].get(), fields["Correo"].get(), fields["Contraseña"].get())
                messagebox.showinfo("registro", "cuenta creada")
                self.show_login()
            except Exception as error:
                messagebox.showerror("no se pudo registrar", str(error))

        ttk.Button(frame, text="registrarme", command=register).pack(fill="x", pady=15)
        ttk.Button(frame, text="volver", command=self.show_login).pack(fill="x")

    def show_main(self):
        self.clear()
        top = ttk.Frame(self.root, padding=10)
        top.pack(fill="x")
        ttk.Label(top, text=f"Viajes Aventura | {self.user.nombre} ({self.user.rol})",
                  font=("Arial", 15, "bold")).pack(side="left")
        ttk.Button(top, text="cerrar sesion", command=self.logout).pack(side="right")

        tabs = ttk.Notebook(self.root)
        tabs.pack(fill="both", expand=True, padx=10, pady=10)

        package_tab = ttk.Frame(tabs, padding=10)
        reservation_tab = ttk.Frame(tabs, padding=10)
        tabs.add(package_tab, text="Paquetes")
        tabs.add(reservation_tab, text="Mis reservas")
        self.build_packages(package_tab)
        self.build_reservations(reservation_tab)

        if self.user.rol == "admin":
            destination_tab = ttk.Frame(tabs, padding=10)
            tabs.insert(0, destination_tab, text="destinos")
            self.build_destinations(destination_tab)
            admin_package_tab = ttk.Frame(tabs, padding=10)
            tabs.add(admin_package_tab, text="administrar paquetes")
            self.build_admin_packages(admin_package_tab)

    def logout(self):
        self.user = None
        self.show_login()

    def make_tree(self, parent, columns, headings):
        tree = ttk.Treeview(parent, columns=columns, show="headings", height=17)
        for col, heading in zip(columns, headings):
            tree.heading(col, text=heading)
            tree.column(col, width=130, anchor="center")
        tree.pack(fill="both", expand=True, pady=8)
        return tree

    def build_destinations(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(fill="x")
        tree = self.make_tree(parent, ("id", "nombre", "pais", "descripcion", "costo"),
                              ("ID", "Destino", "País", "Descripción", "Costo"))
        def refresh():
            tree.delete(*tree.get_children())
            for row in self.catalog.destinations():
                tree.insert("", "end", values=row[:5])
        def form(existing=None):
            labels = ("Nombre", "País", "Descripción", "Costo")
            values = existing or ("", "", "", "")
            win = tk.Toplevel(self.root)
            win.title("Destino")
            entries = []
            for label, value in zip(labels, values):
                ttk.Label(win, text=label).pack(padx=12, pady=(8, 2), anchor="w")
                entry = ttk.Entry(win, width=40)
                entry.insert(0, str(value or ""))
                entry.pack(padx=12)
                entries.append(entry)
            def save():
                try:
                    cost = Decimal(entries[3].get())
                    if cost < 0 or not entries[0].get().strip() or not entries[1].get().strip():
                        raise ValueError("Complete nombre, país y un costo válido.")
                    data = [e.get().strip() for e in entries]
                    if existing:
                        self.catalog.update_destination(existing[0], data[0], data[1], data[2], cost)
                    else:
                        self.catalog.add_destination(data[0], data[1], data[2], cost)
                    win.destroy()
                    refresh()
                except (InvalidOperation, ValueError, Exception) as error:
                    messagebox.showerror("Error", str(error), parent=win)
            ttk.Button(win, text="Guardar", command=save).pack(pady=12)
        def selected():
            item = tree.selection()
            if not item:
                messagebox.showwarning("Atención", "Seleccione un destino.")
                return None
            return tree.item(item[0], "values")
        ttk.Button(bar, text="Agregar destino", command=lambda: form()).pack(side="left", padx=4)
        ttk.Button(bar, text="Modificar", command=lambda: (lambda r: form(r) if r else None)(selected())).pack(side="left", padx=4)
        def delete():
            row = selected()
            if row and messagebox.askyesno("Confirmar", "¿Eliminar destino?"):
                try:
                    self.catalog.delete_destination(row[0])
                    refresh()
                except Exception as error:
                    messagebox.showerror("No se pudo eliminar", "El destino puede estar asociado a un paquete.\n" + str(error))
        ttk.Button(bar, text="Eliminar", command=delete).pack(side="left", padx=4)
        ttk.Button(bar, text="Actualizar", command=refresh).pack(side="left", padx=4)
        refresh()

    def build_packages(self, parent):
        tree = self.make_tree(parent, ("id", "nombre", "inicio", "fin", "precio", "cupos", "destinos"),
                              ("ID", "Paquete", "Inicio", "Fin", "Precio", "Cupos", "Destinos"))
        def refresh():
            tree.delete(*tree.get_children())
            for row in self.catalog.packages():
                tree.insert("", "end", values=row)
        ttk.Button(parent, text="Actualizar paquetes", command=refresh).pack(anchor="w")
        refresh()

    def build_admin_packages(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(fill="x")
        tree = self.make_tree(parent, ("id", "nombre", "inicio", "fin", "precio", "cupos", "destinos"),
                              ("ID", "Paquete", "Inicio", "Fin", "Precio", "Cupos", "Destinos"))
        def refresh():
            tree.delete(*tree.get_children())
            for row in self.catalog.packages():
                tree.insert("", "end", values=row)
        
        def form(existing=None):
            win = tk.Toplevel(self.root)
            win.title("Paquete turistico")

            labels = [
                "Nombre",
                "Fecha inicio (AAAA-MM-DD)",
                "Fecha fin (AAAA-MM-DD)",
                "Precio (calculado automáticamente)",
                "Cupos",
                "ID de destinos separados por coma"
            ]

            if existing:
                ids_actuales = self.catalog.destination_ids(int(existing[0]))
                defaults = [
                    existing[1],
                    existing[2],
                    existing[3],
                    "Se calcula automáticamente",
                    existing[5],
                    ", ".join(str(x) for x in ids_actuales)
                ]
            else:
                defaults = [
                    "",
                    str(date.today()),
                    str(date.today()),
                    "Se calcula automáticamente",
                    "1",
                    ""
                ]

            entries = []

            for i, (label, value) in enumerate(zip(labels, defaults)):
                ttk.Label(win, text=label).pack(anchor="w", padx=12, pady=(7, 1))

                entry = ttk.Entry(win, width=48)
                entry.insert(0, str(value or ""))

                if i == 3:
                    entry.configure(state="readonly")

                entry.pack(padx=12)
                entries.append(entry)

            def save():
                try:
                    nombre = entries[0].get().strip()
                    inicio = date.fromisoformat(entries[1].get())
                    fin = date.fromisoformat(entries[2].get())
                    cupos = int(entries[4].get())

                    ids = [
                        int(x.strip())
                        for x in entries[5].get().split(",")
                        if x.strip()
                    ]

                    if not nombre or fin < inicio or cupos <= 0 or not ids:
                        raise ValueError("Revise los datos. Debe ingresar un nombre, fechas válidas, cupos y al menos un destino.")

                    if existing:
                        self.catalog.update_package(
                            int(existing[0]), nombre, inicio, fin, 0, cupos, ids
                        )
                    else:
                        self.catalog.add_package(
                            nombre, inicio, fin, 0, cupos, ids
                        )

                    win.destroy()
                    refresh()

                except Exception as error:
                    messagebox.showerror("Error", str(error), parent=win)

            ttk.Button(win, text="Guardar paquete", command=save).pack(pady=12)

        def selected():
            item = tree.selection()
            if not item:
                messagebox.showwarning("atención", "Seleccione un paquete.")
                return None
            return tree.item(item[0], "values")
        ttk.Button(bar, text="crear paquete", command=lambda: form()).pack(side="left", padx=4)
        ttk.Button(bar, text="modificar", command=lambda: (lambda r: form(r) if r else None)(selected())).pack(side="left", padx=4)
        def delete():
            row = selected()
            if row and messagebox.askyesno("Confirmar", "¿Eliminar paquete?"):
                try:
                    self.catalog.delete_package(row[0])
                    refresh()
                except Exception as error:
                    messagebox.showerror("Error", str(error))
        ttk.Button(bar, text="eliminar", command=delete).pack(side="left", padx=4)
        ttk.Button(bar, text="actualizar", command=refresh).pack(side="left", padx=4)
        ttk.Label(parent, text="para asociar destinos, ingrese sus IDs separados por coma.").pack(anchor="w", pady=5)
        refresh()

    def build_reservations(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(fill="x")
        tree = self.make_tree(parent, ("id", "usuario", "paquete", "fecha", "personas", "total", "estado"),
                              ("ID", "Cliente", "Paquete", "Fecha", "Personas", "Total", "Estado"))
        def refresh():
            tree.delete(*tree.get_children())
            for row in self.reservations.history(self.user.id, self.user.rol == "admin"):
                tree.insert("", "end", values=row)
        def book():
            packages = self.reservations.available_packages()
            if not packages:
                messagebox.showinfo("Reservas", "No hay paquetes con cupos disponibles.")
                return
            choices = "\n".join([f"ID {p[0]} - {p[1]} | Precio: {p[4]} | Cupos: {p[5]}" for p in packages])
            package_id = simpledialog.askinteger("Reservar paquete", choices + "\n\nIngrese el ID del paquete:")
            if package_id is None:
                return
            quantity = simpledialog.askinteger("Cantidad", "cuantas personas?", minvalue=1)
            if quantity is None:
                return
            try:
                self.reservations.create(self.user.id, package_id, quantity)
                messagebox.showinfo("Reserva", "Reserva registrada correctamente")
                refresh()
            except Exception as error:
                messagebox.showerror("No se pudo reservar", str(error))
        ttk.Button(bar, text="Reservar paquete", command=book).pack(side="left", padx=4)
        ttk.Button(bar, text="actualizar historial", command=refresh).pack(side="left", padx=4)
        refresh()

if __name__ == "__main__":
    root = tk.Tk()
    app = ViajesAventuraApp(root)
    root.mainloop()
