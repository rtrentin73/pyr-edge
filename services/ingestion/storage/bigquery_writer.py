"""BigQuery writer for flow records"""

import logging
from typing import List

from google.cloud import bigquery
from google.cloud.exceptions import GoogleCloudError

logger = logging.getLogger(__name__)


class BigQueryWriter:
    """Write flow records to BigQuery"""

    def __init__(self, project_id: str, dataset: str, table: str):
        self.project_id = project_id
        self.dataset = dataset
        self.table = table
        self.client = bigquery.Client(project=project_id)
        self.table_ref = f"{project_id}.{dataset}.{table}"

        logger.info(f"BigQuery writer initialized for {self.table_ref}")

    async def write_batch(self, flows: List) -> bool:
        """
        Write a batch of flow records to BigQuery

        Args:
            flows: List of FlowRecord objects

        Returns:
            True if successful, False otherwise
        """
        if not flows:
            return True

        try:
            # Convert FlowRecord objects to dicts
            rows = [self._flow_to_row(flow) for flow in flows]

            # Insert rows
            errors = self.client.insert_rows_json(self.table_ref, rows)

            if errors:
                logger.error(f"BigQuery insert errors: {errors}")
                return False

            logger.info(f"Successfully wrote {len(flows)} flows to BigQuery")
            return True

        except GoogleCloudError as e:
            logger.error(f"BigQuery write error: {e}")
            return False
        except Exception as e:
            logger.error(f"Unexpected error writing to BigQuery: {e}")
            return False

    @staticmethod
    def _flow_to_row(flow) -> dict:
        """Convert FlowRecord to BigQuery row format"""
        row = {
            "timestamp": flow.timestamp,
            "source": flow.source,
            "src_ip": flow.src_ip,
            "dst_ip": flow.dst_ip,
            "src_port": flow.src_port,
            "dst_port": flow.dst_port,
            "protocol": flow.protocol,
            "packets": flow.packets,
            "bytes": flow.bytes,
            "action": flow.action,
        }

        # Add geo data if available
        if flow.src_geo:
            row["src_country"] = flow.src_geo.get("country")
            row["src_city"] = flow.src_geo.get("city")
            row["src_lat"] = flow.src_geo.get("lat")
            row["src_lon"] = flow.src_geo.get("lon")

        if flow.dst_geo:
            row["dst_country"] = flow.dst_geo.get("country")
            row["dst_city"] = flow.dst_geo.get("city")
            row["dst_lat"] = flow.dst_geo.get("lat")
            row["dst_lon"] = flow.dst_geo.get("lon")

        # Add metadata
        if flow.metadata:
            row["protocol_name"] = flow.metadata.get("protocol_name")
            row["metadata_json"] = str(flow.metadata)

        return row
