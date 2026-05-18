import tkinter as tk
import matplotlib.pyplot as plt
import numpy as np
from config import POBLACION_SIZE, GENERACIONES, W, C1
import random

from utils import generar_ciudades, ciudades
from algoritmos import algoritmo_hibrido

class App:
    def __init__(self, root):
        self.root = root
        self.root.title("IntelRR - Optimización Híbrida")
        self.root.geometry("900x650")
        self.root.configure(bg="#1e1e2f")

        self.modo_manual = False

        # ====== CANVAS ======
        self.canvas = tk.Canvas(
            root,
            width=600,
            height=600,
            bg="#2b2b3c",
            highlightthickness=0
        )
        self.canvas.grid(row=0, column=0, padx=10, pady=10)
        self.canvas.bind("<Button-1>", self.agregar_ciudad)

        # ====== PANEL DERECHO ======
        panel = tk.Frame(root, bg="#1e1e2f")
        panel.grid(row=0, column=1, sticky="n", padx=10)

        # ====== TITULOS ======
        titulo = tk.Label(
            panel,
            text="IntelRR",
            font=("Arial", 22, "bold"),
            fg="#00d4ff",
            bg="#1e1e2f"
        )
        titulo.pack(pady=10)

        subtitulo = tk.Label(
            panel,
            text="Optimización GA + PSO",
            font=("Arial", 12),
            fg="white",
            bg="#1e1e2f"
        )
        subtitulo.pack(pady=5)

        # ====== SLIDER ======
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
        self.slider_ciudades.set(20)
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

        self.btn_manual = tk.Button(
            panel, text="Modo Manual",
            command=self.activar_manual,
            bg="#ff6b6b", fg="black",
            font=("Arial", 11, "bold"),
            width=20, height=2,
            relief="flat"
        )
        self.btn_manual.pack(pady=10)

        

        self.btn_clear = tk.Button(
            panel, text="Limpiar",
            command=self.limpiar,
            bg="#cccccc", fg="black",
            font=("Arial", 11),
            width=20, height=2,
            relief="flat"
        )
        self.btn_clear.pack(pady=5)

        # ====== INFO ======
        self.info_frame = tk.Frame(panel, bg="#2b2b3c", bd=2, relief="ridge")
        self.info_frame.pack(pady=20, fill="x")

        self.label_fitness = tk.Label(
            self.info_frame,
            text="Fitness: -",
            font=("Arial", 12),
            fg="#00ff9f",
            bg="#2b2b3c"
        )
        self.label_fitness.pack(pady=5)

        self.label_estado = tk.Label(
            self.info_frame,
            text="Estado: Esperando",
            font=("Arial", 10),
            fg="white",
            bg="#2b2b3c"
        )
        self.label_estado.pack(pady=5)

        # ====== FOOTER ======
        footer = tk.Label(
            panel,
            text="Proyecto Metaheurístico",
            font=("Arial", 8),
            fg="gray",
            bg="#1e1e2f"
        )
        footer.pack(side="bottom", pady=10)

    # ==============================
    # FUNCIONES
    # ==============================
    def generar(self):
        global ciudades
        num = self.slider_ciudades.get()
        ciudades[:] = generar_ciudades(num)
        self.label_estado.config(text=f"Estado: {num} ciudades generadas")
        self.dibujar_ciudades()

    def activar_manual(self):
        self.modo_manual = True
        self.label_estado.config(text="Estado: Click para agregar ciudades")

    def limpiar(self):
        global ciudades
        ciudades.clear()
        self.canvas.delete("all")

    def agregar_ciudad(self, event):
        global ciudades

        if not self.modo_manual:
            return

        x, y = event.x, event.y

        if len(ciudades) == 0:
            ciudades[:] = np.array([[x, y]])
        else:
            ciudades[:] = np.vstack([ciudades, [x, y]])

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
        self.root.after(20)  # 👈 animación suave

    def optimizar(self):
        import time

        self.label_estado.config(text="Estado: Optimizando...")
        self.root.update()

        inicio = time.time()

        mejor, historial = algoritmo_hibrido(ciudades, self.dibujar_ruta)

        fin = time.time()
        tiempo = fin - inicio

        self.label_fitness.config(text=f"Fitness: {mejor.fitness:.2f}")
        self.label_estado.config(text=f"Tiempo: {tiempo:.2f}s")

        # 👇 AQUÍ VA EL GUARDADO
        with open("resultados.txt", "a") as f:
            f.write(f"Fitness: {mejor.fitness:.2f} | Tiempo: {tiempo:.2f}s\n")

        import matplotlib.pyplot as plt
        plt.figure()
        plt.plot(historial)
        plt.title("Convergencia del algoritmo híbrido")
        plt.show()

    
    
    def comparar(self):
        from algoritmos import algoritmo_hibrido, algoritmo_genetico_simple, algoritmo_pso_simple

        self.label_estado.config(text="Estado: Comparando...")
        self.root.update()

        mejor_ga, hist_ga = algoritmo_genetico_simple(ciudades)
        mejor_pso, hist_pso = algoritmo_pso_simple(ciudades)
        mejor_hib, hist_hib = algoritmo_hibrido(ciudades)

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

   