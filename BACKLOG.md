# BACKLOG AgentViz

## 🔴 Bugs P1 - BLOCKING → ✅ CORRIGÉS

| ID | Bug | Statut | Commit |
|----|-----|--------|--------|
| ~~B-001~~ | ~~Module `httpx` manquant~~ | ✅ **CORRIGÉ** | requirements.txt mis à jour |
| ~~B-002~~ | ~~Inconsistance agents (5→7)~~ | ✅ **CORRIGÉ** | Backend a les 7 agents |
| ~~B-003~~ | ~~DeprecationWarning FastAPI~~ | ✅ **CORRIGÉ** | Migration `lifespan` |

**Note:** Tous les bugs P1 corrigés dans les commits récents.

---

## 🟡 Améliorations P2 - HIGH

| ID | Amélioration | Statut | Détails |
|----|--------------|--------|---------|
| ~~I-001~~ | ~~requirements.txt~~ | ✅ **COMPLET** | Avec `httpx>=0.25.0` |
| ~~I-002~~ | ~~Makefile complet~~ | ✅ **COMPLET** | Targets `install`, `dev`, `test`, `lint`, `config-check` |
| ~~I-003~~ | ~~Tests frontend Playwright/Jest~~ | ✅ **COMPLET** | Jest + Testing Library + Playwright E2E |
| ~~I-004~~ | ~~CI GitHub Actions valide~~ | ✅ **COMPLET** | Workflow complet: backend, frontend, e2e, lint |
| ~~I-005~~ | ~~Documentation API Swagger~~ | ✅ **COMPLET** |Descriptions + tags sur tous les endpoints |

---

## 🟢 Améliorations P3 - LOW

| ID | Amélioration | Priorité |
|----|--------------|----------|
| I-006 | **Tests API avec serveur** - Exécuter test_api.py avec backend démarré | P3 |
| I-007 | **README.md complet** - Corriger commandes obsolètes | P3 |
| I-008 | **Icônes différenciées** - `hunter` 🎯 vs `main` 🎯 doublon | P3 |
| I-009 | **Docker Compose** - Configuration complète avec Ollama | P3 |
| I-010 | **Monitoring** - Métriques et health checks avancés | P3 |

---

## Historique - Corrections

### 2026-02-23: Tests Cron par Neo
- ✅ **Tests unitaires**: 16/16 PASS (100%)
- ✅ **Validation JSON**: agents.json + agents_status.json valides
- ✅ **Compilation syntaxe**: Aucune erreur détectée
- ✅ **Dépendances**: requirements.txt complet
- 🟡 **Tests API**: En attente (requiert serveur)
- 🟡 **Tests frontend**: Non implémentés

### 2026-02-23: Corrections P1 par Builder (historique)
- ✅ B-001: httpx présent dans requirements.txt
- ✅ B-002: 7 agents complets
- ✅ B-003: Migration `lifespan` handlers
- ✅ I-002: Makefile complet
- ✅ I-004: CI GitHub Actions corrigé (paths)

---

## Notes Techniques

### Configuration
- **Backend:** `backend/main.py` (port 8765)
- **Tests:** `tests/test_agents.py` (16 tests OK)

### Commandes Utiles
```bash
cd /home/nadir/openclaw-projet2-Agentviz
make config-check    # Valider JSON
make test            # Lancer tous les tests
make lint            # Vérifier syntaxe
make dev             # Démarrer serveur
```

### Agents Configurés (7)
1. main 🎯 | 2. builder 👷 | 3. neo 🛠️ | 4. hunter 🎯 | 5. madmen 📢 | 6. architect 🏗️ | 7. vision 👁️

---

**Dernière mise à jour:** 2026-02-23 05:00 CET | Source: Test Cron Neo
