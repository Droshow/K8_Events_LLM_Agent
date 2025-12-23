"""CLI interface for the K8s Events Agent"""

import typer
from rich.console import Console
from rich.panel import Panel
from rich.markdown import Markdown

from src.agent import create_agent
from src.config import settings

app = typer.Typer()
console = Console()


@app.command()
def chat():
    """Interactive chat with the K8s Events Agent"""
    
    console.print(Panel.fit(
        "[bold blue]🤖 K8s Events Agent[/bold blue]\n\n"
        "Ask me about your Kubernetes cluster events!\n\n"
        "Example questions:\n"
        "• What pods crashed in the last hour?\n"
        "• Show me cluster health status\n"
        "• Are there any failing deployments?\n"
        "• What warnings happened in the production namespace?\n\n"
        "[dim]Type 'exit' or 'quit' to leave[/dim]",
        title="Welcome"
    ))
    
    # Create agent
    try:
        agent = create_agent()
        console.print("[green]✓ Agent initialized[/green]\n")
    except Exception as e:
        console.print(f"[red]✗ Failed to initialize agent: {e}[/red]")
        console.print("[yellow]Make sure you have set OPENAI_API_KEY or ANTHROPIC_API_KEY[/yellow]")
        raise typer.Exit(1)
    
    # Chat loop
    while True:
        try:
            # Get user input
            user_query = console.input("\n[bold cyan]You:[/bold cyan] ")
            
            if user_query.lower() in ['exit', 'quit', 'q']:
                console.print("\n[yellow]Goodbye! 👋[/yellow]")
                break
            
            if not user_query.strip():
                continue
            
            # Query agent
            console.print("\n[bold green]Agent:[/bold green] ", end="")
            
            with console.status("[bold green]Thinking..."):
                response = agent.query(user_query)
            
            # Display response
            console.print(response)
        
        except KeyboardInterrupt:
            console.print("\n\n[yellow]Interrupted. Type 'exit' to quit.[/yellow]")
            continue
        except Exception as e:
            console.print(f"\n[red]✗ Error: {e}[/red]")


@app.command()
def query(question: str):
    """Ask a single question to the agent"""
    
    try:
        agent = create_agent()
        console.print(f"\n[bold cyan]Question:[/bold cyan] {question}\n")
        
        with console.status("[bold green]Thinking..."):
            response = agent.query(question)
        
        console.print(f"[bold green]Answer:[/bold green]\n{response}\n")
    
    except Exception as e:
        console.print(f"[red]✗ Error: {e}[/red]")
        raise typer.Exit(1)


@app.command()
def info():
    """Show configuration information"""
    
    console.print(Panel(
        f"[bold]Configuration[/bold]\n\n"
        f"Database Type: {settings.database_type}\n"
        f"LLM Provider: {settings.llm_provider}\n"
        f"LLM Model: {settings.llm_model}\n"
        f"K8s Namespace: {settings.k8s_namespace}\n"
        f"Verbose Mode: {settings.agent_verbose}",
        title="K8s Events Agent Info"
    ))


if __name__ == "__main__":
    app()
