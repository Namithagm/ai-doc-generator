# AI Interview Simulator
## Badges
[![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.92.0-red.svg)](https://fastapi.tiangolo.com/)
[![Streamlit](https://img.shields.io/badge/Streamlit-1.20.0-yellow.svg)](https://streamlit.io/)

## Overview
The AI Interview Simulator project is a web-based application designed to help individuals practice system design interviews with the aid of artificial intelligence-powered feedback. The project utilizes a FastAPI backend and provides users with a platform to engage in simulated interviews, receive evaluations, and track their progress through a scoreboard. The primary value proposition of this project lies in its ability to offer personalized feedback and assessment, enabling users to improve their system design skills and prepare for real-world technical interviews. The project is ideal for software engineers, developers, and technical professionals seeking to enhance their interview skills and gain confidence in their ability to design and implement complex systems.

## Tech Stack
The following technologies are used in this project:
* **Backend**: Python, FastAPI
* **Frontend**: Streamlit
* **Database**: SQLite
* **Visualization**: Graphviz, Plotly
* **Validation**: Pydantic
* **Data Format**: JSON

## Project Structure
The project is organized into the following directories:
```markdown
ai-interview-sim/
|---- app/
|       |---- database/
|       |       |---- db.py
|       |---- frontend/
|       |       |---- ui.py
|       |---- main.py
|---- requirements.txt
|---- .env
|---- README.md
```

## API Documentation
Currently, there are **0** API endpoints available. Future updates will include API documentation using a tool like Swagger or API Docs.

## Setup & Installation
To set up and install the project, follow these steps:
1. Install Python 3.11+
2. Install pip package manager
3. Install a code editor or IDE of your choice
4. Clone the ai-interview-sim repository using git
5. Navigate to the ai-interview-sim directory
6. Create a virtual environment using `python -m venv venv`
7. Activate the virtual environment using `source venv/bin/activate` (on Linux/Mac) or `venv\Scripts\activate` (on Windows)
8. Install dependencies by running `pip install -r requirements.txt`
9. Install Streamlit using `pip install streamlit`
10. Install Graphviz using `pip install graphviz`
11. Install Plotly using `pip install plotly`
12. Install Pydantic using `pip install pydantic`
13. Initialize the SQLite database by running `python ai-interview-sim/app/database/db.py`
14. Configure environment variables in a `.env` file if necessary
15. Run the FastAPI application using `uvicorn ai-interview-sim.app.main:app --host 0.0.0.0 --port 8000`
16. Run the Streamlit frontend using `streamlit run ai-interview-sim/app/frontend/ui.py`
17. Access the application at `http://localhost:8000` and the frontend at `http://localhost:8501`

## Architecture
The project architecture consists of the following components:
* **FastAPI Backend**: Handles API requests and interacts with the database
* **Streamlit Frontend**: Provides a user interface for users to interact with the application
* **SQLite Database**: Stores user data and interview results

## Contributing
To contribute to this project, please follow these steps:
1. Fork the repository
2. Create a new branch for your feature or bug fix
3. Make your changes and commit them
4. Open a pull request against the main branch
5. Wait for review and approval

## Improvement Roadmap
The following improvements are planned for future updates:
| Improvement | Description | Priority |
| --- | --- | --- |
| Input Validation | Add input validation with Pydantic models on all POST endpoints | High |
| Authentication and Authorization | Implement authentication and authorization using OAuth or JWT to secure API endpoints | High |
| Database Upgrade | Use a more robust database like PostgreSQL instead of SQLite for production environments | Medium |
| Database Optimization | Optimize database queries by using indexing and caching to improve performance | Medium |
| Unit Tests and Integration Tests | Write unit tests and integration tests for all API endpoints using Pytest or Unittest | High |
| API Documentation | Use a documentation tool like Swagger or API Docs to generate API documentation automatically | Medium |
| Logging and Error Handling | Implement logging and error handling mechanisms to track and debug issues | Medium |
| Coding Standards | Use a linter like Black or Pylint to enforce coding standards and best practices | Low |
| API Rate Limiting and IP Blocking | Add API rate limiting and IP blocking to prevent abuse and denial-of-service attacks | Medium |
| CI/CD Pipeline | Use a CI/CD pipeline tool like GitHub Actions or Jenkins to automate testing and deployment | High |