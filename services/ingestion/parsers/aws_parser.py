"""AWS VPC Flow Log Parser"""

from datetime import datetime
from typing import List
import logging

logger = logging.getLogger(__name__)


class AWSFlowParser:
    """Parser for AWS VPC Flow Logs format"""

    def parse(self, data: str) -> List:
        """
        Parse AWS VPC Flow Logs
        Format: version account-id interface-id srcaddr dstaddr srcport dstport protocol packets bytes start end action log-status
        """
        from main import FlowRecord

        flows = []
        lines = data.strip().split('\n')

        for line in lines:
            if line.startswith('version') or not line.strip():
                continue

            try:
                fields = line.split()

                # AWS VPC Flow Log v2 format
                version = fields[0]
                account_id = fields[1]
                interface_id = fields[2]
                srcaddr = fields[3]
                dstaddr = fields[4]
                srcport = int(fields[5]) if fields[5] != '-' else 0
                dstport = int(fields[6]) if fields[6] != '-' else 0
                protocol = int(fields[7])
                packets = int(fields[8])
                bytes_transferred = int(fields[9])
                start = int(fields[10])
                end = int(fields[11])
                action = fields[12]
                log_status = fields[13]

                # Convert Unix timestamp to ISO format
                timestamp = datetime.fromtimestamp(start).isoformat()

                flow = FlowRecord(
                    timestamp=timestamp,
                    source="aws",
                    src_ip=srcaddr,
                    dst_ip=dstaddr,
                    src_port=srcport,
                    dst_port=dstport,
                    protocol=protocol,
                    packets=packets,
                    bytes=bytes_transferred,
                    action=action.upper(),
                    metadata={
                        "account_id": account_id,
                        "interface_id": interface_id,
                        "log_status": log_status,
                        "duration_seconds": end - start
                    }
                )

                flows.append(flow)

            except (IndexError, ValueError) as e:
                logger.warning(f"Failed to parse AWS flow log line: {e}")
                continue

        return flows
