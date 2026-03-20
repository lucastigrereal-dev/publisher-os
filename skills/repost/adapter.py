import json
import os
import subprocess
from litellm import completion

class RepostAdapter:
    def __init__(self):
        pass

    def adapt_video_for_repost(self, video_path: str, brand_logo_path: str, page_destination: str) -> dict:
        # 1. Adicionar intro/logo ao vídeo (simplificado)
        output_video_path = video_path.replace(".mp4", "_adapted.mp4")
        # Comando FFmpeg simplificado para adicionar um overlay de logo
        # Em um cenário real, seria mais complexo com intros e outros elementos
        try:
            subprocess.run([
                "ffmpeg", "-i", video_path, "-i", brand_logo_path,
                "-filter_complex", "[1:v]scale=100:-1[logo];[0:v][logo]overlay=10:10",
                "-c:a", "copy", output_video_path, "-y"
            ], check=True, capture_output=True)
        except subprocess.CalledProcessError as e:
            print(f"Erro ao adicionar logo com FFmpeg: {e.stderr.decode()}")
            return {"status": "error", "message": f"Erro FFmpeg: {e.stderr.decode()}"}

        # 2. Gerar nova legenda e hashtags com LiteLLM
        prompt = f"Crie uma nova legenda e 5 hashtags para repostar o vídeo com o tema \"{os.path.basename(video_path)}\" na página \"{page_destination}\". Responda em JSON com \"caption\" (str) e \"hashtags\" (lista de strings)."
        response = completion(
            model="local-strong",
            messages=[
                {"role": "system", "content": "Você é um especialista em criar legendas e hashtags para reposts."},
                {"role": "user", "content": prompt}
            ],
            response_format={"type": "json_object"}
        )
        llm_output = response.choices[0].message.content.strip()
        llm_output = json.loads(llm_output)

        return {
            "status": "success",
            "adapted_video_path": output_video_path,
            "caption": llm_output.get("caption", ""),
            "hashtags": llm_output.get("hashtags", [])
        }
