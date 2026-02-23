const { validationResult } = require('express-validator');
const { Agent } = require('../models');

// Get all agents
const getAllAgents = async (req, res) => {
  try {
    const agents = await Agent.findAll({
      order: [['created_at', 'DESC']]
    });
    
    res.json({
      count: agents.length,
      agents: agents.map(agent => agent.toJSON())
    });
  } catch (error) {
    console.error('Error fetching agents:', error);
    res.status(500).json({ error: 'Failed to fetch agents' });
  }
};

// Get single agent
const getAgentById = async (req, res) => {
  try {
    const { agentId } = req.params;
    const agent = await Agent.findOne({ where: { agentId } });
    
    if (!agent) {
      return res.status(404).json({ error: 'Agent not found' });
    }
    
    res.json(agent.toJSON());
  } catch (error) {
    console.error('Error fetching agent:', error);
    res.status(500).json({ error: 'Failed to fetch agent' });
  }
};

// Create agent
const createAgent = async (req, res) => {
  try {
    const errors = validationResult(req);
    if (!errors.isEmpty()) {
      return res.status(400).json({ errors: errors.array() });
    }
    
    const agentData = req.body;
    const agent = await Agent.create(agentData);
    
    res.status(201).json(agent.toJSON());
  } catch (error) {
    console.error('Error creating agent:', error);
    if (error.name === 'SequelizeUniqueConstraintError') {
      return res.status(409).json({ error: 'Agent ID already exists' });
    }
    res.status(500).json({ error: 'Failed to create agent' });
  }
};

// Update agent
const updateAgent = async (req, res) => {
  try {
    const { agentId } = req.params;
    const updates = req.body;
    
    const agent = await Agent.findOne({ where: { agentId } });
    if (!agent) {
      return res.status(404).json({ error: 'Agent not found' });
    }
    
    // Update allowed fields
    const allowedUpdates = ['name', 'role', 'icon', 'color', 'status', 
                           'currentTask', 'project', 'positionX', 'positionY'];
    
    allowedUpdates.forEach(field => {
      if (updates[field] !== undefined) {
        agent[field] = updates[field];
      }
    });
    
    agent.lastActive = new Date();
    await agent.save();
    
    res.json(agent.toJSON());
  } catch (error) {
    console.error('Error updating agent:', error);
    res.status(500).json({ error: 'Failed to update agent' });
  }
};

// Delete agent
const deleteAgent = async (req, res) => {
  try {
    const { agentId } = req.params;
    const agent = await Agent.findOne({ where: { agentId } });
    
    if (!agent) {
      return res.status(404).json({ error: 'Agent not found' });
    }
    
    await agent.destroy();
    res.json({ message: 'Agent deleted successfully' });
  } catch (error) {
    console.error('Error deleting agent:', error);
    res.status(500).json({ error: 'Failed to delete agent' });
  }
};

// Add XP to agent
const addXP = async (req, res) => {
  try {
    const { agentId } = req.params;
    const { amount } = req.body;
    
    if (!amount || amount <= 0) {
      return res.status(400).json({ error: 'Valid XP amount required' });
    }
    
    const agent = await Agent.findOne({ where: { agentId } });
    if (!agent) {
      return res.status(404).json({ error: 'Agent not found' });
    }
    
    const result = await agent.addXP(amount);
    
    res.json({
      agent: agent.toJSON(),
      xpAdded: amount,
      ...result
    });
  } catch (error) {
    console.error('Error adding XP:', error);
    res.status(500).json({ error: 'Failed to add XP' });
  }
};

// Get agent stats
const getAgentStats = async (req, res) => {
  try {
    const { Agent, Task } = require('../models');
    
    const totalAgents = await Agent.count();
    const activeAgents = await Agent.count({ where: { status: 'working' } });
    const idleAgents = await Agent.count({ where: { status: 'idle' } });
    
    const avgLevel = await Agent.findOne({
      attributes: [[sequelize.fn('AVG', sequelize.col('level')), 'avgLevel']]
    });
    
    res.json({
      total: totalAgents,
      active: activeAgents,
      idle: idleAgents,
      avgLevel: parseFloat(avgLevel?.get('avgLevel') || 0).toFixed(1)
    });
  } catch (error) {
    console.error('Error fetching stats:', error);
    res.status(500).json({ error: 'Failed to fetch stats' });
  }
};

module.exports = {
  getAllAgents,
  getAgentById,
  createAgent,
  updateAgent,
  deleteAgent,
  addXP,
  getAgentStats
};
