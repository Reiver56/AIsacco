from pathlib import Path

from env.log_reader import read_states

LOG = (
    Path.home()
    / "Documents"
    / "My Games"
    / "Binding of Isaac Repentance"
    / "log.txt"
)

for state in read_states(LOG):
    print(state["frame"], state["player"]["x"], state["player"]["y"])