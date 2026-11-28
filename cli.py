"""Generate a three-digit number with DFA-constrained decoding."""

import os
import time

import dotenv
import openai
import tiktoken

from dfa import build_dfa_for_digits
from mask import get_valid_token_ids


dotenv.load_dotenv()

client = openai.OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=os.getenv("OPENROUTER_API_KEY"),
)


def current_dfa_state(dfa, generated_text):
    """Return the DFA state reached by the generated text."""
    state = 0
    for character in generated_text:
        next_state = dfa[state].get(character)
        if next_state is None:
            raise RuntimeError(
                f"Generated text {generated_text!r} is not accepted by the DFA"
            )
        state = next_state
    return state


def generate_number():
    """Generate and print exactly three digits using token logit bias."""
    enc = tiktoken.get_encoding("cl100k_base")
    vocab = {}
    for token_id in range(enc.n_vocab):
        try:
            vocab[token_id] = enc.decode([token_id])
        except KeyError:
            continue
    dfa = build_dfa_for_digits(3)
    generated_text = ""

    while True:
        current_state = current_dfa_state(dfa, generated_text)
        if current_state == 3:
            break

        valid_token_ids = get_valid_token_ids(dfa, current_state, vocab)
        logit_bias = {str(token_id): 100 for token_id in valid_token_ids}

        request = {
            "model": "meta-llama/llama-3.1-8b-instruct",
            "messages": [{"role": "user", "content": "Output a 3 digit number:"}],
            "max_tokens": 1,
            "logit_bias": logit_bias,
        }
        try:
            response = client.chat.completions.create(**request)
        except Exception:
            # Some OpenRouter/OpenAI-compatible endpoints reject a bias map
            # containing every vocabulary token. Retry with only valid tokens.
            response = client.chat.completions.create(
                **request | {"logit_bias": {token_id: 100 for token_id in valid_token_ids}}
            )

        token_text = response.choices[0].message.content or ""
        generated_text += token_text
        print(token_text, end="", flush=True)
        time.sleep(0.1)

    print()
    print(generated_text)


if __name__ == "__main__":
    generate_number()
