# 🧪 Test E2E — AgentViz

## 📋 Prérequis

### 1. Infrastructure
- [ ] Backend lancé (`python3 backend/main.py`)
- [ ] WebSocket accessible (`ws://localhost:8765`)
- [ ] Navigateur Chrome/Chromium/Firefox
- [ ] Console développeur ouverte (F12)

### 2. URLs à tester
```
http://localhost:8765/api/health     → Health check API
http://localhost:8765/api/agents     → Liste agents
file:///home/nadir/openclaw-projet2-Agentviz/hub.html              → Village
file:///home/nadir/openclaw-projet2-Agentviz/mission-control.html → Mission Control
file:///home/nadir/openclaw-projet2-Agentviz/projects-board.html  → Kanban
file:///home/nadir/openclaw-projet2-Agentviz/agenda-24h.html      → Agenda
```

---

## 🎯 Scénarios de Test

### Test 1 — Navigation complète
```gherkin
Given Je suis sur hub.html
When Je clique sur le ☰ menu
Then Le menu s'ouvre avec 5 liens
When Je clique sur "Mission Control"
Then Je suis redirigé vers mission-control.html
When Je clique sur ☰ puis "Projets"
Then Je suis sur projects-board.html
```

### Test 2 — WebSocket Mission Control
```gherkin
Given Je suis sur mission-control.html
When J'attends 2 secondes
Then Le statut affiche "CONNECTED" vert
And La latence s'affiche en ms
And Les agents apparaissent avec leur progression
When J'attends 30 secondes
Then Le heartbeat est visible dans les logs
```

### Test 3 — Drag & Drop Kanban
```gherkin
Given Je suis sur projects-board.html
And Je vois une tâche en "À faire"
When Je drag la tâche vers "En cours"
Then La tâche apparaît dans "En cours"
And Le compteur "En cours" augmente de 1
```

### Test 4 — Agenda Drag Cron
```gherkin
Given Je suis sur agenda-24h.html
And Je vois un cron à 9h00 pour Builder
When Je drag le cron vers 10h00
Then Le cron est à 10h00
And L'heure affichée est mise à jour
```

### Test 5 — Village Animation
```gherkin
Given Je suis sur hub.html
When J'attends 10 secondes
Then Les agents ont bougé
And Les chat bubbles apparaissent
When Je clique sur un bâtiment
Then L'agent plus proche s'y dirige
```

### Test 6 — API Health
```bash
curl http://localhost:8765/api/health
curl http://localhost:8765/api/agents
```
→ Doit retourner JSON 200 OK

---

## 🐛 Liste des bugs potentiels à vérifier

| Bug | Test | Fix attendu |
|-----|------|-------------|
| Menu ne ferme pas | Clic sur overlay | ✅ Corrigé |
| Scroll horizontal | Sur mobile | ✅ Media queries ajoutés |
| WebSocket déconnecte | Attendre 2min | ✅ Reconnexion auto |
| Latence élevée | > 100ms | Optimisé |
| Animations lag | Vieux PC | Limité à 30fps |
| Padding menu | Mobile < 768px | ✅ Corrigé |

---

## 📊 Métriques E2E

| Indicateur | Cible | Outil |
|------------|-------|-------|
| Lighthouse Score | > 90 | DevTools |
| Time to Interactive | < 3s | DevTools |
| WebSocket latency | < 50ms | Mission Control |
| FPS Village | > 30fps | DevTools |
| Aucune erreur console | 0 | DevTools |

---

## 🚀 Commandes de test rapide

```bash
# 1. Health check
curl -s http://localhost:8765/api/health | jq

# 2. Liste agents
curl -s http://localhost:8765/api/agents | jq

# 3. Ouvrir toutes les pages
for page in hub.html mission-control.html projects-board.html agenda-24h.html; do
  google-chrome --new-tab "file:///home/nadir/openclaw-projet2-Agentviz/$page" &
done

# 4. Logs backend
tail -f /home/nadir/openclaw-projet2-Agentviz/sprint-cron.log
```

---

## ✅ Validation finale

Avant 13h, vérifier :
- [ ] Backend tourne (ps aux | grep uvicorn)
- [ ] WebSocket connecté (Mission Control vert)
- [ ] Navigation fluide (clic menu OK)
- [ ] Drag & drop fonctionne (Kanban + Agenda)
- [ ] Pas d'erreur console (F12 → Console)

---

**Statut:** 🟢 Prêt pour E2E
