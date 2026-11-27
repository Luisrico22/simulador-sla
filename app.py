import random
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

from sistema import servicios, contratos, solicitudes, sla, alertas, reporte

st.set_page_config(page_title="Simulador SLA - ServiTec", layout="wide")
st.title("Simulador de solicitudes de mantenimiento y cumplimiento de SLA")
st.caption("ServiTec Solutions S.A.C. — Fundamentos de Programación 2026-2")

dic_servicios = servicios.dic_servicios
dic_contratos = contratos.dic_contratos

# Barra lateral de configuración
st.sidebar.header("Parámetros de Simulación")
n = st.sidebar.slider("Número de solicitudes (60 a 80)", min_value=60, max_value=80, value=70)
semilla = st.sidebar.number_input("Semilla aleatoria", value=2026, step=1)
escenario_critico = st.sidebar.checkbox("Escenario 3: Contratos más exigentes (-1h respuesta)")

# Ejecución de la simulación
random.seed(int(semilla))
dic_solicitudes = solicitudes.simular_solicitudes(n, dic_servicios, dic_contratos)

contratos_eval = {}
for cod in dic_contratos:
    contratos_eval[cod] = dict(dic_contratos[cod])
    if escenario_critico:
        contratos_eval[cod]["max_respuesta_horas"] -= 1

dic_resultado_sla = sla.evaluar_sla_por_solicitud(dic_solicitudes, contratos_eval)
dic_indicadores = sla.calcular_cumplimiento_por_cliente(dic_solicitudes, dic_resultado_sla, contratos_eval)

# Métricas principales
cumplidas_total = sum(1 for r in dic_resultado_sla.values() if r["cumple"])
pct_general = (cumplidas_total / n) * 100

col1, col2, col3 = st.columns(3)
col1.metric("Total de solicitudes", n)
col2.metric("Solicitudes que cumplieron SLA", cumplidas_total)
col3.metric("Cumplimiento general", f"{pct_general:.2f} %")

st.divider()

# Gráficos en dos columnas
g1, g2 = st.columns(2)

with g1:
    st.subheader("Cumplimiento obtenido vs. Meta del contrato")
    lst_codigos = list(contratos_eval.keys())
    arr_cumplimiento = np.array([dic_indicadores[cod]["porcentaje"] for cod in lst_codigos])
    arr_metas = np.array([contratos_eval[cod]["meta_cumplimiento"] * 100 for cod in lst_codigos])
    x = np.arange(len(lst_codigos))

    fig1, ax1 = plt.subplots(figsize=(6, 3.5))
    ax1.bar(x - 0.2, arr_cumplimiento, width=0.4, label="Cumplimiento obtenido", color="#2E5E8C")
    ax1.bar(x + 0.2, arr_metas, width=0.4, label="Meta del contrato", color="#B9C7D6")
    ax1.set_xticks(x)
    ax1.set_xticklabels(lst_codigos)
    ax1.set_ylabel("%")
    ax1.set_ylim(0, 100)
    ax1.legend(loc="upper center", bbox_to_anchor=(0.5, 1.15), ncol=2, frameon=False)
    plt.tight_layout()
    st.pyplot(fig1)

with g2:
    st.subheader("Incumplimientos por tipo de servicio")
    lst_serv = list(dic_servicios.keys())
    lst_etiquetas = [f"{s} {dic_servicios[s]}" for s in lst_serv]
    lst_inc = [
        sum(1 for req_id, sol in dic_solicitudes.items() if sol["servicio"] == s and not dic_resultado_sla[req_id]["cumple"])
        for s in lst_serv
    ]

    fig2, ax2 = plt.subplots(figsize=(6, 3.5))
    ax2.barh(lst_etiquetas[::-1], lst_inc[::-1], color="#2E5E8C")
    ax2.set_xlabel("Solicitudes con SLA incumplido")
    plt.tight_layout()
    st.pyplot(fig2)

# Alertas de contrato
st.subheader("Estado y Alertas por Contrato")
for cod, info in dic_indicadores.items():
    meta_pct = contratos_eval[cod]["meta_cumplimiento"] * 100
    nombre = contratos_eval[cod]["cliente"]
    if info["porcentaje"] < meta_pct:
        brecha = meta_pct - info["porcentaje"]
        st.error(f"**ALERTA: {nombre} ({cod})** — Cumplimiento: {info['porcentaje']:.2f}% | Meta: {meta_pct:.0f}% | Brecha: {brecha:.2f} puntos")
    else:
        st.success(f"**CUMPLE: {nombre} ({cod})** — Cumplimiento: {info['porcentaje']:.2f}% | Meta: {meta_pct:.0f}%")