ESQUELETO = """# Ficha de Diseño Funcional
 
## 1. Problema de negocio
**Diagnóstico lento y disperso en taller o soporte técnico**

**Situación:**

Interpretar un código OBD2 (como P0300 o P0171) requiere cruzar síntomas, datos del vehículo (marca, modelo, año, motor) y manuales técnicos, lo que alarga el diagnóstico y genera criterios dispares entre técnicos.

**Respuesta del sistema:**

Pipeline RAG anclado a corpus_obd2.txt con memoria de sesión (RunnableWithMessageHistory), entregando pasos concretos, causas probables y nivel de dificultad de forma consistente

**Alucinaciones y riesgo operativo en intervenciones mecánicas**

**Situación:**

Si un modelo responde con información genérica o inventada fuera del manual técnico, puede inducir reparaciones erróneas o riesgos de seguridad en el vehículo.

**Respuesta del sistema:**

Restricción estricta al contexto recuperado entre \<contexto>...\</contexto>, abstención explícita cuando falta información y reglas de seguridad/supervisión humana en el prompt activo.

**Costos variables de API por contexto grande o reindexación innecesaria**

**Situación:**

Enviar manuales completos en cada consulta o reindexar vectores sin cambios encarece el uso de LLM y embeddings.

**Respuesta del sistema:**

Fragmentación con RecursiveCharacterTextSplitter (chunk_size=300, chunk_overlap=50), recuperación acotada (k=2), persistencia en ./chroma_db verificada por hash SHA-256 y registro de tokens (input_tokens, output_tokens, total_tokens) por consulta.

**Vulnerabilidad ante entradas manipuladas (prompt injection) y falta de auditoría**

**Situación**:

Consultas maliciosas o textos contaminados en el corpus pueden intentar alterar el comportamiento del asistente, y sin trazabilidad es difícil auditar qué ocurrió en un diagnóstico fallido o bloqueado.

**Respuesta del sistema:**

Filtro de patrones sospechosos (IntentoDeInyeccionError), delimitación estructural del contexto, versionado de prompts con huella SHA-256 (registro_prompts.json y prompt_activo.json) y logs JSONL correlacionados por trace_id en ./logs/trazas_obd2.jsonl.
 
## 2. Requerimientos y alcance (MVP)

### Requerimientos funcionales
- **RF-01 Validar datos del vehículo y códigos OBD2:** Verificar que marca, modelo, año, motor y código de falla cumplan el formato estándar (P, B, C o U + 4 caracteres hexadecimales) antes de consultar al modelo.
- **RF-02 Indexar y actualizar el conocimiento técnico:** Fragmentar corpus_obd2.txt (chunk_size=300, chunk_overlap=50), generar embeddings con gemini-embedding-2-preview, persistir en ./chroma_db y reindexar solo cuando cambie el hash SHA-256 del archivo.
- **RF-03 Recuperar evidencia y generar diagnóstico:** Buscar los k=2 fragmentos más relevantes y redactar en español el diagnóstico del código según el vehículo y el manual técnico.
- **RF-04 Abstenerse ante información ausente:** Declarar cuando el código o dato solicitado no figure en corpus_obd2.txt en lugar de completar con suposiciones.
- **RF-05 Conservar el historial de la sesión:** Mantener el hilo de consultas previas del vehículo activo durante la sesión (sesion_usuario_1).
- **RF-06 Bloquear intentos de** ***prompt injection*****:** Detectar y frenar entradas o fragmentos con patrones sospechosos (IntentoDeInyeccionError), aislar \<contexto>...\</contexto> y descartar fragmentos contaminados.
- **RF-07 Versionar prompts y registrar trazas:** Mantener el historial y la huella SHA-256 del prompt activo (registro_prompts.json y prompt_activo.json), y guardar en trazas_obd2.json cada evento con trace_id, estado y consumo de tokens (input_tokens, output_tokens, total_tokens).

### Requerimientos no funcionales

- **RNF-01 Proteger credenciales:** Cargar GOOGLE_API_KEY desde el entorno o .env sin exponer claves en el código fuente ni en los archivos de trazas.
- **RNF-02 Garantizar auditoría y escalamiento humano:** Correlacionar cada ejecución y consulta mediante trace_id y exigir revisión humana ante bloqueos de seguridad.
- **RNF-03 Contener costos de inferencia e indexación:** Limitar el contexto recuperado (k=2), usar fragmentos compactos (300 caracteres) y reutilizar el índice persistido cuando no cambie el corpus.
- **RNF-04 Asegurar portabilidad local:** Ejecutar en entorno Python local sobre Windows, Linux o macOS resolviendo rutas relativas desde la ubicación del script (BASE_DIR).
- **RNF-05 Mantener separación de artefactos:** Aislar documentación/versiones (docs/), estado local (local/), base vectorial (chroma_db/) y registros de ejecución (logs/).


### Alcance
| **Dimensión** | **Detalle** |
| --- | --- |
| **Incluido en el MVP (Dentro del alcance)** | **• Interfaz por consola (CLI) para ingresar vehículo y códigos OBD2 estándar (P, B, C, U).**<br>**• Pipeline RAG local con corpus\_obd2.txt y persistencia en ./chroma\_db.**<br>**• Memoria de sesión en memoria durante la ejecución.**<br>**• Filtro de 3 capas contra prompt injection, versionado de prompts por SHA-256 y trazas JSONL con conteo de tokens.** |
| **Excluido del MVP (Fuera de alcance)** | **• Conexión física directa por Bluetooth/USB a adaptadores ELM327 o lectura en tiempo real de la ECU.**<br><br>**• Interfaz web/móvil o autenticación multiusuario con base de datos remota.**<br>**• Base de datos masiva de códigos propietarios por fabricante o diagramas eléctricos interactivos.**<br>**• Orquestación multiagente o ejecución autónoma de acciones sin supervisión humana.** |
 
## 3. Arquitectura de la solución
Flujo de entrada y control previoActor (Usuario):

Provee por consola los datos del vehículo (marca, modelo, año, motor) y el código de falla OBD2 (P, B, C o U + 4 caracteres hexadecimales), o solicita salir.1.

Validación y filtro anti-inyección: Actúa antes de ejecutar la consulta RAG; revisa que los campos no estén vacíos ni incumplan el formato OBD2 y aplica detectar_inyeccion para bloquear entradas maliciosas (IntentoDeInyeccionError) antes de enviar tráfico al modelo o al retriever.

Orquestador RAG y memoria de sesión:

Coordina cada turno con un trace_id único y mantiene el historial conversacional de la sesión (sesion_usuario_1) mediante RunnableWithMessageHistory.

.env y prompt SHA-256

Carga GOOGLE_API_KEY desde el entorno o .env y resuelve el prompt activo verificando su huella SHA-256 contra docs/registro_prompts.json y local/prompt_activo.json, garantizando integridad y control de cambios.

ChromaDB persistido y corpus_obd2.txt

Calcula el hash SHA-256 de corpus_obd2.txt para reutilizar el índice en ./chroma_db sin reindexar innecesariamente o reindexarlo (chunk_size=300, chunk_overlap=50) con embeddings de Gemini (gemini-embedding-2 tras la migración desde gemini-embedding-2-preview), recuperando k=2 fragmentos, filtrando chunks sospechosos y encapsulando la evidencia bajo \<contexto>...\</contexto>.

Gemini API y manejo de errores:

Genera la respuesta en español restringida al contexto recuperado y captura tanto bloqueos de seguridad (IntentoDeInyeccionError) como errores externos/de ejecución sin interrumpir el ciclo de sesión.

Trazas y tokens (logs/trazas_obd2.json)

Registra cada etapa correlacionada por trace_id, huella de prompt, conteo de chunks y consumo real de tokens (input_tokens, output_tokens, total_tokens) por turno y acumulado.
 
## 4. Criterios de aceptación
[PENDIENTE: se completa en el Bloque 34]
 
## 5. Plan de construcción por hitos
[PENDIENTE: se completa en el Bloque 34]
"""