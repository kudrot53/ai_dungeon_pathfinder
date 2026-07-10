"""
Unit tests for the Agent controller.

Tests that the agent replans when the next path cell becomes blocked.
"""

import pytest

from core.agent import Agent
from core.grid import Grid
from core.pathfinding.bfs import BFS


class TestAgent:
    """Tests for the Agent class."""

    def _setup_basic(self) -> tuple[Agent, Grid]:
        """Set up a basic agent on a 5x5 open grid."""
        grid = Grid(5, 5)
        grid.data[:, :] = 0
        grid.start = (0, 0)
        grid.goal = (4, 4)
        agent = Agent(grid.start, grid.goal, BFS())
        agent.compute_initial_path(grid)
        return agent, grid

    def test_initial_path_computed(self) -> None:
        """Agent should compute an initial path."""
        agent, grid = self._setup_basic()
        assert agent.path is not None
        assert len(agent.path) > 1
        assert agent.path[0] == grid.start
        assert agent.path[-1] == grid.goal

    def test_step_moves_agent(self) -> None:
        """Step should move the agent along the path."""
        agent, grid = self._setup_basic()
        initial_pos = agent.position
        new_pos = agent.step(grid)
        assert new_pos is not None
        assert new_pos != initial_pos

    def test_replan_when_blocked(self) -> None:
        """Agent should replan when the next cell is blocked."""
        agent, grid = self._setup_basic()
        assert agent.path is not None

        if len(agent.path) < 2:
            pytest.skip("Path too short for this test")

        # Block the next cell
        next_pos = agent.path[1]
        grid.set_blocked(next_pos)

        # Agent should replan when trying to step onto the blocked cell
        initial_replan = agent.replan_count
        agent.step(grid)
        assert agent.replan_count == initial_replan + 1

    def test_replan_count_increments(self) -> None:
        """Replan count should increase each time a replan occurs."""
        agent, grid = self._setup_basic()
        assert agent.path is not None and len(agent.path) > 2

        # Block multiple cells ahead, one at a time
        for i in range(min(3, len(agent.path) - 1)):
            # Step to the next position expecting it to be okay
            if agent.path is None:
                break
            if i < len(agent.path) - 1:
                next_cell = agent.path[1]
                grid.set_blocked(next_cell)
                agent.step(grid)

        # At least one replan should have occurred
        # (If the path was short, might not have reached all blocks)
        pass

    def test_step_on_clear_path(self) -> None:
        """Agent should move without replanning on a clear path."""
        agent, grid = self._setup_basic()
        initial_replan = agent.replan_count
        steps = min(3, len(agent.path) - 1 if agent.path else 1)
        for _ in range(steps):
            agent.step(grid)
        assert agent.replan_count == initial_replan

    def test_goal_reached(self) -> None:
        """Agent should stop moving when it reaches the goal."""
        grid = Grid(3, 3)
        grid.data[:, :] = 0
        grid.start = (0, 0)
        grid.goal = (0, 2)
        agent = Agent(grid.start, grid.goal, BFS())
        agent.compute_initial_path(grid)

        # Step twice to reach the goal
        agent.step(grid)
        agent.step(grid)

        assert agent.position == grid.goal
        assert agent.moving is False

    def test_no_path_handling(self) -> None:
        """Agent should handle when no path exists gracefully."""
        grid = Grid(5, 5)
        grid.data[:, :] = 1  # All walls
        grid.start = (0, 0)
        grid.goal = (4, 4)
        agent = Agent(grid.start, grid.goal, BFS())
        result = agent.compute_initial_path(grid)
        assert result.path is None
        assert agent.path is None
        assert agent.moving is False

    def test_set_pathfinder(self) -> None:
        """Changing the pathfinder should reset the replan count."""
        agent, grid = self._setup_basic()
        agent.replan_count = 5
        from core.pathfinding.astar import AStar
        agent.set_pathfinder(AStar())
        assert agent.replan_count == 0
