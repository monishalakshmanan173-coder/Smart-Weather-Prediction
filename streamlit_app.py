import streamlit as st
import plotly.express as px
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
h1, h2, h3, p, label, span {
    color: #F5F8FF;
}
.weather-card {
    background: #142F50;
    padding: 25px;
    border-radius: 18px;
    border: 1px solid #315579;
    margin-bottom: 15px;
}
.metric-card {
    background: #19395D;
    padding: 20px;
    border-radius: 15px;
    text-align: center;
    border: 1px solid #315579;
}
.weather-temp {
    font-size: 48px;
    font-weight: bold;
}
.forecast-card {
    background: #19395D;
    padding: 15px;
    border-radius: 14px;
    text-align: center;
    border: 1px solid #315579;
}
div.stButton > button {
    background: #2788E8;
    color: white;
    border-radius: 10px;
    border: none;
}
</style>
""", unsafe_allow_html=True)

# ---------------- WEATHER ICON ----------------
def get_icon(description):
    description = description.lower()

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

# ---------------- HEADER ----------------
st.title("🌤️ Smart Weather Dashboard")
st.write("Your daily weather companion")
st.markdown("---")

# ---------------- SEARCH ----------------
col1, col2 = st.columns([4, 1])

with col1:
    city = st.text_input(
        "Search City",
        placeholder="Enter city name (e.g. Chennai, London)"
    )

with col2:
    st.write("")
    st.write("")
    search = st.button("🔍 Search", use_container_width=True)

# ---------------- SESSION STATE ----------------
if "history" not in st.session_state:
    st.session_state.history = []

if "weather_data" not in st.session_state:
    st.session_state.weather_data = None

if "forecast_data" not in st.session_state:
    st.session_state.forecast_data = None

# ---------------- FETCH WEATHER ----------------
if search:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        search_city = CITY_ALIASES.get(
            city.strip().lower(),
            city.strip()
        )

        with st.spinner("Fetching weather information..."):
            try:
                current = get_weather(search_city)
                forecast = get_forecast(search_city)

                if current and forecast:
                    st.session_state.weather_data = current
                    st.session_state.forecast_data = forecast
                    st.session_state.history.insert(0, city.strip())

                    st.session_state.history = (
                        st.session_state.history[:5]
                    )
                else:
                    st.error("Weather information not available.")

            except Exception as e:
                st.error(f"Unable to fetch weather: {e}")

# ---------------- DISPLAY WEATHER ----------------
weather = st.session_state.weather_data
forecast_data = st.session_state.forecast_data

if weather:

    st.markdown("## 📍 Current Weather")

    st.markdown(f"""
    <div class="weather-card">
        <h2>{weather.get('city', city)}</h2>
        <div class="weather-temp">
            {weather.get('temp', '--')}°C
        </div>
        <h3>{get_icon(str(weather.get('description', '')))}
        {weather.get('description', '').title()}</h3>
        <p>Feels like {weather.get('feels_like', '--')}°C</p>
    </div>
    """, unsafe_allow_html=True)

    # ---------------- METRICS ----------------
    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        ("💧 Humidity", f"{weather.get('humidity', '--')}%"),
        ("🌬️ Wind Speed", f"{weather.get('wind_speed', '--')} m/s"),
        ("🌡️ Pressure", f"{weather.get('pressure', '--')} hPa"),
        ("👁️ Visibility", f"{weather.get('visibility', '--')} m")
    ]

    for col, (label, value) in zip(
        [c1, c2, c3, c4], metrics
    ):
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <h4>{label}</h4>
                <h2>{value}</h2>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")

    # ---------------- FORECAST ----------------
    if forecast_data:
        st.subheader("📅 5-Day Weather Forecast")

        forecast_list = forecast_data.get("forecast", [])

        if forecast_list:
            daily = {}

            for item in forecast_list:
                date = item.get("datetime", "")[:10]

                if date:
                    daily.setdefault(date, item)

            forecast_cols = st.columns(5)

            for col, (date, item) in zip(
                forecast_cols, list(daily.items())[:5]
            ):
                with col:
                    st.markdown(f"""
                    <div class="forecast-card">
                        <h4>{date}</h4>
                        <h1>{get_icon(str(item.get('description', '')))}</h1>
                        <h3>{item.get('temp', '--')}°C</h3>
                        <p>{item.get('description', '').title()}</p>
                    </div>
                    """, unsafe_allow_html=True)

        st.markdown("---")

        # ---------------- TEMPERATURE CHART ----------------
        st.subheader("🌡️ Temperature Trend")

        if forecast_list:
            chart_data = []

            for item in forecast_list[:8]:
                chart_data.append({
                    "Time": item.get("datetime", ""),
                    "Temperature": item.get("temp", 0)
                })

            if chart_data:
                fig = px.line(
                    chart_data,
                    x="Time",
                    y="Temperature",
                    markers=True,
                    title="Next 24 Hours Temperature"
                )

                fig.update_layout(
                    paper_bgcolor="#102B4E",
                    plot_bgcolor="#142F50",
                    font_color="white",
                    xaxis_title="Time",
                    yaxis_title="Temperature (°C)"
                )

                st.plotly_chart(fig, use_container_width=True)

        # ---------------- RAIN PROBABILITY ----------------
        st.subheader("🌧️ Rain Probability")

        if forecast_list:
            rain_data = []

            for item in forecast_list[:8]:
                rain_data.append({
                    "Time": item.get("datetime", ""),
                    "Rain Probability": (
                        item.get("rain_probability", 0) * 100
                    )
                })

            if rain_data:
                fig2 = px.bar(
                    rain_data,
                    x="Time",
                    y="Rain Probability",
                    title="Rain Probability - Next 24 Hours"
                )

                fig2.update_layout(
                    paper_bgcolor="#102B4E",
                    plot_bgcolor="#142F50",
                    font_color="white",
                    yaxis_title="Probability (%)"
                )

                st.plotly_chart(
                    fig2,
                    use_container_width=True
                )

# ---------------- SEARCH HISTORY ----------------
st.markdown("---")
st.subheader("🕘 Recent Searches")

if st.session_state.history:
    st.write(" • ".join(st.session_state.history))
else:
    st.caption("Your recent city searches will appear here.")

# ---------------- FOOTER ----------------
st.markdown("---")
st.caption("Smart Weather Prediction Dashboard | Powered by OpenWeather API")
