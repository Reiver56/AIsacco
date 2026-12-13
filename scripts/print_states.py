from env.log_reader import read_states
from env.paths import find_log


def main() -> None:
    for state in read_states(find_log()):
        player = state["player"]
        player_input = state.get("input")
        print(state["frame"], player["x"], player["y"], player_input)


if __name__ == "__main__":
    main()
