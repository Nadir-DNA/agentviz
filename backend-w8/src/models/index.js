const Agent = require('./Agent');
const Task = require('./Task');
const Project = require('./Project');
const { sequelize } = require('../config/database');

// Define associations
Agent.hasMany(Task, {
  foreignKey: 'assigned_to',
  as: 'tasks'
});

Task.belongsTo(Agent, {
  foreignKey: 'assigned_to',
  as: 'agent'
});

Project.hasMany(Task, {
  foreignKey: 'project',
  sourceKey: 'projectId',
  as: 'tasks'
});

Task.belongsTo(Project, {
  foreignKey: 'project',
  targetKey: 'projectId',
  as: 'projectDetails'
});

// Sync all models with database
const syncDatabase = async (force = false) => {
  try {
    await sequelize.sync({ force });
    console.log('✅ Database synchronized successfully');
    return true;
  } catch (error) {
    console.error('❌ Database synchronization failed:', error.message);
    return false;
  }
};

module.exports = {
  Agent,
  Task,
  Project,
  syncDatabase
};
