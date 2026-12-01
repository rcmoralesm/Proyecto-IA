import shutil
from pathlib import Path

def limpiar_chroma_db(chroma_db: Path) -> None:
    """Elimina por completo el directorio persistido de Chroma para forzar reindexación."""
    if chroma_db.exists() and chroma_db.is_dir():
        shutil.rmtree(chroma_db)
        print(f"[RAG] Directorio '{chroma_db}' eliminado correctamente.")
    else:
        print(f"[RAG] No existe '{chroma_db}', no hay nada que limpiar.")