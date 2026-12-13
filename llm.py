"""Communication avec Ollama via son API HTTP."""
import json
from typing import Dict, Generator, List, Optional

import requests

from config import OLLAMA_BASE_URL, TIMEOUT_SECONDS


class OllamaError(Exception):
    """Erreur de communication avec le serveur Ollama."""


def list_models() -> List[str]:
    """Retourne la liste des modèles installés localement (GET /api/tags)."""
    try:
        r = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=10)
        r.raise_for_status()
    except requests.exceptions.ConnectionError:
        raise OllamaError(
            "Impossible de joindre Ollama. Vérifiez qu'il est lancé (`ollama serve`)."
        )
    except requests.exceptions.Timeout:
        raise OllamaError("Ollama ne répond pas (délai dépassé).")
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Erreur lors de la récupération des modèles : {e}")
    return [m["name"] for m in r.json().get("models", [])]


def model_info(model: str) -> dict:
    """Retourne les caractéristiques d'un modèle (POST /api/show)."""
    try:
        r = requests.post(
            f"{OLLAMA_BASE_URL}/api/show", json={"model": model}, timeout=15
        )
        r.raise_for_status()
        return r.json()
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Impossible de lire les infos du modèle : {e}")


def chat_stream(
    model: str,
    messages: List[Dict[str, str]],
    temperature: float = 0.7,
    stats: Optional[dict] = None,
) -> Generator[str, None, None]:
    """Envoie la conversation au modèle et renvoie la réponse morceau par morceau
    (streaming). Si `stats` est fourni, il est rempli avec les statistiques
    de génération à la fin."""
    payload = {
        "model": model,
        "messages": messages,
        "stream": True,
        "options": {"temperature": temperature},
    }
    try:
        with requests.post(
            f"{OLLAMA_BASE_URL}/api/chat",
            json=payload,
            stream=True,
            timeout=TIMEOUT_SECONDS,
        ) as r:
            if r.status_code == 404:
                raise OllamaError(
                    f"Modèle '{model}' introuvable. Faites `ollama pull {model}`."
                )
            r.raise_for_status()
            for line in r.iter_lines():
                if not line:
                    continue
                data = json.loads(line)
                if "error" in data:
                    raise OllamaError(data["error"])
                chunk = data.get("message", {}).get("content", "")
                if chunk:
                    yield chunk
                if data.get("done") and stats is not None:
                    stats["tokens"] = data.get("eval_count", 0)
                    duration = data.get("eval_duration", 0) / 1e9
                    stats["duration_s"] = round(duration, 2)
                    stats["tokens_per_s"] = (
                        round(stats["tokens"] / duration, 1) if duration else 0
                    )
    except requests.exceptions.ConnectionError:
        raise OllamaError(
            "Connexion à Ollama impossible. Lancez-le avec `ollama serve`."
        )
    except requests.exceptions.Timeout:
        raise OllamaError("Délai dépassé : le modèle met trop de temps à répondre.")
    except requests.exceptions.RequestException as e:
        raise OllamaError(f"Erreur HTTP : {e}")
    except json.JSONDecodeError:
        raise OllamaError("Réponse invalide reçue d'Ollama.")


def chat(model: str, messages: List[Dict[str, str]], temperature: float = 0.7) -> str:
    """Version non progressive : renvoie la réponse complète."""
    return "".join(chat_stream(model, messages, temperature))
