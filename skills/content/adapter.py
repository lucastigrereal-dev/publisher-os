import os
import yaml
from litellm import completion

class Adapter:
    def __init__(self):
        self.platforms_config = self._load_platforms_config()

    def _load_platforms_config(self):
        config_path = "./config/platforms.yaml"
        if not os.path.exists(config_path):
            return {}
        with open(config_path, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)

    def adapt_content(self, content: str, platforms: list) -> dict:
        adapted_versions = {}
        for platform in platforms:
            platform_rules = self.platforms_config.get(platform, {})
            prompt = f"Adapte o seguinte conteúdo para a plataforma {platform} com as seguintes regras: {platform_rules}. Conteúdo original: {content}"
            response = completion(
                model="local-strong", # Usar modelo mais forte para adaptação
                messages=[
                    {"role": "system", "content": "Você é um especialista em adaptar conteúdo para diferentes plataformas de redes sociais."},
                    {"role": "user", "content": prompt}
                ],
                max_tokens=500
            )
            adapted_versions[platform] = response.choices[0].message.content.strip()
        return adapted_versions
