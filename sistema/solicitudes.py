# Módulo solicitudes: generación automática de solicitudes de servicio.
import random
import numpy as np


def simular_solicitudes(n, dic_servicios, dic_contratos):
    """Genera n solicitudes (entre 60 y 80) y las devuelve en dic_solicitudes."""
    if n < 60 or n > 80:
        print("Error: el número de solicitudes debe estar entre 60 y 80.")
        return {}

    lst_clientes = list(dic_contratos.keys())
    lst_servicios = list(dic_servicios.keys())
    dic_solicitudes = {}

    for i in range(1, n + 1):
        codigo = f"REQ{i:03d}"                       # REQ001, REQ002, ...
        dic_solicitudes[codigo] = {
            "cliente": random.choice(lst_clientes),
            "servicio": random.choice(lst_servicios),
            "tiempo_respuesta": random.randint(1, 8),    # horas
            "tiempo_solucion": random.randint(2, 24)     # horas
        }
    return dic_solicitudes


def mostrar_solicitudes(dic_solicitudes, dic_servicios, dic_contratos, cantidad=5):
    """Muestra las primeras 'cantidad' solicitudes con el formato del enunciado."""
    lst_codigos = list(dic_solicitudes.keys())
    for codigo in lst_codigos[:cantidad]:
        datos = dic_solicitudes[codigo]
        cliente = dic_contratos[datos["cliente"]]["cliente"]
        servicio = dic_servicios[datos["servicio"]]
        print(f"{codigo} | {cliente} Servicio: {datos['servicio']} - {servicio}")
        print(f"Tiempo de respuesta: {datos['tiempo_respuesta']} h | "
              f"Tiempo de solución: {datos['tiempo_solucion']} h")


def estadisticas_tiempos(dic_solicitudes):
    """Muestra el promedio y la desviación estándar de los tiempos simulados."""
    lst_respuesta = []
    lst_solucion = []
    for datos in dic_solicitudes.values():
        lst_respuesta.append(datos["tiempo_respuesta"])
        lst_solucion.append(datos["tiempo_solucion"])

    arr_respuesta = np.array(lst_respuesta)
    arr_solucion = np.array(lst_solucion)

    print(f"Tiempo de respuesta: promedio {np.mean(arr_respuesta):.2f} h | "
          f"desviación estándar {np.std(arr_respuesta):.2f} h")
    print(f"Tiempo de solución:  promedio {np.mean(arr_solucion):.2f} h | "
          f"desviación estándar {np.std(arr_solucion):.2f} h")
