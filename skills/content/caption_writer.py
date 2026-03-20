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

        prompt = prompt_template.format(
            topic=topic,
            objective="engajar e informar sobre o destino",
            persona="família brasileira que ama viajar",
            cta_type="salvar para a próxima viagem",
            tom="amigável e inspirador"
        )

        response = completion(
            model="ollama/qwen2.5:7b",
            api_base="http://ollama:11434",
            messages=[
                {"role": "system", "content": "Você é um especialista em escrever legendas para redes sociais."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=200
        )
        return response.choices[0].message.content.strip()
