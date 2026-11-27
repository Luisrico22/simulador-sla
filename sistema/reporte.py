# Módulo reporte: reporte final de gestión de servicios.
import numpy as np
from sistema import sla


def reporte_gestion(dic_solicitudes, dic_resultado_sla, dic_contratos, dic_servicios):
    """Consolida los indicadores generales de la simulación."""
    # Cumplimiento general
    lst_cumple = []
    for codigo in dic_resultado_sla:
        lst_cumple.append(dic_resultado_sla[codigo]["cumple_sla"])
    arr_cumple = np.array(lst_cumple)
    total = len(arr_cumple)
    cumplidas = int(np.sum(arr_cumple))
    cumplimiento_general = float(np.mean(arr_cumple)) * 100 if total > 0 else 0.0

    # Indicadores por cliente
    dic_indicadores = sla.calcular_cumplimiento_por_cliente(dic_solicitudes, dic_resultado_sla, dic_contratos)
    lst_clientes = list(dic_indicadores.keys())
    lst_porcentajes = []
    lst_brechas = []
    for cod_cliente in lst_clientes:
        ind = dic_indicadores[cod_cliente]
        lst_porcentajes.append(ind["porcentaje"])
        if ind["total"] > 0:
            lst_brechas.append(dic_contratos[cod_cliente]["meta_cumplimiento"] * 100 - ind["porcentaje"])
        else:
            lst_brechas.append(0.0)
    arr_porcentajes = np.array(lst_porcentajes)
    arr_brechas = np.array(lst_brechas)

    # Ranking de clientes por cumplimiento (de mayor a menor)
    orden_clientes = np.argsort(-arr_porcentajes, kind="stable")

    # Cliente con mayor riesgo: el de mayor brecha respecto a su meta
    pos_riesgo = int(np.argmax(arr_brechas))
    mayor_brecha = arr_brechas[pos_riesgo]

    # Incumplimientos por tipo de servicio
    lst_servicios = list(dic_servicios.keys())
    lst_incumplimientos = []
    for cod_servicio in lst_servicios:
        contador = 0
        for codigo, datos in dic_solicitudes.items():
            if datos["servicio"] == cod_servicio and not dic_resultado_sla[codigo]["cumple_sla"]:
                contador += 1
        lst_incumplimientos.append(contador)
    arr_incumplimientos = np.array(lst_incumplimientos)
    orden_servicios = np.argsort(-arr_incumplimientos, kind="stable")

    print("========== REPORTE FINAL DE GESTIÓN DE SERVICIOS ==========")
    print(f"Total de solicitudes: {total}")
    print(f"Solicitudes que cumplieron SLA: {cumplidas}")
    print(f"Cumplimiento general: {cumplimiento_general:.2f} %")
    print()
    print("Ranking de clientes por cumplimiento:")
    posicion = 1
    for i in orden_clientes:
        cod_cliente = lst_clientes[i]
        meta = dic_contratos[cod_cliente]["meta_cumplimiento"] * 100
        print(f"  {posicion}. {dic_contratos[cod_cliente]['cliente']} - "
              f"{arr_porcentajes[i]:.2f} % (meta {meta:.0f} %)")
        posicion += 1
    print()
    if mayor_brecha <= 0:
        cliente_riesgo = None
        print("Cliente con mayor riesgo: ninguno (todos cumplen su meta)")
    else:
        cliente_riesgo = lst_clientes[pos_riesgo]
        print(f"Cliente con mayor riesgo: {dic_contratos[cliente_riesgo]['cliente']} - "
              f"brecha de {mayor_brecha:.2f} puntos")
    print()
    print("Servicios con mayor incidencia de incumplimientos:")
    for i in orden_servicios:
        cod_servicio = lst_servicios[i]
        print(f"  {cod_servicio} - {dic_servicios[cod_servicio]}: {arr_incumplimientos[i]}")

    dic_incumplimientos = {}
    for i in range(len(lst_servicios)):
        dic_incumplimientos[lst_servicios[i]] = int(arr_incumplimientos[i])

    return {
        "total": total,
        "cumplidas": cumplidas,
        "cumplimiento_general": cumplimiento_general,
        "cliente_riesgo": cliente_riesgo,
        "incumplimientos_servicio": dic_incumplimientos
    }
