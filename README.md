# Task Manager Application

## Overview
The Task Manager is a FastAPI-based application designed to help users manage their tasks efficiently. It includes features such as user authentication, task creation, updating, deletion, and user-specific task isolation. The application also provides a modern frontend interface and a RESTful API for seamless interaction.

## Features
- **User Authentication**: Secure registration and login using JWT tokens.
- **Task Management**: Create, update, delete, and retrieve tasks.
- **User Isolation**: Each user can only access their own tasks.
- **Modern Frontend**: Responsive design with a stats dashboard.
- **API Documentation**: Interactive Swagger UI available at `/docs`.
- **Health Check**: Endpoint to verify the application status.

## Technologies Used
- **Backend**: FastAPI, SQLite, SQLAlchemy
- **Frontend**: HTML, CSS, JavaScript
- **Authentication**: JWT (JSON Web Tokens)
- **Testing**: Pytest
- **Containerization**: Docker, Docker Compose

## Installation

### Prerequisites
- Python 3.11+
- Node.js (optional, for frontend development)
- Docker (optional, for containerized deployment)

### Steps
1. Clone the repository:
   ```bash
   git clone <repository-url>
   cd taskm
   ```

2. Install dependencies:
   ```bash
   pip install -r src/requirements.txt
   ```

3. Run the application:
   ```bash
   uvicorn main:app --reload
   ```

4. Access the application:
   - Frontend: [http://localhost:8000](http://localhost:8000)
   - API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

## Docker Deployment

### Using Docker Compose
1. Build and run the application:
   ```bash
   docker-compose up --build
   ```

2. Access the application:
   - Frontend: [http://localhost:8000](http://localhost:8000)
   - API Docs: [http://localhost:8000/docs](http://localhost:8000/docs)

### Using Docker CLI
1. Build the Docker image:
   ```bash
   docker build -t taskmanager:latest .
   ```

2. Run the Docker container:
   ```bash
   docker run -d -p 8000:8000 taskmanager:latest
   ```

## API Endpoints

### Authentication
- **POST** `/auth/register`: Register a new user.
- **POST** `/auth/login`: Login and receive a JWT token.

### Tasks
- **GET** `/tasks/`: Retrieve all tasks for the authenticated user.
- **POST** `/tasks/`: Create a new task.
- **PUT** `/tasks/{task_id}`: Update an existing task.
- **DELETE** `/tasks/{task_id}`: Delete a task.

### Health Check
- **GET** `/api/health`: Verify the application status.

## Testing
Run unit and integration tests using Pytest:
```bash
pytest src/tests
```

## Project Structure
```
.
├── src
│   ├── backend
│   │   ├── auth
│   │   ├── data
│   │   ├── model
│   │   ├── service
│   │   └── web
│   ├── frontend
│   │   ├── app.js
│   │   ├── index.html
│   │   └── styles.css
│   ├── main.py
│   └── tests
│       ├── full
│       └── unit
├── Dockerfile
├── docker-compose.yml
└── requirements.txt
```

## Contributing
1. Fork the repository.
2. Create a new branch:
   ```bash
   git checkout -b feature-name
   ```
3. Commit your changes:
   ```bash
   git commit -m "Add feature-name"
   ```
4. Push to the branch:
   ```bash
   git push origin feature-name
   ```
5. Open a pull request.

## License
This project is licensed under the MIT License. See the LICENSE file for details.

## Acknowledgments
- [FastAPI](https://fastapi.tiangolo.com/)
- [Uvicorn](https://www.uvicorn.org/)
- [SQLite](https://www.sqlite.org/)