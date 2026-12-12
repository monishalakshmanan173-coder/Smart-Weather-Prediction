🌤️ Smart Weather Prediction Dashboard

A professional, interactive weather dashboard built using Python, Streamlit and the OpenWeather API. Get real-time weather information, 5-day forecasts, hourly temperature trends and rain probability for cities around the world.

✨ Features

* Live weather information for multiple cities
* Current temperature and feels-like temperature
* Humidity, wind speed, pressure and visibility
* 5-day weather forecast
* Hourly temperature trend chart
* Rain probability analytics
* Dynamic weather condition icons
* Recent search history
* Loading indicators and error handling
* Premium dark-blue responsive dashboard

🛠️ Technologies Used

* Python
* Streamlit
* OpenWeather API
* Requests
* Python-dotenv
* Plotly
* Pandas
* Scikit-learn

📁 Project Structure

Smart_Weather_Prediction/
│
├── app.py
├── weather.py
├── .env
├── .gitignore
├── requirements.txt
└── README.md

⚙️ Installation

1. Clone the repository:

git clone YOUR_GITHUB_REPOSITORY_URL

2. Open the project folder:

cd Smart_Weather_Prediction

3. Install dependencies:

pip install -r requirements.txt

4. Create a .env file and add your OpenWeather API key:

OPENWEATHER_KEY=your_api_key

5. Run the application:

python -m streamlit run app.py

🌍 Tested Cities

* Chennai
* Bangalore
* Mumbai
* Delhi
* London

🔐 API Security

The API key is stored in a local .env file and excluded from Git using .gitignore.

👩‍💻 Developer

Developed as a Python weather application project using live API integration and interactive data visualization.

📌 Future Enhancements

* Weather alerts
* Location-based weather
* Extended weather analytics
* Machine learning experimentation
* Deployment as a public web application