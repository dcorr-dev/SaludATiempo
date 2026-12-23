# Salud a tiempo

Simulación en Python de un panel de Urgencias que avisa de posible sepsis a partir
del puntaje SOFA, usando matrices con NumPy. Inspirado en TREWS (Johns Hopkins),
que a diferencia de este proyecto usa *machine learning*.

> **Prototipo académico.** Usa datos simulados, no está validado clínicamente y no
> debe usarse para tomar decisiones sobre pacientes.

![Panel de Urgencias](docs/panel.png)

## El problema

La sepsis puede agravarse en pocas horas, el sistema público en chile tiene bastantes problemas de manejo de tiempo, una sepsis no monitoreada correctamente puede no solamente gastar tiempo necesario al personal en un hospital, Sí no que también puede salir mucho más caro solucionar un problema ya agravado. La idea es comparar cada lectura de un paciente con su valor basal y destacar quien empeora en un modelo SOFA.

## Cómo funciona

1. Cada paciente es un vector `x`: PaO2/FiO2, plaquetas, bilirrubina, PAM, Glasgow y creatinina.
2. La matriz de umbrales `T` (6×4) define cuándo cada sistema suma 1, 2, 3 o 4 puntos.
3. Para `n` pacientes se obtiene la matriz de puntajes `S` (n×6), y `SOFA = S · 1`.
4. Hay **alerta** si el SOFA sube 2 o más respecto a un basal de hasta 24 horas.
5. El panel ordena por riesgo y notifica una sola vez a cada paciente.

## Instalación y uso

```bash
pip install -r requirements.txt
python src/demo_urgencias.py
```

Pruebas:

```bash
pip install -r requirements-dev.txt
python -m pytest
```

## Limitaciones

- SOFA simplificado: la PAM suma como máximo 1 punto (no considera vasopresores).
- No considera soporte ventilatorio (necesario para 3 y 4 puntos respiratorios) ni diuresis.
- Si falta un dato, el cálculo se detiene con un error para todo el grupo.
- Una vez notificado, un paciente no vuelve a generar aviso aunque empeore.

## Autoría

Proyecto originado en una asignatura de INACAP. El código de este repositorio lo
desarrollé yo, Damián Correa, con apoyo de Claude (IA).
