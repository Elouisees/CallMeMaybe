import re

from typing import (Generator, Any)
from .logits_management import (torch_to_int, get_logits_string,
                                create_allowed_logits)


class FunctionCall():
    '''FunctionCall class receives the prompt from the corresponding .json file
    and function information from the corresponding .json file and will process
    this data into a corresponding function name that should offer the solution
    to the prompt.
    '''
    def __init__(self, model: Any, prompt: str,
                 function_definitions: list[dict[str, str | dict[str, str]]]) \
            -> None:
        '''Initalizes a new object and sets initial attributes.'''

        self._model = model
        self._function_definitions: \
            list[dict[str, str | dict[str, str]]] = function_definitions
        self.prompt: str = prompt
        self.function_name: str = self.get_function_name()
        self.function_description: str = self._get_function_description()
        self.parameters: list[list[str]] = self._get_param_name_type()

    def get_function_name(self) -> str:
        '''Generates the correct function name for the associated prompt.

        The function creates a matrix of integers that consist of tokens
        found in the function names.

        Then filters out all unnecessary logits, the ones that do not match up
        with the token IDs, relative to the prompt.

        When a token has been generated, the decoded representation of the
        token will be compared to a list of allowed function names. The
        tokens of the strings representing the function names, the
        generated token can be found in, will be the new pool of tokens
        and therefore logits.

        Once the length of the generated tokens match up with size between
        the shortest and smallest function_name string, the function checks for
        an identical match. Once an identical match or a singular function name
        is left, those token will represent the new pool the LLM can choose
        from.

        This process will repeats itself untill a complete function name has
        been generated.
        '''
        all_function_names_tks: list[list[int]] = self._create_token_matrix()
        all_function_names: list[str] = self._get_function_names()
        all_function_info: list[str] = self._get_function_info()

        stripped_prompt: str = self._strip_prompt()

        max_len: int = len(max(all_function_names, key=len))
        min_len: int = len(min(all_function_names, key=len))
        max_len_tks: int = len(max(all_function_names_tks, key=len))

        index_nxt_logit: int = 0
        nxt_token: str = ""
        allowed_logits: list[float] = []

        gen_answer: str = ""
        for col_tokens in self._get_tokens_col(max_len_tks,
                                               all_function_names_tks):
            model_context: tuple[str] | Any = \
                self._model_input(stripped_prompt,
                                  all_function_info, gen_answer)
            prompt_logits: list[float] = get_logits_string(model_context,
                                                           self._model)

            if gen_answer != "":
                allowed_logits = self._token_match(prompt_logits, col_tokens,
                                                   all_function_names,
                                                   self._model, gen_answer)
            else:
                allowed_logits = create_allowed_logits(prompt_logits,
                                                       list(col_tokens), True)

            index_nxt_logit = prompt_logits.index(max(allowed_logits))
            nxt_token = self._model.decode(index_nxt_logit)
            gen_answer += nxt_token

            if len(gen_answer) >= min_len and len(gen_answer) <= max_len:
                if self._identical_match(all_function_names, gen_answer):
                    break

        return gen_answer

    def _create_token_matrix(self) -> list[list[int]]:
        '''Creates a multi-dimensional array of all tokens found
        in function names.

        The function loops through the key-value pairs of 'function_defs'
        and appends an integer representing a token to 'func_tokens'.
        Returning a list of lists containing token IDs.
        '''
        function_tokens: list[list[int]] = []

        for dct in self._function_definitions:
            if dct.get("name"):
                function_tokens.append(torch_to_int(str(dct["name"]),
                                                    self._model))

        return function_tokens

    def _torch_to_int(self) -> list[int]:
        '''Converts string into a list of token IDs.

        The function encodes the string received into token IDs,
        then removing any non-token ID related characters.
        '''
        input_ids: list[int] = []

        tmp_tokens: list[str | Any] = \
            self._model.encode(self.prompt).split(",")
        for i in range(len(tmp_tokens)):
            token: str = re.sub(r'[^0-9]', "", tmp_tokens[i])
            if token != "":
                input_ids.append(int(token))

        return input_ids

    def _get_function_names(self) -> list[str]:
        '''Appends all function names to a list.'''

        function_names: list[str] = []

        for dct in self._function_definitions:
            if dct.get("name"):
                function_names.append(str(dct["name"]))

        return function_names

    def _get_function_info(self) -> list[str]:
        '''Appends all function names and their descriptions to a list.'''

        function_info: list[str] = []
        info: str = ""

        for dct in self._function_definitions:
            for item, key in dct.items():
                if item == "name":
                    info = str(key) + ":"
                if item == "description":
                    info += " " + str(key)
            function_info.append(info)

        return function_info

    def _get_function_description(self) -> str:
        '''Return the description of a function.'''

        for dct in self._function_definitions:
            if dct.get("name") == self.function_name.strip():
                return str(dct.get("description"))

        return ""

    def _strip_prompt(self) -> str:
        '''Removes 'filler' words from prompt.'''

        if "?" in self.prompt:
            self.prompt = self.prompt.replace("?", "")

        stripped_prompt: str = ""
        prompt_lst: list[str] = self.prompt.split(" ")

        for word in prompt_lst:
            if word.lower() not in ("what", "the", "is", "a", "of", "and",
                                    "in", "with", "it", "find", "at",
                                    "calculate"):
                if word.lower() == "replace":
                    stripped_prompt += "substitute "
                elif word == self.prompt[len(self.prompt) - 1]:
                    stripped_prompt += str(word)
                else:
                    stripped_prompt += str(word) + " "

        return stripped_prompt

    def _get_tokens_col(self, max_len_tks: int,
                        all_function_names_tks: list[list[int]]) \
            -> Generator[set[int], None, None]:
        '''Loops through each colum of the created matrix containing tokens.

        The function yields a set of token IDs representing the
        token at index 'i' of each function defintion string.
        '''
        i: int = 0
        allowed_tokens: list[int] = []

        while i < max_len_tks:
            allowed_tokens = []
            j: int = 0
            while j < len(all_function_names_tks):
                if i < len(all_function_names_tks[j]):
                    allowed_tokens.append(all_function_names_tks[j][i])
                j += 1
            i += 1
            yield set(allowed_tokens)

    def _token_match(self, prompt_logits: list[float],
                     col_tokens: set[int], all_function_names: list[str],
                     model: Any, gen_answer: str) -> list[float]:
        '''Filters out token IDs that do not correspond with the matching
        function names.

        The function compares the generated answer with the available function
        names, and tries find matches. when a match or multiple matches have
        been found, the corresponding token IDs will be generated.

        Lastly, it will compare the tokens of the current index with the
        corresponding function name tokens, filtering out the ones not
        belonging to the current index and leaving the tokens that will
        make up the next part of the function names.
        '''
        func_matches: list[str] = [name for name in all_function_names
                                   if gen_answer in name]

        token_match_ans: list[list[int]] = [torch_to_int(name, model)
                                            for name in func_matches]

        smallerp_allowed_tokens: list[int] = [token for token_col in col_tokens
                                              for lst in token_match_ans for
                                              token in lst
                                              if token_col == token]

        smallerp_allowed_logits = \
            create_allowed_logits(prompt_logits, smallerp_allowed_tokens, True)

        return smallerp_allowed_logits

    def _identical_match(self, all_function_names: list[str],
                         gen_answer: str) -> bool:
        '''Finds the identical match between generated answer and
        function names.'''

        for name in all_function_names:
            if gen_answer == name:
                return True
        return False

    def _model_input(self, stripped_prompt: str, all_function_info: list[str],
                     gen_answer: str) -> tuple[str] | Any:
        '''Feeds context prompts, clear behavioural instructions, to the LLM.

        When a regex-like function is ecountered, extra context is provided.
        '''
        examples: str = ""
        sign: int = 0

        if "fn" in gen_answer:
            gen_answer.replace("fn", "")

        for name in all_function_info:
            if "regex" in name.lower():
                sign = 1

        if sign == 1:
            examples = "The word 'substitute' or 'replace' is "\
                "important to find a regex-like prompt. "\
                "Examples of regex-like prompts might be: " \
                "- Replace 'dog' with NUMBERS in the sentence: "\
                "'the dog is sleeping'\n"

        model_input: tuple[str] | Any = (
                "You are a function calling assistant.",
                "Your task is function routing, not question answering."
                "Think of each function as a tool.",
                "Choose based on purpose and functionality.",
                "You must generate exactly one function "
                f"from the following list: {all_function_info}",
                "Pay attention to vocabulary overlap between prompt and "
                "function description. ",
                "Pay attention between overlap between first word of prompt "
                "and function name",
                examples,
                stripped_prompt,
                gen_answer,
            )

        return model_input

    def _get_param_name_type(self) -> list[list[str]]:
        '''Returns a list containig the parameters (names and data types)
        of 'function_name': the selected function to the given prompt.'''

        parameters: list[list[str]] = []

        for dct in self._function_definitions:
            if dct.get('name') == self.function_name:
                param_dict: Any = dct.get('parameters')
                for item, key in param_dict.items():
                    param_info: list[str] = []
                    param_info.append(item)
                    for data_type, value in param_dict[item].items():
                        param_info.append(value)
                        parameters.append(list(param_info))

        return parameters
