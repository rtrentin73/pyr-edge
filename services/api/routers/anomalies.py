"""Anomaly detection endpoints"""

import logging
from datetime import datetime, timedelta
from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from google.cloud import bigquery

logger = logging.getLogger(__name__)
router = APIRouter()


def get_bq_client():
    """Dependency to get BigQuery client"""
    from main import app
    return app.state.bq_client


@router.get("/")
async def get_anomalies(
    threshold: float = Query(0.8, ge=0.0, le=1.0, description="Anomaly score threshold"),
    hours: int = Query(24, le=168, description="Time range in hours"),
    limit: int = Query(100, le=1000, description="Result limit"),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """
    Get flows with high anomaly scores
    """
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)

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
                dst_country,
                anomaly_score,
                classification
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
              AND anomaly_score >= @threshold
            ORDER BY anomaly_score DESC, timestamp DESC
            LIMIT @limit
        """

        params = [
            bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", start_time),
            bigquery.ScalarQueryParameter("threshold", "FLOAT64", threshold),
            bigquery.ScalarQueryParameter("limit", "INT64", limit)
        ]

        job_config = bigquery.QueryJobConfig(query_parameters=params)
        query_job = bq_client.query(query.format(project=bq_client.project), job_config=job_config)

        results = []
        for row in query_job.result():
            results.append(dict(row))

        return results

    except Exception as e:
        logger.error(f"Error getting anomalies: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get anomalies: {str(e)}")


@router.get("/summary")
async def get_anomaly_summary(
    hours: int = Query(24, le=168, description="Time range in hours"),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """
    Get summary of anomalous traffic
    """
    try:
        start_time = datetime.utcnow() - timedelta(hours=hours)

        query = """
            SELECT
                COUNT(*) as total_anomalies,
                AVG(anomaly_score) as avg_score,
                MAX(anomaly_score) as max_score,
                COUNT(DISTINCT src_ip) as unique_src_ips,
                COUNT(DISTINCT dst_ip) as unique_dst_ips
            FROM `{project}.network_flows.flows`
            WHERE timestamp >= @start_time
              AND anomaly_score > 0.5
        """

        params = [
            bigquery.ScalarQueryParameter("start_time", "TIMESTAMP", start_time)
        ]

        job_config = bigquery.QueryJobConfig(query_parameters=params)
        query_job = bq_client.query(query.format(project=bq_client.project), job_config=job_config)

        results = list(query_job.result())
        row = results[0]

        return {
            "total_anomalies": row.total_anomalies or 0,
            "avg_score": float(row.avg_score) if row.avg_score else 0.0,
            "max_score": float(row.max_score) if row.max_score else 0.0,
            "unique_src_ips": row.unique_src_ips or 0,
            "unique_dst_ips": row.unique_dst_ips or 0
        }

    except Exception as e:
        logger.error(f"Error getting anomaly summary: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to get anomaly summary: {str(e)}")
