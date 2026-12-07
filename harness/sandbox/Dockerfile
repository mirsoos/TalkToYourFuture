# Universal Isolated Sandbox for AI Coding & Test-Writing Agents
# Network-disabled at runtime via: docker run --network=none --security-opt seccomp=seccomp-profile.json
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DEBIAN_FRONTEND=noninteractive

# Install minimal deterministic tooling (git, ripgrep, jq, ca-certificates)
RUN apt-get update && apt-get install -y --no-install-recommends \
    git \
    ripgrep \
    jq \
    ca-certificates \
    && rm -rf /var/lib/apt/lists/*

# Create non-root unprivileged user for agent execution
RUN groupadd --gid 10001 agent \
    && useradd --uid 10001 --gid agent --shell /bin/bash --create-home agent

WORKDIR /workspace

# Install Python harness dependencies from single source of truth
COPY harness/requirements.txt /tmp/harness-requirements.txt
RUN pip install --no-cache-dir -r /tmp/harness-requirements.txt \
    && rm -f /tmp/harness-requirements.txt

USER agent

# Default entrypoint keeps container ready for orchestrator exec calls
ENTRYPOINT ["/bin/bash", "-c"]
CMD ["echo 'Universal Sandbox Ready'"]
