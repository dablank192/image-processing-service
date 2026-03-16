# 🖼️ Asynchronous Image Processing Service

This project implements an **Asynchronous Image Processing API**, built based on a real-world backend project idea [**Roadmap.sh – Image Processing Service**](https://roadmap.sh/projects/image-processing-service).

The system allows users to upload images and perform multiple complex transformations *(crop, resize, rotate, filter, watermark, etc.)* without blocking the main application thread by leveraging a **Message Queue architecture**. 

---

# 🚀 Tech Stack

| Category | Technology |
|--------|--------|
| Backend Framework | **FastAPI (Python)** |
| Task Queue | **Celery** |
| Message Broker | **RabbitMQ** |
| Database | **PostgreSQL (SQLModel / SQLAlchemy)** |
| Cloud Storage | **Supabase Storage (S3 Compatible / Boto3)** |
| Containerization | **Docker & Docker Compose** |
| Rate Limiting | **SlowAPI** |
| Image Processing | **Pillow (PIL)** |

---

# 💡 System Architecture

1. The **Client** sends a request containing the original image and transformation options (`TransformOptions`) to **FastAPI**.

2. **FastAPI**:
   - Uploads the original image to **Supabase Storage (S3)**
   - Saves metadata to **PostgreSQL**
   - Pushes a **Task** into **RabbitMQ**

3. The API **immediately returns a `task_id` to the client** *(non-blocking response)*.

4. **Celery Worker**:
   - Pulls the task from **RabbitMQ**
   - Downloads the image from **Cloud Storage**
   - Processes the image using **Pillow**
   - Uploads the processed image back to the cloud
   - Updates the task status in the **Database**

5. The **Client** polls the API:

```
GET /tasks/{task_id}
```

to check the task status and retrieve the **public URL of the processed image**.

---

# 🏗️ Architecture Flow

```
Client
   │
   │ Upload / Transform Request
   ▼
FastAPI API Server
   │
   │ Save metadata
   ▼
PostgreSQL
   │
   │ Push Task
   ▼
RabbitMQ (Message Broker)
   │
   ▼
Celery Worker
   │
   │ Download Image
   ▼
Supabase Storage (S3)
   │
   │ Process Image (Pillow)
   ▼
Upload Processed Image
   │
   ▼
Update Database Status
```

---

# 🛠️ Key Features

## 🎨 Image Transformations

Supports multiple image manipulation operations:

- Resize
- Crop
- Rotate
- Flip
- Filters
  - Grayscale
  - Sepia
- Watermark

---

## ⚡ Asynchronous Processing

- The API **responds immediately**
- Heavy processing tasks are handled by **Celery Workers**
- Prevents blocking the **main API thread**

---

## 🧩 Flexible Schema (Pydantic)

Users can provide **only the parameters they want to modify**.

Example:

```json
{
  "resize_width": 800,
  "rotate": 90
}
```

---

## 🧹 Smart File Management

The API automatically:

- Deletes records from the **Database**
- Deletes physical files from **Cloud Storage**

This prevents **orphan files and unnecessary storage usage**.

---

## 🔐 Rate Limiting Protection

Uses **SlowAPI** to protect the API from abuse.

Example:

```
5 requests / minute per IP
```

---

# ⚙️ Installation & Setup (Docker)

The entire system is **fully containerized using Docker**.

You only need **one command** to run the entire system.

---

## 1️⃣ Create Environment Variables

Create a `.env` file in the root directory:

```
.
├── compose.yaml
└── .env
```

Content:

```env
# Database
DATABASE_URL=postgresql://user:password@db:5432/imagedb

# RabbitMQ
CELERY_BROKER_URL=amqp://guest:guest@my_rabbitmq:5672//
CELERY_RESULT_BACKEND=rpc://

# Supabase (S3 Storage)
SUPABASE_S3_ACCESS_KEY=your_access_key
SUPABASE_S3_SECRET_KEY=your_secret_key
SUPABASE_S3_REGION=ap-southeast-1
SUPABASE_S3_ENDPOINT=https://<your_project_id>.supabase.co/storage/v1/s3
SUPABASE_BUCKET_NAME=your_public_bucket_name
```

---

## 2️⃣ Start the System

Run the following command:

```bash
docker-compose up -d --build
```

Docker will automatically start:

- FastAPI
- Celery Worker
- RabbitMQ
- PostgreSQL

---

## 3️⃣ Access Swagger API Docs

Once the application starts successfully:

```
Application startup complete
```

Open your browser and visit:

```
http://localhost:8000/docs
```

---

# 📚 Main API Endpoints

| Method | Endpoint | Description |
|------|------|------|
| POST | `/api/v1/image/upload` | Upload original image |
| POST | `/api/v1/image/transform` | Create an image processing task |
| GET | `/api/v1/image/task/{task_id}` | Check task status |
| GET | `/api/v1/image/processed/all` | Retrieve all processed images |
| DELETE | `/api/v1/image/{img_id}` | Delete image and related data |

---

# 🧠 Engineering Challenges Solved

This project addresses several common **Distributed System challenges**:

- Asynchronous task processing
- Message queue architecture
- Cloud storage integration (S3 API)
- Error handling
  - `NoneType errors`
  - `NoSuchKey (missing object)`
- Data consistency between **Database** and **Cloud Storage**

---

# 📌 Project Origin

This project is based on the backend challenge:

**Roadmap.sh – Image Processing Service**

The goal is to simulate a **production-style backend system** that includes:

- message queues
- background workers
- cloud storage
- scalable architecture