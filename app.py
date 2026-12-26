import tkinter as tk
from tkinter import messagebox
import threading
import requests
from datetime import datetime

GEOCODING_URL = "https://geocoding-api.open-meteo.com/v1/search"
WEATHER_URL = "https://api.open-meteo.com/v1/forecast"

WEATHER_CODES = {
    0: "Clear sky",
    1: "Mainly clear",
    2: "Partly cloudy",
    3: "Overcast",
    45: "Fog",
    48: "Depositing rime fog",
    51: "Light drizzle",
    53: "Moderate drizzle",
    55: "Dense drizzle",
    61: "Slight rain",
    63: "Moderate rain",
    65: "Heavy rain",
    71: "Slight snow",
    73: "Moderate snow",
    75: "Heavy snow",
    80: "Rain showers",
    81: "Moderate rain showers",
    82: "Violent rain showers",
    95: "Thunderstorm",
    96: "Thunderstorm with hail",
    99: "Heavy thunderstorm with hail",
}


def get_weather_icon(code):
    """Return a simple emoji for a weather code."""
    if code == 0:
        return "☀"
    if code in (1, 2):
        return "🌤"
    if code == 3:
        return "☁"
    if code in (45, 48):
        return "🌫"
    if code in (51, 53, 55, 61, 63, 65, 80, 81, 82):
        return "🌧"
    if code in (71, 73, 75):
        return "❄"
    if code in (95, 96, 99):
        return "⛈"
    return "🌡"


def fetch_weather(city):
    """Find a city and get its current weather and 3-day forecast."""
    location_response = requests.get(
        GEOCODING_URL,
        params={"name": city, "count": 1, "language": "en", "format": "json"},
        timeout=15,
    )
    location_response.raise_for_status()
    location_data = location_response.json()

    if not location_data.get("results"):
        raise ValueError("City not found. Check the spelling and try again.")

    place = location_data["results"][0]
    latitude = place["latitude"]
    longitude = place["longitude"]

    weather_response = requests.get(
        WEATHER_URL,
        params={
            "latitude": latitude,
            "longitude": longitude,
            "current": (
                "temperature_2m,relative_humidity_2m,apparent_temperature,"
                "is_day,precipitation,weather_code,wind_speed_10m"
            ),
            "daily": "weather_code,temperature_2m_max,temperature_2m_min",
            "forecast_days": 3,
            "timezone": "auto",
        },
        timeout=15,
    )
    weather_response.raise_for_status()
    return place, weather_response.json()


class WeatherApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Weather App")
        self.root.geometry("620x690")
        self.root.minsize(520, 620)
        self.root.configure(bg="#eaf3ff")

        self.city_entry = None
        self.search_button = None
        self.status_label = None
        self.result_frame = None

        self.build_interface()

    def build_interface(self):
        header = tk.Frame(self.root, bg="#1769aa", padx=24, pady=22)
        header.pack(fill="x")

        tk.Label(
            header,
            text="WEATHER APP",
            font=("Arial", 23, "bold"),
            fg="white",
            bg="#1769aa",
        ).pack()

        tk.Label(
            header,
            text="Check live weather for any city",
            font=("Arial", 11),
            fg="#e4f2ff",
            bg="#1769aa",
        ).pack(pady=(5, 0))

        search_frame = tk.Frame(self.root, bg="#eaf3ff", padx=24, pady=20)
        search_frame.pack(fill="x")

        tk.Label(
            search_frame,
            text="Enter city name",
            font=("Arial", 11, "bold"),
            bg="#eaf3ff",
            fg="#17324d",
        ).pack(anchor="w", pady=(0, 7))

        entry_row = tk.Frame(search_frame, bg="#eaf3ff")
        entry_row.pack(fill="x")

        self.city_entry = tk.Entry(
            entry_row,
            font=("Arial", 13),
            relief="solid",
            bd=1,
        )
        self.city_entry.pack(side="left", fill="x", expand=True, ipady=10)
        self.city_entry.insert(0, "Tirupati")
        self.city_entry.bind("<Return>", lambda event: self.search_weather())

        self.search_button = tk.Button(
            entry_row,
            text="Search",
            font=("Arial", 11, "bold"),
            bg="#1769aa",
            fg="white",
            activebackground="#0f5288",
            activeforeground="white",
            relief="flat",
            padx=18,
            pady=9,
            command=self.search_weather,
            cursor="hand2",
        )
        self.search_button.pack(side="left", padx=(10, 0))

        self.status_label = tk.Label(
            self.root,
            text="Enter a city and press Search.",
            font=("Arial", 10),
            bg="#eaf3ff",
            fg="#536b82",
        )
        self.status_label.pack(pady=(0, 8))

        self.result_frame = tk.Frame(
            self.root, bg="white", padx=22, pady=18,
            highlightbackground="#d5e3f1", highlightthickness=1
        )
        self.result_frame.pack(fill="both", expand=True, padx=24, pady=(4, 20))

        tk.Label(
            self.result_frame,
            text="Your weather will appear here",
            font=("Arial", 14),
            bg="white",
            fg="#7890a8",
        ).pack(expand=True)

        footer = tk.Label(
            self.root,
            text="Weather data provided by Open-Meteo",
            font=("Arial", 9),
            bg="#eaf3ff",
            fg="#71869a",
        )
        footer.pack(pady=(0, 10))

    def search_weather(self):
        city = self.city_entry.get().strip()
        if not city:
            messagebox.showwarning("Missing city", "Please enter a city name.")
            return

        self.search_button.config(state="disabled", text="Loading...")
        self.status_label.config(text="Getting weather information...")
        threading.Thread(
            target=self.load_weather, args=(city,), daemon=True
        ).start()

    def load_weather(self, city):
        try:
            place, data = fetch_weather(city)
            self.root.after(0, self.show_weather, place, data)
        except requests.exceptions.RequestException:
            self.root.after(
                0, self.show_error,
                "Could not connect to the weather service. Check your internet connection."
            )
        except ValueError as error:
            self.root.after(0, self.show_error, str(error))
        except (KeyError, IndexError, TypeError):
            self.root.after(
                0, self.show_error,
                "The weather service returned unexpected data. Please try again."
            )

    def show_error(self, message):
        self.search_button.config(state="normal", text="Search")
        self.status_label.config(text="Unable to get weather.")
        messagebox.showerror("Weather error", message)

    def show_weather(self, place, data):
        self.search_button.config(state="normal", text="Search")
        current = data["current"]
        daily = data["daily"]

        city_name = place.get("name", "Unknown city")
        country = place.get("country", "")
        code = current["weather_code"]
        description = WEATHER_CODES.get(code, "Unknown conditions")
        icon = get_weather_icon(code)

        for widget in self.result_frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.result_frame,
            text=f"{city_name}, {country}",
            font=("Arial", 19, "bold"),
            bg="white",
            fg="#17324d",
        ).pack()

        tk.Label(
            self.result_frame,
            text=f"{icon}  {current['temperature_2m']}°C",
            font=("Arial", 35, "bold"),
            bg="white",
            fg="#1769aa",
        ).pack(pady=(10, 0))

        tk.Label(
            self.result_frame,
            text=description,
            font=("Arial", 13),
            bg="white",
            fg="#536b82",
        ).pack(pady=(0, 15))

        details = tk.Frame(self.result_frame, bg="#f0f6fc", padx=10, pady=12)
        details.pack(fill="x", pady=5)

        values = [
            ("Feels like", f"{current['apparent_temperature']}°C"),
            ("Humidity", f"{current['relative_humidity_2m']}%"),
            ("Wind speed", f"{current['wind_speed_10m']} km/h"),
        ]

        for label, value in values:
            item = tk.Frame(details, bg="#f0f6fc")
            item.pack(side="left", expand=True, fill="x")
            tk.Label(
                item, text=value, font=("Arial", 12, "bold"),
                bg="#f0f6fc", fg="#17324d"
            ).pack()
            tk.Label(
                item, text=label, font=("Arial", 9),
                bg="#f0f6fc", fg="#647b91"
            ).pack(pady=(4, 0))

        tk.Label(
            self.result_frame,
            text="3-DAY FORECAST",
            font=("Arial", 12, "bold"),
            bg="white",
            fg="#17324d",
        ).pack(anchor="w", pady=(20, 10))

        forecast_frame = tk.Frame(self.result_frame, bg="white")
        forecast_frame.pack(fill="x")

        for index, date_text in enumerate(daily["time"]):
            date_object = datetime.strptime(date_text, "%Y-%m-%d")
            day_name = date_object.strftime("%a")
            day_code = daily["weather_code"][index]
            day_icon = get_weather_icon(day_code)
            low = daily["temperature_2m_min"][index]
            high = daily["temperature_2m_max"][index]

            day_card = tk.Frame(
                forecast_frame, bg="#f0f6fc", padx=8, pady=10
            )
            day_card.pack(side="left", expand=True, fill="x", padx=4)

            tk.Label(
                day_card, text=day_name, font=("Arial", 10, "bold"),
                bg="#f0f6fc", fg="#17324d"
            ).pack()
            tk.Label(
                day_card, text=day_icon, font=("Arial", 20),
                bg="#f0f6fc"
            ).pack(pady=4)
            tk.Label(
                day_card, text=f"{high}° / {low}°",
                font=("Arial", 10), bg="#f0f6fc", fg="#17324d"
            ).pack()

        updated_time = current.get("time", "").replace("T", " ")
        self.status_label.config(text=f"Updated: {updated_time}")


if __name__ == "__main__":
    window = tk.Tk()
    app = WeatherApp(window)
    window.mainloop()
