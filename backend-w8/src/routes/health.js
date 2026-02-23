const { sequelize } = require('../config/database');
const os = require('os');

// Health check endpoint
const healthCheck = async (req, res) => {
  try {
    // Check database connection
    await sequelize.authenticate();
    
    const health = {
      status: 'ok',
      timestamp: new Date().toISOString(),
      uptime: process.uptime(),
      version: process.env.npm_package_version || '1.0.0',
      environment: process.env.NODE_ENV || 'development',
      database: {
        status: 'connected',
        dialect: sequelize.options.dialect
      },
      system: {
        platform: os.platform(),
        arch: os.arch(),
        nodeVersion: process.version,
        memory: {
          total: Math.round(os.totalmem() / 1024 / 1024) + 'MB',
          free: Math.round(os.freemem() / 1024 / 1024) + 'MB',
          usage: Math.round(process.memoryUsage().rss / 1024 / 1024) + 'MB'
        }
      }
    };
    
    res.json(health);
  } catch (error) {
    console.error('Health check failed:', error);
    res.status(503).json({
      status: 'error',
      timestamp: new Date().toISOString(),
      error: error.message
    });
  }
};

// Readiness check (for Kubernetes)
const readinessCheck = async (req, res) => {
  try {
    await sequelize.authenticate();
    res.json({ ready: true });
  } catch (error) {
    res.status(503).json({ ready: false });
  }
};

// Liveness check
const livenessCheck = (req, res) => {
  res.json({ alive: true });
};

// Metrics endpoint (Prometheus format)
const metrics = async (req, res) => {
  const { Agent, Task, Project } = require('../models');
  
  try {
    const [agentCount, taskCount, projectCount] = await Promise.all([
      Agent.count(),
      Task.count(),
      Project.count()
    ]);
    
    const metricsText = `
# HELP agentviz_agents_total Total number of agents
# TYPE agentviz_agents_total gauge
agentviz_agents_total ${agentCount}

# HELP agentviz_tasks_total Total number of tasks
# TYPE agentviz_tasks_total gauge
agentviz_tasks_total ${taskCount}

# HELP agentviz_projects_total Total number of projects
# TYPE agentviz_projects_total gauge
agentviz_projects_total ${projectCount}

# HELP agentviz_uptime_seconds Uptime in seconds
# TYPE agentviz_uptime_seconds counter
agentviz_uptime_seconds ${process.uptime()}
`.trim();
    
    res.set('Content-Type', 'text/plain');
    res.send(metricsText);
  } catch (error) {
    console.error('Metrics error:', error);
    res.status(500).send('# Error fetching metrics');
  }
};

module.exports = {
  healthCheck,
  readinessCheck,
  livenessCheck,
  metrics
};

const router = require('express').Router();

router.get('/', healthCheck);
router.get('/ready', readinessCheck);
router.get('/live', livenessCheck);
router.get('/metrics', metrics);

module.exports = router;
