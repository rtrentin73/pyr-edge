"""Azure VNet Flow Log Parser"""

from datetime import datetime
from typing import List, Dict
import logging

logger = logging.getLogger(__name__)


class AzureFlowParser:
    """Parser for Azure VNet Flow Logs format"""

    def parse(self, data: Dict) -> List:
        """
        Parse Azure VNet Flow Logs (JSON format)
        Azure logs are nested JSON structures
        """
        from main import FlowRecord

        flows = []

        try:
            # Azure Flow Logs v2 format
            records = data.get('records', [])

            for record in records:
                properties = record.get('properties', {})
                flow_records = properties.get('flows', [])

                for flow_group in flow_records:
                    flows_data = flow_group.get('flows', [])

                    for flow_tuple in flows_data:
                        flow_tuples = flow_tuple.get('flowTuples', [])

                        for tuple_str in flow_tuples:
                            # Format: timestamp,srcIP,dstIP,srcPort,dstPort,protocol,trafficFlow,trafficDecision,flowState,packetsSrc2Dst,bytesSrc2Dst,packetsDst2Src,bytesDst2Src
                            parts = tuple_str.split(',')

                            if len(parts) < 7:
                                continue

                            timestamp_unix = int(parts[0])
                            timestamp = datetime.fromtimestamp(timestamp_unix).isoformat()
                            src_ip = parts[1]
                            dst_ip = parts[2]
                            src_port = int(parts[3])
                            dst_port = int(parts[4])
                            protocol_char = parts[5]
                            traffic_flow = parts[6]
                            traffic_decision = parts[7] if len(parts) > 7 else 'U'

                            # Map protocol
                            protocol_map = {'T': 6, 'U': 17, 'I': 1}
                            protocol = protocol_map.get(protocol_char, 0)

                            # Get packet/byte counts
                            packets = int(parts[9]) if len(parts) > 9 else 0
                            bytes_transferred = int(parts[10]) if len(parts) > 10 else 0

                            # Map Azure decision to action
                            action = "ACCEPT" if traffic_decision == 'A' else "REJECT"

                            flow = FlowRecord(
                                timestamp=timestamp,
                                source="azure",
                                src_ip=src_ip,
                                dst_ip=dst_ip,
                                src_port=src_port,
                                dst_port=dst_port,
                                protocol=protocol,
                                packets=packets,
                                bytes=bytes_transferred,
                                action=action,
                                metadata={
                                    "traffic_flow": traffic_flow,
                                    "resource_id": record.get('resourceId', ''),
                                    "subscription_id": properties.get('flows', [{}])[0].get('rule', '')
                                }
                            )

                            flows.append(flow)

        except Exception as e:
            logger.error(f"Failed to parse Azure flow log: {e}")

        return flows
