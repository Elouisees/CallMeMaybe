import re

from .logits_management import (get_logits_string,
                                create_allowed_logits,
                                torch_to_int)
from typing import Any


class ExtractParameters():
    '''ExtractParameters class extracts the parameters that belong to
    the function that has been generated in FunctionCall from the
    given prompt.
    '''
    def __init__(self, parameters: list[list[str]], prompt: str,
                 function_name: str, function_description: str,
                 model: Any) -> None:
        '''Initalizes a new object and sets initial attributes.'''

        self._parameters: list[list[str]] = parameters
        self._prompt: str = prompt.replace("?", "")
        self._function_name: str = function_name
        self._function_description: str = function_description
        self._model = model
        self._end_token: int = torch_to_int("\n", self._model)[0]
        self._prompt_tokens: list[int] = torch_to_int(self._prompt,
                                                      self._model)
        self.extracted_parameters: list[list[str]] = self.extract_parameters()

    def extract_parameters(self) -> list[list[str]]:
        '''Receives the parameters (names and data types) of the
        function that has been chosen for the given prompt and will extract
        these parameters from said prompt.

        If the function chosen corresponds with
        'fn_substitute_string_with_regex', a different parameter extration
        method will be applied.

        The function loops through each parameter one by one in the
        outer loop and moves on to the next parameter once the answer
        has been fully generated within the inner loop.

        The inner loops uses the tokens that can be found within the prompt
        to extract a parameter. The generation will stop once the
        '_end_token: \n' has been chosen. This token will only be added to
        the list of prompt tokens AFTER the first iteration to secure a token
        will be selected.

        To create 'accurate' logits context prompts will be used to create
        logits, these logits will be filtered out so only the remaining logits,
        representing the prompt tokens, will remain.

        The function will then choose max(logit) and find the corresponding
        token, which will be decoded into a human-readable string.

        Once _end_token has been selected, the parameter name (parameter[0])
        and generated answer will be made into a tuple and added to a list
        (extracted_parameters). The inner loop wil break, and move on to the
        next parameter OR return the list of tuples containing the parameter
        names and corresponding extracted parameter.
        '''
        extracted_parameters: list[list[str]] = []
        iteration: bool = False

        if self._function_name == "fn_substitute_string_with_regex":
            return self._get_regex()
        else:

            for i, parameter in enumerate(self._parameters):

                self._prompt_tokens = self._prompt_tokens + [self._end_token]

                answer: str = ""
                j: int = 0
                while True:

                    if j == 0:
                        iteration = True
                        self._prompt_tokens.remove(198)
                    else:
                        iteration = False
                        if 198 not in self._prompt_tokens:
                            self._prompt_tokens += [self._end_token]

                    model_context: tuple[str] | Any = \
                        self._model_input(parameter, self._prompt, answer,
                                          iteration)
                    prompt_logits: list[float] = \
                        get_logits_string(model_context, self._model)
                    allowed_logits: list[float] = \
                        create_allowed_logits(prompt_logits,
                                              self._prompt_tokens, False)
                    index_nxt_logit: int = \
                        prompt_logits.index(max(allowed_logits))
                    nxt_token: str = self._model.decode(index_nxt_logit)

                    if index_nxt_logit != 198:
                        self._prompt_tokens.remove(index_nxt_logit)
                    if nxt_token != "\n":
                        answer += nxt_token
                    if nxt_token == "\n":
                        if parameter[1] == "string":
                            answer = answer.strip()
                        lst = [parameter[0], answer]
                        extracted_parameters.append(lst)
                        break

                    j += 1

        return extracted_parameters

    def _get_regex(self) -> list[list[str]]:
        '''Receives the parameters (names and data types) of the
        function 'fn_substitute_string_with_regex' and will extract
        these parameters from the given prompt.

        If the corresponding prompt contains the word 'substitute',
        a different parameter extration method will be applied.

        The function will loop through the parameters one by one.

        When the parameter name equals 'source_string' a method that
        locates the tokens representing the string that serves as the
        basis for transformation, will be located.

        When the parameter name equals 'regex', tokens representing a word
        that specifies the pattern that should be found and transformed
        within 'source_string', will be located.

        When the parameter name equals 'replacement', tokens representing a
        word that specifies a pattern 'regex' should be substituted with.

        '_end_token' will be added to the list, so the model can choose a
        token representing the end of a parameter extraction.

        Then an answer will generated through the tokens by calling
        '_gen_asnwer()'.

        If the answer is not empty and _end_token has been selected,
        the parameter name (parameter[0]) and generated answer will be
        made into a tuple and added to a list (extracted_parameters).

        If the parameter name equals 'regex' the word generated in answer
        will be used to generate the actual regex pattern and thus the method
        '_find_regex_pattern' will be called, before repeating the same process
        as other parameters.
        '''

        extracted_parameters: list[list[str]] = []
        prompt: str = self._prompt

        if "substitute" in self._prompt.lower():
            return self._get_another()
        else:
            for i, parameter in enumerate(self._parameters):
                answer: str = ""
                while True:
                    if parameter[0] == "source_string":
                        self._prompt_tokens = self._find_substr() \
                            + [self._end_token]
                    elif parameter[0] == "regex":
                        self._prompt_tokens = self._find_regex_word() \
                            + [self._end_token]
                    elif parameter[0] == "replacement":
                        self._prompt_tokens = self._get_replacement(prompt)

                    answer = self._gen_answer(self._prompt_tokens)

                    if answer:
                        if parameter[1] == "string":
                            answer = answer.strip()
                        if parameter[0] == "regex":
                            answer = self._find_regex_pattern(answer)
                        lst = [parameter[0], answer]
                        extracted_parameters.append(lst)
                        prompt = prompt.replace(answer, "")
                        break

        return extracted_parameters

    def _get_another(self) -> list[list[str]]:
        '''The function finds all substrings that start with
        an opening quote and end with a closing quote wihtin
        the prompt and stores them in a list. From this the list,
        the substring corresponding to one of the parameter names:
        'source_string', 'regex' or 'replacement' will be selected.

        Once the substring has been selected. the parameter name
        (parameter[0]) and generated answer will be made into a tuple
        and added to a list (extracted_parameters).

        For regex, the generated answer will be conmpleted after going
        through the process of '_find_regex_pattern'.
        '''
        extracted_parameters: list[list[str]] = []
        substr: list[str] = re.findall('\'(.*?)\'', self._prompt)
        answer: str = ""

        for i, parameter in enumerate(self._parameters):
            if parameter[0] == "source_string":
                answer = substr[2]
            elif parameter[0] == "regex":
                answer = self._find_regex_pattern(substr[0])
            elif parameter[0] == "replacement":
                answer = substr[1]

            lst = [parameter[0], answer]
            extracted_parameters.append(lst)

        return extracted_parameters

    def _gen_answer(self, prompt_tokens: list[int]) -> str:
        '''Loops through the tokens received. It then decodes them,
        unless it is equal to token '198' (end_token: '\n'), into
        human-readable strings, before appending to string 'answer'.
        '''
        answer: str = ""

        for token in prompt_tokens:
            if token != 198:
                answer += self._model.decode(token)

        return answer

    def _find_regex_pattern(self, word: str) -> str:
        '''Generates a regex pattern corresponding to the word provided.

        The function follows the same principal as the inner loop of the
        'extract_parameters' method. However the tokens provided are chosen
        based on the contents of the word.

        When the word is not equal to 'numbers' or 'vowels', a token list
        representing printable ascii characters will be created.

        _end_token ('\n') signifying the end of a parameter generation,
        will be added AFTER the first and second iteration to secure a
        non-empty extraction.

        The allowed_tokens list, will be shortened by removing the tokens
        that already have been chosen to create a smaller pool for the model
        to choose from.

        The function will then choose max(logit) and find the corresponding
        token, which will be decoded into a human-readable string. Once the
        end token has been selected, the loop breaks and the generated regex
        pattern gets returned.
        '''
        allowed_tokens: list[int] = []
        ascii_str: str = ("abcdefghijklmnopqrstuvwxyz\
                          ABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789\
                          !@#$%^&*()[]+=_-/\\~")
        answer: str = ""
        prev_tkn: list[int] = []
        i: int = 0
        while True:
            model_context: tuple[str] | Any = self._regex_context(word, answer)
            prompt_logits: list[float] = get_logits_string(model_context,
                                                           self._model)

            if i == 0:
                if word.lower() != "vowels":
                    allowed_tokens = torch_to_int("\\", self._model)
                else:
                    allowed_tokens = torch_to_int("[", self._model)
            else:
                if word.lower() == "numbers":
                    allowed_tokens = torch_to_int("d+", self._model)
                elif word.lower() == "vowels":
                    allowed_tokens = torch_to_int("aeiou", self._model)
                else:
                    allowed_tokens = []
                    tmp: list[int] = torch_to_int(ascii_str, self._model)
                    for item in tmp:
                        allowed_tokens.append(item)

            allowed_tokens = self._remove_tokens(allowed_tokens, prev_tkn)

            if i > 1:
                allowed_tokens = allowed_tokens + [self._end_token]

            allowed_logits: list[float] = create_allowed_logits(prompt_logits,
                                                                allowed_tokens,
                                                                False)
            index_nxt_logit: int = prompt_logits.index(max(allowed_logits))
            nxt_token: str = self._model.decode(index_nxt_logit)

            if index_nxt_logit != 198:
                prev_tkn.append(index_nxt_logit)
            if nxt_token != "\n":
                answer += nxt_token
            if nxt_token == "\n":
                break

            i += 1

        if answer[0] == "[":
            answer += "]"

        return answer

    def _remove_tokens(self, allowed_tokens: list[int],
                       used_tokens: list[int]) -> list[int]:
        '''Loops trough a list of chosen tokens and removes these from
        allowed tokens.'''

        cpy_allowed_tokens = allowed_tokens.copy()

        if used_tokens:
            for item in set(used_tokens):
                if item in cpy_allowed_tokens:
                    if item != 198:
                        allowed_tokens.remove(item)

        return allowed_tokens

    def _regex_context(self, word: str, answer: str) -> tuple[str] | Any:
        '''Returns a string containing context prompts (directions
        that guide the model during its logits generation) based on
        the word specifying the regex pattern. Depending on the word
        different examples and matches will be given.
        '''

        extra_info: str = ""

        if word.lower() == "vowels":
            extra_info += (
                "Pattern: [aeiou] "
                "Matches: a, e, i, o, u ."
            )
        elif word.lower() == "numbers":
            extra_info += (
                "Choose token '67' "
                "Pattern: \\d+ "
                "Matches: \\, d, +"
            )
        elif word.lower() == "asteriks":
            extra_info += (
                "Pattern: \\*+"
                "Matches: \\, *, +"
            )
        else:
            extra_info += (
                "Examples of a regex pattern are:"
                "Pattern: \\bcat\\b"
                "Matches: \\, b, cat"
                "Choose token '198' when the pattern is complete."
            )

        model_input: tuple[str] | Any = (
                "Generate a regex that matches: "
                f"Regex pattern description: find {word} "
                f"Valid answers: {extra_info} "
                "Copy the examples given word for word. "
                f"Generated answer so far: {answer} ."
        )

        return model_input

    def _get_replacement(self, new_prompt: str) -> list[int]:
        '''Finds the word after 'with' that reprents the replacment
        of the regex pattern in the source string.'''

        new_prompt_lst: list[str] = new_prompt.split(" ")

        return torch_to_int(new_prompt_lst[len(new_prompt_lst) - 1],
                            self._model)

    def _find_regex_word(self) -> list[int]:
        '''Finds the word after 'replace all' which indicates the word
        representing the regex pattern.
        '''
        new_prompt: str = self._prompt.replace("Replace all ", "")
        new_prompt_lst: list[str] = new_prompt.split(" ")

        return torch_to_int(new_prompt_lst[0], self._model)

    def _find_substr(self) -> list[int]:
        '''Finds all substrings containing opening and closing quotations,
        and the characters in between.

        If the list is not empty, tokens representing these sub strings are
        created and returned.

        If the list is empty, an error will be raises, telling the user to
        add opening and closing quotations to specify the target strings.
        '''
        allowed_tokens: list[int] = []

        result: list[str] = re.findall('\'(.*?)\'', self._prompt)
        result_2: list[str] = re.findall('"(.*?)"', self._prompt)
        if result_2:
            for item in result_2:
                result.append(item)

        if not result:
            raise ValueError("The source string(s) within the prompt that "
                             "has been assigned 'fn_substitute_string_with_"
                             "regex'is missing opening and/or closing quotes.")

        for substr in result:
            tmp: list[int] = []
            tmp = torch_to_int(substr, self._model)
            for nb in tmp:
                allowed_tokens.append(nb)

        return allowed_tokens

    def _model_input(self, parameter: list[str], prompt: str,
                     param_so_far: str, iteration: bool)\
            -> tuple[str, str, str, str, str]:
        '''Returns a string containing context prompts (directions that
        guide the model during its logits generation). Based on whether
        'iteration' is truth or false: truth being iteration == 0 and
        false being iteration > 0, information regarding whether
        _end_token '198' should be chosen will be added to the prompt.
        '''

        break_point: str = ""

        if iteration:
            break_point = "Do not choose token '198'."
        else:
            break_point = "Only choose token '198' when you've generated " \
                "a singular parameter."

        full_prompt: tuple[str, str, str, str, str] = (
            "You are extracting parameters.",
            f"For function '{self._function_name}': "
            f"{self._function_description}",
            f"extract a parameter '{parameter[0]}' with type "
            f"'{parameter[1]}', "
            f"User prompt: '{prompt}'.",
            f"{break_point}",
            f"Generated parameter so far: {param_so_far}"
        )

        return full_prompt
