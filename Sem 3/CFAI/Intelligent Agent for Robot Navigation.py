# Co1.py - Intelligent Agent for Robot Navigation

from typing import Tuple, Optional
import random


class GridEnvironment:
    """Grid world: 0 = free, 1 = obstacle, G = goal, R = robot."""

    def __init__(self, width: int = 6, height: int = 6, obstacle_prob: float = 0.2):
        self.width = width
        self.height = height
        self.obstacle_prob = obstacle_prob
        self.grid = [[0 for _ in range(width)] for _ in range(height)]
        self.goal = (0, 0)
        self.robot_pos = (height - 1, width - 1)
        self._setup_world()

    def _setup_world(self):
        # Random obstacles
        for i in range(self.height):
            for j in range(self.width):
                if random.random() < self.obstacle_prob:
                    self.grid[i][j] = 1
        # Clear start and goal
        self.grid[self.robot_pos[0]][self.robot_pos[1]] = 0
        self.grid[self.goal[0]][self.goal[1]] = 0

    def is_free(self, x: int, y: int) -> bool:
        if not (0 <= x < self.height) or not (0 <= y < self.width):
            return False
        return self.grid[x][y] == 0

    def print_grid(self, with_agent: bool = True):
        display = [
            [str(self.grid[i][j]) for j in range(self.width)]
            for i in range(self.height)
        ]
        if with_agent:
            i, j = self.robot_pos
            display[i][j] = "R"
            gi, gj = self.goal
            display[gi][gj] = "G"
        print("\n".join(" ".join(row) for row in display))


# =====================================================================
# 1) Sensors
# =====================================================================

class RobotSensors:
    """Sensors simulate perception of the environment around the robot."""

    def __init__(self, env: GridEnvironment):
        self.env = env

    def sense(self) -> dict:
        x, y = self.env.robot_pos
        return {
            "pos": (x, y),
            "goal": self.env.goal,
            "up": self.env.is_free(x - 1, y),
            "down": self.env.is_free(x + 1, y),
            "left": self.env.is_free(x, y - 1),
            "right": self.env.is_free(x, y + 1),
        }


# =====================================================================
# 2) Agent Program (Decision Logic)
# =====================================================================

class SimpleNavigationAgent:
    """Simple reflex agent: choose direction toward goal avoiding obstacles."""

    def __init__(self, sensors: RobotSensors):
        self.sensors = sensors

    def _is_toward_goal(self, new_pos: Tuple[int, int], goal: Tuple[int, int]) -> bool:
        nx, ny = new_pos
        gx, gy = goal
        curr_x, curr_y = self.sensors.env.robot_pos
        # Prefer reducing Manhattan distance
        curr_d = abs(curr_x - gx) + abs(curr_y - gy)
        new_d = abs(nx - gx) + abs(ny - gy)
        return new_d < curr_d

    def choose_action(self) -> Optional[str]:
        percepts = self.sensors.sense()
        x, y = percepts["pos"]
        goal = percepts["goal"]

        candidates = []
        if percepts["up"]:
            candidates.append(("up", (x - 1, y)))
        if percepts["down"]:
            candidates.append(("down", (x + 1, y)))
        if percepts["left"]:
            candidates.append(("left", (x, y - 1)))
        if percepts["right"]:
            candidates.append(("right", (x, y + 1)))

        # Prioritize moves that get closer to goal (if any)
        toward_goal = [
            (move, pos) for move, pos in candidates
            if self._is_toward_goal(pos, goal)
        ]
        if toward_goal:
            return toward_goal[0][0]

        # Otherwise just pick a safe move
        if candidates:
            return candidates[0][0]

        return None  # no safe move


# =====================================================================
# 3) Actuators (Robot Movement)
# =====================================================================

class RobotActuators:
    """Actuators execute the selected movement."""

    def __init__(self, env: GridEnvironment):
        self.env = env

    def move(self, action: str) -> bool:
        x, y = self.env.robot_pos
        if action == "up":
            new_pos = (x - 1, y)
        elif action == "down":
            new_pos = (x + 1, y)
        elif action == "left":
            new_pos = (x, y - 1)
        elif action == "right":
            new_pos = (x, y + 1)
        else:
            return False

        if self.env.is_free(*new_pos):
            self.env.robot_pos = new_pos
            return True
        return False


# =====================================================================
# 4) Main Simulation Loop (Putting it all together)
# =====================================================================

def main():
    # Environment
    env = GridEnvironment(width=6, height=6, obstacle_prob=0.2)
    print("Initial grid:")
    env.print_grid()

    # Sensors and agent
    sensors = RobotSensors(env)
    agent = SimpleNavigationAgent(sensors)
    actuators = RobotActuators(env)

    print("\n--- Robot Navigation Simulation ---")
    step = 0
    max_steps = 30

    while True:
        pos = env.robot_pos
        goal = env.goal
        print(f"\nStep {step}: Robot at {pos}, Goal at {goal}")
        env.print_grid()

        if pos == goal:
            print("\n🎉 Goal reached!")
            break

        action = agent.choose_action()
        if action is None:
            print("\n🚧 No safe move; stuck.")
            break

        print(f"Agent selects action: {action}")
        moved = actuators.move(action)
        if not moved:
            print("⚠️  Actuator failed to move (blocked?).")

        step += 1
        if step >= max_steps:
            print("\n⏳ Maximum steps reached.")
            break

    print("\nFinal grid:")
    env.print_grid()


if __name__ == "__main__":
    main()

