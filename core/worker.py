"""Publisher OS — Redis Worker
Loop infinito: BLPOP publisher:jobs → executa pipeline → atualiza status → broadcast SSE."""

import os
import sys
import json
import logging
import traceback
from datetime import datetime

import redis

logging.basicConfig(level=logging.INFO, format="%(asctime)s - worker - %(levelname)s - %(message)s")
logger = logging.getLogger("worker")

REDIS_URL = os.environ.get("REDIS_URL", "redis://redis:6379")


def get_redis():
    return redis.from_url(REDIS_URL, decode_responses=True)


def broadcast(r, job_id: str, status: str, detail: str = ""):
    """Publica evento SSE via Redis pub/sub."""
    r.publish("publisher:events", json.dumps({
        "job_id": job_id, "status": status, "detail": detail,
        "timestamp": datetime.utcnow().isoformat(),
    }))


def update_status(r, job_id: str, status: str, extra: dict = None):
    """Atualiza status no hash Redis e broadcast."""
    key = f"publisher:job:{job_id}"
    r.hset(key, "status", status)
    if extra:
        for k, v in extra.items():
            r.hset(key, k, v if isinstance(v, str) else json.dumps(v))
    broadcast(r, job_id, status, json.dumps(extra or {}))
    logger.info(f"[{job_id}] status → {status}")


def log_replay(r, job_id: str, agent: str, action: str, message: str):
    """Appends a replay log entry to publisher:job:{id}:log (RPUSH)."""
    ts = datetime.utcnow().isoformat()
    entry = f"{ts}|{agent}|{action}|{message}"
    r.rpush(f"publisher:job:{job_id}:log", entry)
    r.expire(f"publisher:job:{job_id}:log", 86400 * 7)  # 7 days TTL


# ---------- Pipeline executors ----------

def run_reel_from_scratch(payload: dict) -> dict:
    topic = payload.get("topic", "")
    platform = (payload.get("platforms") or ["instagram"])[0]

    # 1. Creative Director — define conceito antes de tudo
    try:
        from skills.strategy.creative_director import CreativeDirector
        cd = CreativeDirector()
        brief = cd.brief(topic, platform=platform)
        payload["_creative_brief"] = brief
        logger.info(f"Creative brief: {brief.get('concept', '')[:60]}")
    except Exception as e:
        logger.warning(f"Creative Director skipped: {e}")

    # 2. Pipeline principal
    from skills.strategy.short_faceless import ShortFaceless1Clique
    sf = ShortFaceless1Clique()
    result = sf.run(tema=topic, duracao_max=45)

    # 3. Audio enhancement — depois do TTS/áudio
    audio_path = result.get("audio_path") or result.get("voice_path")
    if audio_path and os.path.exists(audio_path):
        try:
            from skills.audio.audio_enhancer import AudioEnhancer
            ae = AudioEnhancer()
            enhanced = ae.enhance(audio_path, "full_enhance")
            if enhanced.get("success"):
                result["audio_path_enhanced"] = enhanced["output_path"]
                logger.info(f"Audio enhanced: {enhanced['output_path']}")
        except Exception as e:
            logger.warning(f"AudioEnhancer skipped: {e}")

    # 4. Motion effects — depois do compose (sobre o vídeo final)
    video_path = result.get("video_path") or result.get("output_path") or result.get("file_path")
    if video_path and os.path.exists(video_path):
        try:
            from skills.video.motion_effects import MotionEffects
            me = MotionEffects()
            motion = me.apply(video_path, "ken_burns")
            if motion.get("success"):
                result["video_path_motion"] = motion["output_path"]
                logger.info(f"Motion effect applied: {motion['output_path']}")
        except Exception as e:
            logger.warning(f"MotionEffects skipped: {e}")

    # 5. SEO Optimizer — depois do caption
    caption = result.get("caption") or result.get("legenda", "")
    if caption:
        try:
            from skills.content.seo_optimizer import SeoOptimizer
            so = SeoOptimizer()
            seo = so.optimize(caption, platform, topic)
            if seo.get("success"):
                result["caption_seo"] = seo.get("optimized_text", caption)
                result["hashtags"] = seo.get("hashtags", [])
                result["seo_score"] = seo.get("seo_score", 0)
                logger.info(f"SEO optimized: score={seo.get('seo_score')}")
        except Exception as e:
            logger.warning(f"SeoOptimizer skipped: {e}")

    return result


def run_carousel(payload: dict) -> dict:
    from skills.image.carousel import CarouselCreator
    from skills.strategy.ideia_multiformato import IdeiaMultiformato

    topic = payload.get("topic", "")
    num = payload.get("num_outputs", 5)

    # Gerar conteudo via LLM
    im = IdeiaMultiformato()
    result = im.run(tema=topic, plataformas=["instagram"])
    pacote = result.get("pacote", {})
    slides_data = pacote.get("carrossel", {}).get("slides", [])

    if not slides_data:
        slides_data = [{"titulo": topic, "texto": f"Slide {i+1}"} for i in range(num)]

    topics = [{"title": s.get("titulo", ""), "content": s.get("texto", "")} for s in slides_data[:num]]

    c = CarouselCreator()
    return c.generate_carousel(topic.replace(" ", "_")[:30], topics)


def run_ideia_multiformato(payload: dict) -> dict:
    from skills.strategy.ideia_multiformato import IdeiaMultiformato
    im = IdeiaMultiformato()
    return im.run(
        tema=payload.get("topic", ""),
        plataformas=payload.get("platforms", ["instagram"]),
    )


def run_youtube_to_shorts(payload: dict) -> dict:
    url = payload.get("input_url")
    if not url:
        return {"success": False, "error": "input_url obrigatoria para youtube_to_shorts"}

    from skills.download.downloader import Downloader
    from skills.transcribe.transcriber import Transcriber
    from skills.content.script_writer import ScriptWriter

    dl = Downloader()
    video = dl.download_video(url)
    if video.get("status") != "success":
        return {"success": False, "error": video.get("message", "download failed")}

    tr = Transcriber(model_size="tiny", device="cpu", compute_type="int8")
    trans = tr.transcribe(video["file_path"], vad_filter=False)
    if trans.get("status") != "success":
        return {"success": False, "error": trans.get("message", "transcription failed")}

    sw = ScriptWriter()
    num = payload.get("num_outputs", 3)
    moments = sw.find_interesting_moments(trans["segments"][:20], min_clips=num, max_clips=num)

    return {
        "success": True,
        "video_path": video["file_path"],
        "segments": len(trans.get("segments", [])),
        "clips": moments.get("clips", []),
    }


def run_copy_multi(payload: dict) -> dict:
    return run_ideia_multiformato(payload)


EXECUTORS = {
    "reel_from_scratch": run_reel_from_scratch,
    "carousel": run_carousel,
    "ideia_multiformato": run_ideia_multiformato,
    "copy_multi": run_copy_multi,
    "youtube_to_shorts": run_youtube_to_shorts,
}


# ---------- Main loop ----------

_pm_last_run: float = 0.0
PM_INTERVAL_SEC = 15 * 60  # 15 minutos


def _run_pm_check(r):
    """Executa Project Manager check e salva no Redis."""
    global _pm_last_run
    import time
    now = time.time()
    if now - _pm_last_run < PM_INTERVAL_SEC:
        return
    _pm_last_run = now
    try:
        from skills.strategy.project_manager import ProjectManager
        pm_result = ProjectManager().check()
        logger.info(f"PM check: {pm_result.get('status_geral')} — {pm_result.get('resumo', '')[:80]}")
    except Exception as e:
        logger.warning(f"PM check failed: {e}")


def main():
    r = get_redis()
    logger.info("Worker iniciado. Aguardando jobs em publisher:jobs...")

    while True:
        try:
            # BLPOP bloqueia ate ter um item (timeout 10s pra heartbeat)
            result = r.blpop("publisher:jobs", timeout=10)
            if result is None:
                _run_pm_check(r)  # PM cron a cada 15 min nos idle cycles
                continue

            _, raw = result
            payload = json.loads(raw)
            job_id = payload.get("id", "unknown")
            job_type = payload.get("type", "unknown")

            logger.info(f"[{job_id}] Processando: type={job_type} topic={payload.get('topic','')}")

            # Policy engine — escolhe modelo para o job
            try:
                from core.policy_engine import choose_model
                _routing = choose_model(skill_name=job_type, task_type=job_type, mode=payload.get("mode", "BALANCED"))
                payload["_model"] = _routing["model"]
                payload["_model_difficulty"] = _routing["difficulty"]
                logger.info(f"[{job_id}] policy → {_routing['model']} ({_routing['difficulty']})")
            except Exception as _pe:
                logger.warning(f"[{job_id}] policy_engine skipped: {_pe}")

            update_status(r, job_id, "processing")
            log_replay(r, job_id, "worker", "start", f"Iniciando pipeline: {job_type} — {payload.get('topic', '')}")

            executor = EXECUTORS.get(job_type)
            if not executor:
                log_replay(r, job_id, "worker", "error", f"Tipo desconhecido: {job_type}")
                update_status(r, job_id, "failed", {"error": f"tipo desconhecido: {job_type}"})
                continue

            agent_name = job_type.split("_")[0] if job_type else "worker"
            log_replay(r, job_id, agent_name, "start", f"Executando {job_type}")
            result = executor(payload)
            log_replay(r, job_id, agent_name, "done", f"Pipeline {job_type} concluído")

            success = result.get("success", result.get("status") == "success")
            if success:
                # Brand Guard — verifica texto gerado antes de marcar done
                guard_score = None
                guard_issues = []
                try:
                    text_to_check = (
                        result.get("caption") or
                        result.get("script") or
                        result.get("roteiro") or
                        result.get("copy") or
                        str(result.get("pacote", {}).get("instagram", {}).get("caption", ""))[:500]
                    )
                    if text_to_check and len(text_to_check) > 20:
                        log_replay(r, job_id, "brand_guard", "start", "Verificando compliance de marca")
                        from skills.quality.brand_guard import BrandGuard
                        guard = BrandGuard().check(text_to_check, job_type)
                        guard_score = guard.get("score", 100)
                        guard_issues = guard.get("issues", [])
                        result["guard_score"] = guard_score
                        result["guard_issues"] = guard_issues
                        log_replay(r, job_id, "brand_guard", "done", f"Score: {guard_score}/100 — issues: {len(guard_issues)}")
                except Exception as ge:
                    logger.warning(f"[{job_id}] brand_guard skipped: {ge}")
                    log_replay(r, job_id, "brand_guard", "info", f"Brand guard pulado: {ge}")

                final_status = "done"
                if guard_score is not None and guard_score < 50:
                    final_status = "needs_review"
                    logger.info(f"[{job_id}] brand_guard score={guard_score} → needs_review")
                    log_replay(r, job_id, "brand_guard", "info", f"Score baixo ({guard_score}) → needs_review")

                log_replay(r, job_id, "worker", "done", f"Job {job_id} concluído com sucesso — status: {final_status}")
                update_status(r, job_id, final_status, {
                    "result": json.dumps(result, default=str)[:5000],
                    "finished_at": datetime.utcnow().isoformat(),
                    **({"guard_score": str(guard_score)} if guard_score is not None else {}),
                })
            else:
                err_msg = result.get("error", json.dumps(result, default=str)[:200])
                log_replay(r, job_id, "worker", "error", f"Falha no pipeline: {err_msg}")
                update_status(r, job_id, "failed", {
                    "error": result.get("error", json.dumps(result, default=str)[:1000]),
                    "finished_at": datetime.utcnow().isoformat(),
                })

            # Persist to Supabase
            try:
                from core.db import upsert_job, finish_job, insert_output
                # Upsert com o UUID real do job
                payload_copy = dict(payload)
                payload_copy["status"] = "done" if success else "failed"
                upsert_job(payload_copy)
                finish_job(
                    job_id,
                    "done" if success else "failed",
                    result=result if success else None,
                    error=result.get("error") if not success else None,
                )
                # Registra outputs gerados (arquivos com file_path no resultado)
                for key in ("file_path", "video_path", "audio_path", "image_path"):
                    fp = result.get(key)
                    if fp:
                        ftype = fp.rsplit(".", 1)[-1] if "." in fp else "unknown"
                        insert_output(job_id, fp, ftype, payload.get("platforms", ["instagram"])[0])
            except Exception as db_err:
                logger.warning(f"[{job_id}] Supabase persist failed: {db_err}")

        except KeyboardInterrupt:
            logger.info("Worker parado.")
            break
        except Exception as e:
            logger.error(f"Worker error: {e}\n{traceback.format_exc()}")
            try:
                if job_id:
                    update_status(r, job_id, "failed", {"error": str(e)[:500]})
            except Exception:
                pass


if __name__ == "__main__":
    main()
