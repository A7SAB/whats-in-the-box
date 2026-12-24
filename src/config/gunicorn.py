"""Application server settings. Two workers with threads suit a branch-sized load."""
import os

bind = "0.0.0.0:8000"  # noqa: S104  # nosec B104 - only the internal Docker network can reach this
workers = int(os.environ.get("WEB_WORKERS", "2"))
threads = 4
timeout = 60
max_requests = 2000
max_requests_jitter = 200
worker_tmp_dir = "/dev/shm"  # noqa: S108  # nosec B108
control_socket_disable = True
accesslog = None  # Caddy writes the access log
