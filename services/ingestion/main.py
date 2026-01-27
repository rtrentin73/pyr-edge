"""
Pyr-Edge Flow Ingestion Service

Ingests VPC flow logs from AWS, Azure, and GCP via Cloud Pub/Sub,
normalizes the formats, enriches with metadata, and stores in BigQuery.
"""

import asyncio
import json
import logging
import os
from concurrent.futures import ThreadPoolExecutor
from typing import Dict, List, Optional

from google.cloud import bigquery, pubsub_v1
from google.cloud.pubsub_v1.subscriber.message import Message
from pydantic import BaseModel, Field
from pythonjsonlogger import jsonlogger

from parsers.aws_parser import AWSFlowParser
from parsers.azure_parser import AzureFlowParser
from parsers.gcp_parser import GCPFlowParser
from enrichment.geoip import GeoIPEnricher
from storage.bigquery_writer import BigQueryWriter

# Configure logging
logHandler = logging.StreamHandler()
formatter = jsonlogger.JsonFormatter()
logHandler.setFormatter(formatter)
logger = logging.getLogger(__name__)
logger.addHandler(logHandler)
logger.setLevel(logging.INFO)


class FlowRecord(BaseModel):
    """Normalized flow record"""
    timestamp: str
    source: str  # aws, azure, gcp
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: int
    packets: int
    bytes: int
    action: str  # ACCEPT, REJECT
    src_geo: Optional[Dict[str, str]] = None
    dst_geo: Optional[Dict[str, str]] = None
    metadata: Dict = Field(default_factory=dict)


class IngestionService:
    """Main ingestion service orchestrator"""

    def __init__(self):
        self.project_id = os.getenv("GCP_PROJECT_ID")
        self.subscription_prefix = os.getenv("PUBSUB_SUBSCRIPTION_PREFIX", "flow-logs")
        self.bigquery_dataset = os.getenv("BIGQUERY_DATASET", "network_flows")
        self.bigquery_table = os.getenv("BIGQUERY_TABLE", "flows")

        # Initialize parsers
        self.parsers = {
            "aws": AWSFlowParser(),
            "azure": AzureFlowParser(),
            "gcp": GCPFlowParser()
        }

        # Initialize enrichers
        self.geoip_enricher = GeoIPEnricher()

        # Initialize storage
        self.bq_writer = BigQueryWriter(
            project_id=self.project_id,
            dataset=self.bigquery_dataset,
            table=self.bigquery_table
        )

        # Pub/Sub subscribers
        self.subscriber = pubsub_v1.SubscriberClient()
        self.subscriptions = {
            "aws": f"projects/{self.project_id}/subscriptions/{self.subscription_prefix}-aws",
            "azure": f"projects/{self.project_id}/subscriptions/{self.subscription_prefix}-azure",
            "gcp": f"projects/{self.project_id}/subscriptions/{self.subscription_prefix}-gcp"
        }

        # Threading
        self.executor = ThreadPoolExecutor(max_workers=10)

        logger.info("Ingestion service initialized", extra={
            "project_id": self.project_id,
            "subscriptions": list(self.subscriptions.keys())
        })

    def parse_message(self, source: str, data: bytes) -> List[FlowRecord]:
        """Parse flow log message based on source"""
        try:
            parser = self.parsers[source]
            raw_data = data.decode("utf-8")

            if source == "azure":
                # Azure sends JSON
                raw_data = json.loads(raw_data)

            flows = parser.parse(raw_data)
            return flows
        except Exception as e:
            logger.error(f"Error parsing {source} message", extra={
                "source": source,
                "error": str(e)
            })
            return []

    def enrich_flow(self, flow: FlowRecord) -> FlowRecord:
        """Enrich flow with GeoIP and other metadata"""
        try:
            # Add GeoIP data
            flow.src_geo = self.geoip_enricher.lookup(flow.src_ip)
            flow.dst_geo = self.geoip_enricher.lookup(flow.dst_ip)

            # Add protocol name
            flow.metadata["protocol_name"] = self._get_protocol_name(flow.protocol)

            return flow
        except Exception as e:
            logger.error("Error enriching flow", extra={
                "error": str(e),
                "flow": flow.dict()
            })
            return flow

    @staticmethod
    def _get_protocol_name(protocol_num: int) -> str:
        """Convert protocol number to name"""
        protocols = {
            1: "ICMP",
            6: "TCP",
            17: "UDP",
            47: "GRE",
            50: "ESP",
            58: "ICMPv6"
        }
        return protocols.get(protocol_num, f"PROTOCOL_{protocol_num}")

    async def process_message(self, source: str, message: Message):
        """Process a single Pub/Sub message"""
        try:
            # Parse flows from message
            flows = self.parse_message(source, message.data)

            if not flows:
                message.ack()
                return

            # Enrich flows
            enriched_flows = [self.enrich_flow(flow) for flow in flows]

            # Write to BigQuery
            await self.bq_writer.write_batch(enriched_flows)

            # Acknowledge message
            message.ack()

            logger.info("Processed message", extra={
                "source": source,
                "flow_count": len(flows)
            })

        except Exception as e:
            logger.error("Error processing message", extra={
                "source": source,
                "error": str(e)
            })
            message.nack()

    def message_callback(self, source: str):
        """Create callback for Pub/Sub subscription"""
        def callback(message: Message):
            asyncio.run(self.process_message(source, message))
        return callback

    def start(self):
        """Start consuming from all subscriptions"""
        futures = []

        for source, subscription_path in self.subscriptions.items():
            logger.info(f"Starting subscription for {source}", extra={
                "subscription": subscription_path
            })

            streaming_pull_future = self.subscriber.subscribe(
                subscription_path,
                callback=self.message_callback(source)
            )

            futures.append(streaming_pull_future)

        logger.info("All subscriptions started")

        # Keep the main thread alive
        try:
            for future in futures:
                future.result()
        except KeyboardInterrupt:
            logger.info("Shutting down...")
            for future in futures:
                future.cancel()
        except Exception as e:
            logger.error("Error in subscription", extra={"error": str(e)})
            for future in futures:
                future.cancel()


def main():
    """Main entry point"""
    service = IngestionService()
    service.start()


if __name__ == "__main__":
    main()
