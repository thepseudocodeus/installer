"""
============================================
Canonical Script Template for Polyglot System
============================================

Metadata:
    name: my_task
    type: script
    language: python
    args: ["input_file", "output_file"]
    depends_on: []  # Names of other nodes this script depends on

Purpose:
    This template is meant to be copied for all Python nodes in the system.
    It ensures:
        - CLI-first design via Typer
        - Structured logging with Loguru
        - Orchestration readiness via metadata & JSON logs
        - Reusability and modularity
"""

import json
import os
from datetime import datetime
from pathlib import Path
from dotenv import load_dotenv

import typer
from loguru import logger

PROJECT_ROOT = Path(__file__).parent.resolve()
dotenv_path = PROJECT_ROOT / ".env"

# =====================

# =====================
app = typer.Typer(help="CLI wrapper for my_task node")


if dotenv_path.exists():
    load_dotenv(dotenv_path)
else:
    print(f"Warning: .env file not found at {dotenv_path}, using defaults")
# =====================
# Logging Configuration
# =====================
LOG_DIR = "logs/python"
os.makedirs(LOG_DIR, exist_ok=True)

# Human-readable log file
logger.add(
    f"{LOG_DIR}/my_task_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log",
    rotation="10 MB",
    retention="7 days",
    level="INFO",
    format="<green>{time}</green> | <level>{level}</level> | <cyan>{name}</cyan> | <level>{message}</level>",
)

# Structured JSON log file for orchestration
logger.add(
    f"{LOG_DIR}/my_task_structured.json",
    rotation="10 MB",
    retention="30 days",
    level="INFO",
    serialize=True,
)

# Optional: bind metadata for orchestrator
NODE_METADATA = {
    "node_name": "my_task",
    "project": os.getcwd(),
}

logger = logger.bind(**NODE_METADATA)


def index_project(project_dir: str) -> None:
    """
    Index project files for quick lookup.

    Begin
     For each directory in project_dir
        For each file in directory
            Each
                File_Metadata = Create file metadata
                    - name, path, size, file type, modified_date, etc

                Store File_Metadata in project file database
                    - store in parquet or feather apache file format
            End Each
        End For
     End For
    End
    """
    logger.info(f"Indexing project at {project_dir}")
    # Placeholder: insert indexing logic here
    pass


# =====================
# Core Task Function
# =====================
def run_task(input_file: str, output_file: str):
    """
    Perform the main functionality of this node.
    This should be singular in purpose for first-principles design.
    """
    logger.info(f"Task started with input_file={input_file}, output_file={output_file}")
    try:
        # Placeholder: insert task-specific logic here
        print(f"[SIMULATION] Processing {input_file} -> {output_file}")
        # Log structured info for orchestrator consumption
        logger.info(
            json.dumps(
                {
                    "event": "task_completed",
                    "input_file": input_file,
                    "output_file": output_file,
                    "status": "success",
                    "timestamp": datetime.now().isoformat(),
                }
            )
        )
    except Exception as e:
        # Log exception with full traceback
        logger.exception(f"Task failed: {e}")
        # Optional: report failure in structured JSON for orchestration
        logger.info(
            json.dumps(
                {
                    "event": "task_failed",
                    "input_file": input_file,
                    "output_file": output_file,
                    "status": "failed",
                    "error": str(e),
                    "timestamp": datetime.now().isoformat(),
                }
            )
        )
        raise


# =====================
# Typer CLI Wrapper
# =====================
@app.command()
def main(
    input_file: str = typer.Option("input.txt", help="Input file for processing"),
    output_file: str = typer.Option("output.txt", help="Output file for results"),
):
    """
    CLI entry point for node.
    Always call this function via Typer to ensure orchestration and logging work correctly.
    """
    run_task(input_file, output_file)


# =====================
# Entry Point
# =====================
if __name__ == "__main__":
    # Run CLI with automatic help, validation, and exception handling
    app()
