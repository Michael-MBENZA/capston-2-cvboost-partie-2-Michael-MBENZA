import os
import csv
import requests
from bs4 import BeautifulSoup
from dotenv import load_dotenv

# CONFIGURATION DES CHEMINS & ENVIRONNEMENt
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, "config", ".env")
load_dotenv(dotenv_path=ENV_PATH)

class WebScraper:
    """Robot de scraping autonome configuré exclusivement pour la collecte réelle (REMOTE)."""

    def __init__(self):
        # Récupération de l'URL cible de production ou fallback sur l'adresse d'exercice
        self.url = os.getenv("SCRAPER_TARGET_URL", "http://books.toscrape.com/")
        self.output_path = os.path.join(BASE_DIR, "data", "jobs_scraped.csv")

    def collecter_html(self):
        """Effectue une véritable requête HTTP réseau pour récupérer le flux HTML brut."""
        print(f"[SCRAPER - REMOTE] : Connexion et collecte sur l'infrastructure distante : {self.url}")
        
        headers = {
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
        }
        
        try:
            # Requête réelle avec un timeout de sécurité de 15 secondes
            response = requests.get(self.url, headers=headers, timeout=15)
            response.raise_for_status()
            return response.text
        except requests.exceptions.RequestException as e:
            raise RuntimeError(f" Échec critique de la collecte réseau sur {self.url} : {e}")

    def extraire_offres(self, contenu_html):
        """Analyse sémantiquement le HTML récupéré pour en extraire la matrice de données."""
        print(" : Analyse du code HTML et extraction des nœuds utiles...")
        soup = BeautifulSoup(contenu_html, "html.parser")
        liste_offres = []

        # Ciblage des blocs de données réels (Structure product_pod)
        articles = soup.find_all("article", class_="product_pod")
        
        for article in articles:
            try:
                # Extraction de l'intitulé via l'attribut title ou le texte du lien
                lien_titre = article.find("h3").find("a")
                intitule = lien_titre.get("title") if lien_titre.has_attr("title") else lien_titre.text
                
                # Extraction du salaire / prix
                balise_prix = article.find("p", class_="price_color")
                salaire = balise_prix.text.strip() if balise_prix else "Non spécifié"
                
                # Assignation des données contextuelles du poste pour l'exercice
                entreprise = "Sandbox Jobs Ltd"
                description = "Profil recherché : Expertise en ingénierie et maîtrise des environnements techniques."

                # CORRECTION : Utilisation stricte de la variable "entreprise"
                liste_offres.append({
                    "intitule_poste": intitule,
                    "entreprise": entreprise,
                    "salaire": salaire,
                    "description": description
                })
            except Exception as e:
                print(f" Erreur mineure lors du parsing d'un nœud d'activité : {e}")
                continue

        return liste_offres

    def sauvegarder_donnees(self, liste_offres):
        """Persiste les structures de données extraites dans le fichier CSV brut."""
        champs = ["intitule_poste", "entreprise", "salaire", "description"]
        fichier_existe = os.path.exists(self.output_path)
        
        # Sécurité : Création du dossier data s'il a été purgé
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        
        with open(self.output_path, mode="a", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=champs)
            
            if not fichier_existe:
                writer.writeheader()
                
            writer.writerows(liste_offres)
            
        print(f" [PERSISTANCE] : {len(liste_offres)} offres injectées avec succès dans : {self.output_path}")


if __name__ == "__main__":
    print(" : Collecteur d'Offres d'Emploi Autonome (100% REMOTE)\n")
    
    try:
        robot = WebScraper()
        html_brut = robot.collecter_html()
        offres_extraites = robot.extraire_offres(html_brut)
        
        if offres_extraites:
            robot.sauvegarder_donnees(offres_extraites)
            print("\n Traitement accompli. Les données collectées sont prêtes à être nettoyées.")
        else:
            print("\n Analyse terminée mais aucun volume de données n'a pu être extrait.")
            
    except Exception as e:
        print(f"\n Arrêt d'urgence du scraper suite à une erreur : {e}")