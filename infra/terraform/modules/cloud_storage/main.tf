variable "project_id" {}
variable "region" {}

resource "google_storage_bucket" "landing" {
  name          = "${var.project_id}-landing-zone"
  location      = var.region
  force_destroy = true
  uniform_bucket_level_access = true
}

resource "google_storage_bucket" "dataflow_temp" {
  name          = "${var.project_id}-dataflow-temp"
  location      = var.region
  force_destroy = true
  uniform_bucket_level_access = true
}

resource "google_storage_bucket" "pyspark_scripts" {
  name          = "${var.project_id}-pyspark-scripts"
  location      = var.region
  force_destroy = true
  uniform_bucket_level_access = true
}

output "landing_bucket" {
  value = google_storage_bucket.landing.name
}
