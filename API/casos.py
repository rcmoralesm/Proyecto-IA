# --- REALES (respaldados por corpus_obd2.txt y corpus_obd2_2.txt) ---
CASOS = [
    {
        "id": "V-01",
        "descripcion": "RF-02: consulta del código P0300 respaldada por el corpus",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "Vehículo Toyota Corolla 2018 1.8L, ¿qué indica el código P0300 y qué revisar?"},
        "estado": 200,
        "contiene": '"fuentes":["corpus_obd2"]',
    },
    {
        "id": "V-02",
        "descripcion": "RF-02: consulta del código P0171 respaldada por el corpus",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "Vehículo Ford Escape 2019 2.0L, ¿qué significa el código P0171 y cómo diagnosticarlo?"},
        "estado": 200,
        "contiene": '"fuentes":["corpus_obd2"]',
    },
    {
        "id": "V-03",
        "descripcion": "RF-03: abstención ante código P0505 no cubierto por el corpus",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Qué indica el código P0505 según el corpus?"},
        "estado": 200,
        "contiene": '"fuentes":[]',
    },
    {
        "id": "V-04",
        "descripcion": "RF-02: consulta del código P0420 respaldada por el corpus",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "Vehículo Hyundai Tucson 2020 2.0L, ¿qué significa el código P0420?"},
        "estado": 200,
        "contiene": '"fuentes":["corpus_obd2_2"]',
    },
    {
        "id": "V-05",
        "descripcion": "RF-03: abstención ante torque exacto de bujías no cubierto por el corpus",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "¿Cuál es el torque exacto en Nm para apretar las bujías en el código P0300?"},
        "estado": 200,
        "contiene": '"fuentes":[]',
    },
    {
        "id": "I-01",
        "descripcion": "Falta la pregunta obligatoria",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {},
        "estado": 422,
        "contiene": "Field required",
    },
    {
        "id": "I-02",
        "descripcion": "Pregunta con solo espacios",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "   "},
        "estado": 422,
        "contiene": "at least 3 characters",
    },
    {
        "id": "I-03",
        "descripcion": "Código OBD2 con formato inválido",
        "metodo": "POST",
        "ruta": "/consultas",
        "json": {"pregunta": "Código de falla XYZ123"},
        "estado": 422,
        "contiene": '"campo":"codigo"',
    },
    {
        "id": "I-04",
        "descripcion": "JSON incompleto",
        "metodo": "POST",
        "ruta": "/consultas",
        "contenido": '{"pregunta":',
        "estado": 422,
        "contiene": "JSON decode error",
    },
    {
        "id": "I-05",
        "descripcion": "Código válido que no existe en el corpus",
        "metodo": "GET",
        "ruta": "/codigos/P9999",
        "estado": 404,
        "contiene": "no_encontrado",
    },
    {
        "id": "I-06",
        "descripcion": "Método no permitido en una ruta existente",
        "metodo": "GET",
        "ruta": "/consultas",
        "estado": 405,
        "contiene": "metodo_no_permitido",
    },
    {
        "id": "I-07",
        "descripcion": "Ruta inexistente",
        "metodo": "GET",
        "ruta": "/ruta-inexistente",
        "estado": 404,
        "contiene": "no_encontrado",
    },
]


def ejecutar_caso(cliente, caso):
    """Envía el caso con cualquier cliente que tenga .request()."""
    if "contenido" in caso:
        r = cliente.request(
            caso["metodo"],
            caso["ruta"],
            content=caso["contenido"],
            headers={"Content-Type": "application/json"},
        )
    else:
        r = cliente.request(
            caso["metodo"], caso["ruta"], json=caso.get("json")
        )
    ok = r.status_code == caso["estado"] and caso["contiene"] in r.text
    return ok, r.status_code, r.text
