"""Flow query endpoints"""

import logging
from typing import List
from datetime import datetime, timedelta

from fastapi import APIRouter, Depends, HTTPException, Query
from google.cloud import bigquery

from models.flow import FlowRecord, FlowQuery

logger = logging.getLogger(__name__)
router = APIRouter()


def get_bq_client():
    """Dependency to get BigQuery client"""
    from main import app
    return app.state.bq_client


@router.get("/", response_model=List[FlowRecord])
async def get_flows(
    start_time: datetime = Query(None, description="Start timestamp"),
    end_time: datetime = Query(None, description="End timestamp"),
    src_ip: str = Query(None, description="Source IP address"),
    dst_ip: str = Query(None, description="Destination IP address"),
    src_port: int = Query(None, description="Source port"),
    dst_port: int = Query(None, description="Destination port"),
    protocol: int = Query(None, description="Protocol number"),
    action: str = Query(None, description="Flow action (ACCEPT/REJECT)"),
    source: str = Query(None, description="Flow source (aws/azure/gcp)"),
    limit: int = Query(100, le=1000, description="Result limit"),
    offset: int = Query(0, ge=0, description="Result offset"),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """
    Query network flows with optional filters
    """
    try:
        # Build query
        query = """
            SELECT
                timestamp,
                source,
                src_ip,
                dst_ip,
                src_port,
                dst_port,
                protocol,
                protocol_name,
                packets,
                bytes,
                action,
                src_country,
                src_city,
                dst_country,
                dst_city,
                anomaly_score,
                classification
            FROM `{project}.network_flows.flows`
            WHERE 1=1
        """

        params = []

        # Add filters
        if start_time:
            query += " AND timestamp >= @start_time"
            params.append(bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", start_time))
        else:
            # Default to last 24 hours
            default_start = datetime.utcnow() - timedelta(hours=24)
            query += " AND timestamp >= @start_time"
            params.append(bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", default_start))

        if end_time:
            query += " AND timestamp <= @end_time"
            params.append(bigquery.ScalarQueryParameter("end_time", "TIMESTAMP", end_time))

        if src_ip:
            query += " AND src_ip = @src_ip"
            params.append(bigquery.ScalarQueryParameter("src_ip", "STRING", src_ip))

        if dst_ip:
            query += " AND dst_ip = @dst_ip"
            params.append(bigquery.ScalarQueryParameter("dst_ip", "STRING", dst_ip))

        if src_port:
            query += " AND src_port = @src_port"
            params.append(bigquery.ScalarQueryParameter("src_port", "INT64", src_port))

        if dst_port:
            query += " AND dst_port = @dst_port"
            params.append(bigquery.ScalarQueryParameter("dst_port", "INT64", dst_port))

        if protocol:
            query += " AND protocol = @protocol"
            params.append(bigquery.ScalarQueryParameter("protocol", "INT64", protocol))

        if action:
            query += " AND action = @action"
            params.append(bigquery.ScalarQueryParameter("action", "STRING", action.upper()))

        if source:
            query += " AND source = @source"
            params.append(bigquery.ScalarQueryParameter("source", "STRING", source))

        query += " ORDER BY timestamp DESC LIMIT @limit OFFSET @offset"
        params.append(bigquery.ScalarQueryParameter("limit", "INT64", limit))
        params.append(bigquery.ScalarQueryParameter("offset", "INT64", offset))

        # Execute query
        job_config = bigquery.QueryJobConfig(query_parameters=params)
        query_job = bq_client.query(query.format(project=bq_client.project), job_config=job_config)
        results = query_job.result()

        flows = []
        for row in results:
            flows.append(FlowRecord(**dict(row)))

        return flows

    except Exception as e:
        logger.error(f"Error querying flows: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to query flows: {str(e)}")


@router.get("/{flow_id}")
async def get_flow_by_id(
    flow_id: str,
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """Get a specific flow by ID"""
    # Implementation for getting a specific flow
    # This would require adding an ID field to the flow records
    raise HTTPException(status_code=501, detail="Not implemented")
