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

# Barra lateral con selector explícito de los 3 escenarios
st.sidebar.header("Selección de Escenario")
escenario = st.sidebar.radio(
    "Elija el escenario a ejecutar:",
    [
        "Escenario 1 — Caso normal",
        "Escenario 2 — Casos límite",
        "Escenario 3 — Caso crítico (-1 h respuesta)"
    ]
)

st.sidebar.divider()
st.sidebar.header("Parámetros de Simulación")
n = st.sidebar.slider("Ingrese el número de solicitudes a simular (60 a 80):", min_value=60, max_value=80, value=70)
semilla = st.sidebar.number_input("Semilla fija para que la prueba sea reproducible:", value=2026, step=1)

# Ejecución base con semilla fija
random.seed(int(semilla))   # semilla fija para que la prueba sea reproducible
dic_solicitudes = solicitudes.simular_solicitudes(n, dic_servicios, dic_contratos)

if escenario == "Escenario 2 — Casos límite":
    st.header("Escenario 2 — Casos límite")

    # 2a) Límites del número de solicitudes
    st.subheader("2a) Límites del número de solicitudes")
    salida_2a = ""
    for n_prueba in [59, 60, 80, 81]:
        txt, resultado = capturar_salida(solicitudes.simular_solicitudes, n_prueba, dic_servicios, dic_contratos)
        salida_2a += f"{txt}n = {n_prueba} -> solicitudes generadas: {len(resultado)}\n"
    st.code(salida_2a)

    # 2b) Tiempos exactamente iguales al máximo del contrato C001 (3 h respuesta, 12 h solución)
    st.subheader("2b) Tiempos exactamente iguales al máximo del contrato C001 (3 h respuesta, 12 h solución)")
    prueba = {
        "REQ901": {"cliente": "C001", "servicio": "S001", "tiempo_respuesta": 3, "tiempo_solucion": 12},
        "REQ902": {"cliente": "C001", "servicio": "S001", "tiempo_respuesta": 4, "tiempo_solucion": 12},
        "REQ903": {"cliente": "C001", "servicio": "S001", "tiempo_respuesta": 3, "tiempo_solucion": 13},
        "REQ904": {"cliente": "C001", "servicio": "S001", "tiempo_respuesta": 4, "tiempo_solucion": 13}
    }
    txt_2b, _ = capturar_salida(sla.mostrar_resultado_sla, sla.evaluar_sla_por_solicitud(prueba, dic_contratos))
    st.code(txt_2b)

    # 2c) Cliente nuevo sin solicitudes (no debe producirse división entre cero)
    st.subheader("2c) Cliente nuevo sin solicitudes (no debe producirse división entre cero)")
    dic_resultado_base = sla.evaluar_sla_por_solicitud(dic_solicitudes, dic_contratos)
    contratos_con_nuevo = {}
    for cod in dic_contratos:
        contratos_con_nuevo[cod] = dict(dic_contratos[cod])   # copia de cada contrato
    contratos_con_nuevo["C006"] = {
        "cliente": "Cliente 6 - Nuevo",
        "max_respuesta_horas": 4,
        "max_solucion_horas": 16,
        "meta_cumplimiento": 0.85
    }
    ind = sla.calcular_cumplimiento_por_cliente(dic_solicitudes, dic_resultado_base, contratos_con_nuevo)
    st.code(f"C006: {ind['C006']}")

else:
    # Configuración de contratos según Escenario 1 (normal) o Escenario 3 (exigente)
    es_critico = (escenario == "Escenario 3 — Caso crítico (-1 h respuesta)")
    st.header(escenario)

    contratos_eval = {}
    for cod in dic_contratos:
        contratos_eval[cod] = dict(dic_contratos[cod])   # copia de cada contrato
        if es_critico:
            contratos_eval[cod]["max_respuesta_horas"] -= 1

    dic_resultado_sla = sla.evaluar_sla_por_solicitud(dic_solicitudes, contratos_eval)
    dic_indicadores_cliente = sla.calcular_cumplimiento_por_cliente(dic_solicitudes, dic_resultado_sla, contratos_eval)
    texto_reporte, resumen = capturar_salida(
        reporte.reporte_gestion, dic_solicitudes, dic_resultado_sla, contratos_eval, dic_servicios
    )

    # Resumen general
    cumplidas_total = sum(info["cumplidas"] for info in dic_indicadores_cliente.values())
    pct_general = (cumplidas_total / n) * 100

    col1, col2, col3 = st.columns(3)
    col1.metric("Solicitudes generadas", len(dic_solicitudes))
    col2.metric("Solicitudes que cumplieron SLA", cumplidas_total)
    col3.metric("Cumplimiento general", f"{pct_general:.2f} %")

    st.divider()

    # Gráficos del escenario
    g1, g2 = st.columns(2)
    with g1:
        st.subheader("Cumplimiento obtenido vs. Meta del contrato")
        lst_codigos = list(contratos_eval.keys())
        arr_cumplimiento = np.array([dic_indicadores_cliente[cod]["porcentaje"] for cod in lst_codigos])
        arr_metas = np.array([contratos_eval[cod]["meta_cumplimiento"] * 100 for cod in lst_codigos])
        x = np.arange(len(lst_codigos))

        fig1, ax1 = plt.subplots(figsize=(7, 3.6))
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
        st.subheader("Solicitudes con SLA incumplido por servicio")
        lst_serv = list(dic_servicios.keys())
        lst_etiquetas = [f"{s} {dic_servicios[s]}" for s in lst_serv]
        lst_inc = [resumen["incumplimientos_servicio"][s] for s in lst_serv]

        fig2, ax2 = plt.subplots(figsize=(7, 3.2))
        ax2.barh(lst_etiquetas[::-1], lst_inc[::-1], color="#2E5E8C")
        ax2.set_xlabel("Solicitudes con SLA incumplido")
        plt.tight_layout()
        st.pyplot(fig2)

    # Alertas por contrato
    st.subheader("Alertas por Contrato")
    for cod, info in dic_indicadores_cliente.items():
        meta_pct = contratos_eval[cod]["meta_cumplimiento"] * 100
        nombre = contratos_eval[cod]["cliente"]
        if info["porcentaje"] < meta_pct:
            brecha = meta_pct - info["porcentaje"]
            st.error(f"**ALERTA: {nombre} ({cod})** — Cumplimiento: {info['porcentaje']:.2f} % | Meta: {meta_pct:.0f} % | Brecha: {brecha:.2f} puntos")
        else:
            st.success(f"**CUMPLE META: {nombre} ({cod})** — Cumplimiento: {info['porcentaje']:.2f} % | Meta: {meta_pct:.0f} %")

    # Salidas completas del cuaderno
    st.subheader("Salidas del Sistema")
    c_izq, c_der = st.columns(2)
    with c_izq:
        st.markdown("**Estadísticas de tiempos**")
        txt_est, _ = capturar_salida(solicitudes.estadisticas_tiempos, dic_solicitudes)
        st.code(txt_est)

        st.markdown("**Primeras 5 solicitudes (valor por defecto)**")
        txt_sol, _ = capturar_salida(solicitudes.mostrar_solicitudes, dic_solicitudes, dic_servicios, contratos_eval)
        st.code(txt_sol)

        st.markdown("**Evaluación SLA — primeras 10 (valor por defecto)**")
        txt_sla, _ = capturar_salida(sla.mostrar_resultado_sla, dic_resultado_sla)
        st.code(txt_sla)

    with c_der:
        st.markdown("**Cumplimiento por cliente**")
        txt_cli, _ = capturar_salida(sla.mostrar_cumplimiento_por_cliente, dic_indicadores_cliente, contratos_eval)
        st.code(txt_cli)

        st.markdown("**Reporte final de gestión de servicios**")
        st.code(texto_reporte)
