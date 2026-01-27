variable "project_id" {
  description = "GCP Project ID"
  type        = string
}

variable "region" {
  description = "GCP region"
  type        = string
  default     = "us-central1"
}

variable "zone" {
  description = "GCP zone"
  type        = string
  default     = "us-central1-a"
}

variable "cluster_name" {
  description = "GKE cluster name"
  type        = string
  default     = "pyr-edge-cluster"
}

variable "gke_num_nodes" {
  description = "Number of nodes per zone in GKE cluster"
  type        = number
  default     = 1
}

variable "gke_machine_type" {
  description = "Machine type for GKE nodes"
  type        = string
  default     = "n1-standard-2"
}

variable "gke_min_nodes" {
  description = "Minimum number of nodes per zone for autoscaling"
  type        = number
  default     = 1
}

variable "gke_max_nodes" {
  description = "Maximum number of nodes per zone for autoscaling"
  type        = number
  default     = 10
}

variable "bigquery_dataset" {
  description = "BigQuery dataset name"
  type        = string
  default     = "network_flows"
}

variable "bigquery_table" {
  description = "BigQuery table name for flows"
  type        = string
  default     = "flows"
}

variable "bigquery_retention_days" {
  description = "Number of days to retain flow data"
  type        = number
  default     = 90
}

variable "environment" {
  description = "Environment name (dev, staging, prod)"
  type        = string
  default     = "prod"
}

variable "enable_preemptible_nodes" {
  description = "Enable preemptible nodes for cost savings"
  type        = bool
  default     = false
}

variable "enable_binary_authorization" {
  description = "Enable binary authorization for GKE"
  type        = bool
  default     = false
}

variable "enable_workload_identity" {
  description = "Enable workload identity for GKE"
  type        = bool
  default     = true
}

variable "labels" {
  description = "Common labels to apply to all resources"
  type        = map(string)
  default = {
    app         = "pyr-edge"
    managed_by  = "terraform"
  }
}
