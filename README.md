# 🤖 Assistant conversationnel intelligent (LLM local avec Ollama)

Mini-projet Python : un chatbot qui tourne **entièrement en local** grâce à
[Ollama](https://ollama.com), avec une interface [Streamlit](https://streamlit.io).

![Interface](screenshots/interface.png)

## Fonctionnalités

- Conversation multi-tours avec historique conservé
- Choix du modèle LLM parmi ceux installés dans Ollama
- Prompt système modifiable (comportement de l'assistant)
- Nouvelle conversation / réinitialisation en un clic
- Gestion des erreurs (Ollama éteint, modèle absent, délai dépassé)
- **Bonus** : réponses en streaming, réglage de la température,
  export TXT, statistiques d'utilisation, infos sur le modèle

## Structure

```
mini-projet-llm-ollama/
├── app.py            # Interface Streamlit
├── llm.py            # Client HTTP pour l'API Ollama
├── config.py         # Paramètres (URL, modèle, prompt système)
├── requirements.txt
├── utils/history.py  # Gestion de l'historique
└── screenshots/
```

## Installation

1. **Installer Ollama** : <https://ollama.com/download>
2. **Télécharger un modèle** :
   ```bash
   ollama pull llama3.2
   ollama run llama3.2      # test dans le terminal (Ctrl+D pour quitter)
   ```
3. **Cloner le dépôt et installer les dépendances** :
   ```bash
   git clone https://github.com/<Kadidiaba>/mini-projet-llm-ollama.git
   cd mini-projet-llm-ollama
   python -m venv .venv
   source .venv/bin/activate      # Windows : .venv\Scripts\activate
   pip install -r requirements.txt
   ```

## Exécution

Vérifiez qu'Ollama tourne (`ollama serve`, déjà automatique sur Windows/macOS), puis :

```bash
streamlit run app.py
```

L'application s'ouvre sur <http://localhost:8501>.

## Le modèle utilisé : Llama 3.2 (3B)

| Caractéristique | Valeur |
|---|---|
| Éditeur | Meta |
| Taille | ~3 milliards de paramètres |
| Architecture | Transformer (décodeur, auto-régressif) |
| Quantification | Q4_K_M (4 bits) via Ollama |
| Fenêtre de contexte | 128 000 tokens |
| Taille sur disque | ~2 Go |
| Langues | Multilingue dont le français |
| Atouts | Léger, rapide sur CPU, bon pour le dialogue |
| Limites | Peut halluciner ; moins précis que les gros modèles |

D'autres modèles fonctionnent (`mistral`, `gemma2`, `phi3`…) : après un
`ollama pull <nom>`, ils apparaissent dans la liste déroulante.
Complétez ce tableau avec vos propres observations (`ollama show llama3.2`).

## Fonctionnement technique

L'application communique avec Ollama par **API HTTP** :
- `GET /api/tags` : liste des modèles installés
- `POST /api/show` : caractéristiques d'un modèle
- `POST /api/chat` : génération (avec `stream: true`)

L'historique est renvoyé au modèle à chaque requête : c'est ce qui lui donne
une « mémoire » de la conversation.

## Auteur

Projet réalisé par *<Kadidia Ba>* dans le cadre du mini-projet Python LLM et Ollama.
