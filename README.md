

# API Visualizer

**A Chrome DevTools extension that captures browser API requests and uses Google Gemini to explain API activity and suggest QA test scenarios.**

## Overview

API Visualizer is a developer and QA-focused tool that helps inspect API calls made by web applications directly from Chrome DevTools.

The Chrome extension captures Fetch and XMLHttpRequest (XHR) network requests. Captured API information is sent to a FastAPI backend, sanitized to redact sensitive information, and stored in a SQLite database.

Users can select a captured API call and request an AI-generated explanation using Google Gemini.

## Features

- **Automatic API Capture:** Captures Fetch and XHR requests through Chrome DevTools.
- **API Request Inspection:** Displays HTTP method, URL, status code, request headers, and request body.
- **API Response Inspection:** Displays response headers and response body.
- **Sensitive Data Sanitization:** Redacts sensitive headers, URL parameters, and body fields before storage.
- **Persistent Storage:** Stores captured API information in SQLite.
- **AI-Powered API Explanation:** Uses Google Gemini to analyze captured API requests and responses.
- **QA Recommendations:** Generates potential QA test scenarios based on the captured API information.
- **Capture Management:** Allows users to clear captured API calls from the extension panel.
- **Health Check:** Provides a backend health endpoint to check database connectivity.

## Technology Stack

| Technology | Purpose |
|---|---|
| JavaScript | Chrome extension functionality |
| HTML & CSS | DevTools panel interface |
| Chrome DevTools API | Network request capture |
| Python | Backend implementation |
| FastAPI | REST API backend |
| Google Gemini API | AI-powered API analysis |
| SQLite | API capture storage |
| Pydantic | Request and response data validation |
| Python-dotenv | Environment variable management |

## Architecture

```text
             Chrome Browser
                   |
                   v
          Chrome DevTools Panel
                   |
                   v
       Capture Fetch / XHR Requests
                   |
                   v
          API Visualizer Extension
                   |
                   v
             FastAPI Backend
                   |
          +--------+---------+
          |                  |
          v                  v
   Data Sanitization     API Validation
          |
          v
       SQLite Database
          |
          v
      Select Captured API
          |
          v
      Gemini AI Analysis
          |
          v
   API Explanation and
    QA Recommendations
          |
          v
       DevTools Panel
```

## Project Structure

```text
API-VISUALIZER/
│
├── backend/
│   ├── ai/
│   │   ├── ai_client.py
│   │   └── api_explainer.py
│   │
│   ├── models/
│   │   ├── ai_models.py
│   │   ├── api_models.py
│   │   └── header_model.py
│   │
│   ├── utils/
│   │   └── sanitizer.py
│   │
│   ├── database.py
│   ├── main.py
│   └── .env
│
└── chrome_extension/
    ├── manifest.json
    ├── devtools.html
    ├── devtools.js
    ├── panel.html
    ├── panel.css
    └── panel.js
```

*Adjust filenames and folders to match the actual repository before publishing.*

## How It Works

### 1. Capture API Requests

The Chrome DevTools extension listens for completed browser network requests using:

```javascript
chrome.devtools.network.onRequestFinished
```

It filters requests to capture Fetch and XHR traffic.

### 2. Send API Data to Backend

The extension collects:

- HTTP method
- Request URL
- Response status
- Request headers
- Response headers
- Request body
- Response body

The captured information is sent to the FastAPI backend.

### 3. Sanitize Sensitive Information

Before storing API information, the backend sanitizes sensitive data.

Examples include:

- Authorization headers
- Cookies
- API keys
- Passwords
- Access tokens
- Sensitive URL parameters

Sensitive values are replaced with `[REDACTED]`.

### 4. Store API Information

The backend uses SQLite to store captured API information.

The application includes database operations for inserting, retrieving, and looking up captured API records.

### 5. Explain API Calls Using Gemini

When the user selects an API call and clicks **Explain with AI**, the backend sends the captured API information to Google Gemini.

The AI analysis returns:

- API purpose
- Status interpretation
- Observations from the captured data
- Suggested QA test scenarios

## AI Analysis Output

The AI analysis is structured using the following fields:

```json
{
  "purpose": "What the API appears to do",
  "status": "Successful or Failed",
  "status_explanation": "Explanation of the HTTP status",
  "observations": [
    "Facts observed from the API data"
  ],
  "qa_recommendations": [
    "Suggested QA test scenarios"
  ]
}
```

The response is validated using Pydantic models.

## Backend API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Checks whether the backend is running |
| GET | `/health` | Checks backend and database connectivity |
| POST | `/api/captures` | Stores a captured API request |
| GET | `/api/captures` | Retrieves captured API records |
| POST | `/api/ai/explain` | Explains API information supplied in the request |
| POST | `/api/ai/explain/{capture_id}` | Explains a previously stored API capture |

## Installation and Setup

### 1. Clone the Repository

```bash
git clone https://github.com/Pmvicky/API-VISUALIZER.git
cd API-VISUALIZER
```

### 2. Set Up the Python Environment

```bash
python -m venv venv
```

Activate the environment on Windows:

```bash
venv\Scripts\activate
```

### 3. Install Backend Dependencies

Install the dependencies used by the backend:

```bash
pip install fastapi uvicorn google-genai python-dotenv pydantic
```

### 4. Configure Environment Variables

Create a `.env` file inside the backend directory:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Do not commit your actual `.env` file or API key to GitHub.

### 5. Start the Backend

From the backend directory, run:

```bash
uvicorn main:app --reload
```

This command assumes the FastAPI application is in `main.py` and is exposed as `app`.

### 6. Load the Chrome Extension

1. Open Google Chrome.
2. Navigate to `chrome://extensions/`.
3. Enable **Developer mode**.
4. Select **Load unpacked**.
5. Choose the `chrome_extension` directory.
6. Open a website you want to inspect.
7. Open Chrome DevTools.
8. Select the **API Visualizer** tab.
9. Enable **Automatic Capture**.

Captured Fetch and XHR requests should appear in the extension panel when the backend is running.

## Future Improvements

- Develop a Streamlit dashboard to visualize captured API requests and responses.
- Add API analytics, including HTTP status distribution and request method statistics.
- Add API filtering by HTTP method and status code.
- Improve API search and sorting.
- Add automated API test-case generation.
- Add export functionality for captured API data.
- Improve AI response validation and error handling.
- Add automated tests for backend endpoints and sanitization.
- Improve handling of large API request and response bodies.

## Disclaimer

AI-generated API explanations and QA recommendations should be reviewed by a tester before being used in actual testing. The tool analyzes the information available in captured requests and responses and may not have access to the complete API requirements or business logic.

## Author

**P.M. Vignesh**

GitHub: https://github.com/Pmvicky/

