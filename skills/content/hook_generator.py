import os
from litellm import completion

class HookGenerator:
    def __init__(self):
        pass

    def generate_hook(self, topic: str, hook_type: str = "curiosidade") -> str:
        prompt_path = f"./prompts/hooks/hook_{hook_type}.txt"
        if not os.path.exists(prompt_path):
            # Fallback to viagem (most generic)
            prompt_path = "./prompts/hooks/hook_viagem.txt"
        if not os.path.exists(prompt_path):
            return f"Erro: Nenhum prompt de hook encontrado."

        with open(prompt_path, "r", encoding="utf-8") as f:
            prompt_template = f.read()

        prompt = prompt_template.format(topic=topic)

        response = completion(
            model="ollama/qwen2.5:7b",
            api_base="http://ollama:11434",
            messages=[
                {"role": "system", "content": "Você é um especialista em criar hooks virais."},
                {"role": "user", "content": prompt}
            ],
            max_tokens=100
        )
        return response.choices[0].message.content.strip()
