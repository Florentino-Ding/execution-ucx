# Axon UCX

Axon provides Python bindings for a distributed runtime built on UCX active messages and Axon RPC. The published wheels support CPython 3.12, 3.13, 3.14, and 3.15 with the GIL enabled on Linux x86-64 with glibc 2.39 or newer.

```sh
python -m pip install axon-ucx
```

The `.tar.gz` source distribution builds the CPU extension locally for the same CPython versions. It requires Bazel 7.7.1 and the native build tools and UCX runtime dependencies listed in the [publishing workflow](https://github.com/MoFHeka/execution-ucx/blob/main/.github/workflows/publish.yml).

## CUDA wheel preview

For CPython 3.12 on Linux x86-64 with glibc 2.39 or newer, install the `cp312-cp312-linux_x86_64.whl` asset from the [GitHub release](https://github.com/MoFHeka/execution-ucx/releases) in a fresh environment. The preview requires an NVIDIA driver compatible with CUDA 12.9, including `libcuda.so.1` and `libnvidia-ml.so.1`, and a CUDA 12 runtime with `libcudart.so.12` on the dynamic loader's search path.

To enable release testing, set the `AXON_CUDA_RUNNER` repository variable to the label of a Linux x86-64 GPU runner with glibc 2.39 or newer and the required NVIDIA driver. On an upstream version bump, the GPU job supplies the CUDA runtime through the CUDA 12.9 PyTorch wheel and must pass before CI attaches the preview wheel to the GitHub release.

See the [Axon repository](https://github.com/MoFHeka/execution-ucx) for examples and SDK documentation.
