"""Run a CUDA tensor RPC against an installed Axon wheel."""

import asyncio

import axon
import torch


def allocate_cuda_tensor(metadata):
    (tensor,) = metadata
    return torch.empty(tuple(tensor.shape), dtype=torch.float32, device="cuda")


async def echo_cuda_tensor(tensor: torch.Tensor) -> torch.Tensor:
    assert tensor.is_cuda, "The server must receive a CUDA tensor"
    return tensor


async def main():
    assert torch.cuda.is_available(), "The CUDA wheel test requires an NVIDIA GPU"
    sent = torch.arange(1024 * 1024, dtype=torch.float32, device="cuda")
    torch.cuda.synchronize()

    device = axon.cuda()
    assert device.get_context_handle() is not None, "Axon must see the CUDA context"
    worker_name = "cuda_wheel_smoke"
    runtime = axon.AxonRuntime(worker_name, device=device, timeout=30.0)
    try:
        runtime.start()
        runtime.register_function(
            echo_cuda_tensor,
            from_dlpack_fn=torch.from_dlpack,
            memory_policy=allocate_cuda_tensor,
        )
        await runtime.connect_endpoint_async(runtime.get_local_address(), worker_name)
        received = await runtime.invoke(
            sent,
            worker_name=worker_name,
            session_id=0,
            function="echo_cuda_tensor",
            from_dlpack_fn=torch.from_dlpack,
            memory_policy=allocate_cuda_tensor,
        )
        assert received.is_cuda, "The client must receive a CUDA tensor"
        torch.testing.assert_close(received, sent, rtol=0, atol=0)
    finally:
        runtime.stop()


if __name__ == "__main__":
    asyncio.run(main())
