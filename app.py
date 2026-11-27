import io
import contextlib
import random
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

from sistema import servicios
from sistema import contratos
from sistema import solicitudes
from sistema import sla
from sistema import alertas
from sistema import reporte

st.set_page_config(page_title="Simulador SLA - ServiTec", layout="wide")
st.title("Simulador de solicitudes de mantenimiento y cumplimiento de SLA")
st.caption("ServiTec Solutions S.A.C. — Fundamentos de Programación 2026-2")

dic_servicios = servicios.dic_servicios
dic_contratos = contratos.dic_contratos

# Función auxiliar para mostrar los print() de los módulos en la interfaz web
def capturar_salida(func, *args, **kwargs):
    buffer = io.StringIO()
    with contextlib.redirect_stdout(buffer):
        retorno = func(*args, **kwargs)
    return buffer.getvalue(), retorno

# Barra lateral de configuración
st.sidebar.header("Parámetros de Simulación")
n = st.sidebar.slider("Ingrese el número de solicitudes a simular (60 a 80):", min_value=60, max_value=80, value=70)
semilla = st.sidebar.number_input("Semilla fija para que la prueba sea reproducible:", value=2026, step=1)
escenario_critico = st.sidebar.checkbox("Escenario 3 — Caso crítico: contratos más exigentes (-1 h respuesta)")

# Ejecución base con semilla fija
random.seed(int(semilla))   # semilla fija para que la prueba sea reproducible
dic_solicitudes = solicitudes.simular_solicitudes(n, dic_servicios, dic_contratos)

# Configuración de contratos según escenario normal o exigente
contratos_eval = {}
for cod in dic_contratos:
    contratos_eval[cod] = dict(dic_contratos[cod])   # copia de cada contrato
    if escenario_critico:
        contratos_eval[cod]["max_respuesta_horas"] -= 1

dic_resultado_sla = sla.evaluar_sla_por_solicitud(dic_solicitudes, contratos_eval)
dic_indicadores_cliente = sla.calcular_cumplimiento_por_cliente(dic_solicitudes, dic_resultado_sla, contratos_eval)
texto_reporte, resumen = capturar_salida(
    reporte.reporte_gestion, dic_solicitudes, dic_resultado_sla, contratos_eval, dic_servicios
)

tab1, tab2 = st.tabs([
    "Escenario 1 y 3 — Simulación, Reportes y Gráficos",
    "Escenario 2 — Casos límite"
])

with tab1:
    # Resumen general
    cumplidas_total = sum(info["cumplidas"] for info in dic_indicadores_cliente.values())
    pct_general = (cumplidas_total / n) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Solicitudes generadas", len(dic_solicitudes))
    col2.metric("Solicitudes que cumplieron SLA", cumpl
