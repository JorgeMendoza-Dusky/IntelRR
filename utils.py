import numpy as np

ciudades = []

def generar_ciudades(n):
    return np.random.rand(n, 2) * 500

def distancia(a, b):
    return np.linalg.norm(a - b)

def calcular_distancia_total(ruta):
    total = 0
    for i in range(len(ruta)):
        total += distancia(ciudades[ruta[i]], ciudades[ruta[(i+1) % len(ruta)]])
    return total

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