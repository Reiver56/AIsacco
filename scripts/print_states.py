from env.log_reader import read_states
from env.paths import find_log


def main() -> None:
    for state in read_states(find_log()):
        print(state["frame"], state["player"]["x"], state["player"]["y"])


if __name__ == "__main__":
    main()
