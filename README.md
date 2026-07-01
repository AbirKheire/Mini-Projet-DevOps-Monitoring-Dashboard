# DevOps Monitoring Dashboard — MVP

Dashboard de monitoring composé de deux services :

- **API FastAPI** (`api/`) : expose les métriques système (CPU, RAM, disque) et gère une liste de serveurs surveillés avec health-check.
- **Dashboard Streamlit** (`dashboard/`) : affiche ces métriques en temps réel et permet d'ajouter/supprimer des serveurs.

## Installation

```bash
python -m venv venv
source venv/bin/activate   # Windows : venv\Scripts\activate
pip install -r requirements.txt
```

## Lancer le projet

Terminal 1 — l'API :
```bash
uvicorn api.main:app --reload --port 8000
```
Doc interactive : http://localhost:8000/docs

Terminal 2 — le dashboard (API déjà lancée) :
```bash
streamlit run dashboard/app.py
```
Dashboard visible sur http://localhost:8501

La clé API par défaut (pour ajouter/supprimer un serveur) est `dev-secret-key`.

## Lancer les tests

```bash
pytest tests/ -v
```

## Structure

```
devops-monitor/
├── api/            # backend FastAPI (routes, métriques, auth, health-check)
├── dashboard/      # frontend Streamlit
├── tests/          # tests pytest
└── requirements.txt
```