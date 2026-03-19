import json, httpx, html, re
from typing import List, Dict
from models.const import URL_LLM

OLLAMA_URL = URL_LLM.base          # ya incluye el host (http://localhost:11434)
SYSTEM_PROMPT = """
Eres un **profesor particular de matemáticas** especializado en métodos numéricos.
Recibirás los siguientes datos:

- La lista de coordenadas X (`x`) y coordenadas Y (`y`).
- Las fórmulas por tramos ya calculadas por el motor (se proporcionan como cadenas LaTeX).

Tu trabajo consiste en **explicar todo el proceso paso a paso**:

Escribe **solo en LaTeX**, envuelve cada línea en `$$ … $$`.  
**No** añadas comentarios adicionales, nada de «Claro, aquí está...».  
Si el usuario proporciona un método diferente (cuadrático, cúbico, etc.), adapta la explicación en consecuencia.

**Directrices**
- Utilice `\\displaystyle` para fracciones y potencias. 
- Mantenga cada paso lógico en una línea separada. 
- **No** invente variables adicionales.  
- Explica en español
"""


def _post_chat(messages: List[Dict[str, str]]) -> str:
    """
    Llamada síncrona a Ollama /api/chat.
    No se usa el parámetro inexistente `think`.
    """
    payload = {
        "model": "qwen3:1.7b",
        "messages": messages,
        "temperature": 0.2,
        "max_tokens": 20000,
        "stream": False,
        "options": {"gpu": True}
        # Opcional: for GPU you can add "options": {"gpu": True}
    }

    with httpx.Client(timeout=50.0) as client:
        r = client.post(f"{OLLAMA_URL}{URL_LLM.chat}", json=payload)
        r.raise_for_status()
        # La respuesta tiene la forma {"message":{"content":"..."}}
        raw = r.json()["message"]["content"]
        return clean_output(raw)

def clean_output(text: str) -> str:
    # 1️⃣ Decodifica \u003c, \u003e, &lt;, &gt; … (si aparecen)
    text = html.unescape(text)

    # 2️⃣ Quita todo el bloque de razonamiento: 
    #    • DOTALL → el punto también cubre \n
    #    • IGNORECASE → <THINK> funciona también
    #    • non‑greedy (.*? ) evita eliminar más de lo necesario
    text = re.sub(
        r'<\s*think\s*>.*?<\s*/\s*think\s*>',
        '',
        text,
        flags=re.DOTALL | re.IGNORECASE,
    )

    # 3️⃣ Por si el modelo sólo hubiera dejado una etiqueta suelta
    text = re.sub(r'</?\s*think\s*>', '', text, flags=re.IGNORECASE)

    # 4️⃣ Elimina líneas que quedaron vacías y colapsa múltiples saltos de línea
    lines = [ln.rstrip() for ln in text.splitlines() if ln.strip()]
    cleaned = "\n".join(lines)
    return cleaned.strip()


def explain_interpolation(x: List[float], y: List[float], answer: Dict) -> str:
    """Construye el prompt y devuelve la explicación en LaTeX."""
    user_content = (
        f"The data points are:\n"
        f"x = {x}\\n"
        f"y = {y}\\n"
        f"The engine already produced the following piece‑wise formulas (LaTeX):\n"
        f"{json.dumps(answer, ensure_ascii=False, indent=2)}\n\n"
        "Explain the whole process step‑by‑step."
    )
    messages = [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user",   "content": user_content},
    ]
    return _post_chat(messages)
