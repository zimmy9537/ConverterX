# ConverterX Architecture Guide

This project converts uploaded bank statement PDFs into Excel files using an event-driven AWS serverless flow.

## 1) CDK folder (`cdk/`) – what it builds and how it works

The CDK entrypoint is `app.py`, which deploys `ServiceStack` in account `427547500501`, region `ap-south-1`.

`cdk/constructs/service_stack.py` composes the stack from smaller constructs in this order:

1. **S3Construct** (`s3.py`)
2. **DynamoDBConstruct** (`dynamodb.py`)
3. **IamConstruct** (`iam.py`)
4. **LambdaConstruct** (`lambda_functions.py`)
5. **ApiGatewayConstruct** (`api_gateway.py`)

### Resources created by CDK

#### A) S3 buckets
From `constructs/config/s3.json`:

- **Input bucket** (example name in config: `input-427547500501`)
	- Receives uploaded PDF files.
	- `block_public_access = BLOCK_ALL`
	- `auto_delete_objects = true` (from config)
	- `RemovalPolicy.DESTROY`

- **Output bucket** (example name in config: `output-427547500501`)
	- Stores generated Excel files.
	- Same public-access and removal settings as input bucket.

#### B) DynamoDB table
From `constructs/config/dynamoDb.json`:

- **Table name**: `jobs`
- **Partition key**: `jobId` (string)
- **Billing mode**: `PAY_PER_REQUEST`
- **Removal policy**: `DESTROY`

This table tracks each conversion job lifecycle (pending → processing → processed/failed).

#### C) IAM role + permissions
`IamConstruct` creates one Lambda execution role with:

- AWS managed policy: `AWSLambdaBasicExecutionRole`
- S3 permissions on input + output buckets:
	- `s3:GetObject`, `s3:PutObject`, `s3:DeleteObject`
- DynamoDB permissions on `jobs` table:
	- `dynamodb:PutItem`, `dynamodb:GetItem`, `dynamodb:UpdateItem`

#### D) Lambda functions
From `constructs/config/lambda.json`:

- **allrounder**
	- Purpose: upload/status operations.
	- Timeout: 30s
	- Memory: 512 MB
- **processor**
	- Purpose: PDF → Excel conversion.
	- Timeout: 900s
	- Memory: 1024 MB

Both Lambdas attach two layers:
- `CommonCodeLayer` (shared in-house Python modules)
- `LibsLayer` (third-party dependencies)

Both Lambdas also receive environment variables including:
- `INPUT_BUCKET`
- `OUTPUT_BUCKET`
- `JOBS_TABLE`

#### E) S3 event trigger
`LambdaConstruct` configures an event notification:

- On **input bucket object creation (PUT)** → invoke **processor Lambda**.

So once a PDF is uploaded, processing starts automatically.

#### F) API Gateway HTTP API
From `constructs/config/api_resources.json`:

- **POST `/upload`** (integrated to upload handler Lambda)
- **GET `/status/{jobId}`** (integrated to upload handler Lambda)

This API is the client-facing entry point to request upload URLs and query job state.

---

## 2) Lambda functions – especially manager classes and their jobs

There are two Lambda domains under `Service/handlers/lambdas/`.

### A) Allrounder Lambda (`allrounder/`)

Files:
- `lambda_handler.py`
- `jobs_manager.py`
- `presigned_helper.py`
- `jobs.py`

#### Request flow
`lambda_handler` checks request method/action and delegates business logic to `JobsManager`.

#### `JobsManager` responsibilities

1. **`get_presigned_post_url(file_name, file_size)`**
	 - Generates a new `job_id` (UUID).
	 - Calls `PresignedHelper.generate_presigned_post_url(...)` to create an S3 upload URL for the input bucket.
	 - Creates a new job record in DynamoDB with status `pending` and source `s3_path`.
	 - Returns upload form details to the client.

2. **`get_job_status(job_id)`**
	 - Fetches job metadata from DynamoDB.
	 - Returns current status.
	 - If status is `processed`, generates and returns a pre-signed **download** URL for the output file.

#### `PresignedHelper` responsibilities
- `generate_presigned_post_url`: produces temporary upload credentials + policy (with size condition).
- `generate_presigned_get_url`: produces temporary download URL from output bucket.

So the allrounder Lambda is the **API-facing orchestration point** for starting and monitoring jobs.

### B) Processor Lambda (`processor/`)

Files:
- `lambda_handler.py`
- `process_manager.py`
- `process_helper.py`

#### Trigger flow
This Lambda is triggered by S3 when a new PDF is uploaded to the input bucket.

#### `ProcessManager` responsibilities

Main method: **`process_s3_event(event)`**

1. Parse S3 event and derive `job_id` from the object key.
2. Update job status to `processing` in DynamoDB.
3. Call `ProcessHelper.extract_pdf_tables(...)` to parse tables from the uploaded PDF.
4. Build an Excel in memory with `ProcessHelper.create_excel_buffer(...)`.
5. Upload Excel to output bucket via `ProcessHelper.upload_excel(...)`.
6. Update job status to `processed` (or `failed` on error).

This manager is the **core conversion orchestrator**.

#### `ProcessHelper` responsibilities
- PDF download from S3.
- PDF table extraction (`pdfplumber`).
- Data shaping (`pandas`).
- Excel generation (`openpyxl` engine via pandas).
- Upload final Excel artifact to S3.

---

## 3) Layer code – what it does and why it helps

Layers are under `Service/handlers/layers/` and are attached to both Lambdas.

### A) `common` layer (`common/python/...`)

Shared project modules used by multiple Lambdas:

- `db/generic_repository.py`
	- Reusable repository abstraction for model CRUD operations.
	- Keeps data access logic consistent and centralized.

- `db/jobs_model.py`
	- PynamoDB model for `jobs` table schema.
	- Provides typed attributes and table mapping.

- `exceptions/exceptions.py`
	- Custom exception hierarchy (`ProcessingException`, `JobsException`).
	- Standardizes failure signaling.

- `response/response_handler.py`
	- Decorator to wrap handlers and enforce consistent response/error shape.

- `utils/utils.py`
	- Utility helpers (timestamp/time-related helpers).

### B) `libs` layer

External Python dependencies are installed into this layer from `Service/handlers/layers/libs/requirements.txt`.

This keeps heavy packages (for example, PDF/data libraries) out of each function bundle and avoids duplicate packaging.

### Why layers help in this project

- **Smaller Lambda deployment artifacts** (shared code is not copied into each function package).
- **Faster updates** for common logic (update layer once, reuse across functions).
- **Cleaner function code** by separating infrastructure/business logic/dependencies.
- **Consistent behavior** across all Lambdas through shared response, exception, DB, and utility modules.

---

## End-to-end flow summary

1. Client asks API for pre-signed upload URL.
2. Allrounder creates job row (`pending`) and returns upload URL.
3. Client uploads PDF to input bucket.
4. S3 event triggers processor Lambda.
5. Processor converts PDF to Excel, writes output file, updates job state.
6. Client polls status API; when processed, receives pre-signed download URL.
