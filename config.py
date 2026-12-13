"""Configuration centrale de l'application."""
import os

# URL du serveur Ollama (modifiable via la variable d'environnement OLLAMA_HOST)
OLLAMA_BASE_URL = os.getenv("OLLAMA_HOST", "http://localhost:11434")

# Modèle utilisé par défaut si aucun n'est choisi / détecté
DEFAULT_MODEL = "llama3.2"

# Prompt système : définit le comportement de l'assistant
DEFAULT_SYSTEM_PROMPT = (
    "Tu es un assistant conversationnel intelligent, clair et bienveillant. "
    "Tu réponds en français sauf si l'utilisateur écrit dans une autre langue. "
    "Tu es concis, précis, et tu admets quand tu ne sais pas."
)

# Paramètres de génération
DEFAULT_TEMPERATURE = 0.7
TIMEOUT_SECONDS = 120
