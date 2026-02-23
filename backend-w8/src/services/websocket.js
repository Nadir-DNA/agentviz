const WebSocket = require('ws');

class WebSocketService {
  constructor() {
    this.wss = null;
    this.clients = new Set();
  }

  initialize(server) {
    this.wss = new WebSocket.Server({ server, path: '/ws' });
    
    this.wss.on('connection', (ws, req) => {
      console.log(`🔗 WebSocket client connected from ${req.socket.remoteAddress}`);
      this.clients.add(ws);
      
      // Send initial connection acknowledgement
      ws.send(JSON.stringify({
        type: 'connection',
        message: 'Connected to AgentViz WebSocket',
        timestamp: new Date().toISOString()
      }));
      
      ws.on('message', (data) => {
        try {
          const message = JSON.parse(data);
          this.handleMessage(ws, message);
        } catch (error) {
          console.error('Invalid WebSocket message:', error);
          ws.send(JSON.stringify({
            type: 'error',
            message: 'Invalid JSON message'
          }));
        }
      });
      
      ws.on('close', () => {
        console.log('👋 WebSocket client disconnected');
        this.clients.delete(ws);
      });
      
      ws.on('error', (error) => {
        console.error('WebSocket error:', error);
        this.clients.delete(ws);
      });
    });
    
    console.log('✅ WebSocket server initialized on /ws');
  }
  
  handleMessage(ws, message) {
    switch (message.type) {
      case 'ping':
        ws.send(JSON.stringify({
          type: 'pong',
          timestamp: message.timestamp
        }));
        break;
        
      case 'subscribe':
        ws.subscription = message.channel || 'all';
        ws.send(JSON.stringify({
          type: 'subscribed',
          channel: ws.subscription
        }));
        break;
        
      default:
        ws.send(JSON.stringify({
          type: 'error',
          message: `Unknown message type: ${message.type}`
        }));
    }
  }
  
  broadcast(data, channel = 'all') {
    const message = JSON.stringify(data);
    
    this.clients.forEach(client => {
      if (client.readyState === WebSocket.OPEN) {
        if (channel === 'all' || client.subscription === channel) {
          client.send(message);
        }
      }
    });
  }
  
  notifyAgentUpdate(agent) {
    this.broadcast({
      type: 'agent_update',
      agent: agent.toJSON ? agent.toJSON() : agent,
      timestamp: new Date().toISOString()
    });
  }
  
  notifyTaskUpdate(task) {
    this.broadcast({
      type: 'task_update',
      task: task,
      timestamp: new Date().toISOString()
    });
  }
  
  getConnectedClientsCount() {
    return this.clients.size;
  }
}

module.exports = new WebSocketService();
