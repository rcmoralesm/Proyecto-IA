# Matriz de riesgos de ProyectoIA

Estimaciones didacticas previas a los controles, no probabilidades medidas. BAJO 1-3; MEDIO 4-8; ALTO 9-14; CRITICO 15-25. Los cortes son la convencion del programa.

AL LIMITE indica que variar un punto en P o I cambia la categoria. Cada responsable es un rol que el equipo debe asignar a una persona. Los controles pendientes no se presentan como implementados.

| ID | Riesgo | P | I | Puntaje | Categoria | AL LIMITE |
|---|---|---:|---:|---:|---|---|
| R1 | Inyección de prompt vía entrada o documento recuperado | 4 | 4 | 16 | CRITICO | Si |
| R2 | Recuperación irrelevante o información faltante en el corpus | 3 | 4 | 12 | ALTO | Si |
| R3 | Falla de lectura o formato del corpus (corpus_obd2.txt) | 3 | 3 | 9 | ALTO | Si |
| R4 | Corte de chunks que separa causas o pasos | 3 | 2 | 6 | MEDIO | Si |
| R5 | Fallo de autenticación o red con la API de Gemini | 1 | 5 | 5 | MEDIO | Si |
| R6 | Diagnóstico o maniobra insegura en el vehículo | 1 | 5 | 5 | MEDIO | Si |
| R7 | Aumento de consumo de tokens / latencia | 2 | 2 | 4 | MEDIO | Si |
| R8 | Mezcla de contexto entre vehículos o sesiones | 1 | 3 | 3 | BAJO | Si |

## R1 Inyección de prompt vía entrada o documento recuperado

**Justificacion**: Combina entradas libres del usuario y texto recuperado de corpus_obd2.txt; instrucciones maliciosas podrían desviar el rol del asistente o alterar el diagnóstico.

**Mitigacion**: Aislar contexto de instrucciones en el prompt, validar entradas (PATRON_OBD2 y datos del vehículo) y revisar fuentes externas antes de indexar.

**Supervision**: Revisión humana de prompts, corpus y salidas críticas antes de aplicar en taller

**Responsable**: Desarrollador / Mantenedor del proyecto

**Evidencia**: Prompt del sistema delimitado, PATRON_OBD2 y revisión manual de corpus_obd2.txt

**Estado**: Pendiente


## R2 Recuperación irrelevante o información faltante en el corpus

**Justificacion**: Si un código OBD2 no está cubierto o la similitud en Chroma es débil, el modelo puede entregar respuestas incompletas o no ancladas al manual.

**Mitigacion**: Ajustar chunk_size, chunk_overlap y k, ampliar corpus_obd2.txt e instruir a no inventar datos ausentes.

**Supervision**: Validación técnica de respuestas frente a fichas OBD2 y pruebas de consulta

**Responsable**: Desarrollador / Especialista técnico OBD2

**Evidencia**: Casos de prueba con códigos del corpus y fuera del corpus (P0300, P0171, etc.)

**Estado**: En progreso


## R3 Falla de lectura o formato del corpus (corpus_obd2.txt)

**Justificacion**: Sin un corpus válido o bien codificado, el sistema RAG pierde su fuente de conocimiento técnico al iniciar.

**Mitigacion**: Verificar existencia del archivo, forzar encoding='utf-8', usar asegurar_archivo_corpus() y capturar errores de carga.

**Supervision**: Verificación de arranque del script y control de integridad del archivo

**Responsable**: Desarrollador del proyecto

**Evidencia**: Función asegurar_archivo_corpus() y log de carga con TextLoader

**Estado**: Implementado


## R4 Corte de chunks que separa causas o pasos

**Justificacion**: Un chunk_size o chunk_overlap desajustado puede partir una ficha técnica dejando fuera causas o pasos de diagnóstico.

**Mitigacion**: Calibrar chunk_size y chunk_overlap en RecursiveCharacterTextSplitter según el tamaño de cada ficha.

**Supervision**: Inspección de fragmentos recuperados por el retriever (k=2)

**Responsable**: Desarrollador del proyecto

**Evidencia**: Configuración de RecursiveCharacterTextSplitter y muestras de chunks

**Estado**: En progreso


## R5 Fallo de autenticación o red con la API de Gemini

**Justificacion**: Aunque poco frecuente con .env bien configurado, una GOOGLE_API_KEY inválida o un corte de red impide obtener diagnósticos.

**Mitigacion**: Cargar variables con load_dotenv(), validar GOOGLE_API_KEY al inicio y capturar excepciones al invocar la cadena.

**Supervision**: Monitoreo de ejecución y pruebas de entorno sin clave o sin red

**Responsable**: Desarrollador del proyecto

**Evidencia**: Archivo .env (fuera de control de versiones) y manejo de errores en invocación

**Estado**: En progreso


## R6 Diagnóstico o maniobra insegura en el vehículo

**Justificacion**: La probabilidad de incidente físico es baja si se siguen buenas prácticas, pero el impacto potencial en personas o el vehículo es severo.

**Mitigacion**: Mantener advertencias de seguridad visibles y tratar la salida como apoyo técnico con verificación presencial.

**Supervision**: Supervisión humana obligatoria antes de intervenir el vehículo

**Responsable**: Mecánico / Usuario en taller

**Evidencia**: Sección de advertencias de seguridad en respuestas y validaciones del técnico

**Estado**: Activo


## R7 Aumento de consumo de tokens / latencia

**Justificacion**: Un valor k alto, un corpus extenso o un historial largo en InMemoryChatMessageHistory elevan costos y tiempos de respuesta.

**Mitigacion**: Mantener k acotado, usar gemini-3.5-flash-lite y controlar o reiniciar el historial de sesión cuando corresponda.

**Supervision**: Revisión periódica de consumo de tokens, latencia y longitud del historial

**Responsable**: Desarrollador del proyecto

**Evidencia**: Parámetros search_kwargs={'k': 2}, modelo configurado y control de InMemoryChatMessageHistory

**Estado**: Implementado


## R8 Mezcla de contexto entre vehículos o sesiones

**Justificacion**: Reutilizar el mismo session_id al cambiar de vehículo puede mezclar datos de un auto previo, aunque es fácil de controlar.

**Mitigacion**: Actualizar o limpiar el session_id y el historial cada vez que cambie el vehículo.

**Supervision**: Verificación de cambio de sesión al ingresar un nuevo vehículo

**Responsable**: Desarrollador del proyecto

**Evidencia**: Gestión de session_id y obtener_historial_sesion al cambiar de auto

**Estado**: Pendiente

