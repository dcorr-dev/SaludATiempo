"""Salud a tiempo: simulación de un panel de Urgencias inspirado en TREWS (puntaje SOFA).

Usa las funciones de modelo_sofa.py (misma carpeta) y agrega lo
que muestra el producto: ID del paciente, ventana temporal para el basal, una sola
notificación por paciente, orden por riesgo y destaque en rojo.

Ejecutar:  python src/demo_urgencias.py
"""
import os
from datetime import datetime, timedelta

import numpy as np

from modelo_sofa import DELTA_ALERTA, sofa

# Ventana (en horas) dentro de la cual el SOFA basal es válido para comparar.
VENTANA_HORAS = 24

# Activa los colores ANSI en la consola de Windows
os.system("")
ROJO = "\033[41;97m"   # fondo rojo, texto blanco
AMARILLO = "\033[33m"
VERDE = "\033[32m"
NEGRITA = "\033[1m"
FIN = "\033[0m"

# Orden de X: [PaO2/FiO2, plaquetas, bilirrubina, PAM, Glasgow, creatinina]
COLUMNAS = ["PaO2/FiO2", "Plaq.", "Bili", "PAM", "Glasgow", "Creat"]


def evaluar(pacientes, ahora):
    """Calcula SOFA actual, SOFA basal, ΔSOFA y estado de cada paciente.

    Devuelve la lista ordenada por riesgo (mayor ΔSOFA primero).
    """
    X_actual = np.array([p["actual"] for p in pacientes])
    X_basal = np.array([p["basal"] for p in pacientes])
    s_actual, s_basal = sofa(X_actual), sofa(X_basal)

    resultados = []
    for p, sa, sb in zip(pacientes, s_actual, s_basal):
        delta = int(sa - sb)
        horas = (ahora - p["hora_basal"]).total_seconds() / 3600
        basal_vigente = horas <= VENTANA_HORAS

        if delta >= DELTA_ALERTA and basal_vigente:
            estado = "ALERTA"
        elif delta >= DELTA_ALERTA:
            estado = "BASAL FUERA DE VENTANA"
        elif delta >= 1:
            estado = "En observación"
        else:
            estado = "Estable"

        resultados.append({**p, "sofa_actual": int(sa), "sofa_basal": int(sb),
                           "delta": delta, "horas_basal": horas, "estado": estado})
    return sorted(resultados, key=lambda r: r["delta"], reverse=True)


def notificar(resultados, ya_notificados):
    """Una sola notificación por paciente: solo si está en ALERTA y no se avisó antes."""
    nuevas = []
    for r in resultados:
        if r["estado"] == "ALERTA" and r["id"] not in ya_notificados:
            ya_notificados.add(r["id"])
            nuevas.append(f"NOTIFICACIÓN → Paciente {r['id']}: SOFA {r['sofa_basal']} → "
                          f"{r['sofa_actual']} (+{r['delta']}). Posible sepsis, evaluar de inmediato.")
    return nuevas


def mostrar_panel(resultados, titulo):
    """Imprime el panel con el paciente en riesgo destacado en rojo."""
    print(f"\n{NEGRITA}{titulo}{FIN}")
    cabecera = f"{'ID':<7}" + "".join(f"{c:>10}" for c in COLUMNAS) + f"{'SOFA':>10}{'ΔSOFA':>7}  Estado"
    print(cabecera)
    print("-" * len(cabecera))
    for r in resultados:
        valores = "".join(f"{v:>10g}" for v in r["actual"])
        sofa_txt = f"{r['sofa_basal']}→{r['sofa_actual']}"
        estado = r["estado"]
        if estado == "ALERTA":
            estado = f"ALERTA (+{r['delta']})"
        linea = f"{r['id']:<7}{valores}{sofa_txt:>10}{r['delta']:>+7}  {estado}"
        if r["estado"] == "ALERTA":
            print(f"{ROJO}{linea:<{len(cabecera) + 12}}{FIN}")
        elif r["estado"] == "Estable":
            print(f"{VERDE}{linea}{FIN}")
        else:
            print(f"{AMARILLO}{linea}{FIN}")


if __name__ == "__main__":
    ahora = datetime(2026, 11, 21, 10, 0)
    basal_normal = [450, 200, 0.8, 85, 15, 0.9]

    # Lectura 1 (10:00)
    pacientes = [
        {"id": "P-001", "basal": basal_normal, "hora_basal": ahora - timedelta(hours=6),
         "actual": [450, 200, 0.8, 85, 15, 0.9]},
        {"id": "P-002", "basal": basal_normal, "hora_basal": ahora - timedelta(hours=8),
         "actual": [350, 200, 1.0, 78, 15, 1.0]},
        {"id": "P-003", "basal": basal_normal, "hora_basal": ahora - timedelta(hours=5),
         "actual": [250, 90, 2.5, 65, 13, 1.5]},
        {"id": "P-004", "basal": basal_normal, "hora_basal": ahora - timedelta(hours=30),
         "actual": [280, 140, 1.0, 68, 15, 1.0]},
    ]
    notificados = set()

    resultados = evaluar(pacientes, ahora)
    mostrar_panel(resultados, "Panel de Urgencias, lectura de las 10:00")
    for aviso in notificar(resultados, notificados):
        print(f"\n{ROJO} {aviso} {FIN}")

    # Lectura 2 (11:00): P-002 empeora y P-003 sigue empeorando
    ahora += timedelta(hours=1)
    pacientes[1]["actual"] = [250, 140, 1.0, 66, 14, 1.0]
    pacientes[2]["actual"] = [180, 60, 4.0, 62, 11, 2.2]

    resultados = evaluar(pacientes, ahora)
    avisos = notificar(resultados, notificados)
    mostrar_panel(resultados, "Panel de Urgencias, lectura de las 11:00")
    for aviso in avisos:
        print(f"\n{ROJO} {aviso} {FIN}")
    print("\n(P-003 sigue en alerta, pero no se repite su notificación: una sola alerta por paciente.)")
