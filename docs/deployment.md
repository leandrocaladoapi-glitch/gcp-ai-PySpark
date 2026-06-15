# Deployment Guide

This guide explains how to deploy the GCP AI Data Engineering Platform.

## Prerequisites
- Google Cloud SDK (`gcloud`) installed and configured.
- Terraform >= 1.3.0
- Docker
- Git
- Python 3.10+
- A GCP Project with Billing Enabled.

## Required GCP APIs
Enable the following APIs in your GCP project:
- `compute.googleapis.com`
- `storage-component.googleapis.com`
- `bigquery.googleapis.com`
- `pubsub.googleapis.com`
- `dataflow.googleapis.com`
- `run.googleapis.com`
- `cloudscheduler.googleapis.com`
- `secretmanager.googleapis.com`
- `datacatalog.googleapis.com` (for Policy Tags)
- `aiplatform.googleapis.com` (Vertex AI)
- `dataproc.googleapis.com`

```bash
gcloud services enable compute.googleapis.com \
    storage-component.googleapis.com \
    bigquery.googleapis.com \
    pubsub.googleapis.com \
    dataflow.googleapis.com \
    run.googleapis.com \
    cloudscheduler.googleapis.com \
    secretmanager.googleapis.com \
    datacatalog.googleapis.com \
    aiplatform.googleapis.com \
    dataproc.googleapis.com
```

## 1. Infrastructure Deployment (Terraform)

1. Navigate to the Terraform production environment:
   ```bash
   cd infra/terraform/environments/prod
   ```
2. Create a `terraform.tfvars` file and provide your project ID:
   ```hcl
   project_id = "YOUR_GCP_PROJECT_ID"
   region     = "us-central1"
   ```
3. Initialize and apply:
   ```bash
   terraform init
   terraform plan -out=tfplan
   terraform apply tfplan
   ```

## 2. Secrets Management
You must create a secret for the OpenAI API Key used by the AI Assistant:
```bash
echo -n "YOUR_OPENAI_API_KEY" | gcloud secrets create openai-api-key --data-file=- --replication-policy=automatic
```

## 3. Application Deployment
### AI Assistant (FastAPI)
The AI Assistant is deployed to Cloud Run. It can be built and deployed via the CI/CD pipeline or manually:
```bash
cd apps/api
gcloud builds submit --tag gcr.io/YOUR_GCP_PROJECT_ID/ai-assistant
gcloud run deploy ai-assistant --image gcr.io/YOUR_GCP_PROJECT_ID/ai-assistant \
    --region us-central1 --allow-unauthenticated \
    --set-secrets="OPENAI_API_KEY=openai-api-key:latest"
```

## 4. Pipeline Deployment
### Dataflow
Compile and run the Dataflow pipeline (Streaming):
```bash
cd pipelines/dataflow
python streaming_ingest.py \
    --project=YOUR_GCP_PROJECT_ID \
    --region=us-central1 \
    --input_topic=projects/YOUR_GCP_PROJECT_ID/topics/web-events \
    --output_table=YOUR_GCP_PROJECT_ID:bronze.web_events_raw \
    --runner=DataflowRunner \
    --temp_location=gs://YOUR_TEMP_BUCKET/temp
```

## Local Development
To run the AI Assistant locally:
```bash
cd apps/api
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
export OPENAI_API_KEY="your-key"
export GCP_PROJECT="your-project"
uvicorn main:app --reload
```
