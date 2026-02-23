const { Project } = require('../models');

// Get all projects
const getAllProjects = async (req, res) => {
  try {
    const projects = await Project.findAll({
      order: [['created_at', 'DESC']]
    });
    
    res.json({
      count: projects.length,
      projects
    });
  } catch (error) {
    console.error('Error fetching projects:', error);
    res.status(500).json({ error: 'Failed to fetch projects' });
  }
};

// Get single project
const getProjectById = async (req, res) => {
  try {
    const { projectId } = req.params;
    const project = await Project.findOne({ where: { projectId } });
    
    if (!project) {
      return res.status(404).json({ error: 'Project not found' });
    }
    
    // Get associated tasks
    const tasks = await project.getTasks();
    
    res.json({
      ...project.toJSON(),
      tasks
    });
  } catch (error) {
    console.error('Error fetching project:', error);
    res.status(500).json({ error: 'Failed to fetch project' });
  }
};

// Create project
const createProject = async (req, res) => {
  try {
    const projectData = req.body;
    const project = await Project.create(projectData);
    
    res.status(201).json(project);
  } catch (error) {
    console.error('Error creating project:', error);
    if (error.name === 'SequelizeUniqueConstraintError') {
      return res.status(409).json({ error: 'Project ID already exists' });
    }
    res.status(500).json({ error: 'Failed to create project' });
  }
};

// Update project
const updateProject = async (req, res) => {
  try {
    const { projectId } = req.params;
    const updates = req.body;
    
    const project = await Project.findOne({ where: { projectId } });
    if (!project) {
      return res.status(404).json({ error: 'Project not found' });
    }
    
    await project.update(updates);
    res.json(project);
  } catch (error) {
    console.error('Error updating project:', error);
    res.status(500).json({ error: 'Failed to update project' });
  }
};

// Delete project
const deleteProject = async (req, res) => {
  try {
    const { projectId } = req.params;
    const project = await Project.findOne({ where: { projectId } });
    
    if (!project) {
      return res.status(404).json({ error: 'Project not found' });
    }
    
    await project.destroy();
    res.json({ message: 'Project deleted successfully' });
  } catch (error) {
    console.error('Error deleting project:', error);
    res.status(500).json({ error: 'Failed to delete project' });
  }
};

module.exports = {
  getAllProjects,
  getProjectById,
  createProject,
  updateProject,
  deleteProject
};

const router = require('express').Router();
const { body } = require('express-validator');

// Routes
router.get('/', getAllProjects);
router.get('/:projectId', getProjectById);
router.post('/', [
  body('projectId').notEmpty(),
  body('name').notEmpty()
], createProject);
router.patch('/:projectId', updateProject);
router.delete('/:projectId', deleteProject);

module.exports = router;
