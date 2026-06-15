variable "project_id" {}
variable "region" {}
variable "service_account_email" {}
variable "db_host" {
  description = "The IP address or host of the operational database"
  default = "127.0.0.1"
}

resource "google_cloud_run_v2_job" "sql_extract_job" {
  name     = "sql-extract-job"
  location = var.region
  project  = var.project_id

  template {
    template {
      service_account = var.service_account_email
      containers {
        image = "us-docker.pkg.dev/cloudrun/container/job" # Placeholder image, to be replaced by CI/CD
        env {
          name  = "GCP_PROJECT"
          value = var.project_id
        }
        env {
          name  = "DB_HOST"
          value = var.db_host
        }
        env {
          name = "DB_PASS"
          value_source {
            secret_key_ref {
              secret  = "op-db-password"
              version = "latest"
            }
          }
        }
      }
    }
  }
}

resource "google_cloud_scheduler_job" "trigger_extract" {
  name             = "trigger-sql-extract"
  description      = "Trigger the Cloud Run Job for SQL extraction"
  schedule         = "0 2 * * *" # Every day at 2 AM
  time_zone        = "America/New_York"
  project          = var.project_id
  region           = var.region

  http_target {
    http_method = "POST"
    uri         = "https://${var.region}-run.googleapis.com/apis/run.googleapis.com/v1/namespaces/${var.project_id}/jobs/sql-extract-job:run"

    oauth_token {
      service_account_email = var.service_account_email
    }
  }

  depends_on = [google_cloud_run_v2_job.sql_extract_job]
}
