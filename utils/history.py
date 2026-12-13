"""Gestion de l'historique d'une conversation."""
from datetime import datetime
from typing import Dict, List


class ConversationHistory:
    """Stocke les messages échangés (format compatible avec l'API Ollama)."""

    def __init__(self, system_prompt: str = ""):
        self.system_prompt = system_prompt
        self.messages: List[Dict[str, str]] = []

    def add(self, role: str, content: str) -> None:
        self.messages.append({"role": role, "content": content})

    def add_user(self, content: str) -> None:
        self.add("user", content)

    def add_assistant(self, content: str) -> None:
        self.add("assistant", content)

    def reset(self) -> None:
        """Réinitialise la conversation (le prompt système est conservé)."""
        self.messages = []

    def to_api_messages(self) -> List[Dict[str, str]]:
        """Messages à envoyer au modèle, prompt système en tête."""
        msgs = []
        if self.system_prompt.strip():
            msgs.append({"role": "system", "content": self.system_prompt})
        return msgs + self.messages

    def export_txt(self, model: str = "") -> str:
        """Exporte la conversation au format texte."""
        lines = [
            f"Conversation exportée le {datetime.now():%d/%m/%Y %H:%M}",
            f"Modèle : {model}" if model else "",
            f"Prompt système : {self.system_prompt}",
            "=" * 60,
        ]
        for m in self.messages:
            who = "Utilisateur" if m["role"] == "user" else "Assistant"
            lines.append(f"\n[{who}]\n{m['content']}")
        return "\n".join(l for l in lines if l is not None)

    def __len__(self) -> int:
        return len(self.messages)
