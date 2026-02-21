/**
 * OpenClaw Real-time Connector v2
 * Connecte AgentViz au backend OpenClaw avec données réelles
 */

class OpenClawClient {
  constructor() {
    this.ws = null;
    this.reconnectInterval = 5000;
    this.agents = {};
    this.crons = [];
    this.tasks = [];
    this.connected = false;
    this.messageCallbacks = [];
    
    this.connect();
    this.startHeartbeat();
  }
  
  connect() {
    const wsUrl = 'ws://localhost:8765/ws/agents';
    console.log('🔌 Connexion à OpenClaw...');
    
    try {
      this.ws = new WebSocket(wsUrl);
      
      this.ws.onopen = () => {
        console.log('✅ Connecté à OpenClaw');
        this.connected = true;
        this.send({ type: 'subscribe', channel: 'agents' });
        this.send({ type: 'subscribe', channel: 'tasks' });
        this.send({ type: 'subscribe', channel: 'crons' });
        
        // Notifier les listeners
        this.notifyListeners('connected', { status: true });
      };
      
      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          this.handleMessage(data);
        } catch (e) {
          console.error('❌ Parse error:', e);
        }
      };
      
      this.ws.onclose = () => {
        console.log('⚠️ Déconnecté, reconnexion dans', this.reconnectInterval, 'ms');
        this.connected = false;
        setTimeout(() => this.connect(), this.reconnectInterval);
      };
      
      this.ws.onerror = (err) => {
        console.error('❌ WebSocket error:', err);
        this.connected = false;
      };
      
    } catch (err) {
      console.error('❌ Connexion failed:', err);
      setTimeout(() => this.connect(), this.reconnectInterval);
    }
  }
  
  startHeartbeat() {
    // Heartbeat every 30s
    setInterval(() => {
      if (this.ws && this.ws.readyState === WebSocket.OPEN) {
        this.send({ type: 'ping', timestamp: Date.now() });
      }
    }, 30000);
  }
  
  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }
  
  handleMessage(data) {
    switch (data.type) {
      case 'agent_update':
        this.updateAgent(data.agent);
        break;
      case 'task_update':
        this.updateTask(data.task);
        break;
      case 'cron_update':
        this.updateCron(data.cron);
        break;
      case 'agents_list':
        this.agents = data.agents;
        break;
      case 'tasks_list':
        this.tasks = data.tasks;
        break;
      case 'crons_list':
        this.crons = data.crons;
        break;
      case 'pong':
        const latency = Date.now() - data.timestamp;
        console.log('💓 Latency:', latency, 'ms');
        break;
      default:
        console.log('📨 Message:', data.type);
    }
    
    this.notifyListeners(data.type, data);
  }
  
  updateAgent(agent) {
    if (agent && agent.id) {
      this.agents[agent.id] = { ...this.agents[agent.id], ...agent };
      this.notifyListeners('agent_updated', agent);
    }
  }
  
  updateTask(task) {
    if (task) {
      const idx = this.tasks.findIndex(t => t.id === task.id);
      if (idx >= 0) {
        this.tasks[idx] = { ...this.tasks[idx], ...task };
      } else {
        this.tasks.push(task);
      }
      this.notifyListeners('task_updated', task);
    }
  }
  
  updateCron(cron) {
    if (cron) {
      const idx = this.crons.findIndex(c => c.id === cron.id);
      if (idx >= 0) {
        this.crons[idx] = { ...this.crons[idx], ...cron };
      } else {
        this.crons.push(cron);
      }
      this.notifyListeners('cron_updated', cron);
    }
  }
  
  // Méthodes API pour créer des crons/tâches réelles
  createCron(cronData) {
    this.send({
      type: 'create_cron',
      cron: {
        ...cronData,
        id: Date.now(),
        created_at: new Date().toISOString()
      }
    });
  }
  
  createTask(taskData) {
    this.send({
      type: 'create_task',
      task: {
        ...taskData,
        id: Date.now(),
        created_at: new Date().toISOString(),
        status: 'pending'
      }
    });
  }
  
  assignTaskToAgent(taskId, agentId) {
    this.send({
      type: 'assign_task',
      task_id: taskId,
      agent_id: agentId
    });
  }
  
  getAgent(agentId) {
    return this.agents[agentId];
  }
  
  getAllAgents() {
    return Object.values(this.agents);
  }
  
  getTasks() {
    return this.tasks;
  }
  
  getCrons() {
    return this.crons;
  }
  
  // Event listeners
  onMessage(callback) {
    this.messageCallbacks.push(callback);
  }
  
  notifyListeners(type, data) {
    this.messageCallbacks.forEach(cb => {
      try {
        cb(type, data);
      } catch (e) {
        console.error('Callback error:', e);
      }
    });
  }
  
  // Vérifier connexion
  isConnected() {
    return this.connected && this.ws && this.ws.readyState === WebSocket.OPEN;
  }
}

// Export pour utilisation
if (typeof module !== 'undefined' && module.exports) {
  module.exports = OpenClawClient;
}

// Singleton global
window.openClawClient = new OpenClawClient();
