const { body } = require('express-validator');
const { Task, Agent } = require('../models');

// Get all tasks
const getAllTasks = async (req, res) => {
  try {
    const { status, project, assignedTo } = req.query;
    const whereClause = {};
    
    if (status) whereClause.status = status;
    if (project) whereClause.project = project;
    if (assignedTo) whereClause.assignedTo = assignedTo;
    
    const tasks = await Task.findAll({
      where: whereClause,
      include: [{
        model: Agent,
        as: 'agent',
        attributes: ['agentId', 'name', 'icon']
      }],
      order: [['created_at', 'DESC']]
    });
    
    res.json({
      count: tasks.length,
      tasks
    });
  } catch (error) {
    console.error('Error fetching tasks:', error);
    res.status(500).json({ error: 'Failed to fetch tasks' });
  }
};

// Get single task
const getTaskById = async (req, res) => {
  try {
    const task = await Task.findByPk(req.params.id, {
      include: [{
        model: Agent,
        as: 'agent'
      }]
    });
    
    if (!task) {
      return res.status(404).json({ error: 'Task not found' });
    }
    
    res.json(task);
  } catch (error) {
    console.error('Error fetching task:', error);
    res.status(500).json({ error: 'Failed to fetch task' });
  }
};

// Create task
const createTask = async (req, res) => {
  try {
    const taskData = req.body;
    
    // If assigned to agent, update agent status
    if (taskData.assignedTo) {
      const agent = await Agent.findByPk(taskData.assignedTo);
      if (agent) {
        agent.currentTask = taskData.name;
        agent.status = 'working';
        await agent.save();
      }
    }
    
    const task = await Task.create(taskData);
    res.status(201).json(task);
  } catch (error) {
    console.error('Error creating task:', error);
    res.status(500).json({ error: 'Failed to create task' });
  }
};

// Update task progress
const updateProgress = async (req, res) => {
  try {
    const { id } = req.params;
    const { progress } = req.body;
    
    const task = await Task.findByPk(id);
    if (!task) {
      return res.status(404).json({ error: 'Task not found' });
    }
    
    await task.updateProgress(progress);
    
    // If completed, add XP to agent
    if (task.status === 'completed' && task.assignedTo) {
      const agent = await Agent.findByPk(task.assignedTo);
      if (agent) {
        agent.status = 'idle';
        agent.currentTask = 'En attente...';
        await agent.save();
        await agent.addXP(task.xpReward);
      }
    }
    
    res.json(task);
  } catch (error) {
    console.error('Error updating progress:', error);
    res.status(500).json({ error: 'Failed to update progress' });
  }
};

// Delete task
const deleteTask = async (req, res) => {
  try {
    const task = await Task.findByPk(req.params.id);
    if (!task) {
      return res.status(404).json({ error: 'Task not found' });
    }
    
    await task.destroy();
    res.json({ message: 'Task deleted successfully' });
  } catch (error) {
    console.error('Error deleting task:', error);
    res.status(500).json({ error: 'Failed to delete task' });
  }
};

module.exports = {
  getAllTasks,
  getTaskById,
  createTask,
  updateProgress,
  deleteTask
};

const router = require('express').Router();

// Validation
const createTaskValidation = [
  body('name').notEmpty().withMessage('Task name is required'),
  body('project').optional().isString()
];

// Routes
router.get('/', getAllTasks);
router.get('/:id', getTaskById);
router.post('/', createTaskValidation, createTask);
router.patch('/:id/progress', updateProgress);
router.delete('/:id', deleteTask);

module.exports = router;
