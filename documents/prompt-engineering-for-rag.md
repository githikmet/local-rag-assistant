# Prompt Engineering Basics for RAG

## Two Kinds of Instructions

A chat model receives its input as a structured conversation, and the
first, most privileged part of it is the **system prompt**: standing
instructions that define how the model should behave for every question.
The user's actual question arrives separately, as a user message. This
separation is the main tool a RAG system has for controlling behavior —
rules that must hold for all questions belong in the system prompt, not
appended to each question.

## Injecting Retrieved Context

In a RAG prompt, the passages found by retrieval are pasted directly
into the model's input, clearly marked as context, before the question.
The model does not "look things up" — it simply reads whatever text is
placed in front of it. A typical shape:

```
Context:
[passage 1]
[passage 2]
[passage 3]

Question: [the user's question]
```

Clear delimiters between the passages and around the whole context block
matter more than they may seem: the model must be able to tell where
supplied evidence ends and the question begins, and which passage is
which if the answer needs to name its source.

## Grounding: Answer Only from the Context

The central instruction of a RAG system prompt is a restriction: *answer
using only the information in the provided context.* Without it, the
model freely blends retrieved passages with whatever its training data
suggests, and the boundary between documented fact and model guess
disappears. With it, the model's role changes from "knowledgeable
assistant" to "careful reader of the supplied text" — which is exactly
what makes the answers trustworthy. This anchoring of answers in
supplied evidence is commonly called **grounding**.

## The Honest "I Don't Know"

Grounding has a critical corollary: sometimes the context does not
contain the answer. The system prompt must state explicitly what to do
then — say that the information is not available, and nothing more. This
instruction has to be spelled out, because a model's default tendency is
the opposite: to be helpful and produce *some* answer, plausible or not.
An explicit permission — indeed an order — to admit ignorance is what
converts hallucination into honest refusal. A RAG system without this
rule fails silently: it produces fluent answers whether or not the
retrieval step found anything relevant, and the reader cannot tell the
difference.

## Citing Sources

Because each retrieved passage carries the name of its source document,
the prompt can require the model to name the document its answer relies
on. A cited answer can be checked by opening the document; an uncited
one has to be taken on faith. The mechanism is simple: label each
passage with its source in the context block, and instruct the model to
report the label it used.

## Keeping Generation Focused

RAG answers should be factual restatements, not creative writing. Chat
models expose a setting — commonly called temperature — that controls
how much randomness enters the choice of each word. Lower values make
output more deterministic and repeatable, which suits a system whose
goal is to relay what documents say, accurately, the same way every
time.
