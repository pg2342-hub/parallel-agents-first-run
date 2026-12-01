# A clean machine for a new user's first run: Ubuntu 24.04 with only what the mngr README lists
# as core system dependencies (git, tmux, jq), plus curl, sudo and python3 for the replay log.
FROM ubuntu:24.04
ARG EXTRA_CA=""
RUN apt-get update -qq && DEBIAN_FRONTEND=noninteractive apt-get install -y -qq \
      git tmux jq curl ca-certificates sudo python3 >/dev/null && rm -rf /var/lib/apt/lists/*
COPY ca/ /usr/local/share/ca-certificates/extra/
RUN update-ca-certificates >/dev/null 2>&1 || true
RUN useradd -m -s /bin/bash newuser && echo "newuser ALL=(ALL) NOPASSWD:ALL" > /etc/sudoers.d/newuser
COPY first_run.sh /usr/local/bin/first_run.sh
RUN chmod +x /usr/local/bin/first_run.sh
USER newuser
WORKDIR /home/newuser
ENTRYPOINT ["/usr/local/bin/first_run.sh"]
