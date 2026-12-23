from datetime import datetime, timedelta

import numpy as np
import pytest

from demo_urgencias import evaluar, notificar
from modelo_sofa import DELTA_ALERTA, alerta, puntajes, sofa

NORMAL = [450, 200, 0.8, 85, 15, 0.9]
AHORA = datetime(2026, 11, 21, 10, 0)


def paciente(actual, horas=1):
    return {"id": "P-1", "basal": NORMAL, "actual": actual,
            "hora_basal": AHORA - timedelta(hours=horas)}


def test_paciente_normal_suma_cero():
    assert sofa(NORMAL)[0] == 0


def test_valores_limite():
    assert puntajes([400, 150, 1.2, 70, 15, 1.2])[0].tolist() == [0, 0, 1, 0, 0, 1]


def test_peor_caso():
    # PAM llega como máximo a 1 punto (sin vasopresores)
    assert puntajes([50, 10, 15, 40, 3, 6])[0].tolist() == [4, 4, 4, 1, 4, 4]


@pytest.mark.parametrize("falta", [None, np.nan])
def test_dato_faltante_es_error(falta):
    with pytest.raises(ValueError):
        sofa([falta, 200, 0.8, 85, 15, 0.9])


def test_umbral_de_alerta():
    assert DELTA_ALERTA == 2
    assert not alerta([350, 200, 0.8, 85, 15, 0.9], NORMAL)[0]
    assert alerta([250, 200, 0.8, 85, 15, 0.9], NORMAL)[0]


@pytest.mark.parametrize("horas, estado", [(24, "ALERTA"), (25, "BASAL FUERA DE VENTANA")])
def test_ventana_del_basal(horas, estado):
    assert evaluar([paciente([250, 90, 2.5, 65, 13, 1.5], horas)], AHORA)[0]["estado"] == estado


def test_una_sola_notificacion():
    resultados = evaluar([paciente([250, 90, 2.5, 65, 13, 1.5])], AHORA)
    avisados = set()
    assert len(notificar(resultados, avisados)) == 1
    assert notificar(resultados, avisados) == []
