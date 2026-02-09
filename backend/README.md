# Paper Trade Backend

This is the Django backend for the Paper Trade application. It provides REST APIs consumed by the Angular frontend.

## Prerequisites

- Python 3.8+
- pip

## Installation

1. Navigate to the backend directory:
   ```bash
   cd backend
   ```

2. Install dependencies:
   ```bash
   pip install django djangorestframework django-cors-headers
   ```

3. Apply migrations:
   ```bash
   python manage.py migrate
   ```

## Running the Server

To start the development server:

```bash
python manage.py runserver
```

The server will start at `http://localhost:8000`.

## API Endpoints

### Health Check

- **URL**: `/api/health/`
- **Method**: `GET`
- **Response**:
  ```json
  {
      "status": "online",
      "message": "Backend connected"
  }
  ```
