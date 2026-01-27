#!/bin/bash
# BigQuery setup script for pyr-edge

set -e

PROJECT_ID=${GCP_PROJECT_ID:-"your-project-id"}
DATASET="network_flows"
TABLE="flows"
REGION="us-central1"

echo "Setting up BigQuery for project: $PROJECT_ID"

# Create dataset
echo "Creating dataset: $DATASET"
bq mk --dataset \
  --location=$REGION \
  --description="Network flow logs dataset" \
  $PROJECT_ID:$DATASET || echo "Dataset already exists"

# Create flows table with partitioning and clustering
echo "Creating table: $TABLE"
bq mk --table \
  --time_partitioning_field=timestamp \
  --time_partitioning_type=DAY \
  --time_partitioning_expiration=7776000 \
  --clustering_fields=source,src_ip,dst_ip,action \
  --description="Network flow records" \
  $PROJECT_ID:$DATASET.$TABLE \
  ./schema.json || echo "Table already exists"

# Create views for common queries
echo "Creating views..."

# View: Recent flows (last 24 hours)
bq mk --view \
  "SELECT * FROM \`$PROJECT_ID.$DATASET.$TABLE\`
   WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
   ORDER BY timestamp DESC" \
  $PROJECT_ID:$DATASET.flows_24h || echo "View flows_24h already exists"

# View: Top talkers by bytes
bq mk --view \
  "SELECT
     src_ip,
     dst_ip,
     SUM(bytes) as total_bytes,
     SUM(packets) as total_packets,
     COUNT(*) as flow_count
   FROM \`$PROJECT_ID.$DATASET.$TABLE\`
   WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
   GROUP BY src_ip, dst_ip
   ORDER BY total_bytes DESC
   LIMIT 100" \
  $PROJECT_ID:$DATASET.top_talkers || echo "View top_talkers already exists"

# View: Anomalies
bq mk --view \
  "SELECT * FROM \`$PROJECT_ID.$DATASET.$TABLE\`
   WHERE anomaly_score > 0.8
     AND timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 24 HOUR)
   ORDER BY anomaly_score DESC, timestamp DESC" \
  $PROJECT_ID:$DATASET.anomalies || echo "View anomalies already exists"

echo "BigQuery setup complete!"
echo "Dataset: $PROJECT_ID:$DATASET"
echo "Table: $TABLE (partitioned by day, clustered by source, src_ip, dst_ip, action)"
