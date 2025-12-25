"""Kubernetes event collector"""

import time
from datetime import datetime
from typing import Optional
from kubernetes import client, config, watch
from rich.console import Console
from rich.live import Live
from rich.table import Table

from src.config import settings
from src.database import db_manager

console = Console()


class EventCollector:
    """Collects Kubernetes events and stores them in the database"""
    
    def __init__(self, namespace: str = "default", cluster_name: str = "local"):
        """
        Initialize the event collector
        
        Args:
            namespace: Kubernetes namespace to watch (use "all" for all namespaces)
            cluster_name: Name of the cluster for identification
        """
        self.namespace = namespace
        self.cluster_name = cluster_name
        self.watch_all = namespace == "all"
        
        # Load Kubernetes config
        try:
            config.load_kube_config(config_file=settings.kubeconfig)
            console.print("[green]✓ Loaded kubeconfig successfully[/green]")
        except Exception as e:
            console.print(f"[yellow]⚠️  Could not load kubeconfig, trying in-cluster config: {e}[/yellow]")
            try:
                config.load_incluster_config()
                console.print("[green]✓ Loaded in-cluster config successfully[/green]")
            except Exception as e2:
                console.print(f"[red]✗ Failed to load Kubernetes config: {e2}[/red]")
                raise
        
        self.v1 = client.CoreV1Api()
        
        # Initialize database
        db_manager.create_tables()
        console.print("[green]✓ Database tables initialized[/green]")
    
    def collect_existing_events(self):
        """Collect all existing events from the cluster"""
        console.print(f"\n[bold blue]📊 Collecting existing events...[/bold blue]")
        
        if self.watch_all:
            events = self.v1.list_event_for_all_namespaces()
        else:
            events = self.v1.list_namespaced_event(namespace=self.namespace)
        
        count = 0
        for event in events.items:
            self._process_event(event)
            count += 1
        
        console.print(f"[green]✓ Collected {count} existing events[/green]\n")
    
    def watch_events(self):
        """Watch for new events in real-time"""
        console.print(f"[bold blue]👀 Watching for new events in namespace: {self.namespace}[/bold blue]\n")
        
        w = watch.Watch()
        
        try:
            if self.watch_all:
                stream = w.stream(self.v1.list_event_for_all_namespaces)
            else:
                stream = w.stream(self.v1.list_namespaced_event, namespace=self.namespace)
            
            for event_watch in stream:
                event = event_watch['object']
                event_type = event_watch['type']
                
                if event_type in ['ADDED', 'MODIFIED']:
                    self._process_event(event)
                    self._display_event(event)
        
        except KeyboardInterrupt:
            console.print("\n[yellow]⚠️  Stopping event watcher...[/yellow]")
        except Exception as e:
            console.print(f"[red]✗ Error watching events: {e}[/red]")
            raise
    
    def _process_event(self, event):
        """Process and store a Kubernetes event"""
        try:
            # Extract event details
            namespace = event.metadata.namespace or "default"
            resource_kind = event.involved_object.kind
            resource_name = event.involved_object.name
            event_type = event.type
            reason = event.reason
            message = event.message or ""  # Handle None messages
            timestamp = event.last_timestamp or event.event_time or datetime.utcnow()
            first_seen = event.first_timestamp or timestamp
            
            # Store in database
            db_manager.insert_event(
                cluster_name=self.cluster_name,
                namespace=namespace,
                resource_kind=resource_kind,
                resource_name=resource_name,
                event_type=event_type,
                reason=reason,
                message=message,
                timestamp=timestamp,
                first_seen=first_seen
            )
        
        except Exception as e:
            console.print(f"[red]✗ Error processing event: {e}[/red]")
    
    def _display_event(self, event):
        """Display event in console"""
        namespace = event.metadata.namespace or "default"
        resource = f"{event.involved_object.kind}/{event.involved_object.name}"
        event_type = event.type
        reason = event.reason
        message = event.message or ""
        message = message[:80] + "..." if len(message) > 80 else message
        
        # Color code by event type
        if event_type == "Warning":
            color = "yellow"
            icon = "⚠️"
        elif event_type == "Error":
            color = "red"
            icon = "❌"
        else:
            color = "green"
            icon = "✓"
        
        console.print(
            f"[{color}]{icon} {namespace:15} {resource:30} {reason:20} {message}[/{color}]"
        )
    
    def run(self):
        """Run the event collector"""
        console.print("[bold]🚀 K8s Event Collector Starting...[/bold]\n")
        console.print(f"Cluster: {self.cluster_name}")
        console.print(f"Namespace: {self.namespace}\n")
        
        # Collect existing events
        self.collect_existing_events()
        
        # Watch for new events
        self.watch_events()


def main():
    """Main entry point"""
    collector = EventCollector(
        namespace=settings.k8s_namespace,
        cluster_name="local"
    )
    collector.run()


if __name__ == "__main__":
    main()
