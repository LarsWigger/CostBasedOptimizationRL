from typing import Optional
import numpy as np
import gymnasium as gym
from Pipeline import ColumnName, ErrorClass, Algorithm, Step, Pipeline

class OptimizationEnv(gym.Env):
    def __init__(self):

        # initialize pipeline - will be set randomly in reset()
        self._pipeline = Pipeline()

        # Define what the agent can observe
        num_steps = 4
        pipeline_step = gym.spaces.Dict(
            { 
                "column": gym.spaces.Discrete(len(ColumnName)),
                "errorClass": gym.spaces.Discrete(len(ErrorClass)),
                "algorithm": gym.spaces.Discrete(len(Algorithm))
             }
        )
        self.observation_space = gym.spaces.Tuple(
            [pipeline_step] *len(self._pipeline.steps)
        )

        # Define what actions are available (4 directions)
        self.action_space = gym.spaces.OneOf((
            # adjust algorithm implementation
            pipeline_step,
            # exchange steps
            gym.spaces.Tuple(gym.spaces.Discrete(num_steps), gym.spaces.Discrete(num_steps - 1))
        ))

    def _get_obs(self):
        """Convert internal state to observation format.

        Returns:
            dict: Observation with agent and target positions
        """
        return {"agent": self._agent_location, "target": self._target_location}
    
    def _get_info(self):
        """Compute auxiliary information for debugging.

        Returns:
            dict: Info with distance between agent and target
        """
        return {
            "distance": np.linalg.norm(
                self._agent_location - self._target_location, ord=1
            )
        }
    
    def reset(self, seed: Optional[int] = None, options: Optional[dict] = None):
        """Start a new episode.

        Args:
            seed: Random seed for reproducible episodes
            options: Additional configuration (unused in this example)

        Returns:
            tuple: (observation, info) for the initial state
        """
        # IMPORTANT: Must call this first to seed the random number generator
        super().reset(seed=seed)

        # Reset state
        self._pipeline() = Pipeline()

        observation = self._get_obs()
        info = self._get_info()

        return observation, info
    
    def step(self, action):
        """Execute one timestep within the environment.

        Args:
            action: The action to take (0-3 for directions)

        Returns:
            tuple: (observation, reward, terminated, truncated, info)
        """
        # Map the discrete action (0-3) to a movement direction
        direction = self._action_to_direction[action]

        # Update agent position, ensuring it stays within grid bounds
        # np.clip prevents the agent from walking off the edge
        self._agent_location = np.clip(
            self._agent_location + direction, 0, self.size - 1
        )

        # Check if agent reached the target
        terminated = np.array_equal(self._agent_location, self._target_location)

        # We don't use truncation in this simple environment
        # (could add a step limit here if desired)
        truncated = False

        # Simple reward structure: +1 for reaching target, 0 otherwise
        # Alternative: could give small negative rewards for each step to encourage efficiency
        reward = 1 if terminated else 0

        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, truncated, info