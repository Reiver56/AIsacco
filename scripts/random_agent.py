import time

from env import window
from env.gamepad import GamepadController
from env.isaac_env import IsaacEnv
from env.log_reader import read_messages
from env.paths import find_log

DURATION = 10 * 60  # seconds: the spike exit test is 10 minutes


def run(pad, duration: float = DURATION) -> None:
    """Play random actions for `duration` seconds and print the metrics."""
    env = IsaacEnv(pad, read_messages(find_log()), focus=window.focus_game)
    episodes = {"death": 0, "time": 0, "stuck": 0}
    step_times = []
    max_lag = 0
    start = time.perf_counter()

    env.reset()
    episode_reward = 0.0
    while time.perf_counter() - start < duration:
        t = time.perf_counter()
        _, reward, terminated, truncated, info = env.step(env.action_space.sample())
        step_times.append(time.perf_counter() - t)
        max_lag = max(max_lag, info.get("lag", 0))
        episode_reward += reward

        if terminated or truncated:
            reason = "stuck" if info.get("stuck") else "death" if terminated else "time"
            episodes[reason] += 1
            print(f"episode end: {reason}, reward {episode_reward:.1f}, steps {len(step_times)}")
            env.reset()
            episode_reward = 0.0

    env.close()
    seconds = time.perf_counter() - start
    print(
        f"steps: {len(step_times)} in {seconds:.0f} s, {len(step_times) / seconds:.1f} per second"
    )
    print(
        f"step time: mean {1000 * sum(step_times) / len(step_times):.0f} ms, "
        f"max {1000 * max(step_times):.0f} ms"
    )
    print(f"max lag: {max_lag} states")
    print(f"episodes: {episodes}")


def main() -> None:
    """Create a new pad. It works only if Isaac starts after this script (see docs/setup.md)."""
    with GamepadController() as pad:
        run(pad)


if __name__ == "__main__":
    main()
