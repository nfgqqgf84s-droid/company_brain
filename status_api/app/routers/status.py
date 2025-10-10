from fastapi import APIRouter
from datetime import datetime, timezone
import os
import psutil
import subprocess
from git import Repo, InvalidGitRepositoryError

router = APIRouter(tags=["status"])

def get_git_info():
    repo_path = os.getenv("GIT_REPO_PATH", "/opt/company_brain")
    try:
        repo = Repo(repo_path)
        head_commit = repo.head.commit
        return {
            "branch": repo.active_branch.name,
            "last_commit": {
                "id": head_commit.hexsha[:8],
                "message": head_commit.message.strip(),
                "author": head_commit.author.name,
                "date": head_commit.committed_datetime.isoformat(),
            }
        }
    except InvalidGitRepositoryError:
        return {"error": f"No git repo found at {repo_path}"}
    except Exception as e:
        return {"error": str(e)}

def get_system_info():
    cpu = psutil.cpu_percent(interval=0.5)
    mem = psutil.virtual_memory()
    disk = psutil.disk_usage('/')
    boot_time = datetime.fromtimestamp(psutil.boot_time(), timezone.utc)
    uptime = (datetime.now(timezone.utc) - boot_time).total_seconds() / 3600
    return {
        "cpu_percent": cpu,
        "memory_percent": mem.percent,
        "disk_percent": disk.percent,
        "uptime_hours": round(uptime, 1)
    }

def get_recent_logs():
    log_file = "/opt/company_brain/status_api/logs/system.log"
    try:
        with open(log_file, "r") as f:
            lines = f.readlines()[-10:]
        return [line.strip() for line in lines]
    except FileNotFoundError:
        return ["No log file found"]
    except Exception as e:
        return [f"Error reading logs: {e}"]

def get_journal_logs():
    try:
        output = subprocess.check_output(
            ["journalctl", "-n", "10", "--no-pager", "--output=short-iso"],
            stderr=subprocess.STDOUT,
            text=True
        )
        return output.strip().split("\n")
    except subprocess.CalledProcessError as e:
        return [f"journalctl error: {e.output.strip()}"]
    except Exception as e:
        return [f"Error fetching journal logs: {e}"]

@router.get("/health")
def health():
    return {"status": "ok"}

@router.get("/status")
def status():
    now = datetime.now(timezone.utc).isoformat()
    return {
        "app": os.getenv("APP_NAME", "company-brain-status"),
        "version": os.getenv("APP_VERSION", "0.0.0"),
        "env": os.getenv("APP_ENV", "dev"),
        "server_time_utc": now,
        "git": get_git_info(),
        "system": get_system_info(),
        "logs": get_recent_logs(),
        "journal": get_journal_logs(),
        "notes": "Rapporterar nu git, system och senaste loggar."
    }
