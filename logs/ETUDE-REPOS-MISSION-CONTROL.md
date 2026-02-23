# 🔬 ÉTUDE DES REPOS CLONÉS - Mission Control

**Date:** 22 février 2026  
**Repos étudiés:**
1. `Keeeeeeeks/opencode-dashboard` - Kanban & Task Management
2. `kunekune/mission-control-dashboard` - Next.js + Convex temps réel

---

## 📦 REPO 1: opencode-dashboard

### 🎯 Architecture globale

```
opencode-dashboard/
├── src/
│   ├── components/
│   │   ├── kanban/                 ⭐ Système Kanban complet
│   │   │   ├── KanbanBoard.tsx     # Board principal avec DnD
│   │   │   ├── KanbanColumn.tsx    # Colonnes (pending, in_progress...)
│   │   │   ├── KanbanCard.tsx      # Cartes draggables
│   │   │   ├── types.ts            # Interfaces TypeScript
│   │   │   ├── NewTicketModal.tsx  # Création de tâches
│   │   │   └── TaskDetailModal.tsx # Détails tâche
│   │   ├── agents/                 # Gestion agents
│   │   │   ├── AgentCard.tsx
│   │   │   ├── AgentPanel.tsx
│   │   │   └── AgentDetailModal.tsx
│   │   ├── analytics/              # Graphiques
│   │   │   ├── DonutChart.tsx
│   │   │   ├── BarChart.tsx
│   │   │   └── LineChart.tsx
│   │   └── auth/                   # Authentification
│   └── opencode-hook/              # Hooks personnalisés
├── package.json
└── ...
```

### ⭐ Système Kanban (À COPIER)

#### Types TypeScript (`types.ts`)
```typescript
export interface Todo {
  id: string;
  name?: string | null;
  content: string;
  status: 'pending' | 'in_progress' | 'blocked' | 'completed' | 'cancelled' | 'icebox';
  priority: 'high' | 'medium' | 'low';
  agent?: string | null;
  project?: string | null;
  parent_id?: string | null;
  comment_count?: number;
  session_id?: string | null;
  completed_at?: number | null;
  sprints?: Array<{ id: string; name: string }>;
  created_at: number;
  updated_at: number;
}

export interface KanbanBoardProps {
  todos: Todo[];
  activeSprintId?: string | null;
  onStatusChange: (id: string, newStatus: Todo['status']) => void;
  onSelectTodo?: (todo: Todo) => void;
  isLoading?: boolean;
}

export interface KanbanColumnProps {
  title: string;
  status: Todo['status'];
  todos: Todo[];
  onStatusChange: (id: string, newStatus: Todo['status']) => void;
  onSelectTodo?: (todo: Todo) => void;
  childTodosMap: Map<string, Todo[]>;
  expandedParents: Set<string>;
  onToggleExpand: (parentId: string) => void;
}
```

#### Tech Stack Drag & Drop
- **@dnd-kit/core** - Système de drag & drop moderne
- **@dnd-kit/sortable** - Tri des éléments
- **PointerSensor + KeyboardSensor** - Support souris + clavier

```typescript
// Extrait KanbanBoard.tsx
import {
  DndContext,
  DragOverlay,
  closestCorners,
  KeyboardSensor,
  PointerSensor,
  useSensor,
  useSensors,
  type DragEndEvent,
  type DragStartEvent,
} from '@dnd-kit/core';
import { sortableKeyboardCoordinates } from '@dnd-kit/sortable';

const columns: Todo['status'][] = [
  'pending',
  'in_progress', 
  'blocked',
  'completed',
  'icebox'
];

const sensors = useSensors(
  useSensor(PointerSensor, {
    activationConstraint: { distance: 8 },
  }),
  useSensor(KeyboardSensor, {
    coordinateGetter: sortableKeyboardCoordinates,
  })
);
```

### 📊 Système d'Analytics
- **DonutChart** - Distribution des tâches
- **BarChart** - Performance agents
- **LineChart** - Tendance temporelle
- **HorizontalBarChart** - Comparaisons

### 🔐 Authentification
- AuthGuard pour protéger les routes
- Intégration possible avec OAuth

---

## 📦 REPO 2: mission-control-dashboard

### 🎯 Architecture globale

```
mission-control-dashboard/
├── src/
│   ├── app/
│   │   ├── api/
│   │   │   ├── sessions/spawn/route.ts    # POST spawn agent
│   │   │   └── subagents/route.ts         # GET list / POST kill|steer
│   │   └── page.tsx                       # Dashboard principal
│   ├── components/
│   │   ├── team/
│   │   │   ├── TeamBoard.tsx              # Vue équipe
│   │   │   ├── OpenClawIntegration.ts     # Wrapper API
│   │   │   ├── AgentSessionList.tsx
│   │   │   └── TeamHierarchy.tsx
│   │   ├── dashboard/                     # Kanban board
│   │   ├── content/                       # Pipeline contenu
│   │   ├── calendar/                      # Calendrier
│   │   └── memory/                        # Système mémoire
│   └── types/
├── convex/                                ⭐ Backend temps réel
│   ├── schema.ts                          # Schéma DB
│   ├── team.ts                            # Gestion team
│   ├── seedTeam.ts                        # Données initiales
│   └── ...
├── package.json
└── README.md
```

### ⭐ Backend Convex (Temps Réel)

#### Schéma Database (`schema.ts`)
```typescript
// Extrait du schéma Convex
{
  team_members: defineTable({
    id: v.string(),
    name: v.string(),
    level: v.number(), // 1-5 hierarchy
    specialization: v.string(),
    cost_per_hour: v.number(),
    status: v.union(
      v.literal('active'),
      v.literal('busy'),
      v.literal('idle'),
      v.literal('maintenance')
    ),
    current_session_id: v.optional(v.string()),
    recent_sessions: v.array(v.string()),
    total_sessions: v.number(),
    success_rate: v.number(),
  }),
  
  agent_sessions: defineTable({
    id: v.string(),
    team_member_id: v.string(),
    taskTitle: v.string(),
    priority: v.union(
      v.literal('low'),
      v.literal('medium'),
      v.literal('high')
    ),
    status: v.union(
      v.literal('running'),
      v.literal('completed'),
      v.literal('failed'),
      v.literal('killed')
    ),
    started_at: v.number(),
    completed_at: v.optional(v.number()),
    cost: v.optional(v.number()),
  }),

  tasks: defineTable({
    id: v.string(),
    title: v.string(),
    status: v.union(
      v.literal('recurring'),
      v.literal('backlog'),
      v.literal('in_progress'),
      v.literal('review'),
      v.literal('done')
    ),
    priority: v.string(),
    assignee: v.optional(v.string()),
    project: v.optional(v.string()),
    due_date: v.optional(v.number()),
  }),

  scheduled_events: defineTable({
    id: v.string(),
    title: v.string(),
    type: v.union(
      v.literal('cron'),
      v.literal('task'),
      v.literal('meeting'),
      v.literal('deadline')
    ),
    scheduled_at: v.number(),
    recurrence: v.optional(v.string()),
  }),

  memory_documents: defineTable({
    id: v.string(),
    title: v.string(),
    content: v.string(),
    category: v.union(
      v.literal('personal'),
      v.literal('project'),
      v.literal('learning'),
      v.literal('reference'),
      v.literal('archived')
    ),
    tags: v.array(v.string()),
    created_at: v.number(),
    updated_at: v.number(),
  }),
}
```

### 🎯 5 Systèmes Clés

#### 1. **Task Management** (Kanban)
- 5 colonnes: Recurring, Backlog, In Progress, Review, Done
- Drag & drop entre colonnes
- Métriques temps réel

#### 2. **Content Pipeline**
- 6 étapes: Ideas → Scripting → Thumbnail → Filming → Editing → Published
- Gestion de fichiers
- Classification par type

#### 3. **Calendar System**
- Vue hebdomadaire
- Cron jobs en section "Always Running"
- Compte à rebours

#### 4. **Memory System**
- Recherche full-text
- Catégories: Personal, Project, Learning, Reference, Archived
- Système de tags

#### 5. **Team Structure**
- Hiérarchie 5 niveaux:
  - **Crown** (Lead) - Strategic oversight
  - **Scout** (Research) - Info gathering
  - **Builder** (Implementation) - Dev
  - **Writer** (Content) - Writing
  - **Monitor** (System) - Monitoring
  - **Analyst** (Data) - Analytics

### 🔌 API OpenClaw Intégrée

```typescript
// POST /api/sessions/spawn
{
  "agentId": "<team_member_id>",
  "taskTitle": "...",
  "priority": "medium"
}
// Response: { "sessionId": "...", "status": "running" }

// GET /api/subagents?action=list
// Returns all running sessions

// POST /api/subagents
{
  "action": "kill",
  "target": "<sessionId>"
}
// ou
{
  "action": "steer",
  "target": "<sessionId>",
  "message": "..."
}
```

---

## 🏗️ ARCHITECTURE RECOMMANDÉE POUR AGENTVIZ

### Option 1: Sans Backend (HTML/JS Simple)

```
AgentViz-v2/
├── index.html                    # Dashboard principal
├── css/
│   ├── kanban.css               # Styles Kanban
│   ├── dashboard.css            # Layout général
│   └── components.css           # Composants UI
├── js/
│   ├── kanban.js                # Logique Kanban + DnD
│   ├── agents.js                # Gestion agents
│   ├── live-feed.js             # Activity stream
│   ├── session-manager.js       # Sessions OpenClaw
│   └── cron-scheduler.js        # Visualisation crons
├── components/
│   ├── kanban-column.html       # Template colonne
│   ├── kanban-card.html         # Template carte
│   ├── agent-card.html          # Template agent
│   └── sidebar.html             # Navigation
└── data/
    └── sample-tasks.json        # Données exemple
```

#### Tech Stack Simple
- **SortableJS** - Drag & drop (plus simple que @dnd-kit)
- **Vanilla JavaScript** - Pas de framework
- **LocalStorage** - Persistence données
- **WebSocket** (optionnel) - Temps réel

### Option 2: Next.js + Convex (Avancé)

Reprendre exactement l'architecture de `kunekune` avec:
- **Next.js 14** + TypeScript
- **Convex** pour temps réel
- **TailwindCSS** pour styling
- **@dnd-kit** pour drag & drop

### Fichiers à Créer (Option 1 - Simple)

#### 1. `index.html` - Dashboard Principal
```html
<!DOCTYPE html>
<html>
<head>
  <title>AgentViz - Mission Control</title>
  <link rel="stylesheet" href="css/dashboard.css">
  <link rel="stylesheet" href="css/kanban.css">
</head>
<body>
  <div id="app">
    <aside class="sidebar">...</aside>
    <main class="main-content">
      <div id="kanban-board"></div>
      <div id="live-feed"></div>
      <div id="agent-panel"></div>
    </main>
  </div>
  <script src="js/kanban.js"></script>
  <script src="js/live-feed.js"></script>
  <script src="js/agents.js"></script>
</body>
</html>
```

#### 2. `js/kanban.js` - Système Kanban
```javascript
// Colonnes
const COLUMNS = [
  { id: 'backlog', title: 'Backlog', color: '#6b7280' },
  { id: 'todo', title: 'À faire', color: '#3b82f6' },
  { id: 'in_progress', title: 'En cours', color: '#f59e0b' },
  { id: 'blocked', title: 'Bloqué', color: '#ef4444' },
  { id: 'done', title: 'Terminé', color: '#10b981' }
];

// Créer une carte
function createTaskCard(task) {
  return `
    <div class="kanban-card" data-id="${task.id}" data-status="${task.status}">
      <div class="priority priority-${task.priority}"></div>
      <h4>${task.title}</h4>
      <div class="meta">
        <span class="agent">${task.agent}</span>
        <span class="project">${task.project}</span>
      </div>
    </div>
  `;
}

// Initialiser SortableJS pour le drag & drop
function initKanban() {
  COLUMNS.forEach(col => {
    new Sortable(document.getElementById(`col-${col.id}`), {
      group: 'kanban',
      animation: 150,
      onEnd: (evt) => {
        const taskId = evt.item.dataset.id;
        const newStatus = evt.to.dataset.status;
        updateTaskStatus(taskId, newStatus);
      }
    });
  });
}
```

#### 3. `js/agents.js` - Gestion Agents
```javascript
const AGENTS = [
  { id: 'builder', name: 'Builder', role: 'Dev', status: 'online' },
  { id: 'hunter', name: 'Hunter', role: 'Research', status: 'busy' },
  { id: 'neo', name: 'Neo', role: 'Backend', status: 'offline' },
  { id: 'madmen', name: 'Madmen', role: 'Marketing', status: 'online' }
];

function renderAgentPanel() {
  const panel = document.getElementById('agent-panel');
  panel.innerHTML = AGENTS.map(agent => `
    <div class="agent-card ${agent.status}" data-id="${agent.id}">
      <div class="status-dot ${agent.status}"></div>
      <div class="agent-info">
        <h4>${agent.name}</h4>
        <span class="role">${agent.role}</span>
      </div>
      <div class="actions">
        <button onclick="startAgent('${agent.id}')">▶</button>
        <button onclick="stopAgent('${agent.id}')">⏹</button>
      </div>
    </div>
  `).join('');
}
```

#### 4. `js/live-feed.js` - Activity Stream
```javascript
const feed = document.getElementById('live-feed');

function addActivity(message, type = 'info') {
  const entry = document.createElement('div');
  entry.className = `activity-entry ${type}`;
  entry.innerHTML = `
    <span class="timestamp">${new Date().toLocaleTimeString()}</span>
    <span class="message">${message}</span>
  `;
  feed.prepend(entry);
  
  // Garder seulement les 50 dernières entrées
  while (feed.children.length > 50) {
    feed.removeChild(feed.lastChild);
  }
}

// Simuler des activités
setInterval(() => {
  const activities = [
    'Agent Builder: Task completed',
    'Cron executed: nightly backup',
    'Agent Hunter: Found 5 leads',
    'Session started: neo',
  ];
  addActivity(activities[Math.floor(Math.random() * activities.length)]);
}, 5000);
```

---

## 📊 COMPARAISON DES DEUX APPROCHES

| Critère | Option 1 (Simple HTML/JS) | Option 2 (Next.js + Convex) |
|---------|---------------------------|----------------------------|
| **Complexité** | ⭐ Basse | ⭐⭐⭐ Haute |
| **Temps réel** | ❌ Poll ou WebSocket manuel | ✅ Convex natif |
| **Persistance** | LocalStorage | Base de données |
| **Multi-device** | ❌ Local uniquement | ✅ Sync cloud |
| **Coût** | Gratuit | Gratuit (Convex free tier) |
| **Temps dev** | 2-3 jours | 1-2 semaines |
| **Scalabilité** | Limitée | Élevée |

---

## 🎯 RECOMMANDATION

### Pour AgentViz Actuel (HTML statique existant)

**Option 1 - Simple HTML/JS:**
- Ajouter juste le système Kanban avec SortableJS
- Panel agents avec status
- Live feed basique
- **Coût:** 1 jour de dev

### Pour AgentViz v2.0 (Réécriture complète)

**Option 2 - Next.js + Convex:**
- Reprendre architecture `kunekune`
- Intégrer `agenda-24h.html` comme widget
- Ajouter village comme visualisation
- **Coût:** 1 semaine de dev

---

## 📦 DÉPENDANCES À INSTALLER

### Option 1 (Simple)
```bash
# Pas de build nécessaire
# Juste SortableJS via CDN
<script src="https://cdn.jsdelivr.net/npm/sortablejs@1.15.0/Sortable.min.js"></script>
```

### Option 2 (Next.js)
```bash
# Dépendances clés
cd mission-control-dashboard
npm install
# Déjà inclus: next, react, @dnd-kit, convex
```

---

*Étude complétée: 22 février 2026*
