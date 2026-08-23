# The Problem RAG Solves

## Language Models Know a Lot — and Stop Knowing at Some Point

A large language model learns everything it knows during training. The
training data ends at a specific date, called the **knowledge cutoff**.
Anything that happened after that date — a new product release, an
updated policy, this week's meeting notes — simply does not exist for the
model. Asking about it cannot work, no matter how the question is phrased,
because the information was never part of the model's training.

## Hallucination: Confidently Wrong

A more subtle problem is that language models do not usually say "I don't
know." A model generates the most plausible-sounding continuation of a
conversation, and a fluent, confident, entirely invented answer is often
more plausible-sounding than an admission of ignorance. This behavior is
called **hallucination**. It is dangerous precisely because the wrong
answers look exactly like right ones: same tone, same fluency, same
confidence. For any application where correctness matters, hallucination
is the central risk to control.

## Private Data Is Invisible to the Model

Even within its training period, a model has only seen public data. A
company's internal documentation, a team's project notes, a personal
archive — none of this was in the training set, and none of it can be.
Yet these private collections are exactly what people most often want to
ask questions about. A model on its own has no path to that knowledge.

## Why Not Just Retrain the Model?

One answer to these gaps is **fine-tuning**: continuing the model's
training on your own documents. In practice this is rarely the right
tool for keeping a model informed. Fine-tuning requires significant
compute and expertise, must be repeated every time the documents change,
and does not reliably make the model quote its sources — it shifts the
model's general behavior rather than implanting exact facts. For a small,
frequently changing document collection, retraining a neural network is a
disproportionately heavy solution.

## The RAG Idea

**Retrieval-Augmented Generation (RAG)** takes the opposite approach:
instead of pushing knowledge into the model, it hands the model the
relevant material at the moment of the question. The documents live
outside the model, in an ordinary database. When a question arrives, the
system first finds the few passages most related to it, then asks the
model to answer using those passages as its working material. In short:
retrieve the relevant text, then generate an answer grounded in it.

This directly addresses all three problems above. The knowledge cutoff
stops mattering, because the documents are supplied fresh at question
time. Private data becomes usable, because it never has to enter model
training. And hallucination can be constrained, because the model can be
instructed to answer only from the supplied passages — and to say so
honestly when they contain no answer. Updating the assistant's knowledge
becomes trivial: edit a document, re-index it, done. No retraining, no
new model, no waiting.
