"""Statistics endpoints"""

import logging
from datetime import datetime, timedelta
from typing import Dict, List

from fastapi import APIRouter, Depends, HTTPException, Query
from google.cloud import bigquery

from models.flow import FlowStats

logger = logging.getLogger(__name__)
router = APIRouter()


def get_bq_client():
    """Dependency to get BigQuery client"""
    from main import app
    return app.state.bq_client


@router.get("/summary", response_model=FlowStats)
async def get_flow_stats(
    start_time: datetime = Query(None, description="Start timestamp"),
    end_time: datetime = Query(None, description="End timestamp"),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """
    Get aggregate statistics for flows
    """
    try:
        # Default time range
        if not start_time:
            start_time = datetime.utcnow() - timedelta(hours=24)
        if not end_time:
            end_time = datetime.utcnow()

        query = """
            SELECT
                COUNT(*) as total_flows,
                SUM(bytes) as total_bytes,
                SUM(packets) as total_packets,
                COUNT(DISTINCT src_ip) as unique_src_ips,
                COUNT(DISTINCT dst_ip) as unique_dst_ips
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
              AND timestamp <= @end_time
        """

        params = [
            bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", start_time),
            bigquery.ScalarQueryParameter("end_time", "TIMESTAMP", end_time)
        ]

        job_config = bigquery.QueryJobConfig(query_parameters=params)
        query_job = bq_client.query(query.format(project=bq_client.project), job_config=job_config)
        results = list(query_job.result())
        row = results[0]

        # Get protocol breakdown
        protocol_query = """
            SELECT protocol_name, COUNT(*) as count
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
              AND timestamp <= @end_time
            GROUP BY protocol_name
            ORDER BY count DESC
        """
        protocol_job = bq_client.query(protocol_query.format(project=bq_client.project), job_config=job_config)
        by_protocol = {row.protocol_name or "UNKNOWN": row.count for row in protocol_job.result()}

        # Get action breakdown
        action_query = """
            SELECT action, COUNT(*) as count
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
              AND timestamp <= @end_time
            GROUP BY action
        """
        action_job = bq_client.query(action_query.format(project=bq_client.project), job_config=job_config)
        by_action = {row.action: row.count for row in action_job.result()}

        # Get source breakdown
        source_query = """
            SELECT source, COUNT(*) as count
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
              AND timestamp <= @end_time
            GROUP BY source
        """
        source_job = bq_client.query(source_query.format(project=bq_client.project), job_config=job_config)
        by_source = {row.source: row.count for row in source_job.result()}

        stats = FlowStats(
            total_flows=row.total_flows or 0,
            total_bytes=row.total_bytes or 0,
            total_packets=row.total_packets or 0,
            unique_src_ips=row.unique_src_ips or 0,
            unique_dst_ips=row.unique_dst_ips or 0,
            by_protocol=by_protocol,
            by_action=by_action,
            by_source=by_source
        )

        return stats

    except Exception as e:
        logger.error(f"Error getting statistics: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get statistics: {str(e)}")


@router.get("/top-talkers")
async def get_top_talkers(
    limit: int = Query(10, le=100, description="Number of results"),
    hours: int = Query(1, le=24, description="Time range in hours"),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """Get top traffic sources by volume"""
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)

        query = """
            SELECT
                src_ip,
                dst_ip,
                SUM(bytes) as total_bytes,
                SUM(packets) as total_packets,
                COUNT(*) as flow_count
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
            GROUP BY src_ip, dst_ip
            ORDER BY total_bytes DESC
            LIMIT @limit
        """

        params = [
            bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", start_time),
            bigquery.ScalarQueryParameter("limit", "INT64", limit)
        ]

        job_config = bigquery.QueryJobConfig(query_parameters=params)
        query_job = bq_client.query(query.format(project=bq_client.project), job_config=job_config)

        results = []
        for row in query_job.result():
            results.append({
                "src_ip": row.src_ip,
                "dst_ip": row.dst_ip,
                "total_bytes": row.total_bytes,
                "total_packets": row.total_packets,
                "flow_count": row.flow_count
            })

        return results

    except Exception as e:
        logger.error(f"Error getting top talkers: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get top talkers: {str(e)}")


@router.get("/timeseries")
async def get_timeseries(
    interval_minutes: int = Query(5, ge=1, le=60, description="Time bucket interval"),
    hours: int = Query(24, le=168, description="Time range in hours"),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """Get time series data for flows"""
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)

        query = """
            SELECT
                TIMESTAMP_TRUNC(timestamp, MINUTE, @interval_minutes) as time_bucket,
                COUNT(*) as flow_count,
                SUM(bytes) as total_bytes,
                SUM(packets) as total_packets
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
            GROUP BY time_bucket
            ORDER BY time_bucket ASC
        """

        params = [
            bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", start_time),
            bigquery.ScalarQueryParameter("interval_minutes", "INT64", interval_minutes)
        ]

        job_config = bigquery.QueryJobConfig(query_parameters=params)
        query_job = bq_client.query(query.format(project=bq_client.project), job_config=job_config)

        results = []
        for row in query_job.result():
            results.append({
                "timestamp": row.time_bucket.isoformat(),
                "flow_count": row.flow_count,
                "total_bytes": row.total_bytes,
                "total_packets": row.total_packets
            })

        return results

    except Exception as e:
        logger.error(f"Error getting timeseries: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get timeseries: {str(e)}")
