"""
Registra os 3 triggers autônomos no n8n.
Rodar uma vez: python scripts/setup_n8n_triggers.py
"""
import requests
import json
import os

N8N_URL = os.getenv("N8N_URL", "http://n8n:5678")
N8N_API_KEY = os.getenv("N8N_API_KEY", "")
JARVIS_URL = "http://publisher-core:8000"

headers = {"Content-Type": "application/json"}
if N8N_API_KEY:
    headers["X-N8N-API-KEY"] = N8N_API_KEY

workflow_morning = {
    "name": "JARVIS - Briefing Matinal 06h",
    "nodes": [
        {
            "parameters": {"rule": {"interval": [{"triggerAtHour": 6}]}},
            "name": "Cron 06h",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [250, 300]
        },
        {
            "parameters": {
                "url": f"{JARVIS_URL}/api/v1/triggers/morning-briefing",
                "method": "POST",
                "options": {"timeout": 300000}
            },
            "name": "Dispara Briefing",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [470, 300]
        }
    ],
    "connections": {
        "Cron 06h": {"main": [[{"node": "Dispara Briefing", "type": "main", "index": 0}]]}
    },
    "active": True
}

workflow_evening = {
    "name": "JARVIS - Check Calendário 21h",
    "nodes": [
        {
            "parameters": {"rule": {"interval": [{"triggerAtHour": 21}]}},
            "name": "Cron 21h",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [250, 300]
        },
        {
            "parameters": {
                "url": f"{JARVIS_URL}/api/v1/triggers/evening-calendar-check",
                "method": "POST",
                "options": {"timeout": 300000}
            },
            "name": "Check Calendário",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [470, 300]
        }
    ],
    "connections": {
        "Cron 21h": {"main": [[{"node": "Check Calendário", "type": "main", "index": 0}]]}
    },
    "active": True
}

workflow_engagement = {
    "name": "JARVIS - Monitor Engagement 4h",
    "nodes": [
        {
            "parameters": {"rule": {"interval": [{"field": "hours", "hoursInterval": 4}]}},
            "name": "Cron 4h",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [250, 300]
        },
        {
            "parameters": {
                "url": f"{JARVIS_URL}/api/v1/triggers/low-engagement-alert",
                "method": "POST",
                "options": {"timeout": 120000}
            },
            "name": "Check Engagement",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [470, 300]
        }
    ],
    "connections": {
        "Cron 4h": {"main": [[{"node": "Check Engagement", "type": "main", "index": 0}]]}
    },
    "active": True
}

workflow_dspy = {
    "name": "JARVIS - DSPy Optimizer Domingo 23h",
    "nodes": [
        {
            "parameters": {"rule": {"interval": [{"triggerAtHour": 23, "triggerAtDay": [0]}]}},
            "name": "Cron Domingo 23h",
            "type": "n8n-nodes-base.scheduleTrigger",
            "typeVersion": 1.2,
            "position": [250, 300]
        },
        {
            "parameters": {
                "url": f"{JARVIS_URL}/api/v1/triggers/optimize-hooks",
                "method": "POST",
                "options": {"timeout": 600000}
            },
            "name": "DSPy Optimizer",
            "type": "n8n-nodes-base.httpRequest",
            "typeVersion": 4.2,
            "position": [470, 300]
        }
    ],
    "connections": {
        "Cron Domingo 23h": {"main": [[{"node": "DSPy Optimizer", "type": "main", "index": 0}]]}
    },
    "active": True
}

print("Registrando workflows no n8n...")
for wf in [workflow_morning, workflow_evening, workflow_engagement, workflow_dspy]:
    try:
        resp = requests.post(f"{N8N_URL}/api/v1/workflows", headers=headers, json=wf, timeout=10)
        if resp.status_code in (200, 201):
            data = resp.json()
            print(f"  OK {wf['name']} — ID: {data.get('id', 'ok')}")
        else:
            print(f"  WARN {wf['name']} — {resp.status_code}: {resp.text[:200]}")
    except Exception as e:
        print(f"  ERR {wf['name']} — {e}")
        print(f"     (crie manualmente via UI em http://localhost:5678)")

print("\nDone.")
