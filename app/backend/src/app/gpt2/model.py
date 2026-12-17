import os, json, torch
from transformers import GPT2Tokenizer
from app.gpt2.inference import GPT2 as GPT2Model
from pathlib import Path


class GPT2Inference:

    PARAMS_DIR = Path(__file__).resolve().parent / "params"
    GPT2_MODEL = "openai-community/gpt2"

    def __init__(
        self,
        context_size: int = 256,
        max_tokens: int = 1024,
        temperature: float = 0.7,
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
    ):

        if not 0 < temperature:
            raise ValueError("Temperature must be greater than 0.")

        if not 0 < context_size <= 256:
            raise ValueError("Invalid context size.")

        if max_tokens <= 0:
            raise ValueError("max_tokens must be greater than 0.")

        self.context_size = context_size
        self.max_tokens = max_tokens
        self.temperature = temperature
        self.device = device

        self.tokenizer = self.load_tokenizer()
        self.model = self.load_model()

    def load_tokenizer(self):
        path = os.path.join(self.PARAMS_DIR, "tokenizer.json")

        if os.path.exists(path):
            return GPT2Tokenizer.from_pretrained(self.PARAMS_DIR)

        tokenizer = GPT2Tokenizer.from_pretrained(self.GPT2_MODEL)
        tokenizer.save_pretrained(self.PARAMS_DIR)

        return tokenizer

    def load_model(self):

        model_path = os.path.join(self.PARAMS_DIR, "gpt2_model.pth")
        config_path = os.path.join(self.PARAMS_DIR, "config.json")

        if not os.path.exists(model_path):
            raise FileNotFoundError("Model weights not found!")

        if not os.path.exists(config_path):
            raise FileNotFoundError("Model configuration not found!")

        with open(config_path, "r") as file:
            config = json.load(file)

        # Initializing GPT-2 architecture
        model = GPT2Model(**config)

        # Load trained weights
        state_dict = torch.load(
            model_path,
            map_location=self.device,
            weights_only=True,
        )

        model.load_state_dict(state_dict)

        model.to(self.device)
        model.eval()

        return model

    def generate_text(self, prompt: str):

        labels = self.tokenizer(prompt, return_tensors="pt")

        input_ids = labels["input_ids"].to(self.device)
        generated_ids = input_ids.clone()

        with torch.inference_mode():

            for _ in range(self.max_tokens):

                # Maintain context window
                context_ids = generated_ids[:, -self.context_size :]

                # Forward pass
                logits = self.model(context_ids)

                # Get final position logits
                next_token_logits = logits[:, -1, :]

                # Temperature scaling
                next_token_logits = next_token_logits / self.temperature

                # Greedy decoding
                next_token = torch.argmax(next_token_logits, dim=-1, keepdim=True)

                # Append generated token
                generated_ids = torch.cat((generated_ids, next_token), dim=1)

                # Stop at EOS
                if next_token.item() == self.tokenizer.eos_token_id:
                    break

        return self.tokenizer.decode(
            generated_ids[0],
            skip_special_tokens=True,
        )

    def generate_text_stream(self, prompt: str):
        """Yield the generated completion after each newly selected token."""
        labels = self.tokenizer(prompt, return_tensors="pt")
        generated_ids = labels["input_ids"].to(self.device)
        completion_ids = []

        with torch.inference_mode():
            for _ in range(self.max_tokens):
                context_ids = generated_ids[:, -self.context_size :]
                logits = self.model(context_ids)
                next_token_logits = logits[:, -1, :] / self.temperature
                next_token = torch.argmax(next_token_logits, dim=-1, keepdim=True)

                if next_token.item() == self.tokenizer.eos_token_id:
                    break

                generated_ids = torch.cat((generated_ids, next_token), dim=1)
                completion_ids.append(next_token.item())

                yield self.tokenizer.decode(
                    completion_ids,
                    skip_special_tokens=True,
                    clean_up_tokenization_spaces=False,
                )
