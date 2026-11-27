# Módulo contratos: contratos de mantenimiento y metas de servicio (SLA).
# max_respuesta_horas: tiempo máximo para atender la solicitud.
# max_solucion_horas: tiempo máximo para solucionar el problema.
# meta_cumplimiento: porcentaje mínimo de solicitudes que deben cumplir el SLA.

dic_contratos = {
    "C001": {
        "cliente": "Cliente 1 - Minera Andina",
        "max_respuesta_horas": 3,
        "max_solucion_horas": 12,
        "meta_cumplimiento": 0.90
    },
    "C002": {
        "cliente": "Cliente 2 - Agroindustrial del Sur",
        "max_respuesta_horas": 5,
        "max_solucion_horas": 18,
        "meta_cumplimiento": 0.80
    },
    "C003": {
        "cliente": "Cliente 3 - Logística Pacífico",
        "max_respuesta_horas": 4,
        "max_solucion_horas": 16,
        "meta_cumplimiento": 0.85
    },
    "C004": {
        "cliente": "Cliente 4 - Manufacturas del Centro",
        "max_respuesta_horas": 6,
        "max_solucion_horas": 20,
        "meta_cumplimiento": 0.75
    },
    "C005": {
        "cliente": "Cliente 5 - Retail Express",
        "max_respuesta_horas": 8,
        "max_solucion_horas": 24,
        "meta_cumplimiento": 0.95
    }
}
