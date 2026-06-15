variable "project_id" {}
variable "region" {}
variable "datasets" {
  type = list(string)
  default = ["bronze", "silver", "gold", "metadata"]
}

resource "google_bigquery_dataset" "datasets" {
  for_each                   = toset(var.datasets)
  dataset_id                 = each.value
  project                    = var.project_id
  location                   = var.region
  delete_contents_on_destroy = true
}

resource "google_data_catalog_taxonomy" "pii_taxonomy" {
  provider     = google-beta
  project      = var.project_id
  region       = var.region
  display_name = "PII Taxonomy"
  description  = "Taxonomy for PII data"
}

resource "google_data_catalog_policy_tag" "pii_policy_tag" {
  provider     = google-beta
  taxonomy     = google_data_catalog_taxonomy.pii_taxonomy.id
  display_name = "High Sensitivity PII"
  description  = "High sensitivity PII such as email and phone"
}

output "pii_policy_tag_name" {
  value = google_data_catalog_policy_tag.pii_policy_tag.name
}
