# Understand ConverterX Quickly (AWS CDK Beginner Guide)

This guide is for engineers who are new to AWS CDK and want to start contributing to this project quickly.

## 1) What this project does

ConverterX is a serverless pipeline that converts uploaded bank statement PDFs into Excel files.

High-level flow:
1. Client requests upload URL from API.
2. `allrounder` Lambda creates a job and returns a pre-signed S3 upload URL.
3. Client uploads PDF to input S3 bucket.
4. S3 event triggers `processor` Lambda.
5. `processor` extracts table data from PDF and creates Excel in output bucket.
6. Client checks job status and gets download URL when processing is complete.

---

## 2) AWS/CDK basics you need for this repo

- **CDK app**: Python code that defines AWS infrastructure.
- **Stack**: A deployable unit of infrastructure (CloudFormation stack).
- **Construct**: Reusable building blocks that create resources.
- **Synthesis**: Convert CDK code to CloudFormation template.
- **Deploy**: Provision/update resources in AWS.

In this repo:
- App entrypoint: `app.py`
- Stack: `BankStmtConverterStack` in `cdk/constructs/service_stack.py`
- Constructs: S3, DynamoDB, IAM, Lambda, API Gateway under `cdk/constructs/`

---

## 3) Project structure (what to open first)

### Infrastructure (`cdk/`)
- `cdk/constructs/service_stack.py` → wiring/orchestration of all constructs.
- `cdk/constructs/s3.py` → input/output buckets.
- `cdk/constructs/dynamodb.py` → jobs table.
- `cdk/constructs/iam.py` → Lambda role + permissions.
- `cdk/constructs/lambda_functions.py` → functions, layers, env vars, triggers.
- `cdk/constructs/api_gateway.py` → HTTP API routes.
- `cdk/constructs/config/*.json` → config-driven resource settings.

### Application code (`Service/handlers/`)
- `lambdas/allrounder/` → upload URL + status APIs.
- `lambdas/processor/` → PDF processing pipeline.
- `layers/common/python/` → shared app modules (db, response, utils, exceptions).
- `layers/libs/requirements.txt` → third-party packages for Lambda layer.

---

## 4) Resources created by CDK in this project

From the current construct/config code, CDK creates:

1. **2 S3 buckets**
	- Input bucket for uploaded PDFs.
	- Output bucket for generated Excel files.

2. **1 DynamoDB table (`jobs`)**
	- Tracks job state (`pending`, `processing`, `processed`, `failed`).

3. **1 IAM role for Lambdas**
	- Basic Lambda execution policy.
	- S3 object access (input/output buckets).
	- DynamoDB Put/Get/Update access on jobs table.

4. **2 Lambda functions**
	- `allrounder` (API-facing orchestration).
	- `processor` (conversion worker).

5. **2 Lambda layers**
	- `CommonCodeLayer` (shared internal modules).
	- `LibsLayer` (external dependencies).

6. **S3 event notification**
	- Input bucket object-created event invokes `processor` Lambda.

7. **HTTP API Gateway routes**
	- `POST /upload`
	- `GET /status/{jobId}`

---

## 5) Quick start (first-time setup)

### A) Prerequisites

- AWS account access with permissions for CDK deploy.
- AWS CLI installed and configured (`aws configure`).
- Node.js installed (needed for CDK CLI).
- Python 3.12 (project Lambdas target Python 3.12).

### B) Install project dependencies

From repo root:

1. Create and activate virtual environment.
2. Install infrastructure dependencies from `requirements.txt`.
3. Install CDK CLI globally (if not already installed):
	- `npm install -g aws-cdk`

### C) Bootstrap and deploy

Use the same account/region configured in `app.py` unless you intentionally change it.

1. Bootstrap environment once per account+region:
	- `cdk bootstrap aws://<ACCOUNT_ID>/<REGION>`
2. Synthesize templates:
	- `cdk synth`
3. Deploy:
	- `cdk deploy`

Tip: run these commands from repository root where `app.py` exists.

---

## 6) How to work on the project safely

### Common change types

- **Add/modify API routes**
  - Update `cdk/constructs/config/api_resources.json`
  - Update handler routing logic in `allrounder/lambda_handler.py`

- **Add environment variable for Lambda**
  - Update `cdk/constructs/config/lambda.json`
  - Consume env var inside Lambda code

- **Adjust permissions**
  - Update policy statements in `cdk/constructs/iam.py`

- **Add new AWS resource**
  - Create/update construct in `cdk/constructs/`
  - Wire it in `service_stack.py`

- **Add shared utility code**
  - Put reusable code in `layers/common/python/...`
  - Keep handlers thin and business logic in manager/helper classes

### CDK workflow for every change

1. Update code/config.
2. Run `cdk synth` to validate templates.
3. Run `cdk diff` to inspect infrastructure changes.
4. Run `cdk deploy` to apply.

---

## 7) Understand Lambda responsibilities quickly

### `allrounder` Lambda
- Handles API-side actions through `JobsManager`.
- Creates job records and pre-signed upload URLs.
- Returns processing status and pre-signed download URL when ready.

### `processor` Lambda
- Triggered by S3 upload event.
- `ProcessManager` orchestrates extraction, conversion, and job status updates.
- `ProcessHelper` performs PDF parsing, DataFrame creation, Excel generation, and upload.

---

## 8) Why layers are important here

- Avoid duplicating common code across Lambdas.
- Keep function deployment packages smaller.
- Share consistent exception, response, DB, and utility behavior.
- Keep heavy external dependencies in one layer (`libs`) instead of packaging per function.

---

## 9) First day contribution checklist

1. Read `app.py` and `cdk/constructs/service_stack.py`.
2. Read both manager files:
	- `Service/handlers/lambdas/allrounder/jobs_manager.py`
	- `Service/handlers/lambdas/processor/process_manager.py`
3. Run `cdk synth` and `cdk diff` locally.
4. Make one small change (for example, add an env var or route).
5. Deploy to a non-production environment.

If you follow this checklist, you will understand both infra and runtime flow quickly and can start feature work with confidence.
