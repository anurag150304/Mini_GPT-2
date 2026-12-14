# GPT-2 From Scratch

A beginner-friendly implementation of a **GPT-2-style language model
built from scratch using PyTorch**.

This project explores how a language model reads text, turns it into
tokens, learns relationships between words, and generates new text one
token at a time.

---

## Table of Contents

- [Project Overview](#project-overview)
- [What This Project Does](#what-this-project-does)
- [Decoder-Only Transformer
  Architecture](#decoder-only-transformer-architecture)
- [Tokenizer](#tokenizer)
- [Dataset and Preprocessing](#dataset-and-preprocessing)
- [Model Configuration](#model-configuration)
- [How the Model Works](#how-the-model-works)
- [Training](#training)
- [Training Results](#training-results)
- [Text Generation](#text-generation)
- [Project Structure](#project-structure)
- [Technologies Used](#technologies-used)
- [What I Learned](#what-i-learned)
- [What's Next](#whats-next)

---

## Project Overview

GPT-2 is a **decoder-only Transformer language model**. It learns
patterns in text and uses those patterns to predict what token is likely
to come next.

For this project, I implemented a small GPT-2-style model using PyTorch.
The model's neural network weights were initialized and trained from
scratch. I used the Hugging Face GPT-2 tokenizer to convert text into
token IDs.

The goal was to understand the main parts of GPT-2 by implementing them
step by step, rather than simply loading a pretrained language model.

## What This Project Does

- Converts text into token IDs using the GPT-2 tokenizer.
- Processes token sequences using token and positional embeddings.
- Uses masked self-attention so each position can only look at earlier
  positions and itself.
- Processes information through multiple Transformer decoder blocks.
- Learns to predict the next token.
- Generates text from a user-provided prompt.

## Decoder-Only Transformer Architecture

The model follows a decoder-only Transformer design. Each block contains
masked multi-head self-attention and a feed-forward network.

### Architecture

![GPT-2 Decoder-Only Transformer
Architecture](.\architectures\decoder_transformer.png)

### Main parts

1.  **Tokenizer** -- converts text into token IDs.
2.  **Token embeddings** -- turns token IDs into vectors the model can
    process.
3.  **Positional embeddings** -- give the model information about token
    positions.
4.  **Transformer decoder blocks** -- learn relationships between
    tokens.
5.  **Final Layer Normalization** -- normalizes the final hidden
    representations.
6.  **Language-model head** -- produces a score (logit) for every
    vocabulary token.

### Inside a Transformer decoder block

Each decoder block contains:

- **Layer Normalization:** helps keep values stable while the model is
  training.
- **Masked Multi-Head Self-Attention:** lets the model focus on
  relevant earlier tokens. The causal mask prevents it from looking at
  future tokens.
- **Feed-Forward Network (FFN):** processes each token representation
  through two linear layers with a GELU activation.
- **Residual connections:** add each sub-layer's input back to its
  output, helping information flow through the network.

This implementation uses a **pre-layer-normalization** arrangement:
Layer Normalization is applied before the attention and feed-forward
sub-layers.

## Tokenizer

This project uses the **Hugging Face GPT-2 tokenizer**.

The tokenizer uses byte-level Byte Pair Encoding (BPE). In simple terms,
it breaks text into pieces called tokens. A token can be a complete
word, part of a word, punctuation, or whitespace-related text.

Each token is represented by an integer ID. The model works with these
IDs rather than directly processing raw text.

- Vocabulary size: **50,257**
- End-of-text token: **`<|endoftext|>`**
- End-of-text token ID: **50256**

**Important:** The tokenizer was reused, but the GPT-2 model weights
were not loaded from a pretrained GPT-2 model. The model itself was
trained from scratch.

## Dataset and Preprocessing

The model was trained using the **TinyStories** dataset from Hugging
Face.

The preprocessing workflow:

1.  Load the stories from the dataset.
2.  Remove duplicate stories.
3.  Keep the training and validation data separate.
4.  Tokenize each story using the GPT-2 tokenizer.
5.  Add an end-of-text token to mark the end of each story.
6.  Combine token IDs and split them into fixed-size chunks.
7.  Create input and target sequences for next-token prediction.

For each chunk, the input contains the tokens except the last one, while
the target contains the same sequence shifted one position to the left.

For example:

Input Target

---

The cat sat cat sat down

The model learns to predict the next token at every position.

The configured context length is **256 tokens**. After shifting inputs
and targets, each training sequence contains 255 positions.

## Model Configuration

The model used in this project has the following configuration:

Setting Values

---

- Vocabulary size 50,257
- Model dimension 256
- Context length 256
- Transformer decoder blocks 4
- Attention heads 4
- Dimension per attention head 64
- Feed-forward dimension 1,024
- Dropout 0.1
- Approximate trainable parameters 16.09 million

These settings describe a small GPT-2-style model for learning and
experimentation. They are not the same size as the original GPT-2 models
released by OpenAI.

## How the Model Works

Here is the overall flow:

```text
Input text
    |
    v
GPT-2 Tokenizer
    |
    v
Token IDs
    |
    v
Token Embeddings + Positional Embeddings
    |
    v
Transformer Decoder Block 1
    |
    v
Transformer Decoder Block 2
    |
    v
Transformer Decoder Block 3
    |
    v
Transformer Decoder Block 4
    |
    v
Final Layer Normalization
    |
    v
Language Model Head
    |
    v
Next-token scores (logits)
```

The model produces logits for the vocabulary at each sequence position.
During training, these scores are compared with the correct next tokens
using cross-entropy loss.

During generation, the model uses the scores at the final position to
choose or sample the next token. That token is added to the input, and
the process repeats until the generation limit or an end-of-text token
is reached.

## Training

The model was trained with a next-token prediction objective.

Main training components:

- **Loss function:** Cross-Entropy Loss
- **Optimizer:** AdamW
- **Learning rate:** `3e-4`
- **Weight decay:** `0.1`
- **Gradient clipping:** maximum norm of `1.0`
- **Batch size:** `8`
- **Training device:** Google Colab NVIDIA T4 GPU

The training loop performs these steps:

1.  Pass a batch of input token IDs through the model.
2.  Compare the output logits with the target token IDs.
3.  Calculate the loss.
4.  Calculate gradients using backpropagation.
5.  Clip gradients to help prevent unusually large updates.
6.  Update model parameters using AdamW.
7.  Evaluate the model on validation data after each epoch.
8.  Save the model when validation loss improves.

## Training Results

Results from the **50K-story training experiment (8 epochs)**:

| Epoch | Training Loss | Validation Loss | Perplexity | Next-token Accuracy |
| ----: | ------------: | --------------: | ---------: | ------------------: |
|     1 |        3.3870 |          2.8257 |    16.8730 |              42.65% |
|     2 |        2.7388 |          2.5888 |    13.3138 |              45.74% |
|     3 |        2.5800 |          2.4852 |    12.0038 |              47.25% |
|     4 |        2.4993 |          2.4292 |    11.3494 |              48.03% |
|     5 |        2.4535 |          2.4013 |    11.0372 |              48.49% |
|     6 |        2.4217 |          2.3702 |    10.6992 |              48.89% |
|     7 |        2.3966 |          2.3565 |    10.5537 |              49.21% |
|     8 |        2.3768 |          2.3413 |    10.3947 |              49.38% |

**Total Training Time:** 59 minutes 35 seconds.

The validation loss decreased across these epochs, which indicates that
the model improved on the validation data during this run.

**A quick note about the metrics:**

- **Training loss** measures how far the model's predictions are from
  the correct next tokens on training data.
- **Validation loss** measures the same thing on data not used for
  parameter updates.
- **Perplexity** is another way to express prediction uncertainty.
  Lower is generally better.
- **Next-token accuracy** measures how often the model's top
  prediction matches the correct next token.

These results are from this particular training run and dataset setup.
They do not mean the model will produce perfect or factually reliable
text.

## Text Generation

The trained model can generate text from a prompt.

The generation process:

1.  Tokenize the prompt.
2.  Pass the token IDs through the model.
3.  Get the logits for the next token.
4.  Select the next token using the chosen generation strategy.
5.  Append the token to the sequence.
6.  Repeat until the maximum number of new tokens is reached or the
    end-of-text token is generated.
7.  Decode the generated token IDs back into text.

The implementation supports generation controls such as:

- **Maximum new tokens:** limits how much text the model generates.
- **Temperature:** controls how predictable or varied the token
  selection is.
- **Top-k:** limits selection to the `k` most likely next tokens.
- **Top-p:** selects from a group of tokens whose cumulative
  probability reaches the chosen threshold.
- **Greedy decoding:** always selects the token with the highest
  score.

The model is a small learning project, so its generated stories may
sometimes be repetitive, inconsistent, or grammatically imperfect.

## Project Structure

The exact filenames may differ as the project evolves. A possible
high-level layout is:

```text
GPT-2-Lab/
│
├── data/                 # Dataset or processed data
├── tokenizer/            # Saved GPT-2 tokenizer files
├── model/                # Saved model weights and configuration
├── images/
│   └── gpt2-decoder-architecture.png
│
├── notebooks/            # Experiments and implementation steps
├── requirements.txt
└── README.md
```

## Technologies Used

- **Python**
- **PyTorch** -- model implementation and training
- **Hugging Face Transformers** -- GPT-2 tokenizer
- **Hugging Face Datasets** -- TinyStories dataset
- **NumPy** -- data handling and numerical operations
- **Google Colab** -- T4 GPU-based training environment

## What I Learned

Through this project, I got practical experience with:

- How tokenizers convert text into token IDs.
- Token embeddings and positional embeddings.
- Layer Normalization and residual connections.
- Self-attention and causal masking.
- Multi-head attention.
- Feed-forward networks and GELU activation.
- How decoder-only Transformers predict the next token.
- Training with backpropagation, Cross-Entropy Loss, and AdamW.
- Evaluating a language model using validation loss, perplexity, and
  accuracy.
- Generating text using greedy decoding, temperature, top-k, and
  top-p.

---

**This project was built for learning and understanding how a
GPT-2-style language model works, from tokenization and Transformer
blocks to training and text generation.**
