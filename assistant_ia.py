import requests

URL_IA = "http://127.0.0.1:8080/v1/chat/completions"

def demander_ia(question):
    try:
        reponse = requests.post(
            URL_IA,
            json={
                "messages": [
                    {
                        "role": "system",
                        "content": (
                            "Tu es l'assistant intelligent de "
                            "CEDRICK BUSINESS. Tu aides à gérer "
                            "les ventes, les stocks, les clients, "
                            "les dépenses et les bénéfices. "
                            "Réponds toujours en français."
                        )
                    },
                    {
                        "role": "user",
                        "content": question
                    }
                ],
                "max_tokens": 300,
                "temperature": 0.7
            },
            timeout=120
        )

        reponse.raise_for_status()
        return reponse.json()["choices"][0]["message"]["content"]

    except Exception as e:
        return f"Erreur IA : {e}"
