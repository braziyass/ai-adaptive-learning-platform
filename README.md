# AI Adaptive Learning Platform

Plateforme d'apprentissage adaptatif fondée sur l'**IA générative textuelle** : un LLM (Qwen via Groq), encadré par une architecture **RAG** (PyMuPDF, embeddings, FAISS), génère automatiquement en français des leçons, des quiz, des tests de positionnement et des tests de validation à partir des supports de cours PDF. Chaque étudiant est positionné sur l'un des 4 niveaux puis progresse en réussissant les tests de validation.

Projet du module *Intelligence Artificielle Générative Textuelle*, EMSI, 5ᵉ année, filière AISDR (2025 – 2026).

**Démo en ligne :** https://ai-learning-labrazi.onrender.com  
_Hébergement gratuit : le premier chargement peut prendre environ une minute le temps que le serveur se réveille._

### Comptes de démonstration

Essayez l'application sur **https://ai-learning-labrazi.onrender.com** avec l'un de ces comptes publics :

| Rôle | E-mail | Mot de passe |
|---|---|---|
| Administrateur | `admin@gmail.com` | `password` |
| Enseignant | `teacher@gmail.com` | `password` |
| Étudiant | `student@gmail.com` | `password` |

Ils sont créés automatiquement au démarrage de l'API (`backend/scripts/create_admin.py`, désactivable avec `SEED_DEMO_ACCOUNTS=false`) et sont aussi affichés sur la page de connexion.

[![Deploy to Render](https://render.com/images/deploy-to-render-button.svg)](https://render.com/deploy?repo=https://github.com/braziyass/ai-adaptive-learning-platform-v2)

![Page d'accueil](docs/screenshots/01-accueil.jpg)

## Fonctionnalités

- **Génération par IA** de leçons, quiz, tests de positionnement et de validation, en français, avec sortie JSON validée avant stockage.
- **RAG** : import de PDF, extraction, découpage avec chevauchement, embeddings, index FAISS et récupération des 5 passages les plus pertinents. Les passages sources sont conservés avec chaque contenu généré.
- **Parcours adaptatif** : test de positionnement (niveaux 1 à 4), 10 points par bonne réponse, montée de niveau avec 80 % au test de validation (+50 points).
- **Trois espaces** : administrateur, enseignant et étudiant.
- **Sécurité** : JWT avec jetons de rafraîchissement, rôles, isolation multi-organisation, limitation de débit, journal d'audit.

## Captures d'écran

| Administrateur | Génération par IA |
|---|---|
| ![Gestion des utilisateurs](docs/screenshots/02-admin-utilisateurs.jpg) | ![Import de PDF et génération](docs/screenshots/04-admin-generation-ia.jpg) |
| ![Administration](docs/screenshots/03-admin-2.jpg) | ![Administration](docs/screenshots/05-admin-4.jpg) |

| Étudiant | |
|---|---|
| ![Tableau de bord étudiant](docs/screenshots/06-etudiant-tableau-de-bord.jpg) | ![Leçons](docs/screenshots/07-etudiant-lecons.jpg) |
| ![Espace étudiant](docs/screenshots/08-etudiant-3.jpg) | ![Espace étudiant](docs/screenshots/09-etudiant-4.jpg) |
| ![Espace étudiant](docs/screenshots/10-etudiant-5.jpg) | |

| Enseignant | |
|---|---|
| ![Suivi des étudiants](docs/screenshots/11-enseignant-suivi.jpg) | ![Espace enseignant](docs/screenshots/12-enseignant-2.jpg) |

## Architecture

| Composant | Technologies |
|---|---|
| Backend | Python 3.11, FastAPI, SQLAlchemy 2 (async), Alembic, PostgreSQL |
| IA générative | API Groq (compatible OpenAI), modèle `qwen/qwen3.8-27b`, température 0.2 |
| RAG | PyMuPDF, chunking 1200 mots / 180 de chevauchement, embeddings 1536-d, FAISS `IndexFlatIP` |
| Frontend | React 18, TypeScript, Vite, Tailwind CSS, TanStack Query, react-i18next |

Le pipeline : requête → récupération des passages (FAISS) → prompt (rôle, consigne, schéma JSON, passages) → LLM → analyse et validation du JSON → stockage en base avec les sources.

Le rapport complet et la présentation de soutenance sont dans [`docs/rapport_ia_generative`](docs/rapport_ia_generative).

## Lancer en local

```bash
docker compose up -d                       # PostgreSQL

cd backend
python3.11 -m venv .venv && source .venv/bin/activate
pip install -e .
cp .env.example .env                       # renseigner GROQ_API_KEY et JWT_SECRET_KEY
alembic upgrade head
python scripts/create_admin.py             # admin@example.com / adminpass123 (ADMIN_EMAIL / ADMIN_PASSWORD) + les comptes de démonstration
uvicorn app.main:app --reload

cd ../frontend
npm install
npm run dev                                # http://localhost:3000
```

## Déploiement

Le fichier [`render.yaml`](render.yaml) décrit tout le déploiement sur [Render](https://render.com) (offre gratuite) : la base PostgreSQL, l'API et le site web.

1. Cliquez sur le bouton **Deploy to Render** ci-dessus et connectez votre compte GitHub.
2. Renseignez `GROQ_API_KEY` (clé à créer sur [console.groq.com](https://console.groq.com)), `ADMIN_EMAIL` et `ADMIN_PASSWORD`.
3. À la fin du déploiement, l'application est disponible à l'adresse du service `ai-learning-labrazi` (ici : https://ai-learning-labrazi.onrender.com, API : https://ai-learning-api-labrazi.onrender.com/docs).

## Auteurs

- **Mohammed Yassine Labrazi** — [LinkedIn](https://www.linkedin.com/in/mohammed-yassine-labrazi-a83022177/) · [labrazimohammedyassine90@gmail.com](mailto:labrazimohammedyassine90@gmail.com)
- **Mohammed Ben-Azza**
- **Abdeljalil Achalhi**
