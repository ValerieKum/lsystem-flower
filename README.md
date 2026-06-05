# L-System: A Flower Grown From One Rule

An L-system grows a flower from a single rule applied over and over, turning a string rewrite into a plant.

Part of my portfolio of small, from-scratch visualisations of computer-science ideas. Built on numpy and matplotlib, so every moving part is visible.

## Setup

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

## Run

```bash
python lsystem_flower.py                  # live animated window
python lsystem_flower.py --save out.gif   # export a looping GIF
python lsystem_flower.py --save out.mp4   # smaller file, best for the web (needs ffmpeg)
```
