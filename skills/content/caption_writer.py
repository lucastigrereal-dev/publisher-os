import os
from litellm import completion

class CaptionWriter:
    def __init__(self):
        pass

    def write_caption(self, topic: str, platform: str) -> str:
        prompt_path = f"./prompts/captions/caption_{platform}.txt"
        if not os.path.exists(prompt_path):
            return f"Erro: Prompt para plataforma ", platform, " não encontrado."

        with open(prompt_path, "r", encoding="utf-8") as f:
            prompt_template = f.read()

        prompt = prompt_template.format(topic=topic)

        response = completion(
            model="local-fast", # Usar modelo local para legendas
            messages=[
                {"role": "system", "content": "Você é um especialista em escrever legendas para redes sociais."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200
        )
        return response.choices[0].message.content.strip()
