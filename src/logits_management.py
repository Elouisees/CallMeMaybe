import re

from typing import Any


def get_logits_string(context_prompt: tuple[str] | Any,
                      model: Any) -> list[float]:
    '''Calculates the logits of entire vocab relative to the string given.'''

    prompt_input_ids: list[int] = []

    for prompt in context_prompt:
        input_ids: list[int] = torch_to_int(prompt, model)
        for id in input_ids:
            prompt_input_ids.append(id)

    prompt_logits: list[float] =\
        model.get_logits_from_input_ids(prompt_input_ids)

    return prompt_logits


def torch_to_int(prompt: str, model: Any) -> list[int]:
    '''Converts string into a list of token IDs.

    The function encodes the string received into token IDs,
    then removing any non-token ID related characters.
    '''
    input_ids: list[int] = []

    tmp_tokens: list[str] = str(model.encode(prompt)).split(",")
    for i in range(len(tmp_tokens)):
        token: str = re.sub(r'[^0-9]', '', tmp_tokens[i])
        if token != "":
            input_ids.append(int(token))

    return input_ids


def create_allowed_logits(prompt_logits: list[float],
                          allowed_tokens: list[int] | set[int],
                          set_to_set: bool) -> list[float]:
    '''Filters out all non-allowed logits.

    The function filters out the tokens that are not in the set
    created in 'get_tokens_col' and thus returning the logits of
    the allowed tokens; scaling down the amount of tokens the model
    can choose from.
    '''
    if set_to_set:
        allowed_tokens = set(allowed_tokens)

    allowed_logits: list[float] = []

    for i in range(len(prompt_logits)):
        if i in allowed_tokens:
            allowed_logits.append(prompt_logits[i])

    return allowed_logits


def text_to_int(textnum: str, numwords: Any = {}) -> int:
    '''Converts text that represents numbers into their integer form.'''

    if not numwords:
        units = [
            "zero", "one", "two", "three", "four", "five", "six",
            "seven", "eight", "nine", "ten", "eleven", "twelve",
            "thirteen", "fourteen", "fifteen", "sixteen", "seventeen",
            "eighteen", "nineteen",
        ]

        tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty",
                "seventy", "eighty", "ninety"]

        scales = ["hundred", "thousand", "million", "billion", "trillion"]

        numwords["and"] = (1, 0)
        for idx, word in enumerate(units):
            numwords[word] = (1, idx)
        for idx, word in enumerate(tens):
            numwords[word] = (1, idx * 10)
        for idx, word in enumerate(scales):
            numwords[word] = (10 ** (idx * 3 or 2), 0)

    current = result = 0
    for word in textnum.split():
        if word not in numwords:
            raise Exception("Illegal word: " + word)

        scale, increment = numwords[word]
        current = current * scale + increment
        if scale > 100:
            result += current
            current = 0

    return result + current


def remove_token(tokens: list[int], removed_token: int) -> list[int]:
    '''Removes a specified token from a list of tokens.'''

    new_tokens: list[int] = []

    for token in tokens:
        if token != removed_token:
            new_tokens.append(token)

    return new_tokens
