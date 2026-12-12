import streamlit as st
from weather import get_weather, get_forecast
import plotly.express as px

# Page setup
st.set_page_config(
    page_title="Smart Weather",
    page_icon="🌤️",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
.stApp {
    background: linear-gradient(135deg, #07152e, #102b50, #07152e);
    color: #f1f6ff;
}
header {visibility: hidden;}

.block-container {
    padding-top: 2rem;
    max-width: 1200px;
}

h1, h2, h3, p, label, span {
    color: #f1f6ff;
}

.hero {
    background: linear-gradient(120deg, #173c70, #087eaa);
    padding: 30px;
    border-radius: 22px;
    margin-bottom: 25px;
    box-shadow: 0 8px 30px rgba(0,0,0,0.25);
}

.weather-card {
    background: rgba(255,255,255,0.08);
    border: 1px solid rgba(255,255,255,0.13);
    padding: 24px;
    border-radius: 18px;
    min-height: 145px;
    margin-bottom: 15px;
}

.temperature {
    font-size: 58px;
    font-weight: 700;
    color: #ffffff;
}

.metric-value {
    font-size: 28px;
    font-weight: 700;
    color: #65d9ff;
}

.small-text {
    color: #c4d6ee;
    font-size: 14px;
}

.stButton button {
    background: #16b8e8;
    color: #06152c;
    border: none;
    border-radius: 10px;
    font-weight: 700;
    height: 45px;
    width: 100%;
}

.stButton button:hover {
    background: #65d9ff;
    color: #06152c;
}
</style>
""", unsafe_allow_html=True)

# Header
st.markdown("""
<div class="hero">
    <h1>🌤️ Smart Weather</h1>
    <p>Your personal real-time weather dashboard</p>
</div>
""", unsafe_allow_html=True)

# Search section
st.subheader("📍 Explore Weather")

col1, col2 = st.columns([4, 1])

with col1:
    city = st.text_input(
        "Enter your city",
        value="Chennai",
        placeholder="Search city..."
    )

with col2:
    st.write("")
    st.write("")
    search = st.button("Search Weather")

# Fetch current weather and forecast
if search:
    if not city.strip():
        st.warning("Please enter a city name.")
    else:
        with st.spinner("🌤️ Fetching live weather data..."):
            data = get_weather(city.strip())

    if "error" in data:
        st.error(data["error"])
    else:
        st.session_state.weather_data = data

        forecast_data = get_forecast(city.strip())

        if "error" in forecast_data:
            st.session_state.forecast_data = None
            st.warning(forecast_data["error"])
        else:
            st.session_state.forecast_data = forecast_data["forecast"]

# Save search history
if "search_history" not in st.session_state:
    st.session_state.search_history = []

if city.strip().title() not in st.session_state.search_history:
    st.session_state.search_history.insert(
        0, city.strip().title()
    )

st.session_state.search_history = (
    st.session_state.search_history[:5]
)

# Weather condition icons
def get_weather_icon(description):
    description = description.lower()

    if "thunderstorm" in description:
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
    else:
        return "🌤️"

# Display weather
if "weather_data" in st.session_state:
    data = st.session_state.weather_data

    st.markdown(f"""
    <div class="weather-card">
        <p class="small-text">CURRENT WEATHER</p>
        <h2>📍 {data['city']}, {data['country']}</h2>
        <h3 style="font-size:55px;" >        {
            get_weather_icon(data['description'])
        }
        </h3>
        <div class="temperature">{data['temperature']:.1f}°C</div>
        <h3>{data['description'].title()}</h3>
        <p class="small-text">
            Feels like {data['feels_like']:.1f}°C
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.subheader("Today's Weather Details")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        st.markdown(f"""
        <div class="weather-card">
            <p class="small-text">💧 HUMIDITY</p>
            <div class="metric-value">{data['humidity']}%</div>
        </div>
        """, unsafe_allow_html=True)

    with c2:
        st.markdown(f"""
        <div class="weather-card">
            <p class="small-text">💨 WIND SPEED</p>
            <div class="metric-value">{data['wind_speed']} m/s</div>
        </div>
        """, unsafe_allow_html=True)

    with c3:
        st.markdown(f"""
        <div class="weather-card">
            <p class="small-text">🌡️ PRESSURE</p>
            <div class="metric-value">{data['pressure']} hPa</div>
        </div>
        """, unsafe_allow_html=True)

    with c4:
        st.markdown(f"""
        <div class="weather-card">
            <p class="small-text">👁️ VISIBILITY</p>
            <div class="metric-value">{data['visibility']} km</div>
        </div>
        """, unsafe_allow_html=True)

else:
    st.info("Search for a city to view live weather information.")

# 24-Hour Temperature Chart
if st.session_state.get("forecast_data"):

    st.subheader("📈 Next 24 Hours Temperature")

    hourly_data = st.session_state.forecast_data[:8]

    times = [
        item["dt_txt"][5:16]
        for item in hourly_data
    ]

    temperatures = [
        item["main"]["temp"]
        for item in hourly_data
    ]

    chart_data = {
        "Time": times,
        "Temperature (°C)": temperatures
    }

    fig = px.line(
        chart_data,
        x="Time",
        y="Temperature (°C)",
        markers=True,
        title="Hourly Temperature Trend"
    )

    fig.update_traces(
        line=dict(color="#35C9F5", width=3),
        marker=dict(size=9)
    )

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        title_font_color="white",
        xaxis_title="Time",
        yaxis_title="Temperature (°C)",
        margin=dict(l=20, r=20, t=50, b=20)
    )

    st.plotly_chart(fig, use_container_width=True)

# Rain Probability Analytics
if st.session_state.get("forecast_data"):

    st.subheader("🌧️ Rain Probability Analytics")

    rain_data = st.session_state.forecast_data[:8]

    rain_times = [
        item["dt_txt"][5:16]
        for item in rain_data
    ]

    rain_values = [
        item.get("pop", 0) * 100
        for item in rain_data
    ]

    rain_chart = px.bar(
        x=rain_times,
        y=rain_values,
        labels={
            "x": "Time",
            "y": "Rain Probability (%)"
        },
        title="Rain Chance – Next 24 Hours"
    )

    rain_chart.update_traces(
        marker_color="#35C9F5"
    )

    rain_chart.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font_color="white",
        yaxis=dict(range=[0, 100]),
        margin=dict(l=20, r=20, t=50, b=20)
    )

    st.plotly_chart(
        rain_chart,
        use_container_width=True
    )

# 5-Day Weather Forecast
if st.session_state.get("forecast_data"):

    st.subheader("📅 5-Day Weather Forecast")

    daily_forecast = {}

    for item in st.session_state.forecast_data:
        date = item["dt_txt"].split(" ")[0]

        if date not in daily_forecast:
            daily_forecast[date] = []

        daily_forecast[date].append(item)

    days = list(daily_forecast.items())[:5]

    forecast_columns = st.columns(5)

    for index, (date, entries) in enumerate(days):

        temperatures = [
            item["main"]["temp"] for item in entries
        ]

        max_temp = max(temperatures)
        min_temp = min(temperatures)

        rain_chance = max(
            item.get("pop", 0) for item in entries
        ) * 100

        midday = min(
            entries,
            key=lambda item: abs(
                int(item["dt_txt"][11:13]) - 12
            )
        )

        description = midday["weather"][0]["description"].title()

        with forecast_columns[index]:
            st.markdown(f"""
            <div class="weather-card">
                <p class="small-text">{date}</p>
                <h3>🌤️</h3>
                <h3>{max_temp:.1f}°</h3>
                <p class="small-text">Low: {min_temp:.1f}°C</p>
                <p>{description}</p>
                <p style="color:#65d9ff;">🌧️ {rain_chance:.0f}%</p>
            </div>
            """, unsafe_allow_html=True)

# Search History Display
if st.session_state.get("search_history"):
    st.subheader("🕘 Recent Searches")

    history_columns = st.columns(5)

    for index, history_city in enumerate(
        st.session_state.search_history
    ):
        with history_columns[index]:
            st.markdown(
                f"""
                <div class="weather-card">
                    <p>📍 {history_city}</p>
                </div>
                """,
                unsafe_allow_html=True
            )

# Footer
st.markdown("""
<hr>
<p style="text-align:center; color:#9bb4d3;">
    Smart Weather Prediction | Powered by OpenWeather API
</p>
""", unsafe_allow_html=True)