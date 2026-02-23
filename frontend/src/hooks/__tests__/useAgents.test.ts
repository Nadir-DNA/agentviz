import { renderHook, act, waitFor } from '@testing-library/react';
import { useAgents } from '../useAgents';

// Mock WebSocket
global.WebSocket = jest.fn(() => ({
  onopen: null as any,
  onclose: null as any,
  onerror: null as any,
  onmessage: null as any,
  close: jest.fn(),
  send: jest.fn(),
})) as any;

describe('useAgents', () => {
  beforeEach(() => {
    jest.clearAllMocks();
    jest.useFakeTimers();
  });

  afterEach(() => {
    jest.useRealTimers();
  });

  it('initializes with disconnected state', () => {
    const { result } = renderHook(() => useAgents());
    expect(result.current.connected).toBe(false);
    expect(result.current.data).toBeNull();
    expect(result.current.events).toEqual([]);
  });

  it('connects to WebSocket on mount', () => {
    renderHook(() => useAgents());
    expect(global.WebSocket).toHaveBeenCalledWith('ws://localhost:8765/ws/agents');
  });

  it('sets connected to true on open', () => {
    const { result } = renderHook(() => useAgents());
    const mockWs = (global.WebSocket as any).mock.results[0].value;
    
    act(() => {
      mockWs.onopen();
    });
    
    expect(result.current.connected).toBe(true);
  });

  it('handles village_data message', () => {
    const { result } = renderHook(() => useAgents());
    const mockWs = (global.WebSocket as any).mock.results[0].value;
    
    const mockData = {
      type: 'village_data',
      agents: {
        builder: {
          id: 'builder',
          name: 'Builder',
          icon: '👷',
          role: 'Frontend Dev',
          color: '#4CAF50',
          state: 'working',
          current_task: 'Test',
          level: 5,
          xp: 100,
          total_xp: 2450,
          badges: ['🏆'],
          task_progress: 50,
        },
      },
      happiness: 85,
      village_level: 3,
      tick: 1,
      events: ['Event 1'],
    };
    
    act(() => {
      mockWs.onmessage({ data: JSON.stringify(mockData) });
    });
    
    expect(result.current.data).toBeTruthy();
    expect(result.current.data?.agents).toHaveProperty('builder');
    expect(result.current.data?.happiness).toBe(85);
    expect(result.current.events).toContain('Event 1');
  });

  it('reconnects on close', () => {
    renderHook(() => useAgents());
    const mockWs = (global.WebSocket as any).mock.results[0].value;
    
    act(() => {
      mockWs.onclose();
    });
    
    jest.advanceTimersByTime(1000);
    
    // Should attempt reconnection
    expect(global.WebSocket).toHaveBeenCalledTimes(2);
  });

  it('limits events to 10 items', () => {
    const { result } = renderHook(() => useAgents());
    const mockWs = (global.WebSocket as any).mock.results[0].value;
    
    const mockData = {
      type: 'village_update',
      agents: {},
      happiness: 80,
      village_level: 3,
      tick: 2,
      events: ['E1', 'E2', 'E3', 'E4', 'E5', 'E6', 'E7', 'E8', 'E9', 'E10', 'E11'],
    };
    
    act(() => {
      mockWs.onmessage({ data: JSON.stringify(mockData) });
    });
    
    expect(result.current.events.length).toBeLessThanOrEqual(10);
  });

  it('closes WebSocket on unmount', () => {
    const { unmount } = renderHook(() => useAgents());
    const mockWs = (global.WebSocket as any).mock.results[0].value;
    
    unmount();
    
    expect(mockWs.close).toHaveBeenCalled();
  });
});
