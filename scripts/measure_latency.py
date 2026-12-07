import time
from statistics import mean

from env.log_reader import read_states
from env.paths import find_log

N = 600  # about 10 seconds at 60 lines per second


def main() -> None:
    arrivals = []
    for _state in read_states(find_log()):
        arrivals.append(time.perf_counter())
        if len(arrivals) == N:
            break
    gaps = [(b - a) * 1000 for a, b in zip(arrivals, arrivals[1:], strict=False)]  # in ms
    bursts = sum(1 for g in gaps if g < 1)
    print(f"mean gap: {mean(gaps):.1f} ms")
    print(f"max gap:  {max(gaps):.1f} ms")
    print(f"bursts (gap < 1 ms): {bursts} of {len(gaps)}")


if __name__ == "__main__":
    main()
