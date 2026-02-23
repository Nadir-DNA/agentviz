const { DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

const Task = sequelize.define('Task', {
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  name: {
    type: DataTypes.STRING,
    allowNull: false
  },
  description: {
    type: DataTypes.TEXT
  },
  status: {
    type: DataTypes.ENUM('pending', 'in_progress', 'completed', 'failed'),
    defaultValue: 'pending'
  },
  priority: {
    type: DataTypes.ENUM('low', 'medium', 'high', 'urgent'),
    defaultValue: 'medium'
  },
  progress: {
    type: DataTypes.FLOAT,
    defaultValue: 0,
    validate: {
      min: 0,
      max: 100
    }
  },
  xpReward: {
    type: DataTypes.INTEGER,
    field: 'xp_reward',
    defaultValue: 10
  },
  project: {
    type: DataTypes.STRING,
    defaultValue: 'general'
  },
  assignedTo: {
    type: DataTypes.UUID,
    field: 'assigned_to',
    references: {
      model: 'agents',
      key: 'id'
    }
  },
  createdBy: {
    type: DataTypes.UUID,
    field: 'created_by'
  },
  startedAt: {
    type: DataTypes.DATE,
    field: 'started_at'
  },
  completedAt: {
    type: DataTypes.DATE,
    field: 'completed_at'
  },
  dueDate: {
    type: DataTypes.DATE,
    field: 'due_date'
  },
  metadata: {
    type: DataTypes.JSON,
    defaultValue: {}
  }
}, {
  tableName: 'tasks',
  timestamps: true,
  createdAt: 'created_at',
  updatedAt: 'updated_at'
});

// Instance methods
Task.prototype.updateProgress = async function(amount) {
  this.progress = Math.min(100, Math.max(0, this.progress + amount));
  
  if (this.progress >= 100 && this.status !== 'completed') {
    this.status = 'completed';
    this.completedAt = new Date();
  }
  
  await this.save();
  return this;
};

Task.prototype.start = async function() {
  if (this.status === 'pending') {
    this.status = 'in_progress';
    this.startedAt = new Date();
    await this.save();
  }
  return this;
};

Task.prototype.complete = async function() {
  this.status = 'completed';
  this.progress = 100;
  this.completedAt = new Date();
  await this.save();
  return this.xpReward;
};

module.exports = Task;
