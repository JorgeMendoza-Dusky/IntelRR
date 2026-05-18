import tkinter as tk
from tkinter import ttk
import numpy as np
import random
import matplotlib.pyplot as plt
from tkinter import simpledialog

# ==============================
# CONFIGURACIÓN
# ==============================
NUM_CIUDADES = 20
POBLACION_SIZE = 50
GENERACIONES = 100

W = 0.5
C1 = 1.5

ciudades = []

# ==============================
# FUNCIONES BASE
# ==============================
def generar_ciudades(n):
    return np.random.rand(n, 2) * 500

def distancia(a, b):
    return np.linalg.norm(a - b)

def calcular_distancia_total(ruta):
    total = 0
    for i in range(len(ruta)):
        total += distancia(ciudades[ruta[i]], ciudades[ruta[(i+1) % len(ruta)]])
    return total

# ==============================
# REPARAR RUTA
# ==============================
def reparar_ruta(ruta):
    faltantes = list(set(range(len(ruta))) - set(ruta))
    seen = set()
    repetidos = []

    for i, val in enumerate(ruta):
        if val in seen:
            repetidos.append(i)
        else:
            seen.add(val)

    for i, idx in enumerate(repetidos):
        ruta[idx] = faltantes[i]

    return ruta

# ==============================
# INDIVIDUO
# ==============================
class Individuo:
    def __init__(self, ruta):
        self.ruta = ruta
        self.fitness = calcular_distancia_total(ruta)
        self.pbest = ruta.copy()
        self.pbest_fitness = self.fitness

    def actualizar_pbest(self):
        if self.fitness < self.pbest_fitness:
            self.pbest = self.ruta.copy()
            self.pbest_fitness = self.fitness

# ==============================
# CRUCE OX (CORRECTO)
# ==============================
def cruce_ox(p1, p2):
    size = len(p1)
    a, b = sorted(random.sample(range(size), 2))

    hijo = [-1] * size
    hijo[a:b] = p1[a:b]

    ptr = 0
    for gene in p2:
        if gene not in hijo:
            while hijo[ptr] != -1:
                ptr += 1
            hijo[ptr] = gene

    return hijo

# ==============================
# ALGORITMO HÍBRIDO
# ==============================
def algoritmo_hibrido(callback=None):
    poblacion = []

    for _ in range(POBLACION_SIZE):
        ruta = list(range(len(ciudades)))
        random.shuffle(ruta)
        poblacion.append(Individuo(ruta))

    mejor_global = min(poblacion, key=lambda x: x.fitness)
    historial = []

    for gen in range(GENERACIONES):
        # SELECCIÓN TORNEO
        seleccionados = []
        for _ in range(POBLACION_SIZE):
            a, b = random.sample(poblacion, 2)
            seleccionados.append(a if a.fitness < b.fitness else b)

        # CRUCE + MUTACIÓN
        hijos = []
        for i in range(0, POBLACION_SIZE, 2):
            p1 = seleccionados[i].ruta
            p2 = seleccionados[(i+1) % POBLACION_SIZE].ruta

            h1 = cruce_ox(p1, p2)
            h2 = cruce_ox(p2, p1)

            # MUTACIÓN
            if random.random() < 0.2:
                i1, i2 = random.sample(range(len(h1)), 2)
                h1[i1], h1[i2] = h1[i2], h1[i1]

            if random.random() < 0.2:
                i1, i2 = random.sample(range(len(h2)), 2)
                h2[i1], h2[i2] = h2[i2], h2[i1]

            hijos.append(Individuo(h1))
            hijos.append(Individuo(h2))

        # ==============================
        # PSO CORREGIDO
        # ==============================
        gbest = min(hijos, key=lambda x: x.fitness).ruta

        for ind in hijos:
            nueva = ind.ruta.copy()

            for i in range(len(nueva)):
                # hacia pbest
                if random.random() < W:
                    val = ind.pbest[i]
                    if val in nueva:
                        idx = nueva.index(val)
                        nueva[i], nueva[idx] = nueva[idx], nueva[i]

                # hacia gbest
                if random.random() < C1:
                    val = gbest[i]
                    if val in nueva:
                        idx = nueva.index(val)
                        nueva[i], nueva[idx] = nueva[idx], nueva[i]

            # 🔥 reparar siempre
            nueva = reparar_ruta(nueva)

            ind.ruta = nueva
            ind.fitness = calcular_distancia_total(nueva)
            ind.actualizar_pbest()

        poblacion = hijos

        mejor_actual = min(poblacion, key=lambda x: x.fitness)

        if mejor_actual.fitness < mejor_global.fitness:
            mejor_global = mejor_actual

        historial.append(mejor_global.fitness)

        if callback:
            callback(mejor_global.ruta)

    return mejor_global, historial

# ==============================
# INTERFAZ
# ==============================
class App:
    
    def __init__(self, root):
        self.root = root
        self.root.title("IntelRR - Optimización Híbrida")
        self.root.geometry("900x650")
        self.root.configure(bg="#1e1e2f")
        self.modo_manual = False
        
        

        # ====== FRAME IZQUIERDO (CANVAS) ======
        self.canvas = tk.Canvas(root, width=600, height=600, bg="#2b2b3c", highlightthickness=0)
        self.canvas.grid(row=0, column=0, padx=10, pady=10)

        # ahora sí puedes usarlo
        self.canvas.bind("<Button-1>", self.agregar_ciudad)

        # ====== FRAME DERECHO (CONTROL PANEL) ======
        panel = tk.Frame(root, bg="#1e1e2f")
        panel.grid(row=0, column=1, sticky="n", padx=10)

        titulo = tk.Label(panel, text="IntelRR", font=("Arial", 22, "bold"), fg="#00d4ff", bg="#1e1e2f")
        titulo.pack(pady=10)

        subtitulo = tk.Label(panel, text="Optimización GA + PSO", font=("Arial", 12), fg="white", bg="#1e1e2f")
        subtitulo.pack(pady=5)

        self.slider_ciudades = tk.Scale(
            panel,
        from_=3,
        to=100,
        orient="horizontal",
        label="Número de ciudades",
        bg="#1e1e2f",
        fg="white",
        highlightthickness=0    
        )
        self.slider_ciudades.set(20)  # valor inicial
        self.slider_ciudades.pack(pady=10)

        
        # ====== BOTONES ======
        self.btn_generar = tk.Button(
            panel, text="Generar Ciudades",
            command=self.generar,
            bg="#00d4ff", fg="black",
            font=("Arial", 11, "bold"),
            width=20, height=2,
            relief="flat"
        )
        self.btn_generar.pack(pady=10)

        self.btn_opt = tk.Button(
            panel, text="Optimizar Ruta",
            command=self.optimizar,
            bg="#00ff9f", fg="black",
            font=("Arial", 11, "bold"),
            width=20, height=2,
            relief="flat"
        )
        self.btn_opt.pack(pady=10)
        
        self.btn_compare = tk.Button(
            panel, text="Comparar Algoritmos",
            command=self.comparar,
            bg="#ffcc00", fg="black",
            font=("Arial", 11, "bold"),
            width=20, height=2,
            relief="flat"
        )
        self.btn_compare.pack(pady=10)

        self.btn_clear = tk.Button(
            panel, text="Limpiar",
            command=self.limpiar,
            bg="#cccccc", fg="black",
            width=20, height=2
        )
        self.btn_clear.pack(pady=5)

        # ====== INFO ======
        self.info_frame = tk.Frame(panel, bg="#2b2b3c", bd=2, relief="ridge")
        self.info_frame.pack(pady=20, fill="x")

        self.label_fitness = tk.Label(
            self.info_frame, text="Fitness: -",
            font=("Arial", 12),
            fg="#00ff9f", bg="#2b2b3c"
        )
        self.label_fitness.pack(pady=5)

        self.label_estado = tk.Label(
            self.info_frame, text="Estado: Esperando",
            font=("Arial", 10),
            fg="white", bg="#2b2b3c"
        )
        self.label_estado.pack(pady=5)
        
        self.btn_manual = tk.Button(
            panel, text="Modo Manual",
            command=self.activar_manual,
            bg="#ff6b6b", fg="black",
            font=("Arial", 11, "bold"),
            width=20, height=2,
            relief="flat"
        )
        self.btn_manual.pack(pady=10)

        # ====== FOOTER ======
        footer = tk.Label(panel, text="Proyecto Metaheurístico", font=("Arial", 8),
                          fg="gray", bg="#1e1e2f")
        footer.pack(side="bottom", pady=10)

    def activar_manual(self):
        self.modo_manual = True
        self.label_estado.config(text="Estado: Click para agregar ciudades")
    
    def limpiar(self):
        global ciudades
        ciudades = []
        self.canvas.delete("all")

    def comparar(self):
        self.label_estado.config(text="Estado: Comparando...")
        self.root.update()

        mejor_ga, hist_ga = algoritmo_genetico_simple()
        mejor_pso, hist_pso = algoritmo_pso_simple()
        mejor_hib, hist_hib = algoritmo_hibrido()

        plt.figure()
        plt.plot(hist_ga, label="GA")
        plt.plot(hist_pso, label="PSO")
        plt.plot(hist_hib, label="Híbrido")
        plt.legend()
        plt.title("Comparación de algoritmos")
        plt.xlabel("Generaciones")
        plt.ylabel("Fitness")
        plt.grid()
        plt.show()

        print("GA:", mejor_ga.fitness)
        print("PSO:", mejor_pso.fitness)
        print("Híbrido:", mejor_hib.fitness)

        self.label_estado.config(text="Estado: Comparación lista")

    def generar(self):
        global ciudades

        num = self.slider_ciudades.get()  # 👈 toma valor del slider

        ciudades = generar_ciudades(num)

        self.label_estado.config(text=f"Estado: {num} ciudades generadas")
        self.dibujar_ciudades()
    
    def agregar_ciudad(self, event):
        global ciudades

        if not self.modo_manual:
          return

        x, y = event.x, event.y

        if len(ciudades) == 0:
            ciudades = np.array([[x, y]])
        else:
            ciudades = np.vstack([ciudades, [x, y]])

        self.canvas.create_oval(x-4, y-4, x+4, y+4, fill="#ffcc00", outline="")

    def dibujar_ciudades(self):
        self.canvas.delete("all")
        for c in ciudades:
            x, y = c
            self.canvas.create_oval(x-4, y-4, x+4, y+4, fill="#00d4ff", outline="")

    def dibujar_ruta(self, ruta):
        self.dibujar_ciudades()

        for i in range(len(ruta)):
            x1, y1 = ciudades[ruta[i]]
            x2, y2 = ciudades[ruta[(i+1) % len(ruta)]]

            self.canvas.create_line(x1, y1, x2, y2, fill="#00ff9f", width=2)

        self.root.update()

    def optimizar(self):
        self.label_estado.config(text="Estado: Optimizando...")
        self.root.update()

        mejor, historial = algoritmo_hibrido(callback=self.dibujar_ruta)

        self.label_fitness.config(text=f"Fitness: {mejor.fitness:.2f}")
        self.label_estado.config(text="Estado: Completado")

        # gráfica
        plt.figure()
        plt.plot(historial)
        plt.title("Convergencia del algoritmo híbrido")
        plt.xlabel("Generaciones")
        plt.ylabel("Fitness")
        plt.grid()
        plt.show()
def algoritmo_genetico_simple():
    poblacion = []
    for _ in range(POBLACION_SIZE):
        ruta = list(range(len(ciudades)))
        random.shuffle(ruta)
        poblacion.append(Individuo(ruta))

    historial = []

    for _ in range(GENERACIONES):
        nueva = []

        for _ in range(POBLACION_SIZE // 2):
            p1, p2 = random.sample(poblacion, 2)
            h1 = cruce_ox(p1.ruta, p2.ruta)
            h2 = cruce_ox(p2.ruta, p1.ruta)

            nueva.append(Individuo(h1))
            nueva.append(Individuo(h2))

        poblacion = nueva
        mejor = min(poblacion, key=lambda x: x.fitness)
        historial.append(mejor.fitness)

    return mejor, historial


def algoritmo_pso_simple():
    poblacion = []
    for _ in range(POBLACION_SIZE):
        ruta = list(range(len(ciudades)))
        random.shuffle(ruta)
        poblacion.append(Individuo(ruta))

    historial = []

    for _ in range(GENERACIONES):
        gbest = min(poblacion, key=lambda x: x.fitness).ruta

        for ind in poblacion:
            nueva = ind.ruta.copy()

            for i in range(len(nueva)):
                if random.random() < C1:
                    val = gbest[i]
                    idx = nueva.index(val)
                    nueva[i], nueva[idx] = nueva[idx], nueva[i]

            nueva = reparar_ruta(nueva)
            ind.ruta = nueva
            ind.fitness = calcular_distancia_total(nueva)
            ind.actualizar_pbest()

        mejor = min(poblacion, key=lambda x: x.fitness)
        historial.append(mejor.fitness)

    return mejor, historial

# ==============================
# MAIN
# ==============================
root = tk.Tk()
app = App(root)
root.mainloop()