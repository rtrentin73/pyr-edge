"""GCP VPC Flow Log Parser"""

from datetime import datetime
from typing import List, Dict
import json
import logging

logger = logging.getLogger(__name__)


class GCPFlowParser:
    """Parser for GCP VPC Flow Logs format"""

    def parse(self, data: str) -> List:
        """
        Parse GCP VPC Flow Logs (JSON format from Cloud Logging)
        """
        from main import FlowRecord

        flows = []

        try:
            # GCP sends JSON formatted logs
            if isinstance(data, str):
                log_entry = json.loads(data)
            else:
                log_entry = data

            # Extract the jsonPayload which contains flow data
            json_payload = log_entry.get('jsonPayload', {})

            if not json_payload:
                return flows

            # GCP flow log fields
            connection = json_payload.get('connection', {})
            src_ip = connection.get('src_ip', '')
            dst_ip = connection.get('dest_ip', '')
            src_port = connection.get('src_port', 0)
            dst_port = connection.get('dest_port', 0)
            protocol = connection.get('protocol', 0)

            # Get metrics
            packets = json_payload.get('packets_sent', 0)
            bytes_transferred = json_payload.get('bytes_sent', 0)

            # Get timestamp
            timestamp_str = log_entry.get('timestamp', '')
            if timestamp_str:
                # Parse RFC3339 timestamp
                timestamp = datetime.fromisoformat(timestamp_str.replace('Z', '+00:00')).isoformat()
            else:
                timestamp = datetime.utcnow().isoformat()

            # GCP doesn't explicitly have ACCEPT/REJECT in flow logs
            # We assume ACCEPT since flows are only logged if allowed
            action = "ACCEPT"

            # Extract reporter (SRC or DEST)
            reporter = json_payload.get('reporter', 'UNKNOWN')

            flow = FlowRecord(
                timestamp=timestamp,
                source="gcp",
                src_ip=src_ip,
                dst_ip=dst_ip,
                src_port=src_port,
                dst_port=dst_port,
                protocol=protocol,
                packets=packets,
                bytes=bytes_transferred,
                action=action,
                metadata={
                    "reporter": reporter,
                    "vpc": json_payload.get('vpc', {}).get('vpc_name', ''),
                    "subnetwork": json_payload.get('vpc', {}).get('subnetwork_name', ''),
                    "project_id": json_payload.get('vpc', {}).get('project_id', ''),
                    "zone": log_entry.get('resource', {}).get('labels', {}).get('zone', '')
                }
            )

            flows.append(flow)

        except Exception as e:
            logger.error(f"Failed to parse GCP flow log: {e}")

        return flows
