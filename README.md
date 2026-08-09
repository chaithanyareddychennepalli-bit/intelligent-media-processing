MediaLens — Intelligent Media Processing Pipeline

A FastAPI-based web application for asynchronous vehicle-image analysis. Users can upload a vehicle image, receive a unique processing ID, and retrieve structured image-quality analysis results through the web interface or API.

1. Project Overview

MediaLens accepts vehicle images and performs automated checks to identify possible image-quality issues.

The pipeline currently supports:

Blur detection
Brightness analysis
Duplicate detection
Image-dimension validation
Screenshot detection heuristic
Optional OCR and Indian number-plate format validation
Image metadata extraction

The goal is not perfect ML accuracy, but to provide a practical and explainable media-processing pipeline that can identify possible problems in uploaded vehicle images.

2. Architecture
                    User / Browser
                          |
                          v
                  MediaLens Web UI
                          |
                          v
                    FastAPI API
                          |
              +-----------+-----------+
              |                       |
              v                       v
        SQLite Database         Local File Storage
              |                       |
              +-----------+-----------+
                          |
                          v
                Background Processing
                          |
                          v
                   Image Analyzer
                          |
          +---------------+---------------+
          |       |       |       |       |
          v       v       v       v       v
        Blur   Bright  Duplicate  Size  Screenshot
                          |
                          v
                   Optional OCR
                          |
                          v
                 Structured Results
                          |
                          v
                  Status / Results API
                          |
                          v
                     Web UI
Main Components

Frontend

Browser-based MediaLens interface
Image upload
Image preview
Processing status
Analysis results display

FastAPI Backend

Handles API requests
Validates uploaded files
Creates processing IDs
Serves the web application
Provides Swagger/OpenAPI documentation

SQLite Database

Stores processing information
Stores job status
Stores metadata and analysis information

Local File Storage

Stores uploaded vehicle images

Background Processing

Processes uploaded images after the upload request returns

Image Analyzer

Performs image-quality checks
Generates structured analysis results
3. Service Flow
User selects image
       |
       v
POST /api/v1/images/upload
       |
       v
Validate image
       |
       v
Save image
       |
       v
Create processing ID
       |
       v
Return processing ID
       |
       v
Background analysis
       |
       v
Update status
       |
       +----> completed
       |
       +----> failed
Detailed Flow
The user selects a vehicle image.
The frontend sends the image to:
POST /api/v1/images/upload
The backend validates the uploaded file.
The image is stored locally.
A unique processing ID is generated.
Processing metadata is stored in SQLite.
The API immediately returns the processing ID with pending status.
Background processing starts.
Image-quality checks are performed.
Results are stored.
The processing status becomes completed or failed.
The frontend retrieves and displays the results.
4. Processing Flow
Image Upload
     |
     v
File Validation
     |
     v
Save Image + Metadata
     |
     v
Generate Processing ID
     |
     v
Pending
     |
     v
Background Processing
     |
     +----> Blur Detection
     |
     +----> Brightness Analysis
     |
     +----> Duplicate Detection
     |
     +----> Dimension Validation
     |
     +----> Screenshot Heuristic
     |
     +----> Optional OCR
     |
     +----> Indian Plate Validation
     |
     v
Store Results
     |
     v
Completed

If an exception occurs during processing:

Processing Error
      |
      v
Status = failed
      |
      v
Failure Reason Stored
5. Queue / Background Strategy

The current implementation uses FastAPI BackgroundTasks as a lightweight background-processing mechanism.

The upload API does not wait for the complete image analysis. Instead, it:

Accepts the image.
Stores the image and metadata.
Creates a processing ID.
Returns the processing ID.
Performs image analysis in the background.

The processing lifecycle is:

pending → processing → completed
                         |
                         └── failed
Why BackgroundTasks?

FastAPI BackgroundTasks was selected because it:

Is simple to configure
Does not require an external message broker
Is suitable for a local take-home demonstration
Allows the upload API to return quickly
Production Improvement

For a production system, the background mechanism could be replaced with a durable queue such as:

RabbitMQ
Amazon SQS
BullMQ

Multiple workers could then process images independently.

6. Image Analysis

The system performs multiple meaningful checks.

6.1 Blur Detection

An edge-based image sharpness measurement is used to estimate whether an image is blurry.

Sharp image → higher edge score → PASS
Blurry image → lower edge score → possible issue
6.2 Brightness Analysis

The average brightness of the image is calculated.

Normal brightness → PASS
Very low brightness → possible low-light issue
6.3 Duplicate Detection

A SHA-256 content hash is generated for the uploaded image.

If the same image content has already been uploaded, the hash can be used to identify an exact duplicate.

6.4 Image Dimensions

The width and height of the uploaded image are checked against the minimum recommended dimensions.

6.5 Screenshot Heuristic

Common screenshot dimensions are checked to identify images that may have been captured from a screen.

This is a heuristic and does not guarantee that an image is a screenshot.

6.6 OCR / Number Plate Validation

OCR support is optional.

When Tesseract is available, the system can attempt to extract text from the image and perform an Indian vehicle-registration-format heuristic.

The application can still run when OCR is unavailable.

7. AI Usage Disclosure

AI tools were used during development to assist with project structure, implementation ideas, debugging, error diagnosis, frontend development, and documentation.

Where AI Was Used

AI assistance was used for:

Project structure suggestions
FastAPI implementation guidance
API design ideas
Frontend/UI development
Image-analysis implementation ideas
Debugging Python and dependency errors
README preparation
Testing and troubleshooting guidance
What AI Helped With

AI helped accelerate development by providing implementation approaches, explaining errors, suggesting code structures, and helping document the system.

The generated suggestions were adapted to the actual project rather than being used blindly.

Where AI Output Was Wrong or Required Correction

Some generated suggestions required correction during implementation.

For example, dependency installation caused issues with package compatibility in the Python environment. In particular, installing some versions of NumPy resulted in build/metadata-generation errors.

The dependency setup was adjusted and tested locally until the application could run successfully.

Some generated implementation suggestions also required changes to match the actual project structure and the behavior of the existing FastAPI application.

How AI-Generated Code Was Validated

The generated code and suggestions were validated by running the project locally.

Testing included:

Starting the FastAPI server
Opening the MediaLens web interface
Uploading a vehicle image
Checking the generated processing ID
Checking processing status
Retrieving analysis results
Testing Swagger UI
Testing image-quality checks
Checking optional OCR behavior
Checking API responses

The final implementation was retained only after verifying its behavior locally.

8. Design Decisions
FastAPI

FastAPI was selected because it provides:

Lightweight Python API development
Automatic request validation
Automatic OpenAPI documentation
Swagger UI
Easy integration with background processing
SQLite

SQLite was selected for the demonstration because:

It requires minimal configuration
It provides persistent storage
It is easy to run locally
It is sufficient for a small take-home project

For a production deployment, PostgreSQL would be a stronger choice.

Local File Storage

Uploaded images are stored locally to keep the project simple and easy to run.

For production, object storage such as Amazon S3 could be used.

BackgroundTasks

FastAPI BackgroundTasks provides a simple asynchronous processing mechanism without requiring an external queue.

Structured Results

Analysis results are returned as structured JSON so that both the web interface and API clients can consume them easily.

Optional OCR

OCR is optional because the main image-analysis pipeline should continue working even when the external Tesseract dependency is unavailable.

9. Trade-offs

The implementation intentionally prioritizes simplicity, clarity, and local reproducibility.

SQLite vs PostgreSQL

Advantage:

Easy setup
No external database server required

Trade-off:

Not ideal for high-concurrency production workloads
Local Storage vs Object Storage

Advantage:

Simple local execution
No cloud configuration required

Trade-off:

Not suitable for distributed production environments
BackgroundTasks vs Durable Queue

Advantage:

Simple
No external infrastructure required

Trade-off:

Not a durable distributed job queue
Heuristics vs ML Models

Advantage:

Fast
Explainable
Easy to test
No expensive model infrastructure

Trade-off:

Heuristic results are not equivalent to a specialized production ML model
Optional OCR

Advantage:

Core application works without Tesseract

Trade-off:

Number-plate OCR functionality is limited when OCR is unavailable
10. Scalability

The current implementation is designed for local demonstration but can be extended for production.

Database

Replace:

SQLite

with:

PostgreSQL
Storage

Replace local storage with:

S3 / S3-compatible object storage
Queue

Replace FastAPI BackgroundTasks with:

RabbitMQ / Amazon SQS / BullMQ
Workers

Multiple background workers can process images concurrently.

API Scaling

Multiple FastAPI instances can run behind a load balancer.

Additional Production Improvements
Authentication
Authorization
Rate limiting
Centralized logging
Monitoring
Distributed tracing
Retry mechanisms
Dead-letter queues
Metrics
Object-storage lifecycle management
11. Failure Handling

The system handles possible failures such as:

Invalid file types
Unsupported image formats
Corrupted images
Image-processing exceptions
Missing optional OCR dependency
Invalid processing IDs
Processing States
pending
   |
   v
processing
   |
   +------> completed
   |
   +------> failed

When processing fails, the system records the failure state and failure reason.

The status API can then return the failure information.

Production Failure Improvements

A production version could additionally use:

Retry limits
Exponential backoff
Dead-letter queues
Structured error logging
Monitoring and alerts
Worker health checks
12. API Endpoints
Health Check
GET /health

Checks whether the service is running.

Upload Image
POST /api/v1/images/upload

Uploads an image and starts asynchronous processing.

Processing Status
GET /api/v1/images/{processing_id}/status

Returns the current processing state.

Analysis Results
GET /api/v1/images/{processing_id}/results

Returns structured analysis results.

Uploaded Image
GET /api/v1/images/{processing_id}/image

Returns the uploaded image.

13. Sample API Workflow
Step 1 — Upload
POST /api/v1/images/upload

Example response:

{
  "processing_id": "9f84117c-0abb-4e7a-8b06-4a0a54bcffce",
  "status": "pending",
  "message": "Image accepted and queued for analysis."
}
Step 2 — Check Status
GET /api/v1/images/{processing_id}/status

Example:

{
  "processing_id": "9f84117c-0abb-4e7a-8b06-4a0a54bcffce",
  "status": "completed",
  "failure_reason": null
}
Step 3 — Get Results
GET /api/v1/images/{processing_id}/results

The API returns structured results containing the image-quality checks and metadata.

14. How to Run the Project
Requirements
Python
VS Code
pip
Windows PowerShell

Open the project folder in VS Code.

Create the virtual environment:

python -m venv .venv

Activate the environment:

.\.venv\Scripts\Activate.ps1

Install the dependencies:

python -m pip install -r requirements.txt

Start the FastAPI server:

python -m uvicorn app.main:app --reload

The server should show:

Uvicorn running on http://127.0.0.1:8000
Open the Web Application

Open:

http://127.0.0.1:8000/
Open Swagger UI

Open:

http://127.0.0.1:8000/docs
15. Using the Web Application
Open:
http://127.0.0.1:8000/
Click the image upload area.
Select a vehicle image.
Preview the selected image.
Click Process Image.
Wait for processing to complete.
View the analysis results on the right side.

The results can include:

Overall assessment
Confidence
Blur detection
Brightness
Duplicate check
Image dimensions
Screenshot heuristic
Indian plate format
OCR information
Image metadata
16. Swagger Testing

Swagger UI is available at:

http://127.0.0.1:8000/docs

To test the API:

Open Swagger.
Expand:
POST /api/v1/images/upload
Click Try it out.
Select an image.
Click Execute.
Copy the returned processing_id.
Open:
GET /api/v1/images/{processing_id}/status
Enter the processing ID.
Click Execute.
Wait until the status is:
completed
Open:
GET /api/v1/images/{processing_id}/results
Enter the same processing ID.
Click Execute.
View the analysis results.
17. Testing

Run automated tests with:

pytest -q

Manual testing can be performed using the web interface or Swagger UI.

The main workflow tested is:

Upload Image
     ↓
Processing ID
     ↓
Background Processing
     ↓
Status Check
     ↓
Completed
     ↓
Results API
18. Assumptions

The project makes the following assumptions:

Uploaded files are valid image files.
Local file storage is acceptable for the demonstration.
SQLite is sufficient for the local implementation.
Image-quality checks are heuristic and should not be treated as perfect ML predictions.
OCR is optional and depends on Tesseract availability.
Screenshot and plate-format checks are heuristic indicators.
Exact duplicate detection is based on image-content hashing.
19. Future Improvements

With additional development time, the project could be improved by adding:

PostgreSQL
S3/object storage
RabbitMQ or SQS
Multiple processing workers
Retry mechanisms
Dead-letter queues
Advanced computer-vision models
Better OCR
Vehicle detection
Number-plate detection
Authentication
Rate limiting
Docker/Docker Compose
Monitoring and logging
Automated CI/CD
Performance benchmarking
20. Project Workflow
                    Select Vehicle Image
                            |
                            v
                         Upload
                            |
                            v
                    Generate ID
                            |
                            v
                         Pending
                            |
                            v
                  Background Processing
                            |
             +--------------+--------------+
             |              |              |
             v              v              v
          Quality        Metadata        OCR
           Checks         Checks       (Optional)
             |              |              |
             +--------------+--------------+
                            |
                            v
                     Store Results
                            |
                            v
                 Completed / Failed
                            |
                            v
                     Results API
                            |
                            v
                      Web Interface
21. Conclusion

MediaLens provides an end-to-end asynchronous media-processing workflow for vehicle images.

The system demonstrates:

Image upload
Unique processing IDs
Metadata persistence
Background processing
Multiple image-quality checks
Structured analysis results
Processing status APIs
Failure handling
Optional OCR
Swagger API documentation
Browser-based web interface

The implementation focuses on practical engineering decisions, explainable heuristics, simple local setup, and a clear path toward production scalability.
