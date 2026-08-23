# SQLite as a Local Vector Store

## What SQLite Is

SQLite is a relational database engine with an unusual architecture:
there is no server. The entire database lives in a single ordinary file
on disk, and the engine runs as a library inside the application that
uses it. Python ships with SQLite support in its standard library (the
`sqlite3` module), so using it adds no dependencies, no installation
step, and no background process. Opening a database is one function call
pointed at a file path.

For a fully local, single-user application, this profile is ideal:
nothing to start, nothing to configure, and the whole knowledge store
can be copied or deleted as one file.

## Why Not a Dedicated Vector Database?

Purpose-built vector databases (Chroma, FAISS, Pinecone and similar)
exist to solve one problem: searching among a very large number of
vectors quickly, using specialized index structures. That problem does
not exist in a knowledge base of five to ten documents. The number of
stored vectors here is so small that reading all of them and comparing
each one directly is instantaneous — the specialized machinery would
add a dependency, a new API to learn, and in some cases a running
service, while delivering no observable speedup.

Choosing SQLite is therefore not a compromise; at this scale it is the
proportionate engineering choice. The general rule: reach for
specialized infrastructure when the simple solution measurably fails,
not before.

## Storing Vectors in a Relational Table

SQLite has no native column type for vectors, but it does not need one.
An embedding is just a list of numbers, and a list of numbers can be
**serialized** — converted to a storable form — and kept in a single
column. One convenient form is a JSON string (readable when debugging);
a more compact alternative is a binary blob of packed floats. Either
way, the application writes the serialized vector when indexing and
deserializes it back into a list of numbers when searching.

A minimal table for a RAG store keeps, per row: the chunk's text, the
name of the source document it came from, and the serialized embedding.
The source name matters because the assistant must cite where each
answer came from; it travels with the chunk from indexing all the way to
the final answer.

## What SQLite Does Not Do Here

It is important to place the division of labor correctly: SQLite
**stores** vectors, but it does not **compare** them. It has no built-in
notion of similarity between embeddings. The search itself happens in
the application: Python code loads the stored vectors, scores each one
against the query, and ranks the results. The database's job is
persistence — chunks are embedded once, saved, and reused across every
later question and every restart, so the expensive indexing work is
never repeated.
