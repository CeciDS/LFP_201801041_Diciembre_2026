import os
import webbrowser
import tkinter as tk
from pathlib import Path
from tkinter import ttk, filedialog, messagebox, scrolledtext
from reportes import generar_html, generar_json_errores
from lexer import Lexer
from parser import Parser
from evaluador import ejecutar
from arboles import generar_arboles

DOCS = Path(__file__).resolve().parent.parent / "docs"


def analizar_texto(texto):
    lexer = Lexer(texto)
    tokens, errores_lex = lexer.analizar()
    parser = Parser(tokens)
    datos = parser.analizar()
    errores = errores_lex + parser.errores
    filas = ejecutar(datos.get("Operaciones", []), errores)

    errores.sort(key=lambda e: (e.fila, e.columna))   # en orden de aparición
    for i, e in enumerate(errores, 1):                # y numerados de nuevo
        e.numero = i
    return tokens, errores, filas, datos


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Analizador LSON")
        self.geometry("1000x650")
        self.ruta = None
        self.analizado = False

        self.crear_menu()

        panel = ttk.PanedWindow(self, orient="vertical")
        panel.pack(fill="both", expand=True)

        self.editor = scrolledtext.ScrolledText(panel, font=("Consolas", 11), undo=True)
        panel.add(self.editor, weight=3)

        self.tabs = ttk.Notebook(panel)
        panel.add(self.tabs, weight=2)
        self.tabla_lex = self.crear_tabla("Lexemas", ("No.", "Lexema", "Tipo", "Fila", "Columna"))
        self.tabla_err = self.crear_tabla(
            "Errores", ("No.", "Categoría", "Lexema", "Descripción", "Fila", "Columna"))
        self.tabla_ops = self.crear_tabla(
            "Operaciones", ("No.", "Operación", "Operandos", "Resultado", "Estado"))
        self.arboles = {}
        self.imagen_actual = None
        self.crear_pestana_arboles()


    # ---------- construcción ----------
    def crear_menu(self):
        barra = tk.Menu(self)

        archivo = tk.Menu(barra, tearoff=0)
        archivo.add_command(label="Abrir", command=self.abrir)
        archivo.add_command(label="Guardar", command=self.guardar)
        archivo.add_command(label="Guardar como", command=self.guardar_como)
        archivo.add_command(label="Analizar", command=self.analizar)
        archivo.add_command(label="Errores", command=self.mostrar_errores)
        archivo.add_separator()
        archivo.add_command(label="Salir", command=self.destroy)
        barra.add_cascade(label="Archivo", menu=archivo)

        ayuda = tk.Menu(barra, tearoff=0)
        ayuda.add_command(label="Manual de Usuario",
                          command=lambda: self.abrir_manual("manual_usuario.pdf"))
        ayuda.add_command(label="Manual Técnico",
                          command=lambda: self.abrir_manual("manual_tecnico.pdf"))
        ayuda.add_command(label="Temas de Ayuda", command=self.temas_ayuda)
        barra.add_cascade(label="Ayuda", menu=ayuda)

        self.config(menu=barra)

    def crear_tabla(self, titulo, columnas):
        marco = ttk.Frame(self.tabs)
        self.tabs.add(marco, text=titulo)
        tabla = ttk.Treeview(marco, columns=columnas, show="headings")
        for c in columnas:
            tabla.heading(c, text=c)
            tabla.column(c, width=120, anchor="w")
        barra = ttk.Scrollbar(marco, orient="vertical", command=tabla.yview)
        tabla.configure(yscrollcommand=barra.set)
        tabla.pack(side="left", fill="both", expand=True)
        barra.pack(side="right", fill="y")
        return tabla


    def crear_pestana_arboles(self):
        marco = ttk.Frame(self.tabs)
        self.tabs.add(marco, text="Árboles")

        self.selector = ttk.Combobox(marco, state="readonly")
        self.selector.pack(fill="x", padx=5, pady=5)
        self.selector.bind("<<ComboboxSelected>>", self.mostrar_arbol)

        zona = ttk.Frame(marco)
        zona.pack(fill="both", expand=True)
        self.lienzo = tk.Canvas(zona, bg="white")
        scroll_v = ttk.Scrollbar(zona, orient="vertical", command=self.lienzo.yview)
        scroll_h = ttk.Scrollbar(zona, orient="horizontal", command=self.lienzo.xview)
        self.lienzo.configure(yscrollcommand=scroll_v.set, xscrollcommand=scroll_h.set)
        scroll_v.pack(side="right", fill="y")
        scroll_h.pack(side="bottom", fill="x")
        self.lienzo.pack(side="left", fill="both", expand=True)

    def mostrar_arbol(self, evento=None):
        ruta = self.arboles.get(self.selector.get())
        if ruta is None:
            return
        self.imagen_actual = tk.PhotoImage(file=str(ruta))   # guardar la referencia
        self.lienzo.delete("all")
        self.lienzo.create_image(0, 0, anchor="nw", image=self.imagen_actual)
        self.lienzo.configure(scrollregion=self.lienzo.bbox("all"))

    # ---------- menú Archivo ----------
    def abrir(self):
        ruta = filedialog.askopenfilename(
            filetypes=[("Archivos LSON", "*.lson"), ("Todos los archivos", "*.*")])
        if not ruta:
            return
        with open(ruta, "r", encoding="utf-8-sig") as f:
            texto = f.read()
        self.editor.delete("1.0", "end")
        self.editor.insert("1.0", texto)
        self.ruta = ruta
        self.title(f"Analizador LSON - {os.path.basename(ruta)}")

    def guardar(self):
        if not self.ruta:
            self.guardar_como()
            return
        with open(self.ruta, "w", encoding="utf-8") as f:
            f.write(self.editor.get("1.0", "end-1c"))

    def guardar_como(self):
        ruta = filedialog.asksaveasfilename(
            defaultextension=".lson", filetypes=[("Archivos LSON", "*.lson")])
        if not ruta:
            return
        self.ruta = ruta
        self.guardar()
        self.title(f"Analizador LSON - {os.path.basename(ruta)}")

    def analizar(self):
        texto = self.editor.get("1.0", "end-1c")
        if not texto.strip():
            messagebox.showwarning("Analizar", "El editor está vacío.")
            return

        tokens, errores, filas, datos = analizar_texto(texto)
        self.analizado = True

        for tabla in (self.tabla_lex, self.tabla_err, self.tabla_ops):
            tabla.delete(*tabla.get_children())
        for t in tokens:
            self.tabla_lex.insert("", "end", values=(t.numero, t.lexema, t.tipo, t.fila, t.columna))
        for e in errores:
            self.tabla_err.insert("", "end", values=(
                e.numero, e.categoria, e.lexema, e.descripcion, e.fila, e.columna))
        for f in filas:
            self.tabla_ops.insert("", "end", values=f)
        for f in filas:
            self.tabla_ops.insert("", "end", values=f)

        generar_html(tokens, errores, filas)
        generar_json_errores(errores)
        arboles = generar_arboles(datos)

        self.arboles = {}
        for ruta in arboles:
            numero = ruta.stem.split("_")[-1]
            self.arboles[f"Operación {numero}"] = ruta
        self.selector["values"] = list(self.arboles)
        if self.arboles:
            self.selector.current(0)
            self.mostrar_arbol()
        else:
            self.selector.set("")
            self.lienzo.delete("all")

        messagebox.showinfo(
            "Análisis terminado",
            f"Tokens: {len(tokens)}\nErrores: {len(errores)}\nOperaciones: {len(filas)}\n"
            f"Árboles generados: {len(arboles)}\n\n"
            "Reportes y árboles guardados en la carpeta salida.")

    def mostrar_errores(self):
        if not self.analizado:
            messagebox.showinfo("Errores", "Primero analiza un archivo.")
            return
        self.tabs.select(1)                      # pestaña de errores

    # ---------- menú Ayuda ----------
    def abrir_manual(self, nombre):
        ruta = DOCS / nombre
        if ruta.exists():
            webbrowser.open(ruta.as_uri())
        else:
            messagebox.showwarning("Manual", f"No se encontró {nombre} en la carpeta docs.")

    def temas_ayuda(self):
        messagebox.showinfo(
            "Temas de Ayuda",
            "Nombre: (Cecilia Judoth Dieguez Solis)\n"
            "Carnet: (201801041)\n"
            "Curso: Lenguajes Formales y de Programación\n"
            "Universidad de San Carlos de Guatemala\n"
            "Proyecto 1: Analizador Léxico en LSON")