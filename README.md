# JBK AUTO BOT — Vision

Windows desktop visual assistant for MTA: Province.

## Current prototype
- Finds a visible MTA/GTA/Province window.
- Captures that window while it is open.
- Uses OpenCV HSV color thresholding to highlight colored visual candidates.
- Lets you adjust hue/saturation/value thresholds.
- Stops capture if the game window closes.
- Keeps its control window above other windows.

This prototype is a visual detector only. It does not control the character, automate carrying or delivery, inject into the game, read process memory, or evade anti-cheat. Check the server rules before using automation.

## Run from source
Windows 10/11, Python 3.11:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python app.py
```

Open MTA: Province in windowed mode, then press **Старт**. Adjust HSV values until the desired colored marker is outlined.

## Download the EXE
Open the repository's **Actions** tab, select **Build Windows EXE**, and download the artifact named **JBK-AUTO-BOT-Windows** after a successful run.
