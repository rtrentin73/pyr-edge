# Enable required GCP APIs
resource "google_project_service" "required_apis" {
  for_each = toset([
    "container.googleapis.com",
    "compute.googleapis.com",
    "bigquery.googleapis.com",
    "pubsub.googleapis.com",
    "aiplatform.googleapis.com",
    "cloudbuild.googleapis.com",
    "cloudresourcemanager.googleapis.com",
    "iam.googleapis.com",
    "logging.googleapis.com",
    "monitoring.googleapis.com",
  ])

  project = var.project_id
  service = each.value

  disable_on_destroy = false
}

# VPC Network (using default for simplicity, can create custom VPC)
data "google_compute_network" "default" {
  name    = "default"
  project = var.project_id

  depends_on = [google_project_service.required_apis]
}

# Reserve static IP for Ingress
resource "google_compute_global_address" "pyr_edge_ip" {
  name    = "pyr-edge-ip"
  project = var.project_id

  depends_on = [google_project_service.required_apis]
}

# Service Account for Pyr-Edge workloads
resource "google_service_account" "pyr_edge_sa" {
  account_id   = "pyr-edge-sa"
  display_name = "Pyr-Edge Service Account"
  project      = var.project_id
  description  = "Service account for Pyr-Edge application workloads"

  depends_on = [google_project_service.required_apis]
}

# IAM bindings for service account
resource "google_project_iam_member" "pyr_edge_sa_bigquery_editor" {
  project = var.project_id
  role    = "roles/bigquery.dataEditor"
  member  = "serviceAccount:${google_service_account.pyr_edge_sa.email}"
}

resource "google_project_iam_member" "pyr_edge_sa_bigquery_user" {
  project = var.project_id
  role    = "roles/bigquery.jobUser"
  member  = "serviceAccount:${google_service_account.pyr_edge_sa.email}"
}

resource "google_project_iam_member" "pyr_edge_sa_pubsub_subscriber" {
  project = var.project_id
  role    = "roles/pubsub.subscriber"
  member  = "serviceAccount:${google_service_account.pyr_edge_sa.email}"
}

resource "google_project_iam_member" "pyr_edge_sa_storage_viewer" {
  project = var.project_id
  role    = "roles/storage.objectViewer"
  member  = "serviceAccount:${google_service_account.pyr_edge_sa.email}"
}

resource "google_project_iam_member" "pyr_edge_sa_metric_writer" {
  project = var.project_id
  role    = "roles/monitoring.metricWriter"
  member  = "serviceAccount:${google_service_account.pyr_edge_sa.email}"
}

resource "google_project_iam_member" "pyr_edge_sa_log_writer" {
  project = var.project_id
  role    = "roles/logging.logWriter"
  member  = "serviceAccount:${google_service_account.pyr_edge_sa.email}"
}
