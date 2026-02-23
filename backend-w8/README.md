# AgentViz Backend W8

Backend Express.js avec PostgreSQL pour AgentViz.

## 🚀 Quick Start

### Prérequis

- Node.js ≥ 20
- PostgreSQL ≥ 15
- npm ou yarn

### Installation

```bash
cd backend-w8
npm install
```

### Configuration

```bash
cp .env.example .env
# Éditez .env avec vos paramètres
```

### Démarrage

```bash
# Mode développement
npm run dev

# Mode production
npm start

# Tests
npm test
```

## 🐳 Docker

### Build Local

```bash
# Build l'image
docker build -t agentviz-backend:latest .

# Run avec variables d'environnement
docker run -p 3000:3000 \
  -e DB_HOST=host.docker.internal \
  -e DB_PASSWORD=votre_mot_de_passe \
  agentviz-backend:latest
```

### Docker Compose (Recommandé)

À la racine du projet :

```bash
# Démarrer tous les services
docker-compose up -d

# Voir les logs
docker-compose logs -f

# Arrêter
docker-compose down

# Supprimer les volumes (⚠️ perte de données)
docker-compose down -v
```

### Structure Docker

```
┌─────────────────┐
│   Frontend      │
│   Port: 3001    │
└────────┬────────┘
         │
┌────────▼────────┐
│   Backend       │
│   Port: 3000    │
└────────┬────────┘
         │
┌────────▼────────┐
│   PostgreSQL    │
│   Port: 5432    │
└─────────────────┘
```

## 📚 API Endpoints

### Base URL
```
http://localhost:3000/api
```

### Agents
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/agents` | Liste tous les agents |
| GET | `/api/agents/:agentId` | Détails d'un agent |
| POST | `/api/agents` | Créer un agent |
| PATCH | `/api/agents/:agentId` | Modifier un agent |
| DELETE | `/api/agents/:agentId` | Supprimer un agent |
| POST | `/api/agents/:agentId/xp` | Ajouter XP |

### Tasks
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/tasks` | Liste les tâches |
| POST | `/api/tasks` | Créer une tâche |
| PATCH | `/api/tasks/:id/progress` | Mettre à jour progression |

### Health
| Méthode | Endpoint | Description |
|---------|----------|-------------|
| GET | `/api/health` | Health check complet |
| GET | `/api/health/live` | Liveness probe |
| GET | `/api/health/ready` | Readiness probe |
| GET | `/api/health/metrics` | Prometheus metrics |

### WebSocket
```
ws://localhost:3000/ws
```

## 🧪 Tests

```bash
# Run all tests
npm test

# Run with coverage
npm run test -- --coverage

# Watch mode
npm run test -- --watch
```

## 📁 Structure

```
backend-w8/
├── src/
│   ├── config/         # DB config, env
│   ├── controllers/    # Route handlers
│   ├── middleware/     # Auth, validation
│   ├── models/         # Sequelize models
│   ├── routes/         # API routes
│   ├── services/       # WebSocket, utils
│   └── server.js       # Entry point
├── tests/              # Jest tests
├── .env.example        # Env template
├── Dockerfile          # Multi-stage build
└── package.json
```

## 🏥 Health Checks

Le backend expose plusieurs endpoints de santé :

```bash
# Vérifier le statut
curl http://localhost:3000/api/health

# Vérifier les métriques
curl http://localhost:3000/api/health/metrics

# Test base de données
curl http://localhost:3000/api/health/ready
```

## 📝 Variables d'Environnement

| Variable | Description | Défaut |
|----------|-------------|--------|
| `PORT` | Port du serveur | 3000 |
| `NODE_ENV` | Environnement | development |
| `DB_HOST` | Hôte PostgreSQL | localhost |
| `DB_PORT` | Port PostgreSQL | 5432 |
| `DB_NAME` | Nom de la base | agentviz |
| `DB_USER` | Utilisateur DB | agentviz |
| `DB_PASSWORD` | Mot de passe DB | agentviz123 |
| `FRONTEND_URL` | URL frontend (CORS) | http://localhost:3001 |
| `JWT_SECRET` | Clé JWT | change-me |

## 🚨 Troubleshooting

### Erreur de connexion PostgreSQL

```bash
# Vérifier les logs
docker-compose logs postgres

# Restart le service
docker-compose restart postgres

# Accéder au conteneur
docker-compose exec postgres psql -U agentviz -d agentviz
```

### Port déjà utilisé

```bash
# Libérer le port
sudo lsof -ti:3000 | xargs kill -9

# Ou changer le port dans .env
PORT=3001
```

## 📄 License

MIT
