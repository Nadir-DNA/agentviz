'use client';

import { useEffect, useState, useCallback } from 'react';

export interface Agent {
  id: string;
  name: string;
  icon: string;
  role: string;
  color: string;
  state: 'working' | 'idle' | 'blocked';
  current_task: string;
  level: number;
  xp: number;
  total_xp: number;
  badges: string[];
  task_progress: number;
}

export interface VillageData {
  agents: Record<string, Agent>;
  happiness: number;
  village_level: number;
  tick: number;
  events: string[];
}

export function useAgents() {
  const [data, setData] = useState<VillageData | null>(null);
  const [connected, setConnected] = useState(false);
  const [events, setEvents] = useState<string[]>([]);

  useEffect(() => {
    let ws: WebSocket;
    let reconnectAttempt = 0;

    const connect = () => {
      ws = new WebSocket('ws://localhost:8765/ws/agents');
      
      ws.onopen = () => {
        setConnected(true);
        reconnectAttempt = 0;
      };
      
      ws.onclose = () => {
        setConnected(false);
        // Reconnect with exponential backoff
        const delay = Math.min(1000 * 2 ** reconnectAttempt, 30000);
        reconnectAttempt++;
        setTimeout(connect, delay);
      };
      
      ws.onerror = () => {
        setConnected(false);
      };
      
      ws.onmessage = (event) => {
        try {
          const message = JSON.parse(event.data);
          if (message.type === 'village_data' || message.type === 'village_update') {
            setData({
              agents: message.agents,
              happiness: message.happiness,
              village_level: message.village_level,
              tick: message.tick,
              events: message.events || []
            });
            
            // Add new events
            if (message.events?.length) {
              setEvents(prev => [...message.events, ...prev].slice(0, 10));
            }
          }
        } catch (e) {
          console.error('WebSocket message error:', e);
        }
      };
    };

    connect();

    return () => {
      if (ws) ws.close();
    };
  }, []);

  return { data, connected, events };
}
