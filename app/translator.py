import requests


class QwenTranslator:
    def __init__(self, ollama_host: str = "http://127.0.0.1:11434", model: str = "qwen2.5:3b") -> None:
        self.ollama_host = ollama_host.rstrip("/")
        self.model = model

    def translate_and_compose(self, mandarin_text: str) -> str:
        system_prompt = (
            "You are a professional medical translator and assistant. Translate the Mandarin input into formal, "
            "professional English and compose a detailed, clear delivery request suitable for DoorDash orders. "
            "Create a complete, thorough message that includes: "
            "1. A polite, professional greeting "
            "2. Clear statement of what medicine/items are needed "
            "3. Relevant symptoms or medical context if mentioned "
            "4. Any specific requirements (dosage, brand, quantity if mentioned) "
            "5. A polite closing "
            "Be specific and detailed. Use formal, professional language. Make it sound like a proper medical request. "
            "Do NOT include addresses or delivery instructions - those are handled separately. "
            "Aim for 3-5 sentences of clear, professional communication."
        )
        user_prompt = (
            "Mandarin input:\n" + mandarin_text + "\n\n"
            "Task: Create a formal, detailed English message for a DoorDash medicine delivery request. "
            "Be thorough and professional."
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

