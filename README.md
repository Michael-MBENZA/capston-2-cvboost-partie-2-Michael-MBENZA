# Projet-CVBoost-Module-2
## 🏗️ Note d'Architecture : Pourquoi une approche par "Scripts Indépendants" ?

Félicitations à tous pour avoir validé la **Phase 1** et stabilisé les fondations web (MVP Flask) de notre plateforme **CVBoost** ! 

Pour cette **Phase 2 (Data Pipeline & Analytics)**, l'équipe technique de la startup **TalentIA** a pris une décision d'architecture cruciale et très courante dans le monde professionnel : **le découplage technologique**.

Vous remarquerez que pour ce module, vous n'allez pas modifier le code de votre application Web Flask. À la place, vous allez développer une série de **scripts Python indépendants (standalone)** dans le dossier `src/`. 

### 💡 Pourquoi ce choix ?

1. **Performance & Isolation (Production vs Data) :** Dans la vraie vie d'une entreprise, une pipeline de données effectue des tâches lourdes (Scraping de milliers de pages, calculs statistiques massifs avec Pandas, requêtes SQL analytiques). Si on exécutait ces scripts directement sur le serveur web en même temps qu'un utilisateur navigue, le site ralentirait ou crasherait. Isoler la pipeline protège l'expérience utilisateur.
2. **Focus Métier (Data Engineering) :** Ce découplage vous permet de vous concentrer à 100 % sur la qualité du code, la robustesse de vos algorithmes, la consommation résiliente d'APIs et le nettoyage de données (*Data Preprocessing*), sans perdre de temps à déboguer des problèmes d'interfaces graphiques ou de routes web.
3. **Philosophie G.I.G.O (Garbage In, Garbage Out) :** Votre unique priorité dans ce module est de vous assurer que la donnée qui entre "sale" ressort "parfaitement propre" sous forme de base de données analytique ou de fichier CSV prêt pour l'IA.

### 🔮 Quelle est la suite pour notre Fil Rouge ?

Ne perdez pas de vue l'objectif global : **ce projet reste votre fil rouge**. 

Lors du **Module 3**, lorsque nous aborderons la véritable injection de l'Intelligence Artificielle, nous reprendrons les scripts robustes que vous aurez développés cette semaine pour les encapsuler sous forme de fonctions ou de tâches de fond directement connectées à votre application Flask. 

**Votre mission actuelle :** Créez des scripts autonomes, solides, documentés et capables de gérer les erreurs réseau ou les anomalies de données sans jamais planter. 

Bon code à tous !
