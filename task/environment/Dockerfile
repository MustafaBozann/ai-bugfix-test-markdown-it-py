FROM python:3.12-slim
RUN apt-get update && apt-get install -y --no-install-recommends git build-essential tmux asciinema && rm -rf /var/lib/apt/lists/*
RUN useradd --uid 1000 --create-home --shell /bin/bash worker
WORKDIR /repo
COPY sanitize.py /opt/sanitize.py
COPY requirements.lock /opt/requirements.lock
# markdown-it-py at the commit the issue was filed against, history removed.
RUN git init -q && git remote add origin https://github.com/executablebooks/markdown-it-py.git \
 && git fetch -q --depth=1 origin 1c70dcec10b245bfac7349a31725cc3a8ee06d40 && git checkout -q --detach FETCH_HEAD \
 && python /opt/sanitize.py && rm -rf .git && git init -q && git add .
ENV PIP_DISABLE_PIP_VERSION_CHECK=1 PYTHONDONTWRITEBYTECODE=1 SETUPTOOLS_SCM_PRETEND_VERSION=0.1.0
RUN python -m pip install -q -r /opt/requirements.lock && python -m pip install -q --no-deps -e .
# Read-only pristine copy the grader starts from.
RUN cp -a /repo /opt/base-repo && chown -R root:root /opt/base-repo && chmod -R a-w /opt/base-repo
RUN chown -R 1000:1000 /repo
