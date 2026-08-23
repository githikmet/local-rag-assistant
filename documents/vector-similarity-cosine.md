# Vector Similarity and Cosine Similarity

## Turning "How Related?" into a Number

Once texts are represented as vectors, the question "which stored passage
is most relevant to this query?" becomes a geometry question: which
stored vector is closest to the query vector? To rank candidates, the
system needs a function that takes two vectors and returns a single
score. The measure used in this project — and the most common choice for
text embeddings — is **cosine similarity**.

## The Formula

Cosine similarity is the cosine of the angle between two vectors. For
vectors **A** and **B** it is computed as:

```
cos(A, B) = (A · B) / (‖A‖ × ‖B‖)
```

where `A · B` is the dot product (multiply the vectors element by
element and sum the results) and `‖A‖` is the vector's length, the
square root of the sum of its squared elements. The computation needs
nothing beyond arithmetic and a square root, which is why it fits
comfortably in plain Python.

## Angle, Not Length

The important intuition is that cosine similarity measures the **angle**
between two vectors and deliberately ignores their **lengths** — the
division by both norms cancels magnitude out. Two vectors pointing in the
same direction score 1.0 whether they are long or short.

This is exactly the right behavior for text. A vector's direction encodes
what the text is about, while its magnitude can vary for reasons that
have nothing to do with topic, such as the length of the input text.
A short question and a long paragraph about the same subject should count
as similar — and with cosine similarity, they do. A raw distance measure
like Euclidean distance would let those irrelevant magnitude differences
leak into the score.

## Reading the Score

The score falls between −1 and 1:

- **close to 1** — the vectors point the same way; the texts are about
  the same thing.
- **near 0** — the vectors are roughly perpendicular; the texts are
  unrelated.
- **negative** — pointing in opposing directions; in practice, text
  embeddings rarely produce strongly negative scores.

Ranking is what matters: the system scores the query against every stored
chunk and keeps the top few. The absolute score can additionally serve as
a rough confidence signal — when even the best match scores low, the
knowledge base probably contains no answer to the question.

## Brute Force Is the Right Tool at This Scale

This project compares the query against **every** stored vector, one by
one — a brute-force scan with no index. That would be a problem at web
scale, where systems with millions of vectors use approximate
nearest-neighbor indexes to avoid scanning everything. Here the knowledge
base is a handful of documents yielding a modest number of chunks, and a
full scan finishes in milliseconds. An exact scan is also, by definition,
never wrong — it cannot miss the best match the way an approximate index
can. At small scale, the simple solution is strictly better.
