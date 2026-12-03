import json


class JSONOutput():
    '''JSONOutput class processes the prompt, function name and
    extracted parameters received into a JSON string. Which then
    will be printed onto the terminal screen and written into the
    output file.
    '''
    def __init__(self, prompt: str, function_name: str,
                 extracted_parameters: list[list[str]]) -> None:
        '''Initalizes a new object and sets initial attributes.'''

        self._prompt: str = prompt
        self._function_name: str = function_name
        self._extracted_parameters: list[list[str]] = extracted_parameters

    def write_to_file(self) -> str:
        '''Creates a JSON string for output file and terminal printing.

        The function receives a dictionary containing the prompt,
        function name and its extracted parameters from '_create_dictionary'.

        Then the function will loop through the key, value pairs of this
        dictionary and will add tabs where neccesary (extra tabs for the JSON
        file) to create a more beautiful JSON compliable format for both
        terminal and file output.

        The string will then be printed to the screen, making it possible for
        the user to see the generated answer in real-time.
        '''

        dct: dict[str, str | dict[str, str | float]] = \
            self._create_dictionary()

        parameters: str = json.dumps(dct["parameters"])
        formatted: str = "\t{\n"
        print_version: str = "{\n"

        for key, value in dct.items():
            if key == "parameters":
                formatted += (f'\t\t"parameters": {parameters}\n')
                print_version += (f'\t"parameters": {parameters}\n')
            else:
                formatted += f"\t\t\"{key}\": \"{value}\",\n"
                print_version += f"\t\"{key}\": \"{value}\",\n"

        formatted += "\t}"
        print_version += "}"

        print(print_version)
        return formatted

    def _create_dictionary(self) -> dict[str, str | dict[str, str | float]]:
        '''Creates a python dictionary out of generated answers.

        The function name from FunctionCall,
        its belonging extracted parameters from ExtractParameters,
        and its prompt.

        If opening or closing quotes are found in the prompt, escape
        sequences will be added (_add_escape_sequence), to create
        a JSON compliable string.
        '''
        sep_dct: dict[str, str | dict[str, str | float]] = {}
        parameters_dict: dict[str, str | float] = {}

        for item in self._extracted_parameters:
            try:
                parameters_dict.update({item[0]: float(item[1])})
            except Exception:
                parameters_dict.update({item[0]: item[1]})

        if '"' or "\\" in self._prompt:
            self._prompt = self._add_escape_sequence(self._prompt)

        sep_dct.update({"prompt": self._prompt})
        sep_dct.update({"name": self._function_name})
        sep_dct.update({"parameters": parameters_dict})

        return sep_dct

    def _add_escape_sequence(self, prompt: str) -> str:
        '''Adds an backward slash before every opening an closing quote
        of the string representing prompt.
        '''
        new_str: str = ""

        for i in range(len(prompt) - 1):
            new_str += prompt[i]
            if prompt[i + 1] == '"' and i + 1 <= len(prompt) - 1:
                new_str += "\\"
            if prompt[i + 1] == '\\' and i + 1 <= len(prompt) - 1:
                new_str += "\\"

        return new_str
