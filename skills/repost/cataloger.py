import json
import os
import yt_dlp
from supabase import create_client
from litellm import completion

class Cataloger:
    def __init__(self):
        self.supabase_url = os.environ.get("SUPABASE_URL")
        self.supabase_key = os.environ.get("SUPABASE_KEY")
        self.supabase = create_client(self.supabase_url, self.supabase_key)

    def catalog_video(self, url: str) -> dict:
        # 1. Baixar metadata com yt-dlp
        ydl_opts = {
            'extract_flat': True, # Apenas extrair info, não baixar o vídeo
            'noplaylist': True,
            'quiet': True,
            'no_warnings': True,
        }
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=False)

        metadata = {
            "url": url,
            "title": info.get("title"),
            "description": info.get("description"),
            "duration": info.get("duration"),
            "view_count": info.get("view_count"),
            "like_count": info.get("like_count"),
            "upload_date": info.get("upload_date"),
            "channel": info.get("channel"),
            "tags": info.get("tags", [])
        }

        # 2. Analisar com LiteLLM para tags e viral score inicial
        prompt = f"Analise o seguinte vídeo (título: {metadata['title']}, descrição: {metadata['description']}, tags: {metadata['tags']}) e sugira 5 tags relevantes e um score de viralidade inicial (0-10). Responda em JSON com 'tags' (lista de strings) e 'viral_score' (int)."
        response = completion(
            model="local-strong",
            messages=[
                {"role": "system", "content": "Você é um analista de conteúdo viral."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        llm_analysis = response.choices[0].message.content.strip()
        llm_analysis = json.loads(llm_analysis)

        metadata["llm_tags"] = llm_analysis.get("tags", [])
        metadata["initial_viral_score"] = llm_analysis.get("viral_score", 0)

        # 3. Registrar no Supabase
        data, count = self.supabase.table("videos").insert(metadata).execute()
        return data[1][0] # Retorna o item inserido
