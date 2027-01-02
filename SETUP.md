# How my profile works

The profile is a terminal drawn with small SVGs. GitHub doesn't allow links inside an SVG in a README, so each project and contact line is its own picture with its own link. `generate.py` stacks them so they look like one window.

- `generate.py` holds the text, the links and the drawing code. It also writes `README.md`, so don't edit that file by hand.
- `make_portrait.py` turns `assets/profile.png` into the characters in `assets/portrait.txt`.
- `terminal/` holds the finished SVGs: dark and light, for desktop and for phones.
- A GitHub Action runs `generate.py` every day to refresh the contribution numbers. If GitHub can't be reached, it stops and the last pictures stay up.

## Change something

Edit the lists at the top of `generate.py` (skills, projects, contact), then run:

```bash
GITHUB_TOKEN=$(gh auth token) python generate.py
```

For a new photo, replace `assets/profile.png` and run:

```bash
pip install pillow
python make_portrait.py
```

Adjust `CROP` in `make_portrait.py` if the face isn't centred.
