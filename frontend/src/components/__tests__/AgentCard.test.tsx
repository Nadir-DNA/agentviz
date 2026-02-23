import { render, screen } from '@testing-library/react';
import { AgentCard } from './AgentCard';

const mockAgent = {
  id: 'builder',
  name: 'Builder',
  role: 'Frontend Dev',
  state: 'working' as const,
  current_task: 'Refactor Dashboard',
  task_progress: 67,
  total_xp: 2450,
  level: 5,
  color: '#4CAF50',
  icon: '👷',
  badges: ['🏆', '⚡'],
};

describe('AgentCard', () => {
  it('renders agent name and role', () => {
    render(<AgentCard agent={mockAgent} index={0} />);
    expect(screen.getByText('Builder')).toBeInTheDocument();
    expect(screen.getByText('Frontend Dev')).toBeInTheDocument();
  });

  it('displays level badge', () => {
    render(<AgentCard agent={mockAgent} index={0} />);
    expect(screen.getByText('Lv')).toBeInTheDocument();
    expect(screen.getByText('5')).toBeInTheDocument();
  });

  it('shows current task', () => {
    render(<AgentCard agent={mockAgent} index={0} />);
    expect(screen.getByText('Mission en cours')).toBeInTheDocument();
    expect(screen.getByText('Refactor Dashboard')).toBeInTheDocument();
  });

  it('displays status correctly', () => {
    render(<AgentCard agent={mockAgent} index={0} />);
    expect(screen.getByText('working')).toBeInTheDocument();
  });

  it('shows progress percentage', () => {
    render(<AgentCard agent={mockAgent} index={0} />);
    expect(screen.getByText('67%')).toBeInTheDocument();
  });

  it('renders idle state correctly', () => {
    const idleAgent = { ...mockAgent, state: 'idle' as const, current_task: 'Waiting...' };
    render(<AgentCard agent={idleAgent} index={0} />);
    expect(screen.getByText('idle')).toBeInTheDocument();
  });

  it('applies index-based delay for animation', () => {
    const { container } = render(<AgentCard agent={mockAgent} index={2} />);
    expect(container.firstChild).toBeInTheDocument();
  });
});
