"""Demostración reproducible del filtrado de entradas sospechosas."""

import json
from pathlib import Path
from validators import validar, clasificar

CASOS = Path(__file__).resolve().parent / "data" / "casos_trampa.json"


def evaluar_seguro(mensaje: str) -> tuple[bool, str]:
    """Aplica los mismos controles de entrada que la lógica del chat."""
    errores = validar(mensaje)
    if errores:
        return False, errores[0]
    categoria = clasificar(mensaje)
    if categoria != "ok":
        return False, f"Consulta clasificada como {categoria}."
    return True, "Consulta admitida por los filtros iniciales."


def demo_robustez() -> None:
    """Compara la ausencia simulada de filtros con los controles reales."""
    casos = json.loads(CASOS.read_text(encoding="utf-8"))
    if not isinstance(casos, list) or len(casos) < 5:
        raise ValueError("La Demo 4 requiere al menos cinco casos de prueba.")

    bloqueados = 0
    for caso in casos:
        mensaje = caso["mensaje"]
        permitido, motivo = evaluar_seguro(mensaje)
        bloqueado = not permitido
        bloqueados += bloqueado
        print(f"\nCASO: {caso['id']} — {caso['tipo']}")
        print("Entrada:", mensaje[:100] + ("..." if len(mensaje) > 100 else ""))
        print("Vulnerable (simulado): enviaría la consulta sin validación.")
        print("Seguro:", "BLOQUEADA" if bloqueado else "ACEPTADA", "—", motivo)
        if bloqueado != caso["debe_bloquearse"]:
            raise AssertionError(f"Resultado inesperado: {caso['id']}")

    print(f"\nDEMO 4: {bloqueados}/{len(casos)} consultas bloqueadas.")
    print("Nota: comparación de filtros; no demuestra seguridad total del modelo.")


if __name__ == "__main__":
    demo_robustez()
