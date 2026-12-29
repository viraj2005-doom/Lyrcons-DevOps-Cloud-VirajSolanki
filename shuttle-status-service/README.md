
# Describe a valid status file

## Overview

A Python-based local HTTP service that validates
shuttle status information before serving it.

## Requirements

- Python 3
- Git
- VS Code

## Project Setup

```bash
git clone <your-repository-url>
cd shuttle-status-service
```

## Run Tests

```bash
python -m unittest -v
```

## Start Service

```bash
python service.py
```

## Available Endpoints

| Endpoint | Purpose |
|---|---|
| /healthz | Process health |
| /readyz | Data readiness |
| /status | Shuttle status |

## Update Status

```bash
python update_status.py samples/valid.json
```

## Rollback

```bash
python update_status.py --rollback
```

## Failure Testing

Temporarily rename status.json to simulate a missing file.

Expected:
- /healthz returns 200
- /readyz returns 503
- /status returns 503

Restore the original file and retest.

## Technologies

- Python 3
- JSON
- HTTP
- Git
- unittest
