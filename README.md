# Tactics Board

Live camera overlay tool for drawing arrows on a video feed — useful for tactical analysis, presentations, or annotations.

## Requirements

[pixi](https://prefix.dev/docs/pixi/overview) (manages all dependencies automatically).

## Run

```bash
pixi run start
```

## Features

- **Fullscreen live camera feed** from the default camera (index 0)
- **Spline arrows** drawn with cubic interpolation through your control points, with a filled arrowhead
- **Live preview** — the arrow tip follows your cursor before you commit the final point
- **Three arrow colors** selectable at any time; each arrow remembers its color
- **Pause / freeze** the frame while keeping annotations visible
- **Zoom** into the center of the frame (1×–8×)
- **Screenshot** saves the current frame with all arrows composited

## Keymap

| Key | Action |
|---|---|
| `Q` / `ESC` | Quit |
| `Space` | Pause / resume camera feed |
| `C` | Clear all arrows |
| `R` | Cancel the arrow currently being drawn |
| `S` | Save screenshot to `screenshots/` |
| `1` | Arrow color: red |
| `2` | Arrow color: green |
| `3` | Arrow color: blue |
| `+` / `=` | Zoom in (+0.1 per press, max 8×) |
| `-` | Zoom out (−0.1 per press, min 1×) |
| `0` | Reset zoom to 1× |

## Mouse

| Action | Effect |
|---|---|
| Left-click | Add a control point to the current arrow |
| Left-click near last point | Finish and commit the arrow |

The active arrow color is shown as a small circle in the top-left corner.
