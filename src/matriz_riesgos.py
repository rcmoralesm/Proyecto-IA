"""Bloque 32: riesgos del codigo actual y estado explicito de los controles."""
from configuracion import DOCS, guardar_json

RIESGOS = [
    {"id": "R1", "riesgo": "Inyección de prompt vía entrada o documento recuperado",
     "probabilidad": 4, "impacto": 4,
     "justificacion": "Combina entradas libres del usuario y texto recuperado de corpus_obd2.txt; instrucciones maliciosas podrían desviar el rol del asistente o alterar el diagnóstico.",
     "mitigacion": "Aislar contexto de instrucciones en el prompt, validar entradas (PATRON_OBD2 y datos del vehículo) y revisar fuentes externas antes de indexar.",
     "supervision": "Revisión humana de prompts, corpus y salidas críticas antes de aplicar en taller",
     "responsable": "Desarrollador / Mantenedor del proyecto",
     "evidencia": "Prompt del sistema delimitado, PATRON_OBD2 y revisión manual de corpus_obd2.txt",
     "estado": "Pendiente"},

    {"id": "R2", "riesgo": "Recuperación irrelevante o información faltante en el corpus",
     "probabilidad": 3, "impacto": 4,
     "justificacion": "Si un código OBD2 no está cubierto o la similitud en Chroma es débil, el modelo puede entregar respuestas incompletas o no ancladas al manual.",
     "mitigacion": "Ajustar chunk_size, chunk_overlap y k, ampliar corpus_obd2.txt e instruir a no inventar datos ausentes.",
     "supervision": "Validación técnica de respuestas frente a fichas OBD2 y pruebas de consulta",
     "responsable": "Desarrollador / Especialista técnico OBD2",
     "evidencia": "Casos de prueba con códigos del corpus y fuera del corpus (P0300, P0171, etc.)",
     "estado": "En progreso"},
     
    {"id": "R3", "riesgo": "Falla de lectura o formato del corpus (corpus_obd2.txt)",
     "probabilidad": 3, "impacto": 3,
     "justificacion": "Sin un corpus válido o bien codificado, el sistema RAG pierde su fuente de conocimiento técnico al iniciar.",
    "mitigacion": "Verificar existencia del archivo, forzar encoding='utf-8', usar asegurar_archivo_corpus() y capturar errores de carga.",
     "supervision": "Verificación de arranque del script y control de integridad del archivo",
     "responsable": "Desarrollador del proyecto",
     "evidencia": "Función asegurar_archivo_corpus() y log de carga con TextLoader",
     "estado": "Implementado"},

    {"id": "R4", "riesgo": "Corte de chunks que separa causas o pasos",
     "probabilidad": 3, "impacto": 2,
     "justificacion": "Un chunk_size o chunk_overlap desajustado puede partir una ficha técnica dejando fuera causas o pasos de diagnóstico.",
     "mitigacion": "Calibrar chunk_size y chunk_overlap en RecursiveCharacterTextSplitter según el tamaño de cada ficha.",
     "supervision": "Inspección de fragmentos recuperados por el retriever (k=2)",
     "responsable": "Desarrollador del proyecto",
     "evidencia": "Configuración de RecursiveCharacterTextSplitter y muestras de chunks",
     "estado": "En progreso"},

    {"id": "R5", "riesgo": "Fallo de autenticación o red con la API de Gemini",
     "probabilidad": 1, "impacto": 5,
     "justificacion": "Aunque poco frecuente con .env bien configurado, una GOOGLE_API_KEY inválida o un corte de red impide obtener diagnósticos.",
     "mitigacion": "Cargar variables con load_dotenv(), validar GOOGLE_API_KEY al inicio y capturar excepciones al invocar la cadena.",
     "supervision": "Monitoreo de ejecución y pruebas de entorno sin clave o sin red",
     "responsable": "Desarrollador del proyecto",
     "evidencia": "Archivo .env (fuera de control de versiones) y manejo de errores en invocación",
     "estado": "En progreso"},

    {"id": "R6", "riesgo": "Diagnóstico o maniobra insegura en el vehículo",
     "probabilidad": 1, "impacto": 5,
     "justificacion": "La probabilidad de incidente físico es baja si se siguen buenas prácticas, pero el impacto potencial en personas o el vehículo es severo.",
     "mitigacion": "Mantener advertencias de seguridad visibles y tratar la salida como apoyo técnico con verificación presencial.",
     "supervision": "Supervisión humana obligatoria antes de intervenir el vehículo",
     "responsable": "Mecánico / Usuario en taller",
     "evidencia": "Sección de advertencias de seguridad en respuestas y validaciones del técnico",
     "estado": "Activo"},

         {"id": "R7", "riesgo": "Aumento de consumo de tokens / latencia",
     "probabilidad": 2, "impacto": 2,
     "justificacion": "Un valor k alto, un corpus extenso o un historial largo en InMemoryChatMessageHistory elevan costos y tiempos de respuesta.",
     "mitigacion": "Mantener k acotado, usar gemini-3.5-flash-lite y controlar o reiniciar el historial de sesión cuando corresponda.",
     "supervision": "Revisión periódica de consumo de tokens, latencia y longitud del historial",
     "responsable": "Desarrollador del proyecto",
     "evidencia": "Parámetros search_kwargs={'k': 2}, modelo configurado y control de InMemoryChatMessageHistory",
     "estado": "Implementado"},

         {"id": "R8", "riesgo": "Mezcla de contexto entre vehículos o sesiones",
     "probabilidad": 1, "impacto": 3,
     "justificacion": "Reutilizar el mismo session_id al cambiar de vehículo puede mezclar datos de un auto previo, aunque es fácil de controlar.",
     "mitigacion": "Actualizar o limpiar el session_id y el historial cada vez que cambie el vehículo.",
     "supervision": "Verificación de cambio de sesión al ingresar un nuevo vehículo",
     "responsable": "Desarrollador del proyecto",
     "evidencia": "Gestión de session_id y obtener_historial_sesion al cambiar de auto",
     "estado": "Pendiente"},
]


def puntaje_riesgo(probabilidad, impacto):
    if any(type(n) is not int or not 1 <= n <= 5 for n in (probabilidad, impacto)):
        raise ValueError("P e I deben ser enteros entre 1 y 5")
    return probabilidad * impacto


def categoria_riesgo(puntaje):
    if puntaje >= 15:
        return "CRITICO"
    if puntaje >= 9:
        return "ALTO"
    if puntaje >= 4:
        return "MEDIO"
    return "BAJO"


def esta_en_el_limite(probabilidad, impacto):
    actual = categoria_riesgo(puntaje_riesgo(probabilidad, impacto))
    vecinos = [(probabilidad + 1, impacto), (probabilidad - 1, impacto),
               (probabilidad, impacto + 1), (probabilidad, impacto - 1)]
    return any(categoria_riesgo(p * i) != actual for p, i in vecinos if 1 <= p <= 5 and 1 <= i <= 5)


def completar_matriz():
    filas = []
    for riesgo in RIESGOS:
        fila = dict(riesgo)
        fila["puntaje"] = puntaje_riesgo(fila["probabilidad"], fila["impacto"])
        fila["categoria"] = categoria_riesgo(fila["puntaje"])
        fila["al_limite"] = esta_en_el_limite(fila["probabilidad"], fila["impacto"])
        filas.append(fila)
    return sorted(filas, key=lambda r: -r["puntaje"])


def main():
    filas = completar_matriz()
    guardar_json(DOCS / "matriz_riesgos.json", filas)
    lineas = ["# Matriz de riesgos de ProyectoIA", "",
              "Estimaciones didacticas previas a los controles, no probabilidades medidas. BAJO 1-3; MEDIO 4-8; ALTO 9-14; CRITICO 15-25. Los cortes son la convencion del programa.", "",
              "AL LIMITE indica que variar un punto en P o I cambia la categoria. Cada responsable es un rol que el equipo debe asignar a una persona. Los controles pendientes no se presentan como implementados.", "",
              "| ID | Riesgo | P | I | Puntaje | Categoria | AL LIMITE |",
              "|---|---|---:|---:|---:|---|---|"]
    for r in filas:
        lineas.append(f"| {r['id']} | {r['riesgo']} | {r['probabilidad']} | {r['impacto']} | {r['puntaje']} | {r['categoria']} | {'Si' if r['al_limite'] else 'No'} |")
    for r in filas:
        lineas.extend(["", f"## {r['id']} {r['riesgo']}", ""])
        for campo in ("justificacion", "mitigacion", "supervision", "responsable", "evidencia", "estado"):
            lineas.append(f"**{campo.capitalize()}**: {r[campo]}\n")
    (DOCS / "matriz_riesgos.md").write_text("\n".join(lineas) + "\n", encoding="utf-8")
    for r in filas:
        print(r["id"], r["categoria"], r["puntaje"], "AL LIMITE" if r["al_limite"] else "")


if __name__ == "__main__":
    main()