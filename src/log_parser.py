import os
import re
import sqlite3
from datetime import datetime


# CONFIGURATION DES CHEMINS ET ENVIRONNEMENT

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

def determiner_chemin(nom_fichier):
    """Garantit la détection du fichier dans /data ou dans le répertoire courant."""
    chemin_data = os.path.join(BASE_DIR, "data", nom_fichier)
    if os.path.exists(chemin_data):
        return chemin_data
    return os.path.join(os.getcwd(), nom_fichier)

LOG_FILE_PATH = determiner_chemin("raw_logs.txt")
REPORT_PATH = os.path.join(BASE_DIR, "data", "audit_report.txt") if os.path.exists(os.path.join(BASE_DIR, "data")) else os.path.join(os.getcwd(), "audit_report.txt")
DB_PATH = os.path.join(BASE_DIR, "database", "analytics.db") if os.path.exists(os.path.join(BASE_DIR, "database")) else os.path.join(os.getcwd(), "analytics.db")

class LogPipeline:
    """Pipeline d'ingestion de niveau Production : Robuste, Sécurisé et Indexé."""

    def __init__(self):
        self.seuil_fraude_mo = 5.0

    
    # SPRINT 1 : PARSING RÉSILIENT, STANDARDISATION & AUDIT
    
    def parser_et_auditer(self):
        print(f" : Analyse et nettoyage de : {LOG_FILE_PATH}")
        
        if not os.path.exists(LOG_FILE_PATH):
            print("⚠️ Fichier raw_logs.txt absent. Génération du modèle officiel de test...")
            self._generer_fausses_donnees_logs()

        logs_propres = []
        anomalies = []

        # Regex flexible acceptant les variations d'espaces autour des pipes
        pattern = r"^([\d\-\/\s:]+)\s*\|\s*([\w_]+)\s*\|\s*([^|]+)\s*\|\s*([\d\.]+)\s*(?:Mo|mo|MB|mb)?"

        with open(LOG_FILE_PATH, "r", encoding="utf-8") as f:
            for ligne_num, ligne in enumerate(f, 1):
                ligne_nettoye = ligne.strip()
                if not ligne_nettoye:
                    continue

                match = re.search(pattern, ligne_nettoye)
                if match:
                    date_brute, user_id, nom_fichier, taille = match.groups()
                    taille_mo = float(taille)
                    nom_fichier = nom_fichier.strip()
                    
                    # CORRECTION POINT 3 : Standardisation stricte au format ISO-8601
                    date_iso = self._standardiser_date(date_brute, ligne_num)
                    if not date_iso:
                        print(f" [DATE REJETÉE] : Format temporel inconnu à la ligne {ligne_num} ({date_brute.strip()}).")
                        continue

                    extension = nom_fichier.split('.')[-1].lower() if '.' in nom_fichier else 'inconnu'

                    donnee_log = {
                        "date_envoi": date_iso,
                        "user_id": user_id.strip(),
                        "nom_fichier": nom_fichier,
                        "taille_mo": taille_mo,
                        "format": extension
                    }

                    # Isolation de sécurité
                    if taille_mo > self.seuil_fraude_mo:
                        anomalies.append(f"Ligne {ligne_num} : Alerte Sécurité - Fichier trop lourd détecté pour {user_id} ({taille_mo} Mo)")
                    else:
                        logs_propres.append(donnee_log)
                else:
                    print(f" [LOG CORROMPU] : Structure invalide ignorée à la ligne {ligne_num}.")

        # Écriture sécurisée du rapport d'audit
        os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
        with open(REPORT_PATH, "w", encoding="utf-8") as rep:
            rep.write(f"=== RAPPORT D'AUDIT SÉCURITÉ ===\nSains : {len(logs_propres)} | Alertes : {len(anomalies)}\n\n")
            rep.write("\n".join(anomalies))

        print(f" Rapport d'audit mis à jour avec succès : {REPORT_PATH}")
        return logs_propres

    def _standardiser_date(self, date_str, ligne_num):
        """Tente de parser les formats ISO ou Fr, renvoie une chaîne ISO-8601 ou None."""
        formats_supportes = ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y %H:%M:%S")
        nettoyé = date_str.strip()
        for fmt in formats_supportes:
            try:
                return datetime.strptime(nettoyé, fmt).strftime("%Y-%m-%d %H:%M:%S")
            except ValueError:
                continue
        return None

    # SPRINT 2 : PERSISTANCE RELATIONNELLE ET KPI OPTIMISÉS
   
    def stocker_et_analyser(self, logs_propres):
        os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()

        # CORRECTION POINT 1 : Activation impérative des clés étrangères
        cursor.execute("PRAGMA foreign_keys = ON;")

        # Initialisation défensive de la table parent (users)
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY,
                role TEXT DEFAULT 'candidat'
            )
        """)

        # Initialisation défensive avec contrainte FOREIGN KEY explicite
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS cv_analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date_envoi TEXT NOT NULL,
                user_id TEXT NOT NULL,
                nom_fichier TEXT NOT NULL,
                taille_mo REAL NOT NULL,
                format TEXT NOT NULL,
                FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        """)

        # CORRECTION POINT 2 : Indexation pour supprimer les Table Scans sur les GROUP BY
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_cv_user ON cv_analytics(user_id);")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_cv_date ON cv_analytics(date_envoi);")

        # Nettoyage de la table enfant avant ré-ingestion
        cursor.execute("DELETE FROM cv_analytics")

        if logs_propres:
            for log in logs_propres:
                # Sécurité Relationnelle : On s'assure que l'utilisateur existe dans 'users' avant l'insertion
                cursor.execute("INSERT OR IGNORE INTO users (id) VALUES (?)", (log["user_id"],))
                
                cursor.execute("""
                    INSERT INTO cv_analytics (date_envoi, user_id, nom_fichier, taille_mo, format)
                    VALUES (?, ?, ?, ?, ?)
                """, (log["date_envoi"], log["user_id"], log["nom_fichier"], log["taille_mo"], log["format"]))
            conn.commit()
            print(f" Ingestion complétée : {len(logs_propres)} lignes saines insérées dans {DB_PATH}.")

        # --- BLOC DE RESTITUTION ANALYTIQUE (KPI) ---
        print("\n" + "="*50)
        print(" TABLEAU DE BORD ADMINISTRATEUR (KPI SPRINT 2)")
        print("="*50)

        # KPI 1 : Volume de CV par jour (Bénéficie de idx_cv_date)
        print("\n KPI 1 : Volume de CV soumis par jour :")
        cursor.execute("""
            SELECT date(date_envoi) AS jour, COUNT(*) AS total_cv
            FROM cv_analytics
            GROUP BY jour
            ORDER BY jour ASC
        """)
        for row in cursor.fetchall():
            print(f"  • Date : {row[0]} | CV Reçus en production : {row[1]}")

        # KPI 2 : Panier moyen de compétences (Tolérance de panne si table absente)
        print("\n KPI 2 : Panier moyen de compétences par profil :")
        try:
            cursor.execute("SELECT AVG(nombre_competences) FROM skills_analytics")
            panier_moyen = cursor.fetchone()[0]
            if panier_moyen is not None:
                print(f"  • Moyenne réelle des compétences extraites : {panier_moyen:.2f} par profil")
            else:
                print("  • Aucune donnée disponible dans 'skills_analytics' pour le moment.")
        except sqlite3.OperationalError:
            print("  • [INFO] : La table analytique 'skills_analytics' n'est pas encore initialisée par le module IA.")

        # KPI 3 : Utilisateurs intensifs (Bénéficie de idx_cv_user)
        print("\n KPI 3 : Alerte Utilisateurs Intensifs (> 5 documents) :")
        cursor.execute("""
            SELECT user_id, COUNT(*) AS volume
            FROM cv_analytics
            GROUP BY user_id
            HAVING volume > 5
        """)
        alertes = cursor.fetchall()
        if alertes:
            for row in alertes:
                print(f"  • ALERTE : L'utilisateur [{row[0]}] sur-sollicite l'application avec {row[1]} documents.")
        else:
            print("  • RAS : Aucun utilisateur n'a dépassé le quota limite de 5 documents.")

        print("="*50 + "\n")
        conn.close()

    def _generer_fausses_donnees_logs(self):
        """Génère un jeu de test intégrant volontairement des formats hétérogènes (ISO et FR)."""
        os.makedirs(os.path.dirname(LOG_FILE_PATH), exist_ok=True)
        with open(LOG_FILE_PATH, "w", encoding="utf-8") as f:
            f.write("2026-06-29 10:15:00 | USER_115 | cv_expert_dev.pdf | 1.8 Mo\n")
            f.write("29/06/2026 10:45:00 | USER_115 | cv_final_v2.docx | 2.2 Mo\n")  # Format FR -> Sera standardisé en ISO
            f.write("2026-06-29 11:00:00 | USER_402 | resume_system.pdf | 4.1 Mo\n")
            f.write("2026-06-29 11:30:00 | USER_301 | archive_full_load.zip | 14.5 Mo\n") # Fraude


if __name__ == "__main__":
    pipeline = LogPipeline()
    donnees_saines = pipeline.parser_et_auditer()
    pipeline.stocker_et_analyser(donnees_saines)