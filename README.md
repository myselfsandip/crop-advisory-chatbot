# Voice-Based Crop Advisory Chatbot in Regional Languages

Rule-based advice for Rice, Wheat, Maize, Potato, Tomato and Mustard in English, Hindi and Bengali (36 outcomes). Voice and text chat, crop information, history and feedback. No login.

**Technologies:** Python, Flask, SQLite, HTML, CSS, JavaScript, Bootstrap 5, Web Speech and SpeechSynthesis APIs.

## Setup on Windows
1. Install Python 3.10 or newer from python.org and tick **Add Python to PATH**.
2. Optional: install VS Code from code.visualstudio.com.
3. Extract the ZIP. In VS Code choose File > Open Folder and pick `crop-advisory-chatbot`, then Terminal > New Terminal (PowerShell).

```powershell
py -m venv .venv
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python seed.py
python app.py
```

Open http://127.0.0.1:5000. Press Ctrl+C to stop. Run tests with `python -m pytest`.

`seed.py` creates and fills `crop.db`; the app also does this on start. To recreate it, stop the app, delete `crop.db` and run `python seed.py`.

## Using the chatbot
Choose a language, open Chatbot, pick a crop and then a problem, or type or speak something like "wheat pest". Allow the microphone when asked (or use the icon beside the address bar), and check Windows Settings > Privacy > Microphone. Use Chrome or Edge. Voice recognition usually needs internet. Hindi or Bengali speech output needs that voice installed (Windows Settings > Time & language > Speech). Bootstrap loads from a CDN, so styling needs internet too.

## Troubleshooting
| Problem | Fix |
|---|---|
| `py` not found | Reinstall Python with the PATH option |
| `No module named flask` | Activate `.venv`, then install requirements |
| Port 5000 in use | `flask --app app run --port 5001` |
| Hindi or Bengali reply is not spoken | Use Microsoft Edge, which includes Hindi and Bengali voices. Or open Windows Settings > Time & language > Speech > Add voices, add Hindi and Bengali, then restart the browser |
| No microphone or voice | Type instead; check browser, permission and installed voices |
| History missing after restart | Set `$env:SECRET_KEY="any-long-random-text"` before `python app.py` |

## Structure
- `app.py`: routes and decision engine
- `content.py`: translations, keywords and advisories
- `db.py`, `seed.py`: database
- `templates/`, `static/`: interface
- `tests/`: automated tests

## Database schema
| Table | Columns |
|---|---|
| crops | code, name |
| advisories | id, crop, topic, en, hi, bn |
| consultation_history | id, visitor, advisory_id, created |
| feedback | consultation_id, helpful |

## College demonstration
Show the home page, switch to Bengali, ask a question by voice, replay and stop it, rate the answer, then show History and Crops. Explain the flow: message, keyword match for crop and topic, SQLite lookup, spoken reply.

The advice is general. Ask a Krishi Vigyan Kendra before using any chemical.

## Future enhancements
More crops, login, weather-based alerts, offline assets and expert review of the content.
