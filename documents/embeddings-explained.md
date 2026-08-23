# Text Embeddings and Chunking

## From Text to Numbers

Computers cannot compare meanings directly, but they are very good at
comparing numbers. An **embedding** bridges that gap: it is a fixed-length
list of floating-point numbers — a vector — that represents the meaning
of a piece of text. An embedding model reads the text and produces this
vector as its only output.

The essential property is that **similar meanings produce nearby
vectors**. "How do I install the software?" and "What are the setup
steps?" share almost no words, yet their embeddings land close together,
because the model was trained to place semantically related texts near
each other. A keyword search would miss this pair entirely; an embedding
comparison catches it. This is why embedding-based search is often called
**semantic search** — it matches by meaning, not by exact words.

Every text, whatever its length, maps to a vector of the same fixed
dimensionality. That uniformity is what makes comparison possible: any
two texts can be compared by comparing their two vectors.

## Embedding Models Are Not Chat Models

It is worth being precise about what an embedding model does *not* do: it
never generates text, answers questions, or completes prompts. Its single
job is text-in, vector-out. Chat models do the opposite job — text-in,
text-out — and are much larger because generating good language is a
harder task than representing it. A RAG system needs both, but for
different stages, and confusing the two roles is a common beginner
mistake.

## Why Documents Are Split into Chunks

A document as a whole is a poor unit for semantic search. A five-page
document usually covers several topics, so its single embedding becomes
an average of all of them — close to everything, near to nothing. A
question about one specific detail would match that blurry average only
weakly.

The solution is **chunking**: before embedding, each document is split
into smaller passages, and each passage gets its own vector. Now a
question can match exactly the passage that discusses it, and the
retrieval step can return that passage alone rather than an entire
document. Chunking happens once, at indexing time, and each stored chunk
remembers which document it came from so answers can cite their source.

## Choosing a Chunk Size

Chunk size is a trade-off with pressure from both sides:

- **Too small** (a sentence or two): the passage loses its surrounding
  context, and the meaning of an isolated sentence is often ambiguous.
  Retrieval returns fragments that are related but individually useless.
- **Too large** (multiple pages): the chunk drifts back toward the
  blurry-average problem, and each retrieved chunk consumes a large share
  of the chat model's limited context window.

A practical middle ground is a chunk of roughly one to two paragraphs —
on the order of a few hundred words — big enough to carry a complete
thought, small enough to stay focused on one topic. Splitting on natural
boundaries such as paragraphs preserves coherence better than cutting at
an exact word count.
