import os
import pandas as pd
from dotenv import load_dotenv

# CONFIGURATION DES CHEMINS & ENVIRONNEMENT
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ENV_PATH = os.path.join(BASE_DIR, "config", ".env")
load_dotenv(dotenv_path=ENV_PATH)

class DataPreprocessor:
    """Pipeline de nettoyage de données et d'ingénierie de fonctionnalités."""

    def __init__(self):
        self.input_path = os.path.join(BASE_DIR, "data", "jobs_scraped.csv")
        self.output_path = os.path.join(BASE_DIR, "data", "dataset_cleaned.csv")
        self.df = None

    def charger_donnees(self):
        """Charge le fichier CSV brut issu de la collecte."""
        if not os.path.exists(self.input_path):
            raise FileNotFoundError(f"  Fichier source introuvable : {self.input_path}")
        
        self.df = pd.read_csv(self.input_path)
        print(f"  [PREPROCESSING] : Chargement réussi. Matrice initiale : {self.df.shape[0]} lignes, {self.df.shape[1]} colonnes.")

    def traiter_valeurs_manquantes(self):
        """Étape 1 : Identifie et traite les valeurs manquantes (NaN)."""
        print("  [ÉTAPE 1] : Analyse et traitement des valeurs manquantes...")
        
        # Identification des lignes vides sur les colonnes critiques
        initial_rows = self.df.shape[0]
        self.df.dropna(subset=["intitule_poste", "salaire"], inplace=True)
        
        # Imputation par défaut pour les autres colonnes textuelles si nécessaire
        self.df["entreprise"] = self.df["entreprise"].fillna("Entreprise Anonyme")
        self.df["description"] = self.df["description"].fillna("Aucune description fournie.")
        
        dropped = initial_rows - self.df.shape[0]
        print(f"   ↳ {dropped} ligne(s) vide(s) supprimée(s).")

    def supprimer_doublons(self):
        """Étape 2 : Supprime les entrées dupliquées pour éviter le surapprentissage."""
        print("  [ÉTAPE 2] : Élimination des lignes dupliquées...")
        initial_rows = self.df.shape[0]
        
        # MODIFICATION ICI : Filtrage basé uniquement sur l'intitulé du poste pour éviter les faux uniques
        self.df.drop_duplicates(subset=["intitule_poste"], keep="first", inplace=True)
        
        dropped = initial_rows - self.df.shape[0]
        print(f"   ↳ {dropped} ligne(s) dupliquée(s) purgée(s).")

    def convertir_salaires(self):
        """Étape 3 : Nettoie et convertit les formats de salaires textuels en valeurs numériques continues."""
        print("  [ÉTAPE 3] : Standardisation et conversion numérique des salaires...")
        
        # Nettoyage des artefacts d'encodage réseau (ex: Â£ -> "") et symboles
        self.df["salaire_num"] = (
            self.df["salaire"]
            .astype(str)
            .str.replace("Â", "", regex=False)
            .str.replace("£", "", regex=False)
            .str.replace("€", "", regex=False)
            .str.strip()
        )
        
        # Conversion forcée en type numérique continu (float64)
        self.df["salaire_num"] = pd.to_numeric(self.df["salaire_num"], errors="coerce")
        
        # Imputation de sécurité : Remplacement des salaires invalides par la médiane globale
        mediane_salaire = self.df["salaire_num"].median()
        self.df["salaire_num"] = self.df["salaire_num"].fillna(mediane_salaire)
        
        print(f"   ↳ Conversion OK. Type de la colonne 'salaire_num' : {self.df['salaire_num'].dtype}")
        print(f"   ↳ Statistique salaire - Minimum : {self.df['salaire_num'].min()} | Médiane : {mediane_salaire} | Maximum : {self.df['salaire_num'].max()}")

    def encoder_competences(self):
        """Étape 4 : Catégorisation métier sémantique et encodage vectoriel (One-Hot Encoding)."""
        print("  : Catégorisation des postes et encodage des compétences clés...")

        # 1. Création de jetons de texte normalisés (Lowercasing)
        self.df["poste_token"] = self.df["intitule_poste"].astype(str).str.lower().str.strip()

        # 2. Règle métier de catégorisation par mots-clés sémantiques (Mapping)
        def classifier_metier(titre_token):
            if any(k in titre_token for k in ["data", "ai", "scientist", "intelligence", "analytics"]):
                return "Data_and_AI"
            elif any(k in titre_token for k in ["cloud", "devops", "aws", "azure", "docker"]):
                return "Cloud_and_DevOps"
            elif any(k in titre_token for k in ["dev", "python", "backend", "software", "ingénieur", "engineer"]):
                return "Software_Development"
            elif any(k in titre_token for k in ["support", "network", "cisco", "desk", "maintenance", "réseau"]):
                return "Network_and_IT_Support"
            else:
                return "Technical_and_General"

        self.df["categorie_metier"] = self.df["poste_token"].apply(classifier_metier)

        # 3. Encodage Numérique : Passage en One-Hot Encoding (Variables indicatrices IA-Ready)
        self.df = pd.get_dummies(self.df, columns=["categorie_metier"], prefix="cat", dtype=int)
        print(f"   ↳ Catégorisation et Encodage One-Hot terminés. Nouvelles fonctionnalités IA générées.")

    def sauvegarder_matrice(self):
        """Persiste la matrice finale nettoyée et encodée dans le fichier d'arrivée."""
        os.makedirs(os.path.dirname(self.output_path), exist_ok=True)
        self.df.to_csv(self.output_path, index=False, encoding="utf-8")
        print(f"  [PERSISTANCE] : Matrice de données IA-Ready sauvegardée avec succès !")
        print(f"   ↳ Chemin : {self.output_path}")
        print(f"   ↳ Dimension finale : {self.df.shape[0]} lignes, {self.df.shape[1]} colonnes.\n")


if __name__ == "__main__":
    print("  : Initialisation du Pipeline de Preprocessing Pandas\n")
    
    try:
        pipeline = DataPreprocessor()
        pipeline.charger_donnees()
        
        # Exécution séquentielle des 4 exigences du preprocessing
        pipeline.traiter_valeurs_manquantes()
        pipeline.supprimer_doublons()
        pipeline.convertir_salaires()
        pipeline.encoder_competences()
        
        # Sauvegarde de la structure nettoyée
        pipeline.sauvegarder_matrice()
        print(" [PREPROCESSING TERMINÉ] : Les données sont structurellement prêtes pour l'entraînement.")
        
    except Exception as e:
        print(f"\n  Arrêt d'urgence du pipeline suite à une erreur critique : {e}")