# Weather Application (Python)

A beginner-friendly desktop weather application built with Python, Tkinter, and the free Open-Meteo weather API.

## Features

- Search for a city by name
- Show current temperature and weather conditions
- Show feels-like temperature, humidity, and wind speed
- Display a 3-day forecast
- No API key required
- Simple graphical interface

## Requirements

- Python 3.10 or newer
- Internet connection
- Tkinter (included with most standard Windows Python installations)

## Run in Visual Studio Code

1. Download and extract this project folder.
2. Open Visual Studio Code.
3. Choose **File > Open Folder** and select `Weather-Application`.
4. Open the VS Code terminal using **Terminal > New Terminal**.
5. Install the required package:

   ```bash
   python -m pip install -r requirements.txt
   ```

6. Run the application:

   ```bash
   python app.py
   ```

If `python` does not work on Windows, try `py` instead:

```bash
py -m pip install -r requirements.txt
py app.py
```

## How it works

1. The app sends the city name to the Open-Meteo geocoding service.
2. It receives the city's latitude and longitude.
3. It requests current weather and a 3-day forecast.
4. Tkinter displays the returned information in a desktop window.

## API

- Geocoding: https://geocoding-api.open-meteo.com/v1/search
- Forecast: https://api.open-meteo.com/v1/forecast
- Documentation: https://open-meteo.com/en/docs

Weather data is provided by Open-Meteo. This is an independent learning project and is not affiliated with Open-Meteo.

## GitHub upload

1. Sign in at https://github.com.
2. Create a new **Public** repository named `Weather-Application`.
3. Choose **Add file > Upload files**.
4. Upload `app.py`, `requirements.txt`, and `README.md`.
5. Select **Commit changes**.

## License

This project is available for learning and personal portfolio use.
