import json
import requests

WEB_APP_URL = "https://script.google.com/macros/s/AKfycbxf39etddyLkuOw45OYcd1b9LdCwptzmIMWG0kC0u810COqEHxmRdhbS4I1-moQjk6I-g/exec"


def enviar_a_endpoint(data_json: dict) -> dict:
    """Envía el JSON al Apps Script. Devuelve la respuesta JSON del endpoint."""
    resp = requests.post(
        WEB_APP_URL,
        headers={"Content-Type": "application/json"},
        data=json.dumps(data_json),
        timeout=30
    )
    try:
        return resp.json()
    except Exception:
        return {"ok": False, "status": resp.status_code, "text": resp.text}
