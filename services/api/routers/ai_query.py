"""AI-powered query endpoints using Claude API"""

import logging
import os
from typing import Dict, Any

from fastapi import APIRouter, Depends, HTTPException, Body
from google.cloud import bigquery
from pydantic import BaseModel
from anthropic import Anthropic

logger = logging.getLogger(__name__)
router = APIRouter()


class NaturalLanguageQuery(BaseModel):
    """Natural language query request"""
    query: str
    context: Dict[str, Any] = {}


class QueryResponse(BaseModel):
    """AI query response"""
    query: str
    sql: str
    results: list
    explanation: str


def get_bq_client():
    """Dependency to get BigQuery client"""
    from main import app
    return app.state.bq_client


@router.post("/query", response_model=QueryResponse)
async def natural_language_query(
    nl_query: NaturalLanguageQuery,
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """
    Execute a natural language query against flow data using Claude API

    Example queries:
    - "Show me all traffic from China in the last hour"
    - "What are the top 10 IPs by bandwidth?"
    - "Find unusual traffic patterns"
    """
    try:
        # Initialize Anthropic client
        anthropic = Anthropic(api_key=os.getenv("ANTHROPIC_API_KEY"))

        # Build prompt for Claude
        system_prompt = """You are a SQL expert for network flow analysis.
        You have access to a BigQuery table with the following schema:

        Table: network_flows.flows
        Columns:
        - timestamp (TIMESTAMP): Flow timestamp
        - source (STRING): Flow source (aws, azure, gcp)
        - src_ip (STRING): Source IP address
        - dst_ip (STRING): Destination IP address
        - src_port (INT64): Source port
        - dst_port (INT64): Destination port
        - protocol (INT64): IP protocol number
        - protocol_name (STRING): Protocol name (TCP, UDP, etc.)
        - packets (INT64): Number of packets
        - bytes (INT64): Number of bytes
        - action (STRING): Flow action (ACCEPT, REJECT)
        - src_country (STRING): Source country code
        - src_city (STRING): Source city
        - dst_country (STRING): Destination country code
        - dst_city (STRING): Destination city
        - anomaly_score (FLOAT64): ML anomaly score (0-1, higher = more anomalous)
        - classification (STRING): Traffic classification label

        Generate a BigQuery SQL query to answer the user's question.
        Return ONLY the SQL query, no explanation or markdown formatting.
        Use parameterized queries when possible.
        Limit results to 100 rows unless specifically asked for more.
        """

        user_prompt = f"Generate SQL for: {nl_query.query}"

        # Call Claude API
        message = anthropic.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=1024,
            system=system_prompt,
            messages=[
                {"role": "user", "content": user_prompt}
            ]
        )

        # Extract SQL from response
        sql_query = message.content[0].text.strip()

        # Remove markdown code blocks if present
        if sql_query.startswith("```"):
            lines = sql_query.split("\n")
            sql_query = "\n".join(lines[1:-1])

        # Replace placeholder project ID
        sql_query = sql_query.replace("{project}", bq_client.project)

        logger.info(f"Generated SQL: {sql_query}")

        # Execute the generated SQL
        query_job = bq_client.query(sql_query)
        results = query_job.result()

        # Convert results to list of dicts
        result_list = []
        for row in results:
            result_list.append(dict(row))

        # Generate explanation
        explanation_prompt = f"""The user asked: "{nl_query.query}"

        The SQL query returned {len(result_list)} results.

        Provide a brief, natural language explanation of what the results show.
        Keep it concise (2-3 sentences).
        """

        explanation_message = anthropic.messages.create(
            model="claude-3-5-sonnet-20241022",
            max_tokens=256,
            messages=[
                {"role": "user", "content": explanation_prompt}
            ]
        )

        explanation = explanation_message.content[0].text.strip()

        return QueryResponse(
            query=nl_query.query,
            sql=sql_query,
            results=result_list,
            explanation=explanation
        )

    except Exception as e:
        logger.error(f"Error processing natural language query: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to process query: {str(e)}"
        )


@router.post("/analyze")
async def analyze_traffic(
    analysis_request: Dict[str, Any] = Body(...),
    bq_client: bigquery.Client = Depends(get_bq_client)
):
    """
    Use AI to analyze traffic patterns and provide insights
    """
    try:
        # This would use Claude to analyze recent traffic data
        # and provide insights about patterns, anomalies, etc.

        # For now, return a placeholder
        return {
            "status": "analysis_complete",
            "insights": [
                "Traffic volume increased 25% in the last hour",
                "Detected unusual traffic pattern from IP 192.168.1.100",
                "Most common protocol: TCP (80% of flows)"
            ],
            "recommendations": [
                "Investigate traffic from IP 192.168.1.100",
                "Consider rate limiting for high-volume sources"
            ]
        }

    except Exception as e:
        logger.error(f"Error analyzing traffic: {e}")
        raise HTTPException(status_code=500, detail=f"Failed to analyze traffic: {str(e)}")
