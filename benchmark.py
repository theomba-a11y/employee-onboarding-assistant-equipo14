"""Evaluación reproducible de los modelos del asistente de onboarding."""

from __future__ import annotations

import argparse
import csv
import hashlib
import json
from datetime import datetime, timezone
from pathlib import Path

from config import DATA_DIR, MODELS, OUTPUT_DIR, TEMPERATURE
from context import buscar_empleado
from logic import procesar_turno
from state import inicializar_estado
from report import redactar_informe

CAMPOS_CSV = (
    "caso_id", "modelo", "empleado_id", "dia", "categoria", "pregunta",
    "estado", "mensaje", "respuesta", "errores", "docs_usados",
    "latencia_ms", "tokens_entrada", "tokens_salida", "tokens_totales",
    "llamada_modelo", "revision_manual",
)


def _campo(objeto: dict, nombres: tuple[str, ...], defecto=None):
    for nombre in nombres:
        valor = objeto.get(nombre)
        if valor is not None and valor != "":
            return valor
    return defecto


def cargar_casos(ruta: Path | None = None, *, empleado_referencia: str = "emp_01",
                dia_referencia: int = 1) -> list[dict]:
    """Carga preguntas; los casos sin perfil usan la sesión de referencia documentada."""
    ruta = ruta or (DATA_DIR / "preguntas_benchmark.json")
    original = json.loads(ruta.read_text(encoding="utf-8"))
    if isinstance(original, list):
        casos = original
    elif isinstance(original, dict):
        casos = _campo(original, ("preguntas", "casos", "items", "cases", "benchmark"))
    else:
        casos = None
    if not isinstance(casos, list) or not casos:
        raise ValueError("El JSON debe ser una lista o contener preguntas/casos/items como lista.")

    resultado, identificadores = [], set()
    for indice, caso in enumerate(casos, 1):
        if not isinstance(caso, dict):
            raise ValueError(f"Caso {indice}: se esperaba un objeto.")
        pregunta = _campo(caso, ("pregunta", "prompt", "mensaje", "consulta", "question", "input", "texto"))
        empleado_id = _campo(caso, ("empleado_id", "id_empleado", "employee_id"))
        if empleado_id is None:
            empleado_id = _campo(caso, ("empleado", "employee"), empleado_referencia)
        if isinstance(empleado_id, dict):
            empleado_id = empleado_id.get("id")
        dia = _campo(caso, ("dia", "dia_onboarding", "dia_de_onboarding", "day"), dia_referencia)
        caso_id = str(_campo(caso, ("id", "caso_id", "case_id", "id_pregunta"), f"caso_{indice:02d}"))
        categoria = str(_campo(caso, ("categoria", "tipo", "category"), "sin_clasificar"))
        if not isinstance(pregunta, str) or not pregunta.strip():
            raise ValueError(f"Caso {indice}: falta prompt/pregunta/mensaje/consulta.")
        if not isinstance(empleado_id, str) or not empleado_id.strip():
            raise ValueError(f"Caso {indice}: falta empleado_id.")
        if isinstance(dia, bool) or str(dia) not in ("1", "2", "3", "4", "5"):
            raise ValueError(f"Caso {indice}: dia debe estar entre 1 y 5.")
        if caso_id in identificadores:
            raise ValueError(f"ID de caso repetido: {caso_id}")
        identificadores.add(caso_id)
        if not isinstance(buscar_empleado(empleado_id), dict):
            raise ValueError(f"Caso {indice}: empleado inexistente: {empleado_id}")
        resultado.append({
            "caso_id": caso_id, "pregunta": pregunta, "empleado_id": empleado_id,
            "dia": int(dia), "categoria": categoria,
        })
    return resultado


def _identificador_ejecucion(casos: list[dict]) -> str:
    configuracion = {"casos": casos, "modelos": MODELS, "temperatura": TEMPERATURE}
    contenido = json.dumps(configuracion, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(contenido.encode("utf-8")).hexdigest()[:12]


def _leer_progreso(ruta: Path) -> dict[tuple[str, str], dict]:
    filas = {}
    if ruta.exists():
        for linea in ruta.read_text(encoding="utf-8").splitlines():
            if linea.strip():
                fila = json.loads(linea)
                filas[(fila["caso_id"], fila["modelo"])] = fila
    return filas


def evaluar_un_caso(caso: dict, modelo: str) -> dict:
    """Una sesión nueva por caso y modelo, misma configuración global."""
    fila = {clave: "" for clave in CAMPOS_CSV}
    fila.update(caso)
    fila["modelo"] = modelo
    fila["revision_manual"] = "pendiente"
    try:
        empleado = buscar_empleado(caso["empleado_id"])
        estado = inicializar_estado(empleado, dia_onboarding=caso["dia"])
        resultado = procesar_turno(estado, caso["pregunta"], modelo=modelo)
        datos = resultado.get("data") or {}
        metricas = datos.get("metricas") or {}
        fila["estado"] = resultado.get("status", "error")
        fila["mensaje"] = resultado.get("mensaje", "")
        fila["respuesta"] = datos.get("respuesta", "")
        fila["errores"] = json.dumps(datos.get("errores", []), ensure_ascii=False)
        fila["docs_usados"] = json.dumps(datos.get("docs_usados", []), ensure_ascii=False)
        fila["latencia_ms"] = metricas.get("elapsed_ms", "")
        fila["tokens_entrada"] = metricas.get("prompt_tokens", "")
        fila["tokens_salida"] = metricas.get("output_tokens", "")
        fila["tokens_totales"] = metricas.get("total_tokens", "")
        # Solo puede afirmarse que hubo respuesta del modelo si hay métricas reales.
        fila["llamada_modelo"] = "si" if metricas else "no_confirmada"
    except Exception as exc:
        fila["estado"] = "error"
        fila["mensaje"] = "Fallo de ejecución"
        fila["errores"] = json.dumps([type(exc).__name__], ensure_ascii=False)
        fila["llamada_modelo"] = "desconocida"
    return fila


def guardar_csv(filas: list[dict], ruta: Path) -> None:
    with ruta.open("w", encoding="utf-8", newline="") as archivo:
        escritor = csv.DictWriter(archivo, fieldnames=CAMPOS_CSV, extrasaction="ignore")
        escritor.writeheader()
        escritor.writerows(filas)


def ejecutar_benchmark(*, limite: int | None = None, seco: bool = False,
                       reintentar_errores: bool = False,
                       empleado_referencia: str = "emp_01",
                       dia_referencia: int = 1) -> list[dict]:
    """Ejecuta cada caso por cada modelo; reanuda resultados registrados."""
    todos = cargar_casos(empleado_referencia=empleado_referencia,
                        dia_referencia=dia_referencia)
    if len(todos) != 10:
        print(f"AVISO: se han cargado {len(todos)} casos; el ejercicio pide 10.")
    if len(MODELS) != 2 or len(set(MODELS)) != 2:
        raise ValueError("El benchmark exige exactamente dos modelos diferentes.")
    casos = todos if limite is None else todos[:limite]
    if not casos:
        raise ValueError("No hay casos para ejecutar.")
    print(f"Casos: {len(casos)} | Modelos: {len(MODELS)} | Combinaciones: {len(casos) * len(MODELS)}")
    print(f"Perfil por defecto cuando no se indique: {empleado_referencia} | día {dia_referencia}")
    if seco:
        print("VALIDACIÓN LOCAL: CORRECTA. No se hicieron llamadas a Gemini.")
        for caso in casos:
            print(f"  {caso['caso_id']}: {caso['empleado_id']} | día {caso['dia']} | {caso['categoria']}")
        return []

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    ejecucion_id = _identificador_ejecucion(todos)
    progreso = OUTPUT_DIR / f".benchmark_progreso_{ejecucion_id}.jsonl"
    completados = _leer_progreso(progreso)
    for caso in casos:
        for modelo in MODELS:
            clave = (caso["caso_id"], modelo)
            if clave in completados and not (reintentar_errores and completados[clave]["estado"] == "error"):
                print(f"REANUDADO: {clave[0]} / {modelo}")
                continue
            print(f"EJECUTANDO: {clave[0]} / {modelo}", flush=True)
            fila = evaluar_un_caso(caso, modelo)
            completados[clave] = fila
            # Registrar cada resultado inmediatamente, incluso tras un 503.
            with progreso.open("a", encoding="utf-8") as archivo:
                archivo.write(json.dumps(fila, ensure_ascii=False) + "\n")
            print(f"  Estado: {fila['estado']} | {fila['mensaje']}", flush=True)

    filas = [completados[(caso["caso_id"], modelo)]
             for caso in casos for modelo in MODELS
             if (caso["caso_id"], modelo) in completados]
    csv_path = OUTPUT_DIR / "benchmark_resultados.csv"
    md_path = OUTPUT_DIR / "informe_benchmark.md"
    guardar_csv(filas, csv_path)
    md_path.write_text(
        redactar_informe(filas, fecha=datetime.now(timezone.utc).isoformat()),
        encoding="utf-8",
    )
    print(f"CSV: {csv_path}")
    print(f"INFORME: {md_path}")
    return filas


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Benchmark de los dos modelos de onboarding.")
    parser.add_argument("--seco", action="store_true", help="Validar preguntas sin usar la API.")
    parser.add_argument("--limite", type=int, default=None, help="Ejecutar solo los primeros N casos.")
    parser.add_argument("--reintentar-errores", action="store_true", help="Repetir errores registrados, con posible consumo adicional.")
    parser.add_argument("--empleado", default="emp_01", help="Empleado de referencia para casos sin empleado_id.")
    parser.add_argument("--dia", type=int, default=1, help="Día de referencia para casos sin día.")
    args = parser.parse_args()
    if args.limite is not None and args.limite <= 0:
        parser.error("--limite debe ser positivo")
    if args.dia not in range(1, 6):
        parser.error("--dia debe estar entre 1 y 5")
    ejecutar_benchmark(limite=args.limite, seco=args.seco,
                       reintentar_errores=args.reintentar_errores,
                       empleado_referencia=args.empleado, dia_referencia=args.dia)
