"""Agent tools for querying K8s events database"""

from datetime import datetime, timedelta
from typing import Optional, List, Dict, Any
from langchain_core.tools import tool
from sqlalchemy import func, desc

from src.database import db_manager, K8sEvent


@tool
def query_events(
    query: str,
    namespace: Optional[str] = None,
    event_type: Optional[str] = None,
    hours_back: int = 24
) -> str:
    """
    Query Kubernetes events from the database using natural language.
    
    Args:
        query: Natural language description of what to search for
        namespace: Filter by namespace (optional)
        event_type: Filter by event type: Normal, Warning, or Error (optional)
        hours_back: How many hours back to search (default: 24)
    
    Returns:
        String representation of matching events
    """
    session = next(db_manager.get_session())
    
    # Build query
    query_obj = session.query(K8sEvent)
    
    # Time filter
    time_threshold = datetime.utcnow() - timedelta(hours=hours_back)
    query_obj = query_obj.filter(K8sEvent.timestamp >= time_threshold)
    
    # Namespace filter
    if namespace:
        query_obj = query_obj.filter(K8sEvent.namespace == namespace)
    
    # Event type filter
    if event_type:
        query_obj = query_obj.filter(K8sEvent.event_type == event_type)
    
    # Order by timestamp desc
    query_obj = query_obj.order_by(desc(K8sEvent.timestamp))
    
    # Limit results
    events = query_obj.limit(50).all()
    
    if not events:
        return f"No events found matching: {query}"
    
    # Format results
    result_lines = [f"Found {len(events)} events:\n"]
    for event in events:
        result_lines.append(
            f"[{event.timestamp.strftime('%Y-%m-%d %H:%M:%S')}] "
            f"{event.namespace}/{event.resource_kind}/{event.resource_name} - "
            f"{event.event_type}: {event.reason} - {event.message[:100]}"
        )
    
    return "\n".join(result_lines)


@tool
def get_cluster_health(namespace: Optional[str] = None, hours_back: int = 24) -> str:
    """
    Get the overall health status of the Kubernetes cluster.
    
    Args:
        namespace: Filter by namespace (optional)
        hours_back: How many hours back to analyze (default: 24)
    
    Returns:
        Health summary with error/warning counts by namespace
    """
    session = next(db_manager.get_session())
    
    time_threshold = datetime.utcnow() - timedelta(hours=hours_back)
    
    # Query for event counts by namespace and type
    query = session.query(
        K8sEvent.namespace,
        K8sEvent.event_type,
        func.count(K8sEvent.id).label('count')
    ).filter(
        K8sEvent.timestamp >= time_threshold
    ).group_by(
        K8sEvent.namespace,
        K8sEvent.event_type
    )
    
    if namespace:
        query = query.filter(K8sEvent.namespace == namespace)
    
    results = query.all()
    
    if not results:
        return "No events found in the specified time range."
    
    # Organize by namespace
    health_data = {}
    for ns, event_type, count in results:
        if ns not in health_data:
            health_data[ns] = {"Normal": 0, "Warning": 0, "Error": 0}
        health_data[ns][event_type] = count
    
    # Format output
    output_lines = [f"Cluster Health Summary (last {hours_back} hours):\n"]
    
    for ns, counts in sorted(health_data.items()):
        total = sum(counts.values())
        errors = counts.get("Error", 0)
        warnings = counts.get("Warning", 0)
        normals = counts.get("Normal", 0)
        
        # Determine health status
        if errors > 10:
            status = "🔴 CRITICAL"
        elif errors > 0 or warnings > 20:
            status = "🟡 WARNING"
        else:
            status = "🟢 HEALTHY"
        
        output_lines.append(
            f"{status} {ns:20} | Total: {total:4} | Errors: {errors:3} | Warnings: {warnings:3} | Normal: {normals:3}"
        )
    
    return "\n".join(output_lines)


@tool
def get_failing_resources(namespace: Optional[str] = None, hours_back: int = 24) -> str:
    """
    Get list of resources that are experiencing failures or errors.
    
    Args:
        namespace: Filter by namespace (optional)
        hours_back: How many hours back to search (default: 24)
    
    Returns:
        List of failing resources with error counts
    """
    session = next(db_manager.get_session())
    
    time_threshold = datetime.utcnow() - timedelta(hours=hours_back)
    
    # Query for error/warning events
    query = session.query(
        K8sEvent.namespace,
        K8sEvent.resource_kind,
        K8sEvent.resource_name,
        K8sEvent.event_type,
        K8sEvent.reason,
        func.count(K8sEvent.id).label('count')
    ).filter(
        K8sEvent.timestamp >= time_threshold,
        K8sEvent.event_type.in_(['Warning', 'Error'])
    ).group_by(
        K8sEvent.namespace,
        K8sEvent.resource_kind,
        K8sEvent.resource_name,
        K8sEvent.event_type,
        K8sEvent.reason
    ).order_by(
        desc('count')
    )
    
    if namespace:
        query = query.filter(K8sEvent.namespace == namespace)
    
    results = query.limit(20).all()
    
    if not results:
        return f"No failing resources found in the last {hours_back} hours. Cluster looks healthy!"
    
    output_lines = [f"Failing Resources (last {hours_back} hours):\n"]
    
    for ns, kind, name, event_type, reason, count in results:
        icon = "❌" if event_type == "Error" else "⚠️"
        output_lines.append(
            f"{icon} {ns}/{kind}/{name} - {reason} ({count} occurrences)"
        )
    
    return "\n".join(output_lines)


@tool
def search_events_by_message(search_term: str, hours_back: int = 24) -> str:
    """
    Search for events containing specific text in their message.
    
    Args:
        search_term: Text to search for in event messages
        hours_back: How many hours back to search (default: 24)
    
    Returns:
        Events matching the search term
    """
    session = next(db_manager.get_session())
    
    time_threshold = datetime.utcnow() - timedelta(hours=hours_back)
    
    events = session.query(K8sEvent).filter(
        K8sEvent.timestamp >= time_threshold,
        K8sEvent.message.ilike(f'%{search_term}%')
    ).order_by(desc(K8sEvent.timestamp)).limit(30).all()
    
    if not events:
        return f"No events found containing '{search_term}'"
    
    output_lines = [f"Found {len(events)} events containing '{search_term}':\n"]
    
    for event in events:
        output_lines.append(
            f"[{event.timestamp.strftime('%H:%M:%S')}] "
            f"{event.namespace}/{event.resource_kind}/{event.resource_name} - "
            f"{event.message}"
        )
    
    return "\n".join(output_lines)


# Export all tools
all_tools = [
    query_events,
    get_cluster_health,
    get_failing_resources,
    search_events_by_message
]
