variable "project_id" {}

resource "google_pubsub_topic" "web_events" {
  name    = "web-events"
  project = var.project_id
}

resource "google_pubsub_topic" "inventory_events" {
  name    = "inventory-events"
  project = var.project_id
}

resource "google_pubsub_subscription" "web_events_sub" {
  name  = "web-events-dataflow-sub"
  topic = google_pubsub_topic.web_events.name
  project = var.project_id
  ack_deadline_seconds = 20
}
