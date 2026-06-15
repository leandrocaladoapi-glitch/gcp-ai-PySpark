variable "project_id" {}
variable "region" {}
variable "service_account_email" {}

resource "google_cloud_run_v2_service" "ai_assistant" {
  name     = "ai-assistant"
  location = var.region
  project  = var.project_id

  template {
    service_account = var.service_account_email
    containers {
      image = "us-docker.pkg.dev/cloudrun/container/hello" # Placeholder image, to be replaced by CI/CD
      resources {
        limits = {
          cpu    = "1000m"
          memory = "512Mi"
        }
      }
      env {
        name  = "GCP_PROJECT"
        value = var.project_id
      }
    }
  }
}
