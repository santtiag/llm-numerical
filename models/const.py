from urllib.parse import urljoin
import os

class URL_ENG:
    """Rutas expuestas por engine‑numerical (puerto 3001)."""

    # Base se lee del .env → permite cambiar sin tocar código
    base = os.getenv("ENGINE_URL", "http://localhost:3001")

    class home:
        class inter:
            lin_seg = "/engine/interpolation/linear_segmentation"   # POST
            quad_seg = "/engine/interpolation/quad_seg"
            cub_seg = "/engine/interpolation/cub_seg"


class URL_LLM:
    """URL del servidor Ollama (http://localhost:11434)."""

    base = os.getenv("OLLAMA_URL", "http://localhost:11434")
    chat = "/api/chat"
