# Axon

Axon provides asynchronous RPC and tensor transfers over OpenUCX. Install the `axon-ucx` distribution and import it as `axon`.

```bash
python -m pip install axon-ucx
```

```python
from axon import AxonRuntime, cpu

print(cpu())
```

The PyPI wheels target standard CPython 3.12 and 3.14 on x86-64 Linux with glibc 2.39 or newer. They include the native extension, UCX and its CPU transports. RDMA requires a compatible host driver and provider libraries. For CUDA support, build from source with Bazelisk, GNU Make, Autoconf, Automake, Libtool, pkg-config and patchelf on the build path.

```bash
python -m pip install --no-binary=axon-ucx axon-ucx
```

The project README includes RPC examples and details of the native runtime. [Axon on GitHub](https://github.com/MoFHeka/execution-ucx)
