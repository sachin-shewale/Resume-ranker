# Resume Ranker

An AI-driven resume evaluation and ranking system that helps recruiters quickly identify the most suitable candidates by analyzing and scoring resumes against job descriptions.

## Features

- **Resume Parsing**: Extracts text from PDF, DOCX, and TXT files
- **Job Description Analysis**: Identifies key requirements from job descriptions
- **AI-Powered Matching**: Uses NLP and machine learning to match resumes with job requirements
- **Customizable Weights**: Adjust scoring weights for different criteria (skills, experience, education, etc.)
- **RESTful API**: Easy integration with existing ATS or recruitment systems
- **Multi-format Support**: Handles various resume formats

## Prerequisites

- Python 3.8+
- pip (Python package manager)
- spaCy and other required models

## Installation

1. **Clone the repository**:
   ```bash
   git clone https://github.com/yourusername/resume-ranker.git
   cd resume-ranker
   ```

2. **Create a virtual environment (recommended)**:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Download required NLP models**:
   ```bash
   python -m spacy download en_core_web_sm
   ```

## Usage

### Starting the API Server

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### API Documentation

Once the server is running, you can access the interactive API documentation at:
- Swagger UI: `http://localhost:8000/docs`
- ReDoc: `http://localhost:8000/redoc`

### Example API Requests

1. **Upload a Resume**
   ```bash
   curl -X 'POST' \
     'http://localhost:8000/upload-resume/' \
     -H 'accept: application/json' \
     -H 'Authorization: Bearer your-token' \
     -H 'Content-Type: multipart/form-data' \
     -F 'file=@path/to/resume.pdf;type=application/pdf'
   ```

2. **Analyze Job Description**
   ```bash
   curl -X 'POST' \
     'http://localhost:8000/analyze-job-description/' \
     -H 'accept: application/json' \
     -H 'Authorization: Bearer your-token' \
     -H 'Content-Type: application/json' \
     -d '{"job_description": "We are looking for a Senior Python Developer with 5+ years of experience..."}'
   ```

3. **Rank Resumes**
   ```bash
   curl -X 'POST' \
     'http://localhost:8000/rank-resumes/' \
     -H 'accept: application/json' \
     -H 'Authorization: Bearer your-token' \
     -H 'Content-Type: application/json' \
     -d '{"job_id": "job_1", "resume_ids": ["1", "2"], "top_n": 5}'
   ```

## Project Structure

```
resume-ranker/
├── core/
│   ├── __init__.py
│   ├── config.py           # Application configuration
│   ├── resume_parser.py    # Resume parsing functionality
│   ├── job_analyzer.py     # Job description analysis
│   └── scoring_engine.py   # Resume scoring and ranking
├── data/                   # Sample data directory
│   ├── resumes/            # Sample resumes
│   └── job_descriptions/   # Sample job descriptions
├── api/
│   └── __init__.py         # API routes (to be implemented)
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
└── README.md               # This file
```

## Configuration

You can customize the application behavior by modifying the `core/config.py` file. Key configuration options include:

- File upload settings (size limits, allowed types)
- Scoring weights for different criteria
- Model parameters
- API settings

## Security

- The API uses OAuth2 with Bearer tokens for authentication
- File uploads are validated for type and size
- Sensitive data should be handled according to your organization's security policies

## Deployment

For production deployment, consider using:

1. A production-grade ASGI server like Uvicorn with Gunicorn
2. Environment variables for configuration
3. A proper database for persistent storage
4. Containerization with Docker

Example Dockerfile:

```dockerfile
FROM python:3.9-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
RUN python -m spacy download en_core_web_sm

COPY . .

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
```

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.
