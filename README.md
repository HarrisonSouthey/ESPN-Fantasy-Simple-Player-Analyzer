# ESPN Fantasy Simple Player Analyzer

A Python Tkinter desktop app that pulls live free agents from an ESPN Fantasy Basketball league, ranks them using a custom scoring formula, and displays the top waiver target alongside the next two runners-up with player headshots.

## Features
- Intro screen for entering your **League ID** (plus optional `SWID` and `ESPN_S2` cookies for private leagues)
- Live free-agent data pulled via `espn-api`
- Custom projected score ranking (`PTS + 1.2 * REB + 1.5 * AST`, with `OUT`/`SUSPENDED` players zeroed out)
- Card UI showing the top pick, 2 runners-up, headshots, and `Top` / `Previous` / `Next` navigation

## Requirements
- Python 3
- `espn-api`
- `Pillow`

## Install & Run
```bash
pip install espn-api pillow
python your_script_name.py
