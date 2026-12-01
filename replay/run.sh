#!/usr/bin/env bash
# Build the clean image and replay both modes. Results land in results/replay/.
# Optional: EXTRA_CA=/path/to/proxy-ca.crt when the network sits behind a TLS proxy.
set -euo pipefail
cd "$(dirname "$0")"
rm -f ca/*.crt
if [ -n "${EXTRA_CA:-}" ]; then cp "$EXTRA_CA" ca/extra.crt; fi
docker build -q -t first-run-replay . >/dev/null
out="$(cd .. && pwd)/results/replay"
mkdir -p "$out" && chmod 777 "$out"
for mode in ${MODES:-as_documented with_fixes}; do
  docker run --rm -e MODE="$mode" -e OUT=/out \
    -e ANTHROPIC_API_KEY="${ANTHROPIC_API_KEY:-}" \
    -e HTTPS_PROXY="${HTTPS_PROXY:-}" -e HTTP_PROXY="${HTTP_PROXY:-}" -e NO_PROXY="${NO_PROXY:-}" \
    -e https_proxy="${HTTPS_PROXY:-}" -e http_proxy="${HTTP_PROXY:-}" \
    -e SSL_CERT_FILE=/etc/ssl/certs/ca-certificates.crt -e NODE_EXTRA_CA_CERTS=/etc/ssl/certs/ca-certificates.crt \
    -e UV_NATIVE_TLS=1 \
    --network host -v "$out:/out" first-run-replay || true
done
