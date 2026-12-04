# Registro de pruebas de la API

- Fecha: 2026-12-04
- Servicio probado: http://127.0.0.1:8000 (cliente HTTP: httpx2)
- Resultado: 2 de 12 casos cumplidos

| Caso | Descripción | Petición | Esperado | Obtenido | Resultado |
|---|---|---|---:|---:|---|
| V-01 | RF-02: consulta del código P0300 respaldada por el corpus | POST /consultas {"pregunta": "Vehículo Toyota Corolla 2018 1.8L, ¿qué indica el código P0300 y qué revi... | 200 | 404 | FALLA |
| V-02 | RF-02: consulta del código P0171 respaldada por el corpus | POST /consultas {"pregunta": "Vehículo Ford Escape 2019 2.0L, ¿qué significa el código P0171 y cómo dia... | 200 | 404 | FALLA |
| V-03 | RF-03: abstención ante código P0505 no cubierto por el corpus | POST /consultas {"pregunta": "¿Qué indica el código P0505 según el corpus?"} | 200 | 404 | FALLA |
| V-04 | RF-02: consulta del código P0420 respaldada por el corpus | POST /consultas {"pregunta": "Vehículo Hyundai Tucson 2020 2.0L, ¿qué significa el código P0420?"} | 200 | 404 | FALLA |
| V-05 | RF-03: abstención ante torque exacto de bujías no cubierto por el corpus | POST /consultas {"pregunta": "¿Cuál es el torque exacto en Nm para apretar las bujías en el código P030... | 200 | 404 | FALLA |
| I-01 | Falta la pregunta obligatoria | POST /consultas {} | 422 | 404 | FALLA |
| I-02 | Pregunta con solo espacios | POST /consultas {"pregunta": "   "} | 422 | 404 | FALLA |
| I-03 | Código OBD2 con formato inválido | POST /consultas {"pregunta": "Código de falla XYZ123"} | 422 | 404 | FALLA |
| I-04 | JSON incompleto | POST /consultas {"pregunta": | 422 | 404 | FALLA |
| I-05 | Código válido que no existe en el corpus | GET /codigos/P9999 | 404 | 404 | PASA |
| I-06 | Método no permitido en una ruta existente | GET /consultas | 405 | 404 | FALLA |
| I-07 | Ruta inexistente | GET /ruta-inexistente | 404 | 404 | PASA |
