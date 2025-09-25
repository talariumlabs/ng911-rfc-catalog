from rich.console import Console
_console = Console()

def info(msg: str):    _console.log(f"[cyan]INFO[/] {msg}")
def warn(msg: str):    _console.log(f"[yellow]WARN[/] {msg}")
def error(msg: str):   _console.log(f"[red]ERROR[/] {msg}")
def success(msg: str): _console.log(f"[green]OK[/] {msg}")
