"""
Gamificação TDAH-friendly — XP, streaks, badges, levels.
Cada ação no JARVIS ganha XP. Streaks por dias consecutivos.
Integração Habitica API opcional (futuro).
"""
import redis
import json
import logging
from datetime import datetime, date, timedelta
from typing import Optional

logger = logging.getLogger("gamification")
r = redis.Redis(host="redis", port=6379, decode_responses=True)

# ═══ XP REWARDS ═══
XP_MAP = {
    "content_produced": 25,
    "content_approved": 50,
    "content_published": 100,
    "crew_completed": 75,
    "ab_test_created": 30,
    "war_mode_activated": 200,
    "hook_optimized": 40,
    "quality_score_90plus": 60,
    "streak_day": 150,
    "first_of_day": 50,
}

LEVEL_THRESHOLDS = [
    (0, "Estagiário"),
    (500, "Assistente"),
    (1500, "Produtor"),
    (3000, "Editor Sênior"),
    (5000, "Diretor Criativo"),
    (8000, "Head de Conteúdo"),
    (12000, "VP de Marketing"),
    (18000, "CMO"),
    (25000, "CEO do Conteúdo"),
    (35000, "Lenda"),
]

BADGES = {
    "first_crew": {"name": "Primeira Crew", "description": "Executou a primeira crew de agentes", "emoji": "🎯"},
    "streak_3": {"name": "3 Dias Seguidos", "description": "Produziu conteúdo 3 dias seguidos", "emoji": "🔥"},
    "streak_7": {"name": "Semana de Fogo", "description": "7 dias seguidos de produção", "emoji": "💥"},
    "streak_30": {"name": "Máquina Imparável", "description": "30 dias seguidos!", "emoji": "🏆"},
    "war_veteran": {"name": "Veterano de Guerra", "description": "Ativou Modo Guerra 5 vezes", "emoji": "⚔️"},
    "quality_master": {"name": "Mestre da Qualidade", "description": "10 conteúdos com score > 90", "emoji": "💎"},
    "hundred_posts": {"name": "Centenário", "description": "100 conteúdos produzidos", "emoji": "💯"},
    "viral_hit": {"name": "Viral!", "description": "Conteúdo com engagement > 5%", "emoji": "🚀"},
}


def award_xp(action: str, user_id: str = "tigrao") -> dict:
    """Dá XP por uma ação. Retorna status atualizado."""
    xp_amount = XP_MAP.get(action, 10)
    today = str(date.today())

    # Incrementa XP total
    total_xp = int(r.hincrby(f"xp:{user_id}", "total", xp_amount))
    r.hincrby(f"xp:{user_id}", f"daily:{today}", xp_amount)

    # Check first of day
    daily_key = f"xp:{user_id}:daily:{today}"
    if not r.exists(daily_key):
        total_xp += XP_MAP["first_of_day"]
        r.hincrby(f"xp:{user_id}", "total", XP_MAP["first_of_day"])
    r.setex(daily_key, 86400 * 2, "1")

    # Streak
    yesterday = str(date.today() - timedelta(days=1))
    yesterday_key = f"xp:{user_id}:daily:{yesterday}"
    current_streak = int(r.hget(f"xp:{user_id}", "streak") or 0)

    if r.exists(yesterday_key):
        current_streak += 1
    else:
        current_streak = 1
    r.hset(f"xp:{user_id}", "streak", current_streak)

    # Level
    level_name = "Estagiário"
    level_num = 1
    for i, (threshold, name) in enumerate(LEVEL_THRESHOLDS):
        if total_xp >= threshold:
            level_name = name
            level_num = i + 1

    # Badges check
    new_badges = _check_badges(user_id, action, current_streak, total_xp)

    r.hset(f"xp:{user_id}", mapping={
        "level": str(level_num),
        "level_name": level_name,
        "last_action": action,
        "last_active": today,
    })

    result = {
        "xp_gained": xp_amount,
        "total_xp": total_xp,
        "level": level_num,
        "level_name": level_name,
        "streak": current_streak,
        "new_badges": new_badges,
        "action": action,
    }

    logger.info(f"[XP] +{xp_amount} ({action}) → Total: {total_xp} | Level {level_num}: {level_name} | Streak: {current_streak}")
    return result


def _check_badges(user_id: str, action: str, streak: int, total_xp: int) -> list:
    """Verifica e concede badges."""
    badges_key = f"badges:{user_id}"
    existing = set(r.smembers(badges_key))
    new = []

    checks = {
        "first_crew": action == "crew_completed",
        "streak_3": streak >= 3,
        "streak_7": streak >= 7,
        "streak_30": streak >= 30,
    }

    for badge_id, condition in checks.items():
        if condition and badge_id not in existing:
            r.sadd(badges_key, badge_id)
            new.append(BADGES[badge_id])
            logger.info(f"[BADGE] {BADGES[badge_id]['name']} desbloqueado!")

    return new


def get_profile(user_id: str = "tigrao") -> dict:
    """Retorna perfil completo de gamificação."""
    data = r.hgetall(f"xp:{user_id}")
    badges = list(r.smembers(f"badges:{user_id}"))

    total_xp = int(data.get("total", 0))
    level = int(data.get("level", 1))

    # XP pro próximo level
    next_threshold = LEVEL_THRESHOLDS[min(level, len(LEVEL_THRESHOLDS) - 1)][0]
    current_threshold = LEVEL_THRESHOLDS[max(level - 1, 0)][0]
    xp_for_next = next_threshold - total_xp if level < len(LEVEL_THRESHOLDS) else 0
    progress = ((total_xp - current_threshold) / max(next_threshold - current_threshold, 1)) * 100

    return {
        "user_id": user_id,
        "total_xp": total_xp,
        "level": level,
        "level_name": data.get("level_name", "Estagiário"),
        "streak": int(data.get("streak", 0)),
        "xp_for_next_level": max(0, xp_for_next),
        "progress_percent": min(100, round(progress, 1)),
        "badges": [BADGES.get(b, {"name": b}) for b in badges],
        "badges_count": len(badges),
        "total_badges_available": len(BADGES),
        "last_active": data.get("last_active", ""),
    }
