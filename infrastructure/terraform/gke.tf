# GKE Cluster
resource "google_container_cluster" "pyr_edge" {
  name     = var.cluster_name
  location = var.region
  project  = var.project_id

  # We can't create a cluster with no node pool defined, but we want to only use
  # separately managed node pools. So we create the smallest possible default
  # node pool and immediately delete it.
  remove_default_node_pool = true
  initial_node_count       = 1

  # Network configuration
  network    = data.google_compute_network.default.name
  subnetwork = "default"

  # Enable IP aliasing for pod networking
  ip_allocation_policy {
    cluster_ipv4_cidr_block  = ""
    services_ipv4_cidr_block = ""
  }

  # Workload Identity
  workload_identity_config {
    workload_pool = "${var.project_id}.svc.id.goog"
  }

  # Addons
  addons_config {
    http_load_balancing {
      disabled = false
    }
    horizontal_pod_autoscaling {
      disabled = false
    }
    gce_persistent_disk_csi_driver_config {
      enabled = true
    }
  }

  # Logging and monitoring
  logging_service    = "logging.googleapis.com/kubernetes"
  monitoring_service = "monitoring.googleapis.com/kubernetes"

  # Maintenance window
  maintenance_policy {
    daily_maintenance_window {
      start_time = "03:00"
    }
  }

  # Binary authorization
  dynamic "binary_authorization" {
    for_each = var.enable_binary_authorization ? [1] : []
    content {
      evaluation_mode = "PROJECT_SINGLETON_POLICY_ENFORCE"
    }
  }

  # Cluster resource labels
  resource_labels = merge(
    var.labels,
    {
      environment = var.environment
    }
  )

  depends_on = [
    google_project_service.required_apis,
    google_service_account.pyr_edge_sa
  ]
}

# Primary node pool
resource "google_container_node_pool" "pyr_edge_primary" {
  name       = "primary-node-pool"
  location   = var.region
  cluster    = google_container_cluster.pyr_edge.name
  project    = var.project_id

  initial_node_count = var.gke_num_nodes

  autoscaling {
    min_node_count = var.gke_min_nodes
    max_node_count = var.gke_max_nodes
  }

  management {
    auto_repair  = true
    auto_upgrade = true
  }

  node_config {
    preemptible  = var.enable_preemptible_nodes
    machine_type = var.gke_machine_type

    # Service account for nodes
    service_account = google_service_account.pyr_edge_sa.email

    oauth_scopes = [
      "https://www.googleapis.com/auth/cloud-platform"
    ]

    # Workload Identity
    workload_metadata_config {
      mode = "GKE_METADATA"
    }

    labels = merge(
      var.labels,
      {
        environment = var.environment
        node_pool   = "primary"
      }
    )

    metadata = {
      disable-legacy-endpoints = "true"
    }

    # Disk configuration
    disk_size_gb = 100
    disk_type    = "pd-standard"

    # Shielded instance configuration
    shielded_instance_config {
      enable_secure_boot          = true
      enable_integrity_monitoring = true
    }
  }

  depends_on = [google_container_cluster.pyr_edge]
}

# Workload Identity binding
resource "google_service_account_iam_member" "pyr_edge_workload_identity" {
  count = var.enable_workload_identity ? 1 : 0

  service_account_id = google_service_account.pyr_edge_sa.name
  role               = "roles/iam.workloadIdentityUser"
  member             = "serviceAccount:${var.project_id}.svc.id.goog[pyr-edge/pyr-edge-sa]"

  depends_on = [google_container_cluster.pyr_edge]
}
