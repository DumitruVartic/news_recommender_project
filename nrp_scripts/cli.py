import os
import subprocess
import sys
import time


def _run_module(module: str, args: list[str], wait: bool = True):
    cmd = [sys.executable, "-m", module] + args
    if wait:
        return subprocess.call(cmd)
    return subprocess.Popen(cmd, cwd=os.getcwd())


def run_monolith() -> int:
    print("Starting monolith service on http://localhost:8000")
    use_reload = os.getenv("DEV_RELOAD", "1") not in ("0", "false", "False")
    args = ["monolith.app.main:app", "--port", "8000"]
    if use_reload:
        args.insert(1, "--reload")
    return _run_module("uvicorn", args, wait=True)


def run_article_service() -> int:
    print("Starting article service on http://localhost:8001")
    use_reload = os.getenv("DEV_RELOAD", "1") not in ("0", "false", "False")
    args = ["event_driven.article_service.app:app", "--port", "8001"]
    if use_reload:
        args.insert(1, "--reload")
    return _run_module("uvicorn", args, wait=True)


def run_recommendation_worker() -> int:
    print("Starting recommendation worker...")
    import os as os2
    import sys

    worker_path = os2.path.join(os2.path.dirname(__file__), "..", "recommendation_service", "worker.py")
    return subprocess.call([sys.executable, worker_path])


def run_recommendation_service() -> int:
    print("Starting recommendation service API on http://localhost:8002")
    use_reload = os.getenv("DEV_RELOAD", "1") not in ("0", "false", "False")
    args = ["event_driven.recommendation_service.app:app", "--port", "8002"]
    if use_reload:
        args.insert(1, "--reload")
    return _run_module("uvicorn", args, wait=True)


def run_locust_monolith() -> int:
    print("Starting locust load tester for monolith on http://localhost:8000")
    return _run_module("locust", ["-H", "http://localhost:8000"], wait=True)


def run_locust_eventdriven() -> int:
    print("Starting locust load tester for event-driven article service on http://localhost:8001")
    return _run_module("locust", ["-H", "http://localhost:8001"], wait=True)


def run_locust_comparison() -> int:
    print("Starting Locust comparison test (Monolith vs EDA) Web UI on http://localhost:8089")
    return _run_module("locust", ["-f", "locustfile_comparison.py", "--host", "http://localhost:8000"], wait=True)


def run_all() -> None:
    print("Starting all services...")
    procs = []
    use_reload = os.getenv("DEV_RELOAD", "1") not in ("0", "false", "False")
    m_args = ["monolith.app.main:app", "--port", "8000"]
    a_args = ["event_driven.article_service.app:app", "--port", "8001"]
    if use_reload:
        m_args.insert(1, "--reload")
        a_args.insert(1, "--reload")
    procs.append(_run_module("uvicorn", m_args, wait=False))
    time.sleep(1)
    procs.append(_run_module("uvicorn", a_args, wait=False))
    time.sleep(1)
    r_args = ["event_driven.recommendation_service.app:app", "--port", "8002"]
    if use_reload:
        r_args.insert(1, "--reload")
    procs.append(_run_module("uvicorn", r_args, wait=False))
    time.sleep(1)
    procs.append(_run_module("event_driven.recommendation_service.worker", [], wait=False))

    print("Started processes:", [getattr(p, "pid", None) for p in procs])

    try:
        for p in procs:
            if hasattr(p, "wait"):
                p.wait()
    except KeyboardInterrupt:
        print("Stopping children...")
        for p in procs:
            try:
                p.terminate()
            except Exception:
                pass


if __name__ == "__main__":
    run_monolith()
