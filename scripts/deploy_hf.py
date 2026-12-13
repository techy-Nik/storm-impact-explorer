"""Deploy the app to a Hugging Face Space (Docker SDK) in one commit.

One-time setup: log in with a *write* token from https://huggingface.co/settings/tokens
    python -c "from huggingface_hub import login; login()"
Then, from the project root:
    python scripts/deploy_hf.py
"""
from pathlib import Path

from huggingface_hub import CommitOperationAdd, HfApi, whoami

ROOT = Path(__file__).resolve().parent.parent
SPACE_NAME = "storm-impact-explorer"
GITHUB = "https://github.com/techy-Nik/storm-impact-explorer"

FILES = ["app.py", "storm_data.py", "requirements.txt", "Dockerfile", ".dockerignore",
         "data/storm_events_2016_2025.csv"]
FOLDERS = ["assets", "storm_clock"]

SPACE_README = f"""---
title: Storm Impact Explorer
emoji: 🌪️
colorFrom: blue
colorTo: gray
sdk: docker
app_port: 7860
pinned: false
short_description: Where, when and which storms hurt U.S. states (NOAA)
---

# Storm Impact Explorer

Dash app on the NOAA Storm Events Database (2016-2025) for state emergency-management directors.
NJIT Data Visualization final project by Ashvin Sharma, Nikunj Kantaria and Sahaj Singh.

Code, data and how to run it locally: {GITHUB}
"""


def main() -> None:
    user = whoami()["name"]
    repo_id = f"{user}/{SPACE_NAME}"
    api = HfApi()
    api.create_repo(repo_id, repo_type="space", space_sdk="docker", exist_ok=True)

    ops = [CommitOperationAdd(path_in_repo="README.md", path_or_fileobj=SPACE_README.encode("utf-8"))]
    paths = [ROOT / f for f in FILES]
    for folder in FOLDERS:
        paths += [p for p in (ROOT / folder).rglob("*") if p.is_file() and "__pycache__" not in p.parts]
    for p in paths:
        ops.append(CommitOperationAdd(path_in_repo=p.relative_to(ROOT).as_posix(), path_or_fileobj=str(p)))

    api.create_commit(repo_id, repo_type="space", operations=ops,
                      commit_message="Deploy Storm Impact Explorer")
    print(f"Uploaded {len(ops)} files.")
    print(f"Space:   https://huggingface.co/spaces/{repo_id}")
    print(f"App URL: https://{user.lower()}-{SPACE_NAME}.hf.space")


if __name__ == "__main__":
    main()
