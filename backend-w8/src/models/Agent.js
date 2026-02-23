const { DataTypes } = require('sequelize');
const { sequelize } = require('../config/database');

const Agent = sequelize.define('Agent', {
  id: {
    type: DataTypes.UUID,
    defaultValue: DataTypes.UUIDV4,
    primaryKey: true
  },
  agentId: {
    type: DataTypes.STRING,
    allowNull: false,
    unique: true,
    field: 'agent_id'
  },
  name: {
    type: DataTypes.STRING,
    allowNull: false
  },
  role: {
    type: DataTypes.STRING,
    allowNull: false
  },
  icon: {
    type: DataTypes.STRING,
    defaultValue: '🤖'
  },
  color: {
    type: DataTypes.STRING,
    defaultValue: '#00d4ff'
  },
  status: {
    type: DataTypes.ENUM('idle', 'working', 'paused', 'error'),
    defaultValue: 'idle'
  },
  currentTask: {
    type: DataTypes.STRING,
    field: 'current_task',
    defaultValue: 'En attente...'
  },
  project: {
    type: DataTypes.STRING,
    defaultValue: 'none'
  },
  level: {
    type: DataTypes.INTEGER,
    defaultValue: 1
  },
  xp: {
    type: DataTypes.INTEGER,
    defaultValue: 0
  },
  badges: {
    type: DataTypes.JSON,
    defaultValue: []
  },
  positionX: {
    type: DataTypes.FLOAT,
    field: 'position_x',
    defaultValue: 0
  },
  positionY: {
    type: DataTypes.FLOAT,
    field: 'position_y',
    defaultValue: 0
  },
  lastActive: {
    type: DataTypes.DATE,
    field: 'last_active',
    defaultValue: DataTypes.NOW
  },
  metadata: {
    type: DataTypes.JSON,
    defaultValue: {}
  }
}, {
  tableName: 'agents',
  timestamps: true,
  createdAt: 'created_at',
  updatedAt: 'updated_at'
});

// Instance methods
Agent.prototype.toJSON = function() {
  const values = { ...this.get() };
  return {
    id: values.agentId,
    name: values.name,
    role: values.role,
    icon: values.icon,
    color: values.color,
    status: values.status,
    currentTask: values.currentTask,
    project: values.project,
    level: values.level,
    xp: values.xp,
    badges: values.badges,
    position: {
      x: values.positionX,
      y: values.positionY
    },
    lastActive: values.lastActive,
    createdAt: values.created_at,
    updatedAt: values.updated_at
  };
};

Agent.prototype.addXP = async function(amount) {
  this.xp += amount;
  
  // Level up logic
  const xpThresholds = [0, 50, 150, 350, 700, 1200, 2000, 3500, 5000, 10000];
  const newLevel = xpThresholds.findIndex(threshold => this.xp < threshold) || xpThresholds.length;
  
  if (newLevel > this.level) {
    this.level = newLevel;
    await this.save();
    return { leveledUp: true, newLevel };
  }
  
  await this.save();
  return { leveledUp: false };
};

module.exports = Agent;
