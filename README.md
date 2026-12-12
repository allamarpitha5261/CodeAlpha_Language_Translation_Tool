# CodeAlpha Language Translation Tool

A responsive browser-based translation interface with automatic source-language detection, language swapping, character count, copy and clear controls, and clear error messages.

## Run in VS Code on Windows

1. Open this folder in VS Code and open **Terminal → New Terminal**.
2. Make sure the terminal is in this project folder. If needed, run:

   ```powershell
   cd "$env:USERPROFILE\OneDrive\CodeAlpha_Language_Translation_Tool"
   ```

3. Start the local server with the virtual environment's Python:

   ```powershell
   .\.venv\Scripts\python.exe app.py
   ```

4. Open **http://127.0.0.1:8000** in your browser.
5. Leave the terminal running while you use the app. Press **Ctrl+C** there to stop it.

No activation policy change or additional Python package installation is needed. The server calls Google's public web translation endpoint, so an internet connection is required; this endpoint is not the paid Google Cloud Translation API and may change or rate-limit requests.

## Files

- `app.py` — local web server and translation API request
- `index.html` — translator interface
- `styles.css` — responsive styling
- `script.js` — language controls and browser interactions

