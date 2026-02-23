"""
Tests for agent models and components
"""
import pytest
from core.models.agent import Agent, Vector2, AgentState
from core.components.movement import MovementComponent
from core.components.gamification import GamificationComponent, XP_THRESHOLDS
from core.components.task import TaskComponent, Task
class TestVector2:
    def test_creation(self):
        v = Vector2(10, 20)
        assert v.x == 10
        assert v.y == 20
        
    def test_distance(self):
        v1 = Vector2(0, 0)
        v2 = Vector2(3, 4)
        assert v1.distance_to(v2) == 5.0
        
    def test_addition(self):
        v1 = Vector2(1, 2)
        v2 = Vector2(3, 4)
        result = v1 + v2
        assert result.x == 4
        assert result.y == 6


class TestAgent:
    def test_creation(self):
        agent = Agent(
            agent_id="builder",
            name="Builder",
            role="Dev",
            icon="👷",
            color="#00d4ff",
            position=Vector2(100, 200)
        )
        assert agent.agent_id == "builder"
        assert agent.name == "Builder"
        assert agent.level == 1
        assert agent.xp == 0
        assert agent.state == AgentState.IDLE
        
    def test_to_dict(self):
        agent = Agent(agent_id="test", name="Test", role="Role")
        d = agent.to_dict()
        assert d['id'] == "test"
        assert d['name'] == "Test"
        assert 'level' in d


class TestMovement:
    def test_creation(self):
        agent = Agent("test", "Test", "Role")
        move = MovementComponent(agent)
        assert not move.is_moving
        
    def test_set_target(self):
        agent = Agent("test", "Test", "Role")
        move = MovementComponent(agent)
        move.set_target(Vector2(100, 100))
        assert move.is_moving
        
    def test_movement_update(self):
        agent = Agent("test", "Test", "Role", position=Vector2(0, 0))
        move = MovementComponent(agent)
        move.set_target(Vector2(150, 0))  # Distance = 150
        arrived = move.update(1.0)  # 1 sec at 150 px/sec
        assert arrived
        assert agent.position.x == 150


class TestGamification:
    def test_creation(self):
        agent = Agent("test", "Test", "Role")
        gam = GamificationComponent(agent)
        assert agent.level == 1
        
    def test_add_xp_no_level_up(self):
        agent = Agent("test", "Test", "Role")
        gam = GamificationComponent(agent)
        leveled = gam.add_xp(10)  # Not enough for level 2
        assert not leveled
        assert agent.level == 1
        
    def test_level_up(self):
        agent = Agent("test", "Test", "Role")
        gam = GamificationComponent(agent)
        leveled = gam.add_xp(60)  # Exceeds level 2 threshold (50)
        assert leveled
        assert agent.level == 2
        
    def test_badge_addition(self):
        agent = Agent("test", "Test", "Role")
        gam = GamificationComponent(agent)
        added = gam.add_badge("first_badge")
        assert added
        assert "first_badge" in agent.badges
        
        # Duplicate should fail
        added2 = gam.add_badge("first_badge")
        assert not added2


class TestTask:
    def test_task_creation(self):
        task = Task("Test Task", "Description", 25)
        assert task.name == "Test Task"
        assert task.xp_reward == 25
        assert not task.is_complete
        
    def test_task_progress(self):
        task = Task("Task", "", 10)
        task.update_progress(50)
        assert task.progress == 50
        assert not task.is_complete
        
    def test_task_complete(self):
        task = Task("Task", "", 10)
        task.update_progress(100)
        assert task.is_complete
        
    def test_task_component(self):
        agent = Agent("test", "Test", "Role")
        tc = TaskComponent(agent)
        assert not tc.has_task
        
        task = Task("New Task", "", 15)
        tc.assign_task(task, "MyProject")
        assert tc.has_task
        assert agent.state == AgentState.WORKING
        
        xp = tc.complete_task()
        assert xp == 15
        assert not tc.has_task
        assert agent.state == AgentState.IDLE
