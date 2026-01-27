# Flow Log Setup Guide

This guide explains how to configure VPC flow logs from AWS, Azure, and GCP to send to Pyr-Edge.

## Prerequisites

- Pyr-Edge deployed on GCP with Pub/Sub topics created
- Appropriate permissions in source cloud accounts

## GCP VPC Flow Logs

GCP VPC Flow Logs can be sent directly to Pub/Sub.

### 1. Enable VPC Flow Logs

```bash
# Enable flow logs for a subnet
gcloud compute networks subnets update SUBNET_NAME \
  --region=REGION \
  --enable-flow-logs \
  --logging-aggregation-interval=interval-5-sec \
  --logging-flow-sampling=1.0 \
  --logging-metadata=include-all
```

### 2. Create Log Router Sink

```bash
PROJECT_ID="your-source-project"
PYRE_EDGE_PROJECT="pyr-edge-project"

gcloud logging sinks create flow-logs-to-pubsub \
  pubsub.googleapis.com/projects/$PYRE_EDGE_PROJECT/topics/flow-logs-gcp \
  --log-filter='resource.type="gce_subnetwork" AND log_name:"compute.googleapis.com/vpc_flows"' \
  --project=$PROJECT_ID
```

### 3. Grant Permissions

```bash
# Get the sink's service account
SINK_SA=$(gcloud logging sinks describe flow-logs-to-pubsub --format='value(writerIdentity)' --project=$PROJECT_ID)

# Grant publish permission to Pub/Sub topic
gcloud pubsub topics add-iam-policy-binding flow-logs-gcp \
  --member=$SINK_SA \
  --role=roles/pubsub.publisher \
  --project=$PYRE_EDGE_PROJECT
```

## AWS VPC Flow Logs

AWS VPC Flow Logs must be exported to S3, then forwarded to GCP Pub/Sub.

### Architecture

```
AWS VPC → Flow Logs → S3 → EventBridge → Lambda → GCP Pub/Sub
```

### 1. Enable VPC Flow Logs to S3

```bash
# Create S3 bucket
aws s3 mb s3://my-vpc-flow-logs-bucket

# Enable VPC Flow Logs
aws ec2 create-flow-logs \
  --resource-type VPC \
  --resource-ids vpc-xxxxxxxx \
  --traffic-type ALL \
  --log-destination-type s3 \
  --log-destination arn:aws:s3:::my-vpc-flow-logs-bucket \
  --log-format '${version} ${account-id} ${interface-id} ${srcaddr} ${dstaddr} ${srcport} ${dstport} ${protocol} ${packets} ${bytes} ${start} ${end} ${action} ${log-status}'
```

### 2. Create Lambda Function to Forward to Pub/Sub

Save this as `lambda_function.py`:

```python
import json
import base64
import gzip
import boto3
from google.cloud import pubsub_v1

# Set GCP credentials from environment or Lambda layers
publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path('pyr-edge-project', 'flow-logs-aws')

def lambda_handler(event, context):
    s3 = boto3.client('s3')

    for record in event['Records']:
        bucket = record['s3']['bucket']['name']
        key = record['s3']['object']['key']

        # Download and decompress flow log file
        obj = s3.get_object(Bucket=bucket, Key=key)
        content = gzip.decompress(obj['Body'].read()).decode('utf-8')

        # Publish each line to Pub/Sub
        for line in content.split('\n'):
            if line and not line.startswith('version'):
                publisher.publish(topic_path, line.encode('utf-8'))

    return {'statusCode': 200}
```

### 3. Configure S3 Event Notification

```bash
# Add S3 event notification to trigger Lambda
aws s3api put-bucket-notification-configuration \
  --bucket my-vpc-flow-logs-bucket \
  --notification-configuration '{
    "LambdaFunctionConfigurations": [{
      "LambdaFunctionArn": "arn:aws:lambda:region:account:function:vpc-flow-forwarder",
      "Events": ["s3:ObjectCreated:*"],
      "Filter": {
        "Key": {
          "FilterRules": [{
            "Name": "suffix",
            "Value": ".gz"
          }]
        }
      }
    }]
  }'
```

### 4. Grant Lambda Permissions

```bash
# Allow S3 to invoke Lambda
aws lambda add-permission \
  --function-name vpc-flow-forwarder \
  --statement-id s3-invoke \
  --action lambda:InvokeFunction \
  --principal s3.amazonaws.com \
  --source-arn arn:aws:s3:::my-vpc-flow-logs-bucket
```

## Azure VNet Flow Logs

Azure VNet Flow Logs can be sent to Event Hub, then forwarded to GCP Pub/Sub.

### Architecture

```
Azure VNet → NSG Flow Logs → Storage Account + Event Hub → Azure Function → GCP Pub/Sub
```

### 1. Enable NSG Flow Logs

```bash
# Using Azure CLI
RESOURCE_GROUP="my-resource-group"
NSG_NAME="my-nsg"
STORAGE_ACCOUNT="flowlogsstorage"
WORKSPACE_ID="log-analytics-workspace-id"

az network watcher flow-log create \
  --resource-group $RESOURCE_GROUP \
  --name MyFlowLog \
  --nsg $NSG_NAME \
  --storage-account $STORAGE_ACCOUNT \
  --enabled true \
  --retention 7 \
  --format JSON \
  --log-version 2 \
  --workspace $WORKSPACE_ID
```

### 2. Configure Event Hub

```bash
# Create Event Hub namespace
az eventhubs namespace create \
  --name flowlogs-hub \
  --resource-group $RESOURCE_GROUP \
  --location eastus

# Create Event Hub
az eventhubs eventhub create \
  --name flow-logs \
  --namespace-name flowlogs-hub \
  --resource-group $RESOURCE_GROUP
```

### 3. Create Azure Function to Forward to Pub/Sub

Create `__init__.py` for Azure Function:

```python
import logging
import json
import azure.functions as func
from google.cloud import pubsub_v1

publisher = pubsub_v1.PublisherClient()
topic_path = publisher.topic_path('pyr-edge-project', 'flow-logs-azure')

def main(events: func.EventHubEvent):
    for event in events:
        try:
            message = event.get_body().decode('utf-8')
            data = json.loads(message)

            # Publish to GCP Pub/Sub
            publisher.publish(topic_path, json.dumps(data).encode('utf-8'))

            logging.info(f'Forwarded flow log to GCP Pub/Sub')
        except Exception as e:
            logging.error(f'Error: {e}')
```

### 4. Configure Diagnostic Settings

```bash
# Send NSG Flow Logs to Event Hub
az monitor diagnostic-settings create \
  --resource $NSG_ID \
  --name send-to-eventhub \
  --event-hub flow-logs \
  --event-hub-rule $(az eventhubs namespace authorization-rule show \
    --resource-group $RESOURCE_GROUP \
    --namespace-name flowlogs-hub \
    --name RootManageSharedAccessKey \
    --query id -o tsv) \
  --logs '[{"category": "NetworkSecurityGroupFlowEvent", "enabled": true}]'
```

## Testing Flow Ingestion

### Publish Test Message

```bash
# Test GCP flow
gcloud pubsub topics publish flow-logs-gcp --message '{
  "jsonPayload": {
    "connection": {
      "src_ip": "10.0.0.1",
      "dest_ip": "10.0.0.2",
      "src_port": 443,
      "dest_port": 52314,
      "protocol": 6
    },
    "packets_sent": 10,
    "bytes_sent": 5000
  },
  "timestamp": "2024-01-01T00:00:00.000Z"
}'

# Test AWS flow
gcloud pubsub topics publish flow-logs-aws --message \
  "2 123456789012 eni-abc123 10.0.0.1 10.0.0.2 443 52314 6 10 5000 1672531200 1672531260 ACCEPT OK"
```

### Verify in BigQuery

```sql
-- Check recent flows
SELECT *
FROM `your-project.network_flows.flows`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
ORDER BY timestamp DESC
LIMIT 10;

-- Count by source
SELECT source, COUNT(*) as count
FROM `your-project.network_flows.flows`
WHERE timestamp >= TIMESTAMP_SUB(CURRENT_TIMESTAMP(), INTERVAL 1 HOUR)
GROUP BY source;
```

## Monitoring

### Check Pub/Sub Subscriptions

```bash
# View subscription metrics
gcloud pubsub subscriptions describe flow-logs-aws
gcloud pubsub subscriptions describe flow-logs-azure
gcloud pubsub subscriptions describe flow-logs-gcp

# Check unacked messages
gcloud pubsub subscriptions pull flow-logs-aws --limit=1 --auto-ack
```

### Check Ingestion Service Logs

```bash
kubectl logs -n pyr-edge -l app=ingestion-service --tail=100 -f
```

## Troubleshooting

### No Flows Appearing

1. Check Pub/Sub topics have messages
2. Verify subscriptions are pulling messages
3. Check ingestion service logs for errors
4. Verify service account permissions

### Parsing Errors

1. Check flow log format matches parser expectations
2. Verify JSON structure for Azure/GCP logs
3. Check ingestion service logs for detailed errors

### High Latency

1. Increase ingestion service replicas
2. Check Pub/Sub ack deadline
3. Monitor BigQuery streaming insert quotas
4. Optimize flow log sampling rate

## Cost Optimization

### Sampling

Reduce flow log volume with sampling:

```bash
# GCP: Set sampling rate
--logging-flow-sampling=0.5  # 50% sampling

# AWS: Use format to exclude unnecessary fields
# Azure: Configure retention period
```

### Aggregation

Configure aggregation intervals:

```bash
# GCP: Increase aggregation interval
--logging-aggregation-interval=interval-30-sec
```

### Filtering

Filter logs before ingestion:

```bash
# GCP: Add filters to log router
--log-filter='resource.type="gce_subnetwork" AND
  jsonPayload.connection.dest_port!=443 AND
  jsonPayload.connection.dest_port!=80'
```
