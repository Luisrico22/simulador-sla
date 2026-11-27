# Módulo sla: evaluación del SLA por solicitud y cálculo del cumplimiento por cliente.
import numpy as np


def evaluar_sla_por_solicitud(dic_solicitudes, dic_contratos):
    """Verifica si cada solicitud cumple los tiempos máximos del contrato de su cliente."""
    dic_resultado_sla = {}
    for codigo, datos in dic_solicitudes.items():
        contrato = dic_contratos[datos["cliente"]]
        cumple_respuesta = datos["tiempo_respuesta"] <= contrato["max_respuesta_horas"]
        cumple_solucion = datos["tiempo_solucion"] <= contrato["max_solucion_horas"]

        if cumple_respuesta and cumple_solucion:
            estado = "SLA CUMPLIDO"
        elif not cumple_respuesta and not cumple_solucion:
            estado = "SLA INCUMPLIDO (tiempo de respuesta y de solución excedidos)"
        elif not cumple_respuesta:
            estado = "SLA INCUMPLIDO (tiempo de respuesta excedido)"
        else:
            estado = "SLA INCUMPLIDO (tiempo de solución excedido)"

        dic_resultado_sla[codigo] = {
            "cumple_respuesta": cumple_respuesta,
            "cumple_solucion": cumple_solucion,
            "cumple_sla": cumple_respuesta and cumple_solucion,
            "estado": estado
        }
    return dic_resultado_sla


def mostrar_resultado_sla(dic_resultado_sla, cantidad=10):
    """Muestra el resultado de las primeras 'cantidad' solicitudes."""
    lst_codigos = list(dic_resultado_sla.keys())
    for codigo in lst_codigos[:cantidad]:
        print(f"{codigo} → {dic_resultado_sla[codigo]['estado']}")


def calcular_cumplimiento_por_cliente(dic_solicitudes, dic_resultado_sla, dic_contratos):
    """Calcula total, cumplidas, porcentaje y estado frente a la meta de cada contrato."""
    dic_indicadores_cliente = {}
    for cod_cliente in dic_contratos:
        # lista de True/False con el resultado de las solicitudes de este cliente
        lst_cumple = []
        for codigo, datos in dic_solicitudes.items():
            if datos["cliente"] == cod_cliente:
                lst_cumple.append(dic_resultado_sla[codigo]["cumple_sla"])

        arr_cumple = np.array(lst_cumple)
        total = len(arr_cumple)
        cumplidas = int(np.sum(arr_cumple))          # True cuenta como 1
        meta = dic_contratos[cod_cliente]["meta_cumplimiento"]

        if total == 0:                               # cliente sin solicitudes
            porcentaje = 0.0
            estado = "SIN SOLICITUDES"
        else:
            porcentaje = float(np.mean(arr_cumple)) * 100
            if porcentaje >= meta * 100:
                estado = "CONTRATO CUMPLE META"
            else:
                estado = "CONTRATO EN RIESGO"

        dic_indicadores_cliente[cod_cliente] = {
            "total": total,
            "cumplidas": cumplidas,
            "porcentaje": porcentaje,
            "estado": estado
        }
    return dic_indicadores_cliente


def mostrar_cumplimiento_por_cliente(dic_indicadores_cliente, dic_contratos):
    for cod_cliente, ind in dic_indicadores_cliente.items():
        contrato = dic_contratos[cod_cliente]
        print(f"{contrato['cliente']} Solicitudes: {ind['total']}")
        print(f"Cumplidas: {ind['cumplidas']}")
        print(f"Cumplimiento: {ind['porcentaje']:.2f} %")
        print(f"Meta: {contrato['meta_cumplimiento'] * 100:.0f} %")
        print(f"Estado: {ind['estado']}")
        print()
