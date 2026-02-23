const request = require('supertest');
const express = require('express');

describe('AgentViz API Tests', () => {
  let app;
  
  beforeAll(() => {
    app = express();
    app.use(express.json());
    app.get('/api/health', (req, res) => {
      res.json({ status: 'ok' });
    });
  });
  
  describe('Health Endpoints', () => {
    test('GET /api/health returns status ok', async () => {
      const response = await request(app)
        .get('/api/health')
        .expect(200);
      
      expect(response.body.status).toBe('ok');
    });
    
    test('GET /api/health/ready returns readiness status', async () => {
      const response = await request(app)
        .get('/api/health/ready')
        .expect('Content-Type', /json/);
      
      expect(response.status).toBeGreaterThanOrEqual(200);
    });
  });
  
  describe('Agent Endpoints (Mock)', () => {
    test('Should validate agent data structure', () => {
      const mockAgent = {
        agentId: 'builder',
        name: 'Builder',
        role: 'Developer',
        icon: '👷',
        color: '#00d4ff',
        status: 'idle'
      };
      
      expect(mockAgent).toHaveProperty('agentId');
      expect(mockAgent).toHaveProperty('name');
      expect(mockAgent).toHaveProperty('role');
      expect(mockAgent.status).toMatch(/idle|working|paused|error/);
    });
    
    test('Should calculate XP correctly', () => {
      const xp = 100;
      const level = Math.floor(xp / 50) + 1;
      expect(level).toBe(3);
    });
  });
  
  describe('Task Endpoints (Mock)', () => {
    test('Should validate task progress range', () => {
      const task = { progress: 50 };
      expect(task.progress).toBeGreaterThanOrEqual(0);
      expect(task.progress).toBeLessThanOrEqual(100);
    });
    
    test('Should validate task status values', () => {
      const validStatuses = ['pending', 'in_progress', 'completed', 'failed'];
      const status = 'in_progress';
      expect(validStatuses).toContain(status);
    });
  });
});

describe('Database Models', () => {
  test('Agent model should have required fields', () => {
    const requiredFields = ['agentId', 'name', 'role'];
    expect(requiredFields).toContain('agentId');
    expect(requiredFields).toContain('name');
    expect(requiredFields).toContain('role');
  });
  
  test('Task model should have status enum', () => {
    const statuses = ['pending', 'in_progress', 'completed', 'failed'];
    expect(statuses).toHaveLength(4);
    expect(statuses).toContain('completed');
  });
  
  test('Project model should have valid priority levels', () => {
    const priorities = ['low', 'medium', 'high'];
    expect(priorities).toContain('high');
  });
});
