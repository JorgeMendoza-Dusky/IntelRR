import random
from config import POBLACION_SIZE, GENERACIONES, W, C1
from utils import calcular_distancia_total, reparar_ruta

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

def algoritmo_hibrido(ciudades, callback=None):
    poblacion = []
    for _ in range(POBLACION_SIZE):
        ruta = list(range(len(ciudades)))
        random.shuffle(ruta)
        poblacion.append(Individuo(ruta))

    mejor_global = min(poblacion, key=lambda x: x.fitness)
    historial = []

    for _ in range(GENERACIONES):
        hijos = []

        for _ in range(POBLACION_SIZE // 2):
            p1, p2 = random.sample(poblacion, 2)
            h1 = cruce_ox(p1.ruta, p2.ruta)
            h2 = cruce_ox(p2.ruta, p1.ruta)
            hijos.append(Individuo(h1))
            hijos.append(Individuo(h2))

        gbest = min(hijos, key=lambda x: x.fitness).ruta

        for ind in hijos:
            nueva = ind.ruta.copy()

            for i in range(len(nueva)):
                if random.random() < W:
                    val = ind.pbest[i]
                    idx = nueva.index(val)
                    nueva[i], nueva[idx] = nueva[idx], nueva[i]

                if random.random() < C1:
                    val = gbest[i]
                    idx = nueva.index(val)
                    nueva[i], nueva[idx] = nueva[idx], nueva[i]

            nueva = reparar_ruta(nueva)
            ind.ruta = nueva
            ind.fitness = calcular_distancia_total(nueva)
            ind.actualizar_pbest()

        poblacion = hijos
        mejor = min(poblacion, key=lambda x: x.fitness)
        historial.append(mejor.fitness)

        if callback:
            callback(mejor.ruta)

    return mejor, historial
def algoritmo_genetico_simple(ciudades):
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
    
def algoritmo_pso_simple(ciudades):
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