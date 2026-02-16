#!/bin/sh
set -e

prefect work-pool create jeeves-pool --type process 2>/dev/null || true

cd /service
prefect deploy --all 2>/dev/null || true

prefect worker start --pool jeeves-pool --type process
