'use client';

import { motion } from 'framer-motion';
import { Agent } from '@/hooks/useAgents';

interface AgentCardProps {
  agent: Agent;
  index: number;
}

const statusConfig = {
  working: { class: 'working', emoji: '✨', color: '#4caf50' },
  idle: { class: 'idle', emoji: '💤', color: '#ff9800' },
  blocked: { class: 'blocked', emoji: '💢', color: '#f44336' },
};

export function AgentCard({ agent, index }: AgentCardProps) {
  const config = statusConfig[agent.state];
  const isWorking = agent.state === 'working';
  
  // Calculate XP progress to next level
  const levelThresholds = [0, 100, 300, 600, 1000, 1500, 2100, 2800];
  const currentLevelXp = levelThresholds[agent.level - 1] || 0;
  const nextLevelXp = levelThresholds[agent.level] || currentLevelXp + 500;
  const xpProgress = ((agent.total_xp - currentLevelXp) / (nextLevelXp - currentLevelXp)) * 100;

  return (
    <motion.div
      className="agent-card"
      initial={{ opacity: 0, y: 30, scale: 0.9 }}
      animate={{ opacity: 1, y: 0, scale: 1 }}
      transition={{ 
        type: 'spring', 
        stiffness: 200, 
        damping: 20,
        delay: index * 0.1 
      }}
      whileHover={{ 
        scale: 1.03, 
        y: -6,
        transition: { type: 'spring', stiffness: 300 }
      }}
    >
      {/* Level badge */}
      <div className="level-badge">
        <span>Lv</span>
        <span>{agent.level}</span>
      </div>

      {/* Header */}
      <div className="agent-header">
        <div className="avatar-wrapper">
          <motion.div 
            className="agent-avatar"
            style={{ 
              color: agent.color,
              borderColor: agent.color 
            }}
            animate={isWorking ? {
              scale: [1, 1.05, 1],
              rotate: [0, -2, 2, 0]
            } : {}}
            transition={{ duration: 2, repeat: Infinity }}
          >
            {agent.icon}
          </motion.div>
          
          {/* Speech bubble */}
          <motion.div 
            className="speech-bubble"
            key={agent.state + agent.current_task}
            initial={{ scale: 0, opacity: 0 }}
            animate={{ scale: 1, opacity: 1 }}
            transition={{ type: 'spring', stiffness: 400 }}
          >
            {config.emoji}
          </motion.div>
        </div>
        
        <div className="agent-info">
          <h3>{agent.name}</h3>
          <span className="role">{agent.role}</span>
        </div>
        
        <div className={`status-badge ${agent.state}`}>
          <span 
            className="dot" 
            style={{ 
              width: 10, 
              height: 10, 
              borderRadius: '50%', 
              background: config.color,
              boxShadow: `0 0 8px ${config.color}`
            }}
          />
          {agent.state}
        </div>
      </div>
      
      {/* Task panel */}
      <div className="task-panel">
        <div className="task-label">Mission en cours</div>
        <div className="task-text">{agent.current_task}</div>
      </div>
      
      {/* Task progress */}
      <div className="task-progress">
        <div className="progress-header">
          <span className="progress-label">Progression</span>
          <span className="progress-value">{Math.round(agent.task_progress)}%</span>
        </div>
        <div className="progress-bar">
          <motion.div 
            className="progress-fill working"
            initial={{ width: 0 }}
            animate={{ width: `${agent.task_progress}%` }}
            transition={{ ease: 'easeOut' }}
            style={{ 
              background: `linear-gradient(90deg, ${agent.color}, ${agent.color}88)` 
            }}
          />
        </div>
      </div>
      
      {/* XP bar */}
      <div className="task-progress" style={{ marginTop: 12 }}>
        <div className="progress-header">
          <span className="progress-label">Expérience ({agent.total_xp} XP)</span>
          <span className="progress-value">Niv. {agent.level + 1}</span>
        </div>
        <div className="progress-bar">
          <motion.div 
            className="progress-fill working"
            animate={{ width: `${xpProgress}%` }}
            transition={{ ease: 'easeOut' }}
            style={{ 
              background: `linear-gradient(90deg, #ffd93d, #ff8c5a)`,
              height: 6
            }}
          />
        </div>
      </div>
      
      {/* Badges */}
      {agent.badges.length > 0 && (
        <div className="badges">
          {agent.badges.slice(-3).map((badge, i) => (
            <motion.span 
              key={i} 
              className="badge"
              initial={{ scale: 0 }}
              animate={{ scale: 1 }}
              transition={{ delay: 0.3 + i * 0.1 }}
            >
              {badge}
            </motion.span>
          ))}
        </div>
      )}
    </motion.div>
  );
}
