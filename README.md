<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="docs/banner-dark.svg">
    <img alt="Stickman Studio: trace it, animate it, ship it" src="docs/banner-light.svg" width="100%">
  </picture>
</p>

<p align="center">
  <a href="https://github.com/isaacreign97/stickman-studio/releases/latest"><img alt="Download the latest release" src="https://img.shields.io/github/v/release/isaacreign97/stickman-studio?label=download&style=for-the-badge&color=e3222b"></a>
  <img alt="Windows 10 and 11" src="https://img.shields.io/badge/windows-10%20%7C%2011-2457c5?style=for-the-badge">
  <a href="LICENSE"><img alt="MIT licence" src="https://img.shields.io/badge/licence-MIT-444444?style=for-the-badge"></a>
  <img alt="No AI" src="https://img.shields.io/badge/AI-none-2f9e5a?style=for-the-badge">
</p>

<p align="center">
  <a href="#-watch-it-in-action"><b>▶ Videos</b></a> &nbsp;·&nbsp;
  <a href="#download-and-install-windows-10--11-64-bit"><b>Download</b></a> &nbsp;·&nbsp;
  <a href="#what-it-does"><b>Features</b></a> &nbsp;·&nbsp;
  <a href="#licence"><b>Licence</b></a>
</p>

<p align="center">
  <img alt="A looping sword duel between two stickmen, made in Stickman Studio's Animate screen" src="docs/sword_duel.gif" width="720">
  <br><sub><i>Made in Stickman Studio's Animate screen: two stickmen, 25 fps, a seamless loop.</i></sub>
</p>

<table align="center">
  <tr>
    <td align="center" width="33%"><h3>🎬 Trace</h3>Open any video, click the 12 joints on a few key frames. The in-betweens are made for you.</td>
    <td align="center" width="33%"><h3>🦴 Animate</h3>No video? Pose stickmen like puppets, draw frame by frame, or rig your own drawings.</td>
    <td align="center" width="33%"><h3>🎮 Ship</h3>Export GIF, MP4, PNG frames and sprite sheets with JSON for Unity and other engines.</td>
  </tr>
</table>

Stickman Studio is a free Windows app for making 2D stickman animation. No AI, no account, no internet:
everything is plain geometry running on your own computer.

## ▶ Watch it in action

**Showcase (5½ min):** one move made from start to finish in Source, Trace and Review, then posing, drawing,
painting a prop and rigging your own character in Animate, and how the sword duel was built.

https://github.com/user-attachments/assets/22fc7c46-6581-42ae-a4b8-c7b8aa7fd0ac

**Setup (2 min):** download, unzip and run, including what to click if Windows says "Windows protected your PC".

https://github.com/user-attachments/assets/6df2cdf8-008c-4e43-9174-22a69ac86fef

## Download and install (Windows 10 / 11, 64-bit)

1. Open the [**Releases**](../../releases/latest) page and download `Stickman-Studio-…-windows-x64.zip`.
2. Unzip it anywhere (for example your Desktop or `C:\Programs`). Keep the whole folder together.
3. Double-click **`Stickman Studio.exe`**. A short tour shows you around the first time (F1 brings it back).

Your work is saved in **`Documents\Stickman Studio`**. Nothing needs installing: Python and every library are
inside the folder. To uninstall, delete the folder.

> **"Windows protected your PC"?** The app isn't code-signed yet, so Windows SmartScreen warns about it the first
> time. Click **More info → Run anyway**. The full source code is in this repository, and you can make the
> .exe yourself (see **Other ways to get Stickman Studio** just below).

<details>
<summary><b>Other ways to get Stickman Studio (optional)</b></summary>

<br>

You don't need these: the download above is all you need. They're here for anyone who'd rather run the app
straight from this code, or make the download themselves instead of trusting the one on the Releases page.
Both need [Python](https://www.python.org/downloads/) 3.11 or newer on Windows.

### Run it straight from the code

```
py -m pip install -r requirements.txt
py stickman_studio\studio.py
```

Or double-click `Run Stickman Studio.bat`. Options: `--images <folder>` (where moves are kept), and drag a video,
GIF or pictures onto the .bat to open them.

### Make the download yourself

```
py -m pip install -r requirements.txt pyinstaller
py build_exe.py
```

This makes `dist\Stickman Studio\` (the .exe with its own Python built in, and the app's scripts in `app\`) and a
ready-to-use `.zip`.

</details>

## What it does

<table>
  <tr>
    <td width="50%" valign="top"><img alt="1 Source: the sword duel video, frame 22 of 75, with frames 11 to 45 marked as the move" src="docs/screenshot_source.png"><br><b>1 Source</b><br><sub>Step through a video frame by frame and mark the move (here frames 11–45 of the duel).</sub></td>
    <td width="50%" valign="top"><img alt="2 Trace: the 12 joints clicked on the black fighter at key frame 21, with the key-frame grid and joint list" src="docs/screenshot_trace.png"><br><b>2 Trace</b><br><sub>Click the 12 joints on a few key frames; the panel shows what's done and what's next.</sub></td>
  </tr>
  <tr>
    <td width="50%" valign="top"><img alt="3 Review: the traced stickman mid-jump with motion trails, the key frames on the timeline and the fix panel" src="docs/screenshot_review.png"><br><b>3 Review</b><br><sub>Watch it as a clean stickman with motion trails, then fix camera angle, zoom or floating feet.</sub></td>
    <td width="50%" valign="top"><img alt="5 Animate: the sword duel open, with joint handles, onion skin, tools and the timeline" src="docs/screenshot_animate.png"><br><b>5 Animate</b><br><sub>No video needed: pose, key, draw and rig on one timeline for every character and layer.</sub></td>
  </tr>
</table>

<sub>All four screenshots use the sword duel above, made in Stickman Studio and then traced back in it.</sub>

| Screen | What you do there |
|---|---|
| **1 Source** | Open a video, GIF or pictures. Step through it frame by frame, mark the move (I / O) and save its frames. |
| **2 Trace** | Pick the key frames and click the 12 joints (head, neck, waist, hip, knees, feet, elbows, hands). Faded copies of the last frame, carry-forward, smoothing, motion trails, zoom, undo history and automatic backups help. Several fighters in one video can each get their own trace. |
| **3 Review** | Watch the trace as a clean stickman at the real speed. Fix a slanted camera, zoom changes or floating feet, make it run in place, find key poses, compare versions and measure speeds and angles. |
| **3 Review: Turn** | *(new in 3.4)* Traced a move facing the camera? Turn it round to see it side-on (or ¾, or from behind). Each joint gets a depth from plain geometry (a bone never changes length, so a short-looking bone points toward or away from the camera). If a limb goes the wrong way, **Flip depth** turns it round from that key on. Save Fixed Trace, then import it in Animate. |
| **5 Animate** | Animate without a video: drag joints to pose (bones never stretch by accident), set keys and let the in-betweens be made; draw frame by frame with onion skin and layers; paint pictures; rig your own drawings to the skeleton; several characters, a shared timeline, branching stories and a library of reusable characters and props. |

**Camera (Animate, new in 3.4):** a 2D camera that fakes 3D. Key its position, zoom and roll, and **orbit** it round
the stickmen (side, ¾, front, back) or **tilt** it for low and high angles. Shots (Wide, Full, Medium, Close-up)
frame the picked character in one click; **Cuts** jumps between shots instead of moving. Press **C** for the
camera tool (drag to move it, right-drag to roll it) and **V** to look through it. Exports go through the camera.

**Export:** GIF, MP4 video, PNG frames (transparent if you like), pose data (JSON / CSV) and **sprite sheets** with
JSON metadata (frame positions, timing and pivots) for Unity and other engines. A move with several traced characters can
also be exported *(new in 3.5)* as one `<move>_all_poses.json`: every character, frame by frame, on one clock.

![A sprite sheet of the black fighter's attack, exported from the duel](docs/sprite_sheet_example.png)

**Skeleton:** 12 joints, plus 6 optional ones (shoulders, hand tips and toes) you can add only where you need them.

## Licence

Stickman Studio is open source under the [MIT licence](LICENSE). The download also contains Python, Tk, Pillow,
NumPy and OpenCV (with FFmpeg), each under its own licence: see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).

Only trace videos you have the right to use. Moves you make are yours.
