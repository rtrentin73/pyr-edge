"""Flow data models"""

from datetime import datetime
from typing import Optional, Dict
from pydantic import BaseModel, Field


class FlowRecord(BaseModel):
    """Network flow record"""
    timestamp: datetime
    source: str
    src_ip: str
    dst_ip: str
    src_port: int
    dst_port: int
    protocol: int
    protocol_name: Optional[str] = None
    packets: int
    bytes: int
    action: str
    src_country: Optional[str] = None
    src_city: Optional[str] = None
    dst_country: Optional[str] = None
    dst_city: Optional[str] = None
    anomaly_score: Optional[float] = None
    classification: Optional[str] = None


class FlowQuery(BaseModel):
    """Flow query parameters"""
    start_time: Optional[datetime] = None
    end_time: Optional[datetime] = None
    src_ip: Optional[str] = None
    dst_ip: Optional[str] = None
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    protocol: Optional[int] = None
    action: Optional[str] = None
    source: Optional[str] = None
    limit: int = Field(default=100, le=1000)
    offset: int = Field(default=0, ge=0)


class FlowStats(BaseModel):
    """Flow statistics"""
    total_flows: int
    total_bytes: int
    total_packets: int
    unique_src_ips: int
    unique_dst_ips: int
    by_protocol: Dict[str, int]
    by_action: Dict[str, int]
    by_source: Dict[str, int]
