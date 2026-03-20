"""
FLUX.1-schnell image generator — serviço HTTP local.
Gera imagens 1080x1080 em ~3s na RTX. R$0 vs DALL-E $0.04/img.
NOTA: Carrega modelo sob demanda. Se GPU ocupada pelo Ollama, usa fallback.
"""
import logging
import os
import hashlib
from pathlib import Path
from typing import Optional

logger = logging.getLogger("image_generator")

# Cache de modelo (lazy load)
_pipe = None
_model_loaded = False


def _load_model():
    """Carrega FLUX.1-schnell. Lazy — só quando primeira imagem é pedida."""
    global _pipe, _model_loaded
    if _model_loaded:
        return _pipe

    try:
        import torch
        if not torch.cuda.is_available():
            logger.warning("CUDA não disponível — geração desabilitada")
            _model_loaded = True
            return None

        # Verifica VRAM disponível
        free_vram = torch.cuda.mem_get_info()[0] / (1024**3)
        if free_vram < 3.0:
            logger.warning(f"VRAM insuficiente ({free_vram:.1f}GB livre, precisa 3GB)")
            _model_loaded = True
            return None

        from diffusers import FluxPipeline
        _pipe = FluxPipeline.from_pretrained(
            "black-forest-labs/FLUX.1-schnell",
            torch_dtype=torch.float16
        )
        _pipe.enable_model_cpu_offload()
        _model_loaded = True
        logger.info("FLUX.1-schnell carregado OK")
        return _pipe
    except ImportError:
        logger.warning("diffusers não instalado — geração desabilitada")
        _model_loaded = True
        return None
    except Exception as e:
        logger.error(f"Erro carregando FLUX: {e}")
        _model_loaded = True
        return None


def _unload_model():
    """Descarrega modelo pra liberar VRAM pro Ollama."""
    global _pipe, _model_loaded
    if _pipe is not None:
        import torch
        del _pipe
        _pipe = None
        _model_loaded = False
        torch.cuda.empty_cache()
        logger.info("FLUX descarregado — VRAM liberada")


async def generate_image(
    prompt: str,
    width: int = 1080,
    height: int = 1080,
    steps: int = 4,
    seed: Optional[int] = None,
    output_dir: str = "/app/outputs/images"
) -> dict:
    """Gera imagem com FLUX.1-schnell. Fallback se GPU indisponível."""

    pipe = _load_model()

    if pipe is None:
        return {
            "status": "fallback",
            "message": "GPU indisponível. Use API externa ou Canva.",
            "prompt": prompt,
            "cost": 0,
            "local": False
        }

    try:
        import torch
        from PIL import Image

        generator = torch.Generator("cuda")
        if seed:
            generator.manual_seed(seed)

        with torch.inference_mode():
            result = pipe(
                prompt=prompt,
                width=width,
                height=height,
                num_inference_steps=steps,
                guidance_scale=0.0,
                generator=generator
            )

        image = result.images[0]

        # Salvar
        os.makedirs(output_dir, exist_ok=True)
        filename = f"gen_{hashlib.md5(prompt.encode()).hexdigest()[:8]}_{width}x{height}.png"
        filepath = os.path.join(output_dir, filename)
        image.save(filepath, format="PNG", optimize=True)

        # Descarrega pra liberar VRAM
        _unload_model()

        return {
            "status": "ok",
            "path": filepath,
            "filename": filename,
            "width": width,
            "height": height,
            "prompt": prompt,
            "cost": 0,
            "local": True
        }
    except Exception as e:
        _unload_model()
        return {"status": "error", "error": str(e), "prompt": prompt}


# ═══ ENDPOINT FASTAPI (opcional — roda como serviço separado) ═══
def create_image_app():
    """App FastAPI separado pra servir imagens. Porta 8001."""
    from fastapi import FastAPI
    from pydantic import BaseModel

    app = FastAPI(title="JARVIS Image Generator")

    class ImageRequest(BaseModel):
        prompt: str
        width: int = 1080
        height: int = 1080
        steps: int = 4
        seed: int = None

    @app.post("/generate")
    async def gen(req: ImageRequest):
        return await generate_image(req.prompt, req.width, req.height, req.steps, req.seed)

    @app.get("/health")
    async def health():
        try:
            import torch
            cuda_available = torch.cuda.is_available()
        except ImportError:
            cuda_available = False
        return {
            "cuda": cuda_available,
            "model_loaded": _model_loaded,
            "service": "flux-image-gen"
        }

    return app
