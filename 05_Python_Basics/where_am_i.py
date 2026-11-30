from pathlib import Path

print("running in:      ", Path.cwd())
print("script is in:    ", Path(__file__).resolve().parent)
print("data/ found here?", Path("data/abstracts").exists())
