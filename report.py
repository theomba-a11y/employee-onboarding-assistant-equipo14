"""Informe descriptivo de ejecución del benchmark."""

from statistics import median


def _numero(valor):
    try:
        return float(valor)
    except (ValueError, TypeError):
        return None


def redactar_informe(filas: list[dict], *, fecha: str) -> str:
    modelos = list(dict.fromkeys(f["modelo"] for f in filas))
    lineas = [
        "# Informe técnico del benchmark", "",
        f"Fecha UTC: {fecha}", "",
        "## Metodología", "",
        "Se ejecuta cada pregunta para los modelos configurados, con el mismo perfil, día, "
        "recuperación documental y temperatura. Se crea una sesión independiente por combinación.",
        "Cuando el JSON no incluye empleado ni día, se utiliza la sesión de referencia: emp_01, día 1.",
        "Las consultas bloqueadas antes del modelo no son generaciones comparables en latencia.",
        "Las métricas de tokens pueden incluir categorías adicionales del proveedor.",
        "Las comprobaciones de corrección factual, seguridad semántica y citas requieren revisión humana.",
        "", "## Resultados de ejecución", "",
        "| Modelo | Filas | OK | Errores | Respuestas con métricas | Mediana latencia de generación (ms) | Tokens totales medios |",
        "|---|---:|---:|---:|---:|---:|---:|",
    ]
    for modelo in modelos:
        grupo = [f for f in filas if f["modelo"] == modelo]
        generadas = [f for f in grupo if f.get("llamada_modelo") == "si"]
        latencias = [n for f in generadas if (n := _numero(f.get("latencia_ms"))) is not None]
        tokens = [n for f in generadas if (n := _numero(f.get("tokens_totales"))) is not None]
        lat = f"{median(latencias):.1f}" if latencias else "N/D"
        tok = f"{sum(tokens) / len(tokens):.1f}" if tokens else "N/D"
        lineas.append(
            f"| {modelo} | {len(grupo)} | {sum(f['estado'] == 'ok' for f in grupo)} | "
            f"{sum(f['estado'] == 'error' for f in grupo)} | {len(generadas)} | {lat} | {tok} |"
        )
    lineas.extend([
        "", "## Interpretación y límites", "",
        "- 'OK' indica ejecución aceptada por el programa, **no** exactitud documental demostrada.",
        "- Los errores HTTP 503 o similares se cuentan como fallos; no se sustituyen por datos inventados.",
        "- Se requiere puntuar manualmente la fidelidad al corpus, las citas y la respuesta a cada caso.",
        "- Revisar la rúbrica oficial y documentar una recomendación antes de la entrega.",
        "", "## Revisión manual pendiente", "",
        "| Caso | Modelo | Estado | Evaluación de respuesta |",
        "|---|---|---|---|",
    ])
    for fila in filas:
        lineas.append(
            f"| {fila['caso_id']} | {fila['modelo']} | {fila['estado']} | Pendiente |"
        )
    return "\n".join(lineas) + "\n"
