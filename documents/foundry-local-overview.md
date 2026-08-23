# What Foundry Local Is and How It Works

## On-Device Inference

Foundry Local is Microsoft's runtime for running AI models directly on a
personal computer. "On-device inference" means the model's computation —
turning a prompt into an answer, or a text into an embedding vector —
happens on the machine's own processor and memory. No request leaves the
computer, and no cloud service is involved at any point during inference.

This is a different deployment model from services such as Azure OpenAI,
where the model lives in a data center and every request travels over the
network. With Foundry Local, the model file itself is stored on the local
disk and executed locally.

## How Inference Runs

In the current SDK, inference is performed **in-process**: the Python
application calls into a native inference library through a foreign
function interface (FFI). There is no separate HTTP server to start, no
port to discover, and no endpoint URL to configure — the model runs inside
the same process as the application that uses it. Foundry Local can also
expose an optional local web service for tools that expect an HTTP API,
but that is not the default architecture and this project does not use it.

## The Model Lifecycle

Working with a model follows a clear lifecycle:

1. **Select** a model from the catalog by its alias.
2. **Download** it once; the model file is cached on disk for later runs.
3. **Load** it into memory. This is the slow step, so a loaded model
   should be reused across many requests instead of being reloaded.
4. **Run inference** — chat completion or embedding generation — as many
   times as needed.
5. **Unload** it when finished, releasing the memory it occupied.

Because models occupy gigabytes of RAM while loaded, an application
should load what it needs, keep it loaded for the duration of its work,
and unload it at the end.

## Automatic Hardware Acceleration

Foundry Local detects the hardware it is running on and picks the best
available execution target: a plain CPU, a GPU, or a dedicated NPU. The
developer does not write device-specific code; the same application runs
on different machines, and the runtime chooses an appropriately optimized
model variant for each one.

## Practical Consequences of Having No Cloud Dependency

Running everything locally changes several practical properties of an
application:

- **Privacy.** Documents and questions never leave the machine, which
  matters for personal or confidential data.
- **Offline operation.** Once the models are downloaded, the application
  works with no internet connection at all.
- **No usage costs.** There are no per-token API fees; the only cost is
  local hardware.
- **Hardware limits.** The trade-off is that model size is bounded by
  local RAM and compute, so on-device models are smaller and generally
  less capable than the largest cloud-hosted ones.

These properties are the reason this project can promise a fully offline
question-answering assistant.
