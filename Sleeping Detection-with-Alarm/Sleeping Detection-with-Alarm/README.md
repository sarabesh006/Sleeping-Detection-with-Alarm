# Classroom Drowsiness Indicator

A webcam prototype that detects **prolonged eye closure** and raises a local audible alarm. If configured, it also sends a Telegram message to a phone.

## Important limitations and classroom use

- Sustained eye closure is only a rough indicator. This prototype cannot determine whether a student is asleep and can produce false alerts (for example, when someone blinks slowly, looks down, or the camera cannot see their eyes).
- Face detection can miss students, especially when they are far from the camera, turned away, or in poor lighting. Test camera placement and thresholds before relying on alerts.
- Get appropriate school approval and give students notice before using a camera. Video frames are processed locally and are not recorded or uploaded. Telegram messages contain no image or student identity.
- Treat every alert as a prompt for a human to check in, not as proof of sleeping or a basis for discipline.

## Setup

Use Python 3.10 or newer in a virtual environment. On first run, the app downloads Google's Face Landmarker model to the local application cache; video frames remain local and are not uploaded.

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

## Run

Without Telegram configuration, the app uses only the local alarm:

```powershell
python main.py
```

For Telegram alerts, create a bot with Telegram's BotFather, start a chat with that bot, and set both environment variables in PowerShell. Keep the bot token private:

```powershell
$env:TELEGRAM_BOT_TOKEN = "your-bot-token"
$env:TELEGRAM_CHAT_ID = "your-chat-id"
python main.py
```

The bot must be able to message the configured chat. Set both variables to enable Telegram alerts. If only one is set, Telegram alerts are disabled with a warning and the app continues using the local alarm. The app does not ask for or store credentials in files.

Options:

```powershell
python main.py --camera 0 --closed-seconds 3 --eye-closed-threshold 0.60 --max-faces 10
```

Press **Q** while the camera window is active to quit. Adjust the eye-closure threshold and duration only after testing with the actual camera and lighting.

If the camera briefly stops delivering frames, the app retries for up to five seconds. If it still cannot read frames, close other apps using the camera, check Windows camera privacy permissions, reconnect the camera, or try a different index with `python main.py --camera 1`.

## Tests

```powershell
python -m unittest -v
```
