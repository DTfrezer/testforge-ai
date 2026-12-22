"""Run tests in a Docker container with no network and resource limits.
Build the runner image once: docker build -t testforge-runner -f infra/Runner.Dockerfile .
"""
import subprocess, tempfile
from pathlib import Path

def run_pytest(project_path: Path, test_source: str, timeout: int=35) -> tuple[str,int,int]:
    with tempfile.TemporaryDirectory(prefix="testforge-") as tmp:
        tmp_path=Path(tmp); tests=tmp_path/"tests"; tests.mkdir()
        (tests/"test_generated.py").write_text(test_source,encoding="utf-8")
        # Mount repository read-only and generated tests separately. Docker is the security boundary.
        cmd=["docker","run","--rm","--network","none","--memory=512m","--cpus=1","--pids-limit=128",
             "--read-only","--tmpfs","/tmp:rw,noexec,nosuid,size=64m",
             "-v",f"{project_path.resolve()}:/repo:ro","-v",f"{tests.resolve()}:/tests:ro",
             "testforge-runner","pytest","-q","-p","no:cacheprovider","/tests"]
        try:
            p=subprocess.run(cmd,capture_output=True,text=True,timeout=timeout)
            output=(p.stdout+"\n"+p.stderr)[-12000:]
            # pytest summary is parsed conservatively.
            import re
            passed=int(re.search(r"(\d+) passed",output).group(1)) if re.search(r"(\d+) passed",output) else 0
            failed=int(re.search(r"(\d+) failed",output).group(1)) if re.search(r"(\d+) failed",output) else (1 if p.returncode else 0)
            return output,passed,failed
        except FileNotFoundError:
            return "Docker was not found. Install Docker Desktop, start it, then build testforge-runner.",0,1
        except subprocess.TimeoutExpired:
            return f"Test execution exceeded {timeout} seconds and was stopped.",0,1
