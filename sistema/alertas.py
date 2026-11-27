# Módulo alertas: alertas de gestión contractual.
import numpy as np


def generar_alertas_contrato(dic_indicadores_cliente, dic_contratos):
    """Muestra únicamente los contratos que están por debajo de su meta."""
    lst_codigos = list(dic_indicadores_cliente.keys())
    lst_porcentajes = []
    lst_metas = []
    lst_totales = []
    for cod_cliente in lst_codigos:
        lst_porcentajes.append(dic_indicadores_cliente[cod_cliente]["porcentaje"])
        lst_metas.append(dic_contratos[cod_cliente]["meta_cumplimiento"] * 100)
        lst_totales.append(dic_indicadores_cliente[cod_cliente]["total"])

    arr_porcentajes = np.array(lst_porcentajes)
    arr_metas = np.array(lst_metas)
    arr_totales = np.array(lst_totales)

    # posiciones de los contratos con solicitudes y por debajo de su meta
    en_riesgo = np.where((arr_totales > 0) & (arr_porcentajes < arr_metas))[0]

    if len(en_riesgo) == 0:
        print("Todos los contratos alcanzan su meta de cumplimiento.")
    for i in en_riesgo:
        cod_cliente = lst_codigos[i]
        brecha = arr_metas[i] - arr_porcentajes[i]
        print(f"ALERTA: {dic_contratos[cod_cliente]['cliente']} ({cod_cliente})")
        print(f"  Cumplimiento: {arr_porcentajes[i]:.2f} % | Meta: {arr_metas[i]:.0f} % | "
              f"Brecha: {brecha:.2f} puntos")
