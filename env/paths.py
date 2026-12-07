import os
import sys
from pathlib import Path

GAME_FOLDER = "Binding of Isaac Repentance"


def candidate_paths() -> list[Path]:
    """Places where the game usually writes log.txt, for this system."""
    home = Path.home()
    if sys.platform == "win32":
        return [
            home / "Documents" / "My Games" / GAME_FOLDER / "log.txt",
            home / "OneDrive" / "Documents" / "My Games" / GAME_FOLDER / "log.txt",
        ]
    if sys.platform == "darwin":
        return [home / "Library" / "Application Support" / GAME_FOLDER / "log.txt"]
    # Linux: the game runs with Proton, inside the Steam folder
    proton = "steamapps/compatdata/250900/pfx/drive_c/users/steamuser/Documents/My Games"
    return [
        home / ".local/share/Steam" / proton / GAME_FOLDER / "log.txt",
        home / ".steam/steam" / proton / GAME_FOLDER / "log.txt",
    ]


def find_log() -> Path:
    """Return the path of log.txt. The game must have been started once."""
    from_env = os.environ.get("ISAAC_LOG")
    if from_env:
        return Path(from_env)
    for path in candidate_paths():
        if path.exists():
            return path
    tried = "\n".join(str(p) for p in candidate_paths())
    raise FileNotFoundError(f"log.txt not found. Set ISAAC_LOG. Tried:\n{tried}")
