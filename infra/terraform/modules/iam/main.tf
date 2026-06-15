variable "project_id" {}

resource "google_service_account" "dataflow_sa" {
  account_id   = "dataflow-worker-sa"
  display_name = "Dataflow Worker Service Account"
  project      = var.project_id
}

resource "google_project_iam_member" "dataflow_bq" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.dataflow_sa.email}"
}

resource "google_project_iam_member" "dataflow_pubsub" {
  project = var.project_id
  role    = "roles/pubsub.subscriber"
  member  = "serviceAccount:${google_service_account.dataflow_sa.email}"
}

resource "google_project_iam_member" "dataflow_worker" {
  project = var.project_id
  role    = "roles/dataflow.worker"
  member  = "serviceAccount:${google_service_account.dataflow_sa.email}"
}

resource "google_service_account" "ai_api_sa" {
  account_id   = "ai-assistant-sa"
  display_name = "AI Assistant Cloud Run SA"
  project      = var.project_id
}

resource "google_project_iam_member" "ai_bq_read" {
  project = var.project_id
  role    = "roles/bigquery.metadataViewer"
  member  = "serviceAccount:${google_service_account.ai_api_sa.email}"
}

resource "google_project_iam_member" "ai_bq_job_user" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.ai_api_sa.email}"
}

output "dataflow_sa_email" {
  value = google_service_account.dataflow_sa.email
}

output "ai_api_sa_email" {
  value = google_service_account.ai_api_sa.email
}
