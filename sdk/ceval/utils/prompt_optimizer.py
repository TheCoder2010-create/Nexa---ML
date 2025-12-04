import tiktoken

def count_tokens(text: str, model_name: str = "gpt-4") -> int:
    """
    Counts the number of tokens in a text for a given LLM model.

    Args:
        text: The input string to count tokens for.
        model_name: The name of the model to use for tokenization (e.g., 'gpt-4', 'gpt-3.5-turbo').

    Returns:
        The number of tokens in the text.
    """
    try:
        encoding = tiktoken.encoding_for_model(model_name)
    except KeyError:
        # Fallback for models not directly supported by tiktoken,
        # often by mapping to a common base model or using cl100k_base
        encoding = tiktoken.get_encoding("cl100k_base")
        # print(f"Warning: Model '{model_name}' not found in tiktoken registry. Using 'cl100k_base' encoding.")
    return len(encoding.encode(text))