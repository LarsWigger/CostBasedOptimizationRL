from typing import Optional, TypedDict
import gymnasium as gym
from gymnasium.utils.env_checker import check_env
from rl_zoo3.environment.Pipeline import ColumnName, ErrorClass, Algorithm, Pipeline, VALID_ALGORITHMS_BY_COLUMN_AND_ERROR
from rl_zoo3.environment.Dataset import DatasetSample

class AlgorithmChange(TypedDict):
    column: int
    errorClass: int
    algorithm: int

class OptimizationEnv(gym.Env):
    def __init__(self):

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
            [pipeline_step] * num_steps
        )

        # Define what actions are available (4 directions)
        self.action_space = gym.spaces.OneOf((
            # adjust algorithm implementation
            pipeline_step,
            # exchange steps
            gym.spaces.Tuple([gym.spaces.Discrete(num_steps), gym.spaces.Discrete(num_steps - 1)])
        ))

    def _get_obs(self):
        """Convert internal state to observation format.

        """
        return self._pipeline.observation()
    
    def _get_info(self):
        """Compute auxiliary information for debugging.

        """
        return { "pipeline": self._pipeline.info() }
    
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
        self._pipeline = Pipeline(None, np_random=self.np_random)
        self._dataset = DatasetSample(7, np_random=self.np_random)

        observation = self._get_obs()
        info = self._get_info()
        return observation, info
    
    def step(self, action: tuple[int, AlgorithmChange | tuple[int, int]]):
        """Execute one timestep within the environment.

        Returns:
            tuple: (observation, reward, terminated, truncated, info)
        """
        # Map the discrete action (0-3) to a movement direction
        if isinstance(action[1], tuple):
            if action[1][0] != action[1][1]:
                self._pipeline.exchange_steps(action[1][0], action[1][1])
                terminated = False
            else:
                terminated = True
        else:
            column_name = ColumnName.from_code(action[1]["column"])
            error_class = ErrorClass(action[1]["errorClass"])
            algorithm = Algorithm(action[1]["algorithm"])
            if algorithm in VALID_ALGORITHMS_BY_COLUMN_AND_ERROR[column_name][error_class]:
                self._pipeline.modify_algorithm(column_name, error_class, algorithm)
                terminated = False
            else:
                terminated = True
        # We don't use truncation in this simple environment
        # (could add a step limit here if desired)
        truncated = False

        # Simple reward structure: +1 for reaching target, 0 otherwise
        if not terminated:
            reward = self._dataset.execute_pipeline(self._pipeline).error_score()
        else:
            reward = -1000000

        observation = self._get_obs()
        info = self._get_info()

        return observation, reward, terminated, truncated, info

if __name__ == "__main__":
    gym.register(
        id="gymnasium_env/OptimizationEnv-v0",
        entry_point=OptimizationEnv,
        max_episode_steps=300,  # Prevent infinite episodes
    )

    env = gym.make("gymnasium_env/OptimizationEnv-v0")
    try:
        check_env(env)
        print("Environment passes all checks!")
    except Exception as e:
        print(f"Environment has issues: {e}")