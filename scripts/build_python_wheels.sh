#!/usr/bin/env bash
# Build and repair one PyPI wheel for the active CPython interpreter.
# Usage: scripts/build_python_wheels.sh [python312|python314]
set -euo pipefail

cd "$(dirname "${BASH_SOURCE[0]}")/.."
python_config=$(python -c 'import sys; print(f"python{sys.version_info.major}{sys.version_info.minor}")')
if (($# > 1)) || [[ ${1:-$python_config} != "$python_config" ]]; then
	echo "Select the matching Python interpreter before running this script (active: $python_config)." >&2
	exit 2
fi

# Keep the raw wheel separate from previously repaired distributions in dist/.
work_dir=$(mktemp -d)
trap 'rm -rf "$work_dir"' EXIT
AXON_PORTABLE_WHEEL=1 python -m build --wheel --outdir "$work_dir"

# Optional RDMA transports use the host's matching driver and provider stack.
# All other non-manylinux dependencies must be resolved and repaired.
python -m auditwheel repair \
	--plat manylinux_2_39_x86_64 \
	--strip \
	--exclude libibverbs.so.1 \
	--exclude libmlx5.so.1 \
	--exclude librdmacm.so.1 \
	--wheel-dir dist "$work_dir"/*.whl
