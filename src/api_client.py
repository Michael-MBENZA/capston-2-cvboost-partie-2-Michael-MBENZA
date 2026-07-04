import os
import requests
from dotenv import load_dotenv

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, "config", ".env")
load_dotenv(ENV_PATH)

class ApiClient:
    def __init__(self):
        self.api_key = os.getenv("TALENTIA_API_KEY")
        self.base_url = os.getenv("API_BASE_URL")
        
        # 🛠️ Récupération du mode (par défaut 'local' si non spécifié)
        self.api_mode = os.getenv("API_MODE", "local").lower()
        self.timeout = 10

        # On ne lève une erreur de clé que si on essaie vraiment de se connecter à Internet
        if self.api_mode == "remote" and not self.api_key:
            raise ValueError(" ERREUR CRITIQUE : Clé API manquante pour le mode en ligne.")

    def enrichir_competence(self, competence_brute):
        
        
        # CAS 1 : MODE LOCAL (Zéro Internet, Simulation instantanée)
        
        if self.api_mode == "local":
            print(f"[MODE LOCAL] : Court-circuit réseau. Simulation immédiate pour '{competence_brute}'...")
            return {
                "statut": "Enrichi",
                "competence_origine": competence_brute,
                "secteur_associe": "Technologies de l'Information",
                "mots_cles_ia": [
                    f"{competence_brute} Backend",
                    f"Architecture {competence_brute}",
                    f"Expert {competence_brute}"
                ]
            }


        # CAS 2 : MODE REMOTE (Utilisé à la fin du projet avec la vraie API)
        
        print(f" : Connexion à la vraie API distante pour '{competence_brute}'...")
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "User-Agent": "TalentIA-DataPipeline/2.0"
        }
        params = {"skill": competence_brute}

        try:
            response = requests.get(self.base_url, headers=headers, params=params, timeout=self.timeout)
            response.raise_for_status()
            
            # Traitement de la vraie réponse JSON du futur fournisseur
            donnees_api_reelle = response.json()
            return {
                "statut": "Enrichi",
                "competence_origine": competence_brute,
                "donnees": donnees_api_reelle
            }

        except requests.exceptions.RequestException as e:
            print(f" Erreur réseau sur la vraie API : {e}")
            return {"statut": "Erreur", "motif": "Service distant indisponible"}


if __name__ == "__main__":
    import json
    print(" [LANCEMENT] : Test du Client en Mode Hybride\n")
    try:
        client = ApiClient()
        resultat = client.enrichir_competence("Python")
        print(f"\n Résultat reçu :\n{json.dumps(resultat, indent=4, ensure_ascii=False)}")
    except ValueError as err:
        print(err)