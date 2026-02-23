'use client';

import { useAgents } from '@/hooks/useAgents';
import { AgentCard } from '@/components/AgentCard';
import { motion, AnimatePresence } from 'framer-motion';
import { useState, useEffect } from 'react';

export default function Dashboard() {
  const { data, connected, events } = useAgents();
  const [showLeaderboard, setShowLeaderboard] = useState(false);
  const [visibleEvents, setVisibleEvents] = useState<string[]>([]);

  // Auto-clear events after 5 seconds
  useEffect(() => {
    if (events.length > 0) {
      setVisibleEvents(events);
      const timer = setTimeout(() => {
        setVisibleEvents([]);
      }, 5000);
      return () => clearTimeout(timer);
    }
  }, [events]);

  const agents = data?.agents ? Object.values(data.agents) : [];
  const sortedAgents = [...agents].sort((a, b) => b.total_xp - a.total_xp);

  if (!data) {
    return (
      <div className="dashboard">
        <div className="loading">
          <div className="loading-icon">🏠</div>
          <p style={{ marginTop: 20, fontSize: 18, fontWeight: 600 }}>Construction du village...</p>
          <p style={{ marginTop: 8, color: 'var(--text-light)' }}>Connexion au serveur</p>
        </div>
      </div>
    );
  }

  return (
    <div className="dashboard">
      {/* Header */}
      <motion.header 
        className="header"
        initial={{ opacity: 0, y: -30 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ type: 'spring', stiffness: 200 }}
      >
        <div className="title">
          <motion.h1
            initial={{ opacity: 0, x: -20 }}
            animate={{ opacity: 1, x: 0 }}
            transition={{ delay: 0.2 }}
          >
            🏠 Village des Agents
          </motion.h1>
          <motion.span
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.3 }}
          >
            Bureau de Coordination
          </motion.span>
        </div>
        
        <div className="stats">
          {/* Happiness meter */}
          <motion.div 
            className="happiness-meter"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.4 }}
          >
            <span>✨ Bonheur</span>
            <div className="bar">
              <motion.div 
                className="fill"
                initial={{ width: 0 }}
                animate={{ width: `${data.happiness * 100}%` }}
                transition={{ duration: 1, delay: 0.5 }}
              />
            </div>
            <span className="value">{Math.round(data.happiness * 100)}%</span>
          </motion.div>
          
          {/* Village level */}
          <motion.div 
            className="village-level"
            initial={{ opacity: 0, scale: 0.9 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ delay: 0.5 }}
          >
            🏆 Niv. Village: {data.village_level}
          </motion.div>
          
          {/* Connection status */}
          <motion.div 
            className={`connection ${connected ? 'connected' : ''}`}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.6 }}
          >
            <span className="dot"/>
            {connected ? 'En ligne' : 'Hors ligne'}
          </motion.div>
          
          {/* Leaderboard button */}
          <motion.button
            className="leaderboard-btn"
            onClick={() => setShowLeaderboard(!showLeaderboard)}
            initial={{ opacity: 0 }}
            animate={{ opacity: 1 }}
            transition={{ delay: 0.7 }}
            whileHover={{ scale: 1.05 }}
            whileTap={{ scale: 0.95 }}
          >
            🏆 Classement
          </motion.button>
        </div>
      </motion.header>

      {/* Events notification */}
      <AnimatePresence>
        {visibleEvents.length > 0 && (
          <motion.div
            className="events-panel"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            style={{ marginBottom: 24 }}
          >
            <div className="events-title">📢 Événements</div>
            {visibleEvents.map((event, i) => (
              <motion.div
                key={i}
                className="event-item"
                initial={{ opacity: 0, x: -20 }}
                animate={{ opacity: 1, x: 0 }}
                exit={{ opacity: 0, x: 20 }}
              >
                {event}
              </motion.div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Leaderboard panel */}
      <AnimatePresence>
        {showLeaderboard && (
          <motion.div
            className="events-panel"
            initial={{ opacity: 0, height: 0 }}
            animate={{ opacity: 1, height: 'auto' }}
            exit={{ opacity: 0, height: 0 }}
            style={{ marginBottom: 24 }}
          >
            <div className="events-title">🏆 Classement des Agents</div>
            {sortedAgents.map((agent, i) => (
              <div 
                key={agent.id}
                className="event-item"
                style={{ 
                  background: i < 3 ? `linear-gradient(90deg, ${agent.color}22, transparent)` : undefined 
                }}
              >
                <span style={{ fontWeight: 800, minWidth: 30 }}>
                  {i === 0 ? '🥇' : i === 1 ? '🥈' : i === 2 ? '🥉' : `#${i+1}`}
                </span>
                <span>{agent.icon} {agent.name}</span>
                <span style={{ marginLeft: 'auto', fontWeight: 700 }}>
                  Niv. {agent.level} • {agent.total_xp} XP
                </span>
              </div>
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {/* Agents grid */}
      <main className="grid">
        {agents.map((agent, index) => (
          <AgentCard key={agent.id} agent={agent} index={index} />
        ))}
      </main>
      
      {/* Footer */}
      <footer className="footer">
        <div>🌸 🌳 🏠 🌳 🌸</div>
        <div className="footer-text">
          AgentViz Village v3.0 • {connected ? 'Connecté' : 'Déconnecté'}
        </div>
      </footer>
    </div>
  );
}
