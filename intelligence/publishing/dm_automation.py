"""
DM Automation — funil de vendas por DM.
Detecta intent → responde → captura lead → envia pro CRM.
NOTA: Precisa Instagram Graph API pra DMs reais.
Sem API, prepara as respostas e salva pra envio manual.
"""
import json
import logging
import redis
from datetime import datetime
from typing import Optional

logger = logging.getLogger("dm_automation")
r = redis.Redis(host="redis", port=6379, decode_responses=True)

# Intents detectáveis
INTENT_MAP = {
    "price": ["quanto custa", "preço", "valor", "quanto é", "orçamento"],
    "info": ["como funciona", "me explica", "informação", "detalhes"],
    "location": ["onde fica", "endereço", "localização", "como chega"],
    "booking": ["reservar", "agendar", "disponibilidade", "vaga"],
    "partnership": ["parceria", "publi", "collab", "colaboração"],
    "compliment": ["amei", "lindo", "incrível", "maravilhoso", "top"],
}


def detect_intent(message: str) -> str:
    """Detecta intent da DM."""
    msg_lower = message.lower()
    for intent, keywords in INTENT_MAP.items():
        if any(kw in msg_lower for kw in keywords):
            return intent
    return "general"


def generate_dm_response(message: str, page_id: str = "afamiliatigrereal") -> dict:
    """Gera resposta pra DM baseada no intent."""
    intent = detect_intent(message)

    # Respostas template por intent
    responses = {
        "price": "Oi! 😊 Obrigado pelo interesse! Vou te passar todas as informações por aqui. Me conta um pouco mais sobre o que você tá procurando?",
        "info": "Oi! Que bom que se interessou! 🙌 Vou te explicar tudo. O que especificamente você gostaria de saber?",
        "location": "Oi! 📍 Vou te mandar a localização certinha! É super fácil de chegar.",
        "booking": "Oi! 📅 Vou verificar a disponibilidade pra você! Qual a melhor data?",
        "partnership": "Oi! 🤝 Adoramos parcerias! Me conta mais sobre sua proposta que vamos avaliar.",
        "compliment": "Obrigado demais! 🥰 Fico muito feliz que gostou! Se tiver alguma dúvida é só chamar!",
        "general": "Oi! 😊 Obrigado pela mensagem! Como posso te ajudar?",
    }

    response_text = responses.get(intent, responses["general"])

    # Salva lead se intent comercial
    is_lead = intent in ("price", "booking", "partnership")
    if is_lead:
        _save_lead(message, intent, page_id)

    # Salva pra envio (manual ou automático)
    import uuid
    dm_id = f"dm-{str(uuid.uuid4())[:8]}"
    r.hset(f"dm_queue:{dm_id}", mapping={
        "original_message": message[:500],
        "response": response_text,
        "intent": intent,
        "page_id": page_id,
        "is_lead": str(is_lead),
        "status": "ready",
        "created_at": datetime.utcnow().isoformat()
    })

    return {
        "dm_id": dm_id,
        "intent": intent,
        "response": response_text,
        "is_lead": is_lead,
        "status": "ready_to_send"
    }


def _save_lead(message: str, intent: str, page_id: str):
    """Salva lead no Redis pra CRM."""
    import uuid
    lead_id = f"lead-{str(uuid.uuid4())[:8]}"
    r.hset(f"lead:{lead_id}", mapping={
        "source": "instagram_dm",
        "page_id": page_id,
        "intent": intent,
        "message": message[:500],
        "status": "new",
        "created_at": datetime.utcnow().isoformat()
    })
    logger.info(f"[LEAD] Novo lead capturado: {intent} via @{page_id}")


def get_dm_queue(limit: int = 20) -> list:
    """Lista DMs prontas pra enviar."""
    keys = r.keys("dm_queue:*")
    queue = []
    for k in sorted(keys, reverse=True)[:limit]:
        data = r.hgetall(k)
        data["id"] = k.replace("dm_queue:", "")
        queue.append(data)
    return queue


def get_leads(limit: int = 20) -> list:
    """Lista leads capturados."""
    keys = r.keys("lead:*")
    leads = []
    for k in sorted(keys, reverse=True)[:limit]:
        data = r.hgetall(k)
        data["id"] = k.replace("lead:", "")
        leads.append(data)
    return leads
