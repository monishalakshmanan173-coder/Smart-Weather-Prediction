import streamlit as st
import plotly.express as px
from datetime import datetime
from collections import defaultdict

from weather import get_weather, get_forecast


# ---------------- PAGE CONFIG ----------------

st.set_page_config(
    page_title="Smart Weather Dashboard",
    page_icon="🌤️",
    layout="wide"
)


# ---------------- CUSTOM CSS ----------------

st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #071426, #102B4E);
    color: #F5F8FF;
}

h1, h2, h3, h4, p, label {
    color: #F5F8FF !important;
}

.weather-card {
    background: linear-gradient(120deg, #173B63, #102B4E);
    padding: 30px;
    border-radius: 20px;
    border: 1px solid #315579;
    margin-bottom: 20px;
}

.weather-temp {
    font-size: 55px;
    font-weight: bold;
    color: white;
}

.metric-card {
    background: #19395D;
    padding: 20px 10px;
    border-radius: 16px;
    text-align: center;
    border: 1px solid #315579;
    min-height: 120px;
}

.metric-value {
    font-size: 25px;
    font-weight: bold;
    color: white;
}

.forecast-card {
    background: #19395D;
    padding: 18px 8px;
    border-radius: 15px;
    text-align: center;
    border: 1px solid #315579;
    min-height: 170px;
}

div.stButton > button {
    background: #2788E8;
    color: white;
    border-radius: 10px;
    border: none;
    font-weight: bold;
}

div.stButton > button:hover {
    background: #176CC2;
    color: white;
}

</style>
""", unsafe_allow_html=True)


# ---------------- WEATHER ICON ----------------

def get_icon(description):

    description = str(description).lower()

    if "thunder" in description:
        return "⛈️"
    elif "rain" in description:
        return "🌧️"
    elif "drizzle" in description:
        return "🌦️"
    elif "snow" in description:
        return "❄️"
    elif "cloud" in description:
        return "☁️"
    elif "clear" in description:
        return "☀️"
    elif "mist" in description or "fog" in description:
        return "🌫️"

    return "🌤️"


# ---------------- CITY ALIASES ----------------

CITY_ALIASES = {
    "tiruchirappalli": "Trichy,IN",
    "trichy": "Trichy,IN",
    "thiruchirappalli": "Trichy,IN"
}


# ---------------- SESSION STATE ----------------

if "history" not in st.session_state:
    st.session_state.history = []

if "weather_data" not in st.session_state:
    st.session_state.weather_data = None

if "forecast_data" not in st.session_state:
    st.session_state.forecast_data = None


# ---------------- HEADER ----------------

st.title("🌤️ Smart Weather Dashboard")

st.write("Your daily weather companion")

st.caption(
    "Live weather updates, forecasts and weather insights."
)

st.markdown("---")


# ---------------- SEARCH ----------------

with st.form("weather_search"):

    col1, col2 = st.columns([4, 1])

    with col1:
        city = st.text_input(
            "Search City",
            placeholder="Enter city name (e.g. Chennai, London)"
        )

    with col2:
        st.write("")
        search = st.form_submit_button(
            "🔍 Search",
            use_container_width=True
        )


# ---------------- FETCH WEATHER ----------------

if search:

    if not city.strip():

        st.warning("Please enter a city name.")

    else:

        search_city = CITY_ALIASES.get(
            city.strip().lower(),
            city.strip()
        )

        with st.spinner("Fetching live weather..."):

            try:

                current = get_weather(search_city)
                forecast = get_forecast(search_city)

                if current.get("error"):

                    st.error(current["error"])

                elif forecast.get("error"):

                    st.error(forecast["error"])

                else:

                    st.session_state.weather_data = current
                    st.session_state.forecast_data = forecast

                    st.session_state.history.insert(
                        0, current.get("city", city.strip())
                    )

                    st.session_state.history = (
                        st.session_state.history[:5]
                    )

            except Exception as e:

                st.error(f"Something went wrong: {e}")


# ---------------- DISPLAY WEATHER ----------------

weather = st.session_state.weather_data

forecast_data = st.session_state.forecast_data


if weather:

    # ---------------- CURRENT WEATHER ----------------

    st.subheader("📍 Current Weather")

    temperature = weather.get("temperature")
    description = weather.get("description", "Unknown")
    feels_like = weather.get("feels_like")

    temperature_text = (
        f"{temperature:.1f}°C"
        if temperature is not None else "N/A"
    )

    feels_text = (
        f"{feels_like:.1f}°C"
        if feels_like is not None else "N/A"
    )

    st.markdown(f"""
    <div class="weather-card">
        <h2>📍 {weather.get('city', 'Unknown')},
        {weather.get('country', '')}</h2>

        <div class="weather-temp">
            {get_icon(description)} {temperature_text}
        </div>

        <h3>{str(description).title()}</h3>

        <p>Feels Like: {feels_text}</p>
    </div>
    """, unsafe_allow_html=True)


    # ---------------- WEATHER METRICS ----------------

    st.subheader("Weather Details")

    humidity = weather.get("humidity")
    wind = weather.get("wind_speed")
    pressure = weather.get("pressure")
    visibility = weather.get("visibility")

    metrics = [
        ("💧 Humidity", f"{humidity}%" if humidity is not None else "N/A"),
        ("🌬️ Wind Speed", f"{wind} m/s" if wind is not None else "N/A"),
        ("🌡️ Pressure", f"{pressure} hPa" if pressure is not None else "N/A"),
        ("👁️ Visibility", f"{visibility:.1f} km" if visibility is not None else "N/A")
    ]

    cols = st.columns(4)

    for col, (label, value) in zip(cols, metrics):

        with col:

            st.markdown(f"""
            <div class="metric-card">
                <h4>{label}</h4>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)


    st.markdown("---")


    # ---------------- FORECAST DATA ----------------

    if forecast_data:

        forecast_list = forecast_data.get("forecast", [])

        if forecast_list:

            # ---------------- DAILY FORECAST ----------------

            st.subheader("📅 5-Day Weather Forecast")

            daily_data = defaultdict(list)

            for item in forecast_list:

                date = item.get("dt_txt", "")[:10]

                if date:
                    daily_data[date].append(item)

            daily_items = list(daily_data.items())[:5]

            forecast_cols = st.columns(5)

            for col, (date, items) in zip(
                forecast_cols, daily_items
            ):

                with col:

                    temps = [
                        item.get("main", {}).get("temp")
                        for item in items
                        if item.get("main", {}).get("temp") is not None
                    ]

                    if not temps:
                        continue

                    avg_temp = sum(temps) / len(temps)

                    weather_description = (
                        items[len(items) // 2]
                        .get("weather", [{}])[0]
                        .get("description", "Unknown")
                    )

                    try:
                        display_date = datetime.strptime(
                            date, "%Y-%m-%d"
                        ).strftime("%d %b")
                    except ValueError:
                        display_date = date

                    st.markdown(f"""
                    <div class="forecast-card">
                        <h4>{display_date}</h4>
                        <h1>{get_icon(weather_description)}</h1>
                        <h3>{avg_temp:.1f}°C</h3>
                        <p>{weather_description.title()}</p>
                        <p>{min(temps):.1f}° / {max(temps):.1f}°</p>
                    </div>
                    """, unsafe_allow_html=True)


            st.markdown("---")


            # ---------------- TEMPERATURE TREND ----------------

            st.subheader("🌡️ Temperature Trend")

            hourly_data = []

            for item in forecast_list[:8]:

                hourly_data.append({
                    "Time": item.get("dt_txt", ""),
                    "Temperature": item.get(
                        "main", {}
                    ).get("temp")
                })

            if hourly_data:

                fig = px.line(
                    hourly_data,
                    x="Time",
                    y="Temperature",
                    markers=True,
                    title="Temperature - Next 24 Hours"
                )

                fig.update_traces(
                    line=dict(width=3),
                    marker=dict(size=8)
                )

                fig.update_layout(
                    paper_bgcolor="#102B4E",
                    plot_bgcolor="#142F50",
                    font_color="white",
                    xaxis_title="Time",
                    yaxis_title="Temperature (°C)",
                    yaxis_ticksuffix="°C"
                )

                st.plotly_chart(
                    fig,
                    use_container_width=True
                )


            st.markdown("---")


            # ---------------- RAIN PROBABILITY ----------------

            st.subheader("🌧️ Rain Probability")

            rain_data = []

            for item in forecast_list[:8]:

                probability = item.get("pop", 0)

                rain_data.append({
                    "Time": item.get("dt_txt", ""),
                    "Rain Probability": probability * 100
                })

            if rain_data:

                fig2 = px.bar(
                    rain_data,
                    x="Time",
                    y="Rain Probability",
                    title="Rain Probability - Next 24 Hours",
                    text="Rain Probability"
                )

                fig2.update_layout(
                    paper_bgcolor="#102B4E",
                    plot_bgcolor="#142F50",
                    font_color="white",
                    xaxis_title="Time",
                    yaxis_title="Rain Probability (%)",
                    yaxis_range=[0, 100]
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True
                )

        else:

            st.warning("Forecast data is empty.")

    else:

        st.warning("Unable to load forecast information.")


# ---------------- SEARCH HISTORY ----------------

st.markdown("---")

st.subheader("🕘 Recent Searches")

if st.session_state.history:

    for index, searched_city in enumerate(
        st.session_state.history, 1
    ):

        st.write(f"{index}. 📍 {searched_city}")

else:

    st.caption("Your recent city searches will appear here.")


# ---------------- FOOTER ----------------

st.markdown("---")

st.caption(
    "Smart Weather Prediction Dashboard | Powered by OpenWeather API"
)
