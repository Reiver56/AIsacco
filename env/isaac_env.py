import queue
import threading
import time

import gymnasium as gym
import numpy as np

from env.gamepad import N_ACTIONS
from env.log_reader import is_event
from env.observation import OBS_SIZE, state_to_obs
from env.reward import compute_reward


class IsaacEnv(gym.Env):
    """Gymnasium environment around the game: the log gives states, the pad takes actions."""

    metadata = {"render_modes": []}

    def __init__(
        self,
        pad,
        messages,
        focus=None,
        max_steps: int = 2000,
        frame_skip: int = 1,
        state_timeout: float = 5.0,
    ) -> None:
        self.action_space = gym.spaces.MultiDiscrete([N_ACTIONS, N_ACTIONS])  # move, shoot
        self.observation_space = gym.spaces.Box(
            low=-np.inf, high=np.inf, shape=(OBS_SIZE,), dtype=np.float32
        )
        self._pad = pad
        self._focus = focus  # function that brings Isaac to the front, None in the tests
        self.max_steps = max_steps  # after this many steps the episode is cut (truncated)
        self.frame_skip = frame_skip  # how many states we wait after each action
        self.state_timeout = state_timeout  # seconds without states = the game is stuck

        self._queue = queue.Queue()
        threading.Thread(target=self._pump, args=(messages,), daemon=True).start()

        self._state = None  # last state we saw
        self._steps = 0

    def _pump(self, messages) -> None:
        """Runs in a thread: moves every message from the log to the queue."""
        for message in messages:
            self._queue.put(message)

    def _next_message(self, timeout: float) -> dict | None:
        """The next message, or None if nothing arrives in time."""
        try:
            return self._queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def _next_state(self) -> dict | None:
        """The next state (events are skipped), or None if the game is stuck."""
        deadline = time.perf_counter() + self.state_timeout
        while (left := deadline - time.perf_counter()) > 0:
            message = self._next_message(left)
            if message is not None and not is_event(message):
                return message
        return None
        
    def _wait_for_start(self, timeout: float) -> bool:
        """Skip messages until a game_started event. False if it does not arrive."""
        deadline = time.perf_counter() + timeout
        while (left := deadline - time.perf_counter()) > 0:
            message = self._next_message(left)
            if message is not None and is_event(message) and message["event"] == "game_started":
                return True
        return False

    def reset(self, *, seed=None, options=None):
        super().reset(seed=seed)
        if self._focus is not None:
            self._focus()
        self._pad.release()  # no stick held from the last episode
        for _ in range(3):  # like test_resets: try again if the press is lost
            self._pad.reset_run(hold=0.3)
            if self._wait_for_start(timeout=5.0):
                break
        else:
            raise RuntimeError("the run did not restart after 3 tries")

        self._state = self._next_state()
        if self._state is None:
            raise RuntimeError("no state after the restart")
        self._steps = 0
        return state_to_obs(self._state), {}    

    def step(self, action):
        move, shoot = int(action[0]), int(action[1])
        self._pad.act(move=move, shoot=shoot)

        curr = None
        for _ in range(self.frame_skip):  # the same action for frame_skip states
            curr = self._next_state()
            if curr is None:
                break
        if curr is None:  # the game is stuck (death screen, menu, crash)
            return state_to_obs(self._state), 0.0, False, True, {"stuck": True}

        reward = compute_reward(self._state, curr)
        self._state = curr
        self._steps += 1

        terminated = curr["player"]["hearts"] <= 0  # death: the true end of the episode
        truncated = self._steps >= self.max_steps  # time limit: we cut it, it is not an end
        info = {"lag": self._queue.qsize()}  # states waiting: if it grows, we are too slow
        return state_to_obs(curr), reward, terminated, truncated, info

    def close(self) -> None:
        self._pad.release()