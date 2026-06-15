variable "project_id" {}

resource "google_monitoring_notification_channel" "email" {
  display_name = "Data Engineering Team Alert"
  type         = "email"
  project      = var.project_id
  labels = {
    email_address = "data-eng-alerts@example.com"
  }
}

resource "google_monitoring_alert_policy" "pubsub_old_messages" {
  display_name = "Pub/Sub Old Messages Alert"
  project      = var.project_id
  combiner     = "OR"
  conditions {
    display_name = "Oldest unacked message > 10m"
    condition_threshold {
      filter     = "metric.type=\"pubsub.googleapis.com/subscription/oldest_unacked_message_age\" AND resource.type=\"pubsub_subscription\""
      duration   = "60s"
      comparison = "COMPARISON_GT"
      threshold_value = 600
      aggregations {
        alignment_period   = "60s"
        per_series_aligner = "ALIGN_MAX"
      }
    }
  }
  notification_channels = [google_monitoring_notification_channel.email.name]
}
