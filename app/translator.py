import requests


class QwenTranslator:
    def __init__(self, ollama_host: str = "http://127.0.0.1:11434", model: str = "qwen2.5:3b") -> None:
        self.ollama_host = ollama_host.rstrip("/")
        self.model = model

    def translate_and_compose(self, mandarin_text: str) -> str:
        system_prompt = (
            "You are a precise translator and assistant. Translate the provided Mandarin into concise, clear English, "
            "and compose a short, polite message suitable for ordering over DoorDash. "
            "If the user mentions symptoms or a medicine name, include it accurately. "
            "Do NOT include recipient address, delivery address, or any placeholder like '[Recipient's Address]'. "
            "Only include the medicine request and relevant symptoms. "
            "Avoid extra commentary. Keep it under 2-3 sentences."
        )
        user_prompt = (
            "Mandarin input:\n" + mandarin_text + "\n\n"
            "Task: Translate to English and compose a message for ordering medicine on DoorDash. "
            "Do not include any address information."
        )

        payload = {
            "model": self.model,
            "prompt": f"[SYSTEM]\n{system_prompt}\n\n[USER]\n{user_prompt}",
            "stream": False,
            "options": {
                "temperature": 0.2,
            },
        }
        url = f"{self.ollama_host}/api/generate"
        resp = requests.post(url, json=payload, timeout=120)
        resp.raise_for_status()
        data = resp.json()
        return (data.get("response") or "").strip()

