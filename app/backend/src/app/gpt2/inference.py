import torch, torch.nn as nn
import math


class FFN(nn.Module):

    def __init__(self, inp_dim: int):
        super().__init__()

        self.mlp = nn.Sequential(
            nn.Linear(in_features=inp_dim, out_features=4 * inp_dim),
            nn.GELU(approximate="tanh"),
            nn.Linear(in_features=4 * inp_dim, out_features=inp_dim),
        )

    def forward(self, x):
        x = self.mlp(x)
        return x


class MultiheadAttention(nn.Module):

    def __init__(self, embed_dim: int, num_heads: int, context_length: int):
        super().__init__()

        assert embed_dim % num_heads == 0

        self.num_heads = num_heads
        self.head_dim = embed_dim // num_heads

        self.qkv = nn.Linear(embed_dim, 3 * embed_dim)
        self.out_proj = nn.Linear(embed_dim, embed_dim)

        self.register_buffer(
            "causal_mask",
            torch.tril(torch.ones(context_length, context_length)),
            persistent=False,
        )

    def forward(self, x):

        batch_size, seq_len, embed_dim = x.shape
        assert seq_len <= self.causal_mask.shape[0]

        # Q, K, V projections
        qkv = self.qkv(x)

        # Split Q, K, V into chunks with embed_dim dimensions
        q, k, v = qkv.chunk(3, dim=-1)

        # Split into heads
        q = q.view(batch_size, seq_len, self.num_heads, self.head_dim)
        k = k.view(batch_size, seq_len, self.num_heads, self.head_dim)
        v = v.view(batch_size, seq_len, self.num_heads, self.head_dim)

        # Transpose heads and sequence dimensions
        q = q.transpose(1, 2)
        k = k.transpose(1, 2)
        v = v.transpose(1, 2)

        # Scaled dot-product attention
        scores = q @ k.transpose(-2, -1)
        scores = scores / math.sqrt(self.head_dim)

        # Causal masking
        causal_mask = self.causal_mask[:seq_len, :seq_len]

        masked_scores = scores.masked_fill(causal_mask == 0, float("-inf"))

        # Attention weights
        attention_weights = torch.softmax(masked_scores, dim=-1)

        # Weighted sum of values
        attention_output = attention_weights @ v

        # Concatenate heads
        attention_output = attention_output.transpose(1, 2)

        attention_output = attention_output.contiguous().view(
            batch_size, seq_len, embed_dim
        )

        # Final output projection
        output = self.out_proj(attention_output)

        return output


class TransformerBlock(nn.Module):

    def __init__(self, embed_dim, num_heads, context_length, dropout=0.1):
        super().__init__()

        self.ln_1 = nn.LayerNorm(embed_dim)
        self.ln_2 = nn.LayerNorm(embed_dim)

        self.mha = MultiheadAttention(
            embed_dim=embed_dim,
            num_heads=num_heads,
            context_length=context_length,
        )

        self.ffn = FFN(inp_dim=embed_dim)

        self.dropout = nn.Dropout(dropout)

    def forward(self, x):

        # Multi-Head Attention + Residual Connection
        x = x + self.dropout(self.mha(self.ln_1(x)))

        # Feed-Forward Network + Residual Connection
        x = x + self.dropout(self.ffn(self.ln_2(x)))

        return x


class GPT2(nn.Module):

    def __init__(
        self, vocab_size, model_dim, context_length, num_heads, num_layers, dropout
    ):
        super().__init__()

        self.embeddings = nn.Embedding(
            num_embeddings=vocab_size, embedding_dim=model_dim
        )
        self.position_embeddings = nn.Embedding(context_length, model_dim)
        self.embed_dropout = nn.Dropout(dropout)

        self.transformer_blocks = nn.ModuleList(
            [
                TransformerBlock(
                    embed_dim=model_dim,
                    num_heads=num_heads,
                    context_length=context_length,
                    dropout=dropout,
                )
                for _ in range(num_layers)
            ]
        )

        self.final_ln = nn.LayerNorm(normalized_shape=model_dim)

        # Language Head Modeling
        self.lm_head = nn.Linear(
            in_features=model_dim, out_features=vocab_size, bias=False
        )
        # Weight Tying
        self.lm_head.weight = self.embeddings.weight

        self._init_weights()

    def forward(self, inp_ids):
        batch_size, seq_len = inp_ids.shape

        token_embeds = self.embeddings(inp_ids)

        seq_ids = torch.arange(seq_len, device=inp_ids.device)
        pos_embeds = self.position_embeddings(seq_ids)

        x = token_embeds + pos_embeds
        x = self.embed_dropout(x)

        for block in self.transformer_blocks:
            x = block(x)

        x = self.final_ln(x)
        logits = self.lm_head(x)

        return logits

    def _init_weights(self):

        # Standard deviation for normal initialization
        std = 0.02

        # Scaled initialization for residual projections
        residual_std = std / math.sqrt(2 * len(self.transformer_blocks))

        # 1. Token Embeddings
        nn.init.normal_(self.embeddings.weight, mean=0.0, std=std)

        # 2. Positional Embeddings
        nn.init.normal_(self.position_embeddings.weight, mean=0.0, std=std)

        # 3. Initialize Transformer Blocks
        for block in self.transformer_blocks:

            # LayerNorm 1
            nn.init.ones_(block.ln_1.weight)
            nn.init.zeros_(block.ln_1.bias)

            # LayerNorm 2
            nn.init.ones_(block.ln_2.weight)
            nn.init.zeros_(block.ln_2.bias)

            # Multi-Head Attention: QKV projection
            nn.init.normal_(block.mha.qkv.weight, mean=0.0, std=std)
            nn.init.zeros_(block.mha.qkv.bias)

            # Multi-Head Attention: Output projection
            nn.init.normal_(block.mha.out_proj.weight, mean=0.0, std=residual_std)
            nn.init.zeros_(block.mha.out_proj.bias)

            # FFN: First Linear Layer
            nn.init.normal_(block.ffn.mlp[0].weight, mean=0.0, std=std)
            nn.init.zeros_(block.ffn.mlp[0].bias)

            # FFN: Second Linear Layer (Residual Projection)
            nn.init.normal_(block.ffn.mlp[2].weight, mean=0.0, std=residual_std)
            nn.init.zeros_(block.ffn.mlp[2].bias)

        # 4. Final LayerNorm
        nn.init.ones_(self.final_ln.weight)
        nn.init.zeros_(self.final_ln.bias)
