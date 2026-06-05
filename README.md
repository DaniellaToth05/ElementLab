![Element Lab Logo](docs/Vector_Logo.svg)

# ElementLab

A full-stack weather analysis web application that goes beyond 
short-term forecasts. ElementLab lets users query historical 
weather data, visualize trends, and generate long-term weather 
predictions using a machine learning model trained on 6.4 million 
rows of historical data.

## Features
- Query and filter historical weather data by location and date range
- Interactive data visualizations and graphs
- Interactive regional weather heat map for Ontario
- ML-powered long-term weather predictions (temperature + precipitation)

## Machine Learning
- Model: k-nearest neighbours (regression + classification)
- Dataset: 6.4M rows of historical weather data
- Temperature prediction: r² score of 0.756
- Precipitation prediction: r² score of 0.819 (snowfall), 0.672 (rainfall)

## Tech Stack
- Frontend: Vue.js, JavaScript, HTML, CSS
- Backend: FastAPI (Python)
- Database: PostgreSQL, SQLAlchemy
- ML: k-nearest neighbours (scikit-learn)

## Team
Built by a team of 8 for CIS*3750 at the University of Guelph.

## Installation instructions

1. Install the [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers) extension for VSCode
2. Install the latest version of [Docker Desktop](https://www.docker.com/products/docker-desktop/)
3. Open this repository folder in VSCode
4. You will hopefully see a popup in the bottom right suggesting you to open the folder in a container. ![Open in container example](docs/open_in_container.png) If you do not see this popup or it disappears, open the Command Palette with the hotkey Control+Shift+S (Command+Shift+S on Mac) and search for the option "Dev Containers: Reopen in Container" ![Command palette example](docs/reopen_in_container.png)
5. Docker will now download the container and configure your environment
6. To run the code, first open the "Run and Debug" menu in VSCode ![Run and Debug menu](docs/run_and_debug_menu.png)
7. Next, select the "Run Full App" option in the menu, and click the play button ![Run Full App option](docs/run_full_app.png)
8. After starting, the application will now be available at [http://127.0.0.1:5173](http://127.0.0.1:5173)
