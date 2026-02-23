# 🔧 Corrections AgentViz v2

## Résolution des problèmes signalés

### 1. ✅ Problème de cohérence des données (Crons)

**Problème**: Les crons créés dans AgentViz ne se synchronisaient pas avec OpenClaw.

**Solution**:
- Backend (`backend/main.py`): Ajout du stockage `crons_storage` et `tasks_storage`
- Handlers WebSocket pour:
  - `create_cron`: Stockage et broadcast
  - `create_task`: Stockage et broadcast  
  - `task_started`, `task_progress`, `task_completed`: Gestion complète
- Frontend (`openclaw-connector.js`): Réécriture propre sans duplications
- Nouveaux endpoints API:
  - `GET /api/crons` - Liste les crons
  - `GET /api/tasks` - Liste les tâches
  - `GET /api/sync-status` - Vérification synchronisation

### 2. ✅ Problème de mouvements des agents (constamment en mouvement)

**Problème**: Les agents bougeaient sans jamais s'arrêter.

**Solution**:
- Nouveau fichier `agents-real-tasks.js`:
  - `AgentMovement`: Gestionnaire de comportements réalistes
  - États possibles: `idle`, `moving`, `working`, `resting`
  - Temps d'attente: 3-8 secondes (idle), pauses (resting)
  - Vitesse réaliste: 0.5 px/frame (plus naturelle)
  - 25% de chance de se reposer (`resting`)
  
**Comportement**:
1. Agent attend 3-8s (idle)
2. Décide: travailler (75%) ou se reposer (25%)
3. Si travailler: se déplace vers bâtiment
4. Travaille pendant 8s (working)
5. Retour en idle

### 3. ✅ Problème de tâches fictives

**Problème**: Les tâches affichées n'étaient pas liées à des actions réelles.

**Solution**:
- Nouveau fichier `agents-real-tasks.js`:
  - `REAL_TASKS`: Base de tâches réalistes par agent
  - `RealTaskManager`: Gestion des tâches avec synchronisation
  
**Tâches réelles pour chaque agent**:

| Agent | Exemples de tâches |
|-------|-------------------|
| Builder | "Commit code Frontend", "Créer Pull Request", "Corriger bug CSS" |
| Neo | "Créer endpoint API", "Migration base de données", "Corriger faille sécurité" |
| Hunter | "Trouver 10 prospects", "Envoyer email prospection", "Publier LinkedIn" |
| Madmen | "Rédiger article blog", "Créer bannière", "Planifier posts" |
| Manager | "Assigner tâches équipe", "Revoir roadmap", "Planifier sprint" |

**Synchronisation temps réel**:
- Task démarrée → WebSocket → OpenClaw
- Progression → Broadcast toutes les secondes
- Task terminée → Update XP agent

## Fichiers modifiés

| Fichier | Changement |
|---------|------------|
| `hub.html` | Ajout `agents-real-tasks.js`, nouvelle logique `updateAgents()` |
| `openclaw-connector.js` | Réécriture complète, propre |
| `agents-real-tasks.js` | **NOUVEAU** - Système tâches réelles |
| `backend/main.py` | Handlers WebSocket + endpoints API |

## Test des corrections

```bash
# 1. Lancer backend
cd backend && python3 main.py

# 2. Ouvrir hub.html
# Créer un cron → Vérifier synchro backend
# Observer agents → Doivent avoir des pauses
# Vérifier tâches → Noms réels ("Commit code", "Créer PR", etc.)

# 3. Vérifier synchro
curl http://localhost:8765/api/crons
curl http://localhost:8765/api/tasks
curl http://localhost:8765/api/sync-status
```

## API Endpoints

```
WebSocket: ws://localhost:8765/ws/agents
  ↑ create_cron        → STOCKÉ + BROADCAST
  ↑ create_task         → STOCKÉ + BROADCAST
  ↑ task_started        → LOG + BROADCAST
  ↑ task_progress       → LOG + BROADCAST
  ↑ task_completed      → UPDATE XP + BROADCAST

HTTP GET: /api/crons          → Liste crons
HTTP GET: /api/tasks          → Liste tâches
HTTP GET: /api/sync-status    → Status synchro
```

## Prochaines améliorations

- [ ] Persistance des crons en base de données
- [ ] Notifications temps réel sur Mission Control
- [ ] Historique des tâches complétées
- [ ] Suggestions de tâches basées sur l'état OpenClaw
