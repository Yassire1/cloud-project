# Résumé du Projet - Explicateur d'Ordonnance Médicale

## Résumé Exécutif

Une application cloud-native de microservices qui aide les patients à comprendre leurs prescriptions médicales en téléchargeant des images ou des PDF et en recevant des explications simples générées par l'IA.

## Problème Commercial

**Défi** : Les prescriptions médicales contiennent une terminologie complexe que les patients ont du mal à comprendre, entraînant :
- Des erreurs de médication
- Le non-respect du traitement
- Des visites médicales inutiles pour des clarifications

**Solution** : Une application web alimentée par l'IA qui :
- Accepte les téléchargements d'ordonnances (PDF/Images)
- Extrait les informations médicales
- Fournit des explications simples et adaptées aux patients
- Assure la confidentialité avec une suppression automatique (rétention d'une heure)

## Architecture Technique

### Conception de Haut Niveau

```
┌─────────────┐
│   Patient   │
└──────┬──────┘
       │ (Navigateur)
       ↓
┌─────────────────┐
│   Frontend      │ (HTML/CSS/JS sur Azure Static Web Apps)
│   Port: 3000    │
└──────┬──────────┘
       │ (HTTPS)
       ↓
┌─────────────────┐
│   Service API   │ (FastAPI sur Azure Container Apps)
│   Port: 8000    │ • Authentification (JWT)
│                 │ • Orchestration de téléchargement de fichiers
│                 │ • Intégration Azure Blob Storage
└──────┬──────────┘
       │ (HTTP)
       ├─→ Azure Blob Storage (Stockage de fichiers avec TTL de 1 heure)
       │
       ↓
┌─────────────────┐
│   Service IA    │ (FastAPI sur Azure Container Apps)
│   Port: 8001    │ • Extraction de texte PDF (PyPDF)
│                 │ • Traitement d'image (PyMuPDF)
│                 │ • Intégration LLM
└──────┬──────────┘
       │ (HTTPS)
       ↓
┌─────────────────┐
│  Azure OpenAI   │ GPT-4o avec Vision
│  (GPT-4o)       │ • Compréhension de texte
│                 │ • Analyse d'image
│                 │ • Génération d'explications
└─────────────────┘
```

### Détail des Microservices

#### 1. Service Frontend
- **Technologie** : JavaScript pur, HTML5, CSS3
- **Hébergement** : Azure Static Web Apps (ou conteneur Nginx)
- **Responsabilités** :
  - Interface utilisateur d'authentification
  - Interface de téléchargement de fichiers
  - Affichage des résultats
- **Fonctionnalités Clés** :
  - Téléchargement par glisser-déposer
  - Design adaptatif (Responsive)
  - Authentification basée sur les jetons

#### 2. Service API (Orchestrateur)
- **Technologie** : Python 3.11, FastAPI
- **Hébergement** : Azure Container Apps
- **Responsabilités** :
  - Authentification des utilisateurs (JWT)
  - Validation du téléchargement de fichiers
  - Intégration Azure Blob Storage
  - Routage des demandes vers le service IA
- **Points de Terminaison (Endpoints)** :
  - `POST /token` - Connexion utilisateur
  - `POST /upload` - Téléchargement de fichier
  - `GET /health` - Vérification de l'état de santé

#### 3. Service IA (Processeur)
- **Technologie** : Python 3.11, FastAPI
- **Hébergement** : Azure Container Apps
- **Responsabilités** :
  - Extraction de texte PDF
  - Prétraitement d'image
  - Ingénierie des invites (Prompt Engineering) LLM
  - Formatage des réponses
- **Bibliothèques** :
  - `pypdf` - Extraction de texte PDF
  - `pymupdf` - Conversion PDF en image
  - `openai` - SDK Azure OpenAI
- **Points de Terminaison (Endpoints)** :
  - `POST /extract-and-explain` - Traitement principal
  - `GET /health` - Vérification de l'état de santé

### Flux de Données

1. **Flux de Téléchargement** :
   ```
   Utilisateur → Frontend → Service API → Azure Blob Storage
                                        ↓
                                 Générer URL SAS (expiration 2 heures)
                                        ↓
                                 Service IA ← URL
                                        ↓
                                 Azure OpenAI
                                        ↓
                                 Réponse → API → Frontend → Utilisateur
   ```

2. **Flux de Nettoyage** :
   ```
   Tâche Planifiée (toutes les 30 min)
         ↓
   Interroger Blob Storage pour fichiers > 1 heure
         ↓
   Supprimer les blobs expirés
   ```

## Services Azure Utilisés

| Service | Objectif | Configuration |
|---------|----------|---------------|
| **Resource Group** | Conteneur logique | `ordonnance-rg` |
| **Container Apps** | Hébergement de microservices | 3 apps (API, IA, Frontend) |
| **Container Registry** | Stockage d'images Docker | `cloudprojectacr` |
| **Blob Storage** | Stockage de fichiers | LRS, Conteneur privé |
| **Azure OpenAI** | Traitement IA | Déploiement GPT-4o |
| **Application Insights** | Surveillance (optionnel) | Télémétrie |

## Implémentation de la Sécurité

### Authentification
- **Méthode** : OAuth2 avec jetons JWT
- **Flux** : Nom d'utilisateur/mot de passe → Jeton JWT → Authentification Bearer
- **Expiration** : 60 minutes
- **Algorithme** : HS256

### Autorisation
- **Modèle** : Contrôle d'accès basé sur les jetons
- **Points de terminaison protégés** : `/upload`, `/me`
- **Points de terminaison publics** : `/token`, `/health`

### Confidentialité des Données
- **Téléchargement** : Chiffré en transit (HTTPS)
- **Stockage** : Conteneur privé (pas d'accès public)
- **Jetons SAS** : Expiration de 2 heures pour le traitement
- **Rétention** : Suppression automatique après 1 heure
- **Conformité** : Prêt pour le RGPD (rétention configurable)

### Gestion des Secrets
- **Local** : Fichiers `.env` (ignorés par git)
- **Production** : Azure Key Vault (recommandé)
- **Variables d'environnement** : Injectées à l'exécution

## Évolutivité & Fiabilité

### Évolutivité Horizontale
- **Container Apps** : Mise à l'échelle automatique basée sur les requêtes HTTP
- **Configuration** : Min 1, Max 10 répliques par service

### Résilience
- **Vérifications de santé** : Points de terminaison `/health` sur tous les services
- **Nouvelles tentatives** : Logique de réessai du client HTTP
- **Délais d'attente** : Délai d'attente de 60 secondes pour le traitement IA

### Optimisation des Performances
- **Traitement asynchrone** : Points de terminaison FastAPI asynchrones
- **Regroupement de connexions** : Réutilisation du client HTTP
- **Mise en cache** : Actifs statiques mis en cache par Nginx

## Optimisation des Coûts

### Développement
- **Local** : Docker Compose (gratuit)
- **Azure** : Éligibilité au niveau gratuit

### Estimation de Production (par mois)
| Composant | Coût |
|-----------|------|
| Container Apps (3 × 0.5 vCPU) | ~$30 |
| Storage Account (100GB, 1000 ops) | ~$2 |
| Container Registry (Basic) | ~$5 |
| Azure OpenAI (1M jetons) | ~$10-20 |
| **Total** | **~$50/mois** |

**Azure pour les Étudiants** : Crédit de 200 $ couvre 4 mois

## Pipeline de Déploiement

### CI/CD (GitHub Actions)

```yaml
1. Push Code → GitHub
2. Construire les images Docker
3. Pousser vers Azure Container Registry
4. Déployer sur Container Apps
5. Exécuter les vérifications de santé
6. Notifier l'équipe
```

### Environnements
- **Développement** : Docker Compose local
- **Staging** : Azure Container Apps (slot de staging)
- **Production** : Azure Container Apps (slot de production)

## Surveillance & Observabilité

### Métriques
- Nombre de requêtes
- Temps de réponse (p50, p95, p99)
- Taux d'erreur
- Utilisation des jetons (OpenAI)

### Journalisation
- **Format** : Journaux structurés JSON
- **Destination** : Journaux Container Apps → Application Insights
- **Rétention** : 30 jours

### Alertes
- Temps de réponse API > 5s
- Taux d'erreur > 5%
- Quota de stockage > 80%

## Stratégie de Test

### Tests Unitaires
- Logique des points de terminaison API
- Fonctions d'authentification
- Méthodes du client de stockage

### Tests d'Intégration
- Flux de téléchargement de bout en bout
- Communication avec le service IA
- Opérations Azure Storage

### Tests Manuels
- Compatibilité des navigateurs
- Validation des formats de fichiers
- Gestion des erreurs

## Limitations Connues

1. **Taille de Fichier** : Limite de 10Mo (validation frontend)
2. **Utilisateurs Simultanés** : ~50 simultanés (mise à l'échelle des conteneurs nécessaire pour plus)
3. **Support Linguistique** : Anglais uniquement (limitation du modèle)
4. **Avertissement Médical** : Outil éducatif, pas un avis médical
5. **Limitations de Vision** : L'écriture manuscrite peut être difficile pour GPT-4o

## Améliorations Futures

### Phase 2 (Post-MVP)
- [ ] Support multilingue
- [ ] Comptes utilisateurs avec historique
- [ ] Intégration de base de données de médicaments
- [ ] Application mobile (React Native)
- [ ] Explication vocale (synthèse vocale)

### Phase 3 (Avancé)
- [ ] Vérification de la validité de l'ordonnance
- [ ] Avertissements d'interaction médicamenteuse
- [ ] Localisateur de pharmacie
- [ ] Messagerie avec le médecin

## Métriques de Succès

### Métriques Utilisateurs
- Taux de succès de téléchargement > 95%
- Temps moyen d'explication < 10s
- Score de satisfaction utilisateur > 4/5

### Métriques Techniques
- Disponibilité de l'API > 99.9%
- Temps de réponse moyen < 2s
- Zéro violation de données

### Métriques Commerciales
- Réduire les visites de clarification chez le médecin de 30%
- Améliorer l'observance des médicaments de 20%

## Équipe & Rôles

- **Chef de Projet** : Architecture & déploiement
- **Développeur Backend** : Services API & IA
- **Développeur Frontend** : UI/UX
- **Ingénieur DevOps** : CI/CD & surveillance

## Chronologie

- **Semaine 1** : Développement local & tests
- **Semaine 2** : Configuration de l'infrastructure Azure
- **Semaine 3** : Déploiement & intégration
- **Semaine 4** : Tests & documentation
- **Démo** : Présentation de 4 heures

## Documentation

- [README](../README.md) - Aperçu du projet
- [Quick Start](quickstart.md) - Configuration locale
- [Prérequis Azure](PREREQUISITES.md) - Exigences
- [Guide de Configuration Portail](PORTAL_SETUP_GUIDE.md) - Déploiement manuel
- [Guide de Test](TESTING.md) - Procédures de test
- [Script de Démo](demo-script.md) - Guide de présentation

## Structure du Répertoire

```
cloud_project/
├── .github/
│   └── workflows/         # Pipelines CI/CD
├── services/
│   ├── api/              # Orchestrateur API
│   │   ├── main.py
│   │   ├── auth.py
│   │   ├── storage.py
│   │   ├── Dockerfile
│   │   └── requirements.txt
│   └── ai/               # Processeur IA
│       ├── main.py
│       ├── extraction.py
│       ├── llm_client.py
│       ├── Dockerfile
│       └── requirements.txt
├── frontend/             # Interface Web
│   ├── index.html
│   ├── app.js
│   ├── styles.css
│   ├── Dockerfile
│   └── nginx.conf
├── docs/                 # Documentation
├── infra/               # Modèles Azure (optionnel)
├── docker-compose.yml   # Développement local
└── README.md
```

## Conclusion

Ce projet démontre :
- ✅ **Architecture cloud-native** (Services Azure PaaS)
- ✅ **Conception de microservices** (séparation des préoccupations)
- ✅ **DevOps moderne** (conteneurs, CI/CD)
- ✅ **Intégration de l'IA** (Azure OpenAI, GPT-4o Vision)
- ✅ **Meilleures pratiques de sécurité** (JWT, gestion des secrets)
- ✅ **Confidentialité des données** (suppression automatique, prêt pour le RGPD)

**Prêt pour la production** : Avec des ajustements mineurs (Key Vault, domaine personnalisé, WAF), cela peut servir de vrais utilisateurs.

---

**Contact** : [Votre Équipe]  
**Dernière Mise à Jour** : Février 2026
