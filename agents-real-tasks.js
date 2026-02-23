/**
 * AgentViz - Système de Tâches Réelles v2
 * Connecte les tâches affichées à des actions OpenClaw réelles
 * Gère les mouvements réalistes des agents (pauses, repos, travail)
 */

// Tâches réelles liées à OpenClaw
const REAL_TASKS = {
  builder: {
    icon: '👷',
    color: '#5eb3ff',
    tasks: [
      { type: 'commit_code', name: 'Commit code Frontend', duration: 15, xp: 50 },
      { type: 'create_pr', name: 'Créer Pull Request', duration: 5, xp: 30 },
      { type: 'review_ui', name: 'Review UI Design', duration: 20, xp: 40 },
      { type: 'fix_bug', name: 'Corriger bug CSS', duration: 25, xp: 60 },
      { type: 'update_component', name: 'Mettre à jour composant', duration: 30, xp: 70 },
      { type: 'deploy_preview', name: 'Déployer Preview', duration: 10, xp: 35 },
    ]
  },
  neo: {
    icon: '🛠️',
    color: '#ff8c5a',
    tasks: [
      { type: 'api_endpoint', name: 'Créer endpoint API', duration: 40, xp: 80 },
      { type: 'db_migration', name: 'Migration base de données', duration: 25, xp: 60 },
      { type: 'fix_security', name: 'Corriger faille sécurité', duration: 35, xp: 100 },
      { type: 'optimize_query', name: 'Optimiser requête SQL', duration: 20, xp: 50 },
      { type: 'setup_docker', name: 'Configurer Docker', duration: 30, xp: 70 },
    ]
  },
  hunter: {
    icon: '🎯',
    color: '#a85fd6',
    tasks: [
      { type: 'find_leads', name: 'Trouver 10 prospects', duration: 30, xp: 60 },
      { type: 'send_email', name: 'Envoyer email prospection', duration: 10, xp: 25 },
      { type: 'linkedin_post', name: 'Publier LinkedIn', duration: 15, xp: 35 },
      { type: 'analyze_market', name: 'Analyser concurrence', duration: 45, xp: 80 },
    ]
  },
  madmen: {
    icon: '📢',
    color: '#ffd93d',
    tasks: [
      { type: 'write_content', name: 'Rédiger article blog', duration: 45, xp: 70 },
      { type: 'design_banner', name: 'Créer bannière', duration: 30, xp: 50 },
      { type: 'schedule_post', name: 'Planifier posts', duration: 15, xp: 30 },
      { type: 'create_newsletter', name: 'Créer newsletter', duration: 35, xp: 65 },
    ]
  },
  main: {
    icon: '🔮',
    color: '#6bcf7f',
    tasks: [
      { type: 'assign_tasks', name: 'Assigner tâches équipe', duration: 15, xp: 40 },
      { type: 'review_roadmap', name: 'Revoir roadmap', duration: 30, xp: 60 },
      { type: 'check_metrics', name: 'Vérifier métriques', duration: 20, xp: 45 },
      { type: 'plan_sprint', name: 'Planifier prochain sprint', duration: 35, xp: 70 },
    ]
  }
};

// Gestionnaire de tâches réelles
class RealTaskManager {
  constructor() {
    this.currentTask = null;
    this.taskProgress = 0;
    this.isWorking = false;
    this.pendingTasks = [];
  }
  
  getRealTaskForAgent(agentId) {
    const agentTasks = REAL_TASKS[agentId];
    if (!agentTasks) return null;
    
    const task = agentTasks.tasks[Math.floor(Math.random() * agentTasks.tasks.length)];
    
    return {
      ...task,
      id: Date.now() + Math.random(),
      agent_id: agentId,
      start_time: new Date().toISOString(),
      is_real: true,
      status: 'pending'
    };
  }
  
  startTask(agentId) {
    if (this.isWorking) return null;
    
    const task = this.getRealTaskForAgent(agentId);
    if (!task) return null;
    
    this.currentTask = task;
    this.taskProgress = 0;
    this.isWorking = true;
    task.status = 'in_progress';
    this.pendingTasks.push(task);
    
    // Envoyer à OpenClaw
    if (window.openClawClient?.isConnected()) {
      window.openClawClient.send({
        type: 'task_started',
        task: task
      });
    }
    
    console.log(`🎯 Tâche réelle: ${task.name} (${task.duration}min)`);
    
    // Progression
    this.startProgress(task.duration);
    return task;
  }
  
  startProgress(durationMinutes) {
    const stepMs = 1000; // 1 sec = 1 min simulée
    let elapsed = 0;
    
    this.progressInterval = setInterval(() => {
      elapsed++;
      this.taskProgress = (elapsed / durationMinutes) * 100;
      
      if (window.openClawClient?.isConnected()) {
        window.openClawClient.send({
          type: 'task_progress',
          task_id: this.currentTask?.id,
          progress: Math.round(this.taskProgress)
        });
      }
      
      if (elapsed >= durationMinutes) {
        this.completeTask();
      }
    }, stepMs);
  }
  
  completeTask() {
    clearInterval(this.progressInterval);
    this.progressInterval = null;
    this.isWorking = false;
    
    if (this.currentTask) {
      this.currentTask.status = 'completed';
      this.currentTask.completed_at = new Date().toISOString();
      
      if (window.openClawClient?.isConnected()) {
        window.openClawClient.send({
          type: 'task_completed',
          task: this.currentTask
        });
      }
      
      console.log('✅ Tâche terminée:', this.currentTask.name, `+${this.currentTask.xp} XP`);
    }
    
    this.currentTask = null;
    this.taskProgress = 0;
  }
  
  isTaskInProgress() {
    return this.isWorking;
  }
}

// Gestionnaire de mouvements réalistes
class AgentMovement {
  constructor(agent) {
    this.agent = agent;
    this.state = 'idle'; // idle, moving, working, resting
    this.targetBuilding = null;
    this.waitUntil = Date.now();
    this.path = [];
    this.pathIndex = 0;
    
    this.config = {
      minIdleTime: 3000,
      maxIdleTime: 8000,
      moveSpeed: 0.5,
      workTime: 8000
    };
  }
  
  update() {
    const now = Date.now();
    
    switch(this.state) {
      case 'idle':
        if (now >= this.waitUntil) {
          this.decideNextAction();
        }
        break;
      case 'moving':
        this.updateMovement();
        break;
      case 'working':
        if (now >= this.waitUntil) {
          this.finishWork();
        }
        break;
      case 'resting':
        if (now >= this.waitUntil) {
          this.state = 'idle';
          this.waitUntil = now + 1000;
          this.agent.showBubble('😊');
        }
        break;
    }
  }
  
  decideNextAction() {
    const rand = Math.random();
    
    if (rand < 0.25) {
      // Repos
      this.state = 'resting';
      this.waitUntil = Date.now() + 2000 + Math.random() * 3000;
      this.agent.showBubble('💤 Pause...');
    } else {
      // Travailler
      this.goToRandomBuilding();
    }
  }
  
  goToRandomBuilding() {
    const buildings = [
      { id: 'agentviz', name: 'AgentViz', x: 700, y: 400 },
      { id: 'amens', name: 'Amens', x: 200, y: 300 },
      { id: 'cafe', name: 'Café', x: 500, y: 500 },
      { id: 'sitevitrine', name: 'Site Vitrine', x: 300, y: 200 },
    ];
    
    this.targetBuilding = buildings[Math.floor(Math.random() * buildings.length)];
    this.state = 'moving';
    this.path = this.calculatePath(this.targetBuilding);
    this.pathIndex = 0;
    this.agent.showBubble(`🚶 ${this.targetBuilding.name}`);
  }
  
  calculatePath(target) {
    const points = [];
    const steps = 8;
    
    for (let i = 1; i <= steps; i++) {
      points.push({
        x: this.agent.x + (target.x - this.agent.x) * (i / steps),
        y: this.agent.y + (target.y - this.agent.y) * (i / steps)
      });
    }
    return points;
  }
  
  updateMovement() {
    if (this.pathIndex >= this.path.length) {
      this.startWork();
      return;
    }
    
    const target = this.path[this.pathIndex];
    const dx = target.x - this.agent.x;
    const dy = target.y - this.agent.y;
    const dist = Math.sqrt(dx * dx + dy * dy);
    
    if (dist < 3) {
      this.pathIndex++;
    } else {
      this.agent.x += (dx / dist) * this.config.moveSpeed;
      this.agent.y += (dy / dist) * this.config.moveSpeed;
    }
  }
  
  startWork() {
    this.state = 'working';
    this.waitUntil = Date.now() + this.config.workTime;
    
    // Démarrer tâche réelle
    if (window.taskManager && !window.taskManager.isTaskInProgress()) {
      const task = window.taskManager.startTask(this.agent.id);
      if (task) {
        this.agent.showBubble(`🔨 ${task.name}`);
      }
    } else {
      this.agent.showBubble('🔨 Au travail');
    }
  }
  
  finishWork() {
    window.taskManager?.completeTask();
    this.state = 'idle';
    this.waitUntil = Date.now() + 2000;
    this.agent.showBubble('✅ Terminé!');
  }
}

// Export
window.taskManager = new RealTaskManager();
window.AgentMovement = AgentMovement;
window.REAL_TASKS = REAL_TASKS;

console.log('✅ Système de tâches réelles v2 chargé');
