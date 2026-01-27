# Pub/Sub topics for flow logs
resource "google_pubsub_topic" "flow_logs_aws" {
  name    = "flow-logs-aws"
  project = var.project_id

  labels = var.labels

  message_retention_duration = "604800s" # 7 days

  depends_on = [google_project_service.required_apis]
}

resource "google_pubsub_topic" "flow_logs_azure" {
  name    = "flow-logs-azure"
  project = var.project_id

  labels = var.labels

  message_retention_duration = "604800s" # 7 days

  depends_on = [google_project_service.required_apis]
}

resource "google_pubsub_topic" "flow_logs_gcp" {
  name    = "flow-logs-gcp"
  project = var.project_id

  labels = var.labels

  message_retention_duration = "604800s" # 7 days

  depends_on = [google_project_service.required_apis]
}

# Pub/Sub subscriptions
resource "google_pubsub_subscription" "flow_logs_aws" {
  name    = "flow-logs-aws"
  topic   = google_pubsub_topic.flow_logs_aws.name
  project = var.project_id

  labels = var.labels

  ack_deadline_seconds = 60

  message_retention_duration = "604800s" # 7 days

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  expiration_policy {
    ttl = "" # Never expire
  }

  depends_on = [google_pubsub_topic.flow_logs_aws]
}

resource "google_pubsub_subscription" "flow_logs_azure" {
  name    = "flow-logs-azure"
  topic   = google_pubsub_topic.flow_logs_azure.name
  project = var.project_id

  labels = var.labels

  ack_deadline_seconds = 60

  message_retention_duration = "604800s" # 7 days

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  expiration_policy {
    ttl = "" # Never expire
  }

  depends_on = [google_pubsub_topic.flow_logs_azure]
}

resource "google_pubsub_subscription" "flow_logs_gcp" {
  name    = "flow-logs-gcp"
  topic   = google_pubsub_topic.flow_logs_gcp.name
  project = var.project_id

  labels = var.labels

  ack_deadline_seconds = 60

  message_retention_duration = "604800s" # 7 days

  retry_policy {
    minimum_backoff = "10s"
    maximum_backoff = "600s"
  }

  expiration_policy {
    ttl = "" # Never expire
  }

  depends_on = [google_pubsub_topic.flow_logs_gcp]
}

# Dead letter topics for failed messages
resource "google_pubsub_topic" "flow_logs_dead_letter" {
  name    = "flow-logs-dead-letter"
  project = var.project_id

  labels = merge(
    var.labels,
    {
      purpose = "dead-letter"
    }
  )

  message_retention_duration = "604800s" # 7 days

  depends_on = [google_project_service.required_apis]
}

resource "google_pubsub_subscription" "flow_logs_dead_letter" {
  name    = "flow-logs-dead-letter"
  topic   = google_pubsub_topic.flow_logs_dead_letter.name
  project = var.project_id

  labels = merge(
    var.labels,
    {
      purpose = "dead-letter"
    }
  )

  ack_deadline_seconds = 60

  depends_on = [google_pubsub_topic.flow_logs_dead_letter]
}
