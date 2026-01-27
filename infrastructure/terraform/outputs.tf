output "project_id" {
  description = "GCP Project ID"
  value       = var.project_id
}

output "region" {
  description = "GCP region"
  value       = var.region
}

output "cluster_name" {
  description = "GKE cluster name"
  value       = google_container_cluster.pyr_edge.name
}

output "cluster_endpoint" {
  description = "GKE cluster endpoint"
  value       = google_container_cluster.pyr_edge.endpoint
  sensitive   = true
}

output "cluster_ca_certificate" {
  description = "GKE cluster CA certificate"
  value       = google_container_cluster.pyr_edge.master_auth[0].cluster_ca_certificate
  sensitive   = true
}

output "service_account_email" {
  description = "Pyr-Edge service account email"
  value       = google_service_account.pyr_edge_sa.email
}

output "static_ip_address" {
  description = "Static IP address for Ingress"
  value       = google_compute_global_address.pyr_edge_ip.address
}

output "static_ip_name" {
  description = "Static IP name"
  value       = google_compute_global_address.pyr_edge_ip.name
}

output "pubsub_topics" {
  description = "Pub/Sub topic names"
  value = {
    aws   = google_pubsub_topic.flow_logs_aws.name
    azure = google_pubsub_topic.flow_logs_azure.name
    gcp   = google_pubsub_topic.flow_logs_gcp.name
  }
}

output "pubsub_subscriptions" {
  description = "Pub/Sub subscription names"
  value = {
    aws   = google_pubsub_subscription.flow_logs_aws.name
    azure = google_pubsub_subscription.flow_logs_azure.name
    gcp   = google_pubsub_subscription.flow_logs_gcp.name
  }
}

output "bigquery_dataset" {
  description = "BigQuery dataset ID"
  value       = google_bigquery_dataset.network_flows.dataset_id
}

output "bigquery_table" {
  description = "BigQuery flows table ID"
  value       = google_bigquery_table.flows.table_id
}

output "bigquery_views" {
  description = "BigQuery view names"
  value = {
    flows_24h    = google_bigquery_table.flows_24h.table_id
    top_talkers  = google_bigquery_table.top_talkers.table_id
    anomalies    = google_bigquery_table.anomalies.table_id
  }
}

output "kubectl_connection_command" {
  description = "Command to connect to the GKE cluster"
  value       = "gcloud container clusters get-credentials ${google_container_cluster.pyr_edge.name} --region=${var.region} --project=${var.project_id}"
}
