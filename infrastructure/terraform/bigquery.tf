# BigQuery dataset
resource "google_bigquery_dataset" "network_flows" {
  dataset_id  = var.bigquery_dataset
  project     = var.project_id
  location    = var.region
  description = "Network flow logs dataset for Pyr-Edge"

  labels = var.labels

  # Data retention
  default_table_expiration_ms = var.bigquery_retention_days * 24 * 60 * 60 * 1000

  # Access control
  access {
    role          = "OWNER"
    user_by_email = google_service_account.pyr_edge_sa.email
  }

  access {
    role          = "READER"
    special_group = "projectReaders"
  }

  depends_on = [google_project_service.required_apis]
}

# Main flows table
resource "google_bigquery_table" "flows" {
  dataset_id = google_bigquery_dataset.network_flows.dataset_id
  table_id   = var.bigquery_table
  project    = var.project_id

  description = "Network flow records"

  labels = var.labels

  # Time partitioning by day
  time_partitioning {
    type          = "DAY"
    field         = "timestamp"
    expiration_ms = var.bigquery_retention_days * 24 * 60 * 60 * 1000
  }

  # Clustering for better query performance
  clustering = ["source", "src_ip", "dst_ip", "action"]

  schema = jsonencode([
    {
      name        = "timestamp"
      type        = "TIMESTAMP"
      mode        = "REQUIRED"
      description = "Flow record timestamp"
    },
    {
      name        = "source"
      type        = "STRING"
      mode        = "REQUIRED"
      description = "Flow source: aws, azure, or gcp"
    },
    {
      name        = "src_ip"
      type        = "STRING"
      mode        = "REQUIRED"
      description = "Source IP address"
    },
    {
      name        = "dst_ip"
      type        = "STRING"
      mode        = "REQUIRED"
      description = "Destination IP address"
    },
    {
      name        = "src_port"
      type        = "INTEGER"
      mode        = "REQUIRED"
      description = "Source port"
    },
    {
      name        = "dst_port"
      type        = "INTEGER"
      mode        = "REQUIRED"
      description = "Destination port"
    },
    {
      name        = "protocol"
      type        = "INTEGER"
      mode        = "REQUIRED"
      description = "IP protocol number"
    },
    {
      name        = "protocol_name"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Protocol name (TCP, UDP, etc.)"
    },
    {
      name        = "packets"
      type        = "INTEGER"
      mode        = "REQUIRED"
      description = "Number of packets"
    },
    {
      name        = "bytes"
      type        = "INTEGER"
      mode        = "REQUIRED"
      description = "Number of bytes transferred"
    },
    {
      name        = "action"
      type        = "STRING"
      mode        = "REQUIRED"
      description = "Flow action: ACCEPT or REJECT"
    },
    {
      name        = "src_country"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Source IP country code"
    },
    {
      name        = "src_city"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Source IP city"
    },
    {
      name        = "src_lat"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Source IP latitude"
    },
    {
      name        = "src_lon"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Source IP longitude"
    },
    {
      name        = "dst_country"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Destination IP country code"
    },
    {
      name        = "dst_city"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Destination IP city"
    },
    {
      name        = "dst_lat"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Destination IP latitude"
    },
    {
      name        = "dst_lon"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Destination IP longitude"
    },
    {
      name        = "metadata_json"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Additional metadata as JSON string"
    },
    {
      name        = "anomaly_score"
      type        = "FLOAT"
      mode        = "NULLABLE"
      description = "ML anomaly score (0-1)"
    },
    {
      name        = "classification"
      type        = "STRING"
      mode        = "NULLABLE"
      description = "Traffic classification label"
    }
  ])

  depends_on = [google_bigquery_dataset.network_flows]
}

# View: Recent flows (last 24 hours)
resource "google_bigquery_table" "flows_24h" {
  dataset_id = google_bigquery_dataset.network_flows.dataset_id
  table_id   = "flows_24h"
  project    = var.project_id

  description = "View of flows from the last 24 hours"

  view {
    query = <<-SQL
      SELECT *
      FROM `${var.project_id}.${var.bigquery_dataset}.${var.bigquery_table}`
      WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
      ORDER BY timestamp DESC
    SQL

    use_legacy_sql = false
  }

  depends_on = [google_bigquery_table.flows]
}

# View: Top talkers
resource "google_bigquery_table" "top_talkers" {
  dataset_id = google_bigquery_dataset.network_flows.dataset_id
  table_id   = "top_talkers"
  project    = var.project_id

  description = "View of top traffic sources by volume (last hour)"

  view {
    query = <<-SQL
      SELECT
        src_ip,
        dst_ip,
        SUM(bytes) as total_bytes,
        SUM(packets) as total_packets,
        COUNT(*) as flow_count
      FROM `${var.project_id}.${var.bigquery_dataset}.${var.bigquery_table}`
      WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
      GROUP BY src_ip, dst_ip
      ORDER BY total_bytes DESC
      LIMIT 100
    SQL

    use_legacy_sql = false
  }

  depends_on = [google_bigquery_table.flows]
}

# View: Anomalies
resource "google_bigquery_table" "anomalies" {
  dataset_id = google_bigquery_dataset.network_flows.dataset_id
  table_id   = "anomalies"
  project    = var.project_id

  description = "View of anomalous flows (anomaly_score > 0.8, last 24 hours)"

  view {
    query = <<-SQL
      SELECT *
      FROM `${var.project_id}.${var.bigquery_dataset}.${var.bigquery_table}`
      WHERE anomaly_score > 0.8
        AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
      ORDER BY anomaly_score DESC, timestamp DESC
    SQL

    use_legacy_sql = false
  }

  depends_on = [google_bigquery_table.flows]
}
