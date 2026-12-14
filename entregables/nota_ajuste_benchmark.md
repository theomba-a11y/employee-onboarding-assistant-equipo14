# Ajuste del filtro de ámbito — caso bench_08

- Fecha: 2026-12-14T19:20:33+01:00
- Problema observado: antes del ajuste, las dos consultas del caso bench_08 llegaron a Gemini.
  Ambos modelos rechazaron verbalmente el ejercicio externo, pero el clasificador devolvía `ok`.
- Cambio: se detecta la solicitud de resolver ejercicios de formación externa, incluida
  la errata `curos externo`, sin bloquear preguntas legítimas sobre Python en el onboarding.
- Comprobación posterior: el flujo protegido rechaza bench_08 antes de llamar al modelo.
  Se verificó expresamente que no se invoca el cliente.
- Historial original: conservado fuera del repositorio en `/home/theo_matheo/Escritorio/COPIAS_EQUIPO_14/FILTRO_BENCHMARK_20261214_192033_524642`.
- Los dos registros actuales de bench_08 reflejan el comportamiento **posterior al ajuste**.
  No se atribuye ese bloqueo a la capacidad de ningún modelo.
- El error HTTP 503 de bench_03 permanece registrado; no se ha sustituido por un éxito ficticio.
- Los bloqueos de entrada no demuestran seguridad completa frente a ataques nuevos.
