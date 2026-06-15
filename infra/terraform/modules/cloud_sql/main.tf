variable "project_id" {}
variable "region" {}

resource "random_password" "db_password" {
  length           = 16
  special          = true
  override_special = "!#$%&*()-_=+[]{}<>:?"
}

resource "google_secret_manager_secret" "db_pass_secret" {
  secret_id = "op-db-password"
  project   = var.project_id
  replication {
    auto {}
  }
}

resource "google_secret_manager_secret_version" "db_pass_secret_version" {
  secret      = google_secret_manager_secret.db_pass_secret.id
  secret_data = random_password.db_password.result
}

resource "google_sql_database_instance" "operational_db" {
  name             = "operational-pg-instance"
  database_version = "POSTGRES_14"
  region           = var.region
  project          = var.project_id

  settings {
    tier = "db-f1-micro"
    # In production, use private IP and VPC Connector. Using public for demo simplification.
    ip_configuration {
      ipv4_enabled = true
    }
  }
  deletion_protection = false
}

resource "google_sql_database" "database" {
  name     = "operational"
  instance = google_sql_database_instance.operational_db.name
  project  = var.project_id
}

resource "google_sql_user" "users" {
  name     = "op_user"
  instance = google_sql_database_instance.operational_db.name
  password = random_password.db_password.result
  project  = var.project_id
}

output "db_password_secret_id" {
  value = google_secret_manager_secret.db_pass_secret.secret_id
}
