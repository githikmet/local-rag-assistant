# Installing Foundry Local and Using the Model Catalog

## Installation on Windows

Foundry Local is distributed as a regular Windows application and is
installed with the built-in package manager:

```
winget install Microsoft.FoundryLocal
```

The installation provides two things: the runtime that executes models,
and a command-line tool named `foundry` for managing them. Installing
Foundry Local does not download any models yet — models are fetched
separately, on demand, because each one is hundreds of megabytes to
several gigabytes in size.

For Python development there is an official SDK package,
`foundry-local-sdk`, installed with `pip` into the project's virtual
environment. The application code talks to Foundry Local through this
SDK rather than by shelling out to the command line.

## Exploring Models from the Command Line

The `foundry` CLI is useful for a first look at what is available.
`foundry model list` prints the catalog of models that can be run
locally. Other subcommands can download a model or start an interactive
chat session with it, which is convenient for a quick manual test before
writing any code.

## The Model Catalog and Aliases

The catalog identifies each model by a short **alias**, such as
`phi-4-mini`. An alias is not a single file: behind it sit several
variants of the same model, each prepared for a different kind of
hardware — CPU, GPU, or NPU. When an application asks for an alias,
Foundry Local resolves it to the variant that best matches the machine it
is running on. This is what makes the same code portable across machines
with very different hardware.

Aliases also act as stable configuration values. This project keeps them
in `config.py`, so switching to a different model later means changing
one string, not rewriting application code.

## The Two Models in This Project

The assistant uses two different models, because it has two different
jobs:

- **`phi-4-mini`** (about 2.2 GB) is a small **chat model**. It receives
  a question together with supporting context and writes the final
  answer in natural language. It is the "talking" half of the system.

- **`qwen3-embedding-0.6b`** (about 478 MB) is an **embedding model**.
  It does not generate text at all; it converts a piece of text into a
  numeric vector used for similarity search. It is the "searching" half
  of the system.

Keeping these roles separate is deliberate. Embedding models are much
smaller and faster than chat models, and the searching step runs far more
often than the answering step — every stored document chunk and every
incoming question passes through the embedding model, while the chat
model runs only once per question. Using a small dedicated model for the
frequent job and reserving the larger model for the final answer keeps
the whole pipeline fast enough for a machine with limited memory.
