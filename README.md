# MediaLens — Intelligent Media Processing Pipeline

A FastAPI-based web application for asynchronous vehicle-image analysis. Users upload a vehicle image, receive a unique processing ID, and can view structured image-quality results through the web interface or API.

## 1. Project Overview

MediaLens accepts vehicle images and performs automated media-quality checks such as blur detection, brightness analysis, duplicate detection, image-dimension validation, screenshot heuristics, and optional OCR/Indian plate-format validation.

## 2. Architecture

```text
User / Browser
      |
      v
MediaLens Web UI
      |
      v
FastAPI Backend
      |
      +-------------------+
      |                   |
      v                   v
SQLite Database       Local File Storage
      |
      v
Background Processing
      |
      v
Image Analyzer
      |
      v
Structured Results
      |
      v
Status / Results APIs
      |
      v
Web UI
```

### Main components

- **Frontend:** Browser dashboard for image upload, preview, status, and results.
- **FastAPI backend:** Handles HTTP/API requests and serves the web UI.
- **SQLite:** Persists processing metadata and job state.
- **Local storage:** Stores uploaded images and generated result data.
- **Background processing:** Runs image analysis after the upload request returns.
- **Image analyzer:** Performs the quality and metadata checks.

## 3. Service Flow

1. The user selects a vehicle image in the web interface.
2. The frontend sends the image to `POST /api/v1/images/upload`.
3. The backend validates and stores the image.
4. A unique processing ID is created and saved.
5. The API immediately returns the processing ID and `pending` status.
6. Background processing analyzes the image.
7. The job status changes to `processing` and then `completed` or `failed`.
8. The user can query the status and retrieve results using the processing ID.
9. The web interface displays the structured analysis results.

## 4. Processing Flow

```text
Upload
  |
  v
Validate file
  |
  v
Save image + metadata
  |
  v
Create processing ID
  |
  v
Pending
  |
  v
Background worker
  |
  +--> Blur detection
  +--> Brightness analysis
  +--> Duplicate check
  +--> Dimension validation
  +--> Screenshot heuristic
  +--> Optional OCR / plate validation
  |
  v
Store structured results
  |
  v
Completed
```

If processing fails, the job is marked `failed` and a failure reason is recorded.

## 5. Queue / Background Strategy

The current implementation uses FastAPI `BackgroundTasks` as a lightweight application-level background strategy. This keeps the demo simple and avoids requiring an external broker during local setup.

The upload request does not wait for all image analysis to finish. It returns a processing ID first, while the analysis runs in the background.

For production, the background mechanism can be replaced with a durable queue such as RabbitMQ, Amazon SQS, or BullMQ. Multiple workers could then process jobs independently.

## 6. Image Analysis / AI Usage

The current implementation uses practical computer-vision and heuristic checks rather than requiring a large AI model.

- **Blur detection:** Estimates image sharpness using an edge-based heuristic.
- **Brightness:** Calculates average image brightness and checks for low-light conditions.
- **Duplicate detection:** Uses a SHA-256 content hash to identify exact duplicates.
- **Dimensions:** Validates image width and height against a minimum recommended size.
- **Screenshot heuristic:** Checks for common screen-capture dimensions.
- **OCR:** Optional Tesseract integration can extract text and provide Indian registration-format heuristics when Tesseract is installed.

## 7. Design Decisions

- **FastAPI:** Chosen for a lightweight Python API and automatic OpenAPI/Swagger documentation.
- **SQLite:** Keeps local setup simple while providing persistent job metadata.
- **Local file storage:** Avoids cloud-storage configuration for the take-home demonstration.
- **BackgroundTasks:** Provides asynchronous processing without requiring an external queue for the demo.
- **Structured JSON results:** Makes results easy for both the browser UI and API clients to consume.
- **Optional OCR:** The application remains usable when Tesseract is not installed.

## 8. Trade-offs

The implementation prioritizes simplicity, reproducibility, and easy local execution.

- SQLite is easier to configure than a production database but is not ideal for high-concurrency workloads.
- Local file storage is simple but does not provide the durability and sharing benefits of object storage.
- FastAPI BackgroundTasks is convenient for a demo but is not a durable distributed queue.
- Heuristic image checks are fast and transparent but are not equivalent to a specialized production ML model.
- OCR is optional so that the core pipeline does not fail when the external Tesseract dependency is unavailable.

## 9. Scalability

For production scale, the architecture can be extended by:

- Replacing local storage with S3-compatible object storage.
- Replacing SQLite with PostgreSQL.
- Replacing BackgroundTasks with a durable message queue.
- Running multiple background workers.
- Running multiple API instances behind a load balancer.
- Adding centralized logging and monitoring.
- Adding rate limiting and authentication.
- Adding retry policies and dead-letter queues.

## 10. Failure Handling

Possible failures include invalid file types, corrupted images, unsupported image data, processing exceptions, and unavailable optional OCR dependencies.

The processing lifecycle supports:

- `pending`
- `processing`
- `completed`
- `failed`

When processing cannot be completed, the job is marked `failed` and a failure reason can be returned through the status API.

For production, retry limits, structured error logging, dead-letter queues, and alerting should be added.

## 11. API Endpoints

### Health

`GET /health`

Checks whether the service is running.

### Upload

`POST /api/v1/images/upload`

Uploads an image and starts asynchronous processing.

### Status

`GET /api/v1/images/{processing_id}/status`

Returns the current processing state.

### Results

`GET /api/v1/images/{processing_id}/results`

Returns the structured analysis results after processing completes.

### Image

`GET /api/v1/images/{processing_id}/image`

Returns the uploaded image associated with a processing ID.

## 12. How to Run the Project

### Windows PowerShell

Open the terminal in the project folder.

Create the virtual environment:

```powershell
python -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
python -m pip install -r requirements.txt
```

Start the server:

```powershell
python -m uvicorn app.main:app --reload
```

Open the website:

`http://127.0.0.1:8000/`

Open Swagger API documentation:

`http://127.0.0.1:8000/docs`

## 13. Testing

Run the automated tests with:

```powershell
pytest -q
```

A manual API test can also be performed from Swagger:

1. Upload an image using `POST /api/v1/images/upload`.
2. Copy the returned `processing_id`.
3. Check `GET /api/v1/images/{processing_id}/status` until the status is `completed`.
4. Call `GET /api/v1/images/{processing_id}/results` to view the analysis.

## 14. AI Usage Disclosure

AI tools were used during development to assist with project structure, implementation ideas, debugging, error diagnosis, frontend development, and documentation. Generated suggestions were reviewed and validated by running the application and testing the upload, status, and results workflow.

## 15. Project Workflow

```text
Choose Image
    |
    v
Upload
    |
    v
Processing ID
    |
    v
Background Analysis
    |
    v
Completed / Failed
    |
    v
Retrieve Results
    |
    v
Display Results
```

## 16. Conclusion

MediaLens provides an end-to-end asynchronous media-processing workflow for vehicle images. It demonstrates upload handling, background processing, persistent job status, multiple image-quality checks, structured results, API documentation, and a browser-based user interface.
