import argparse
import os
import sys
import json

from pydantic import (BaseModel, ValidationError,
                      Field, model_validator)
from pathlib import Path


# ------------------------------------------------------- SCHEMA VALIDATION

class Type(BaseModel):
    '''Public class to validate dictionary within dictionary
    representing parameters.'''
    param_type: str = Field(alias="type")

    @model_validator(mode='after')
    def type_check(self) -> "Type":
        if self.param_type.lower() not in ("number", "int", "integer",
                                           "float", "string", "boolean",
                                           "bool", "array", "list",
                                           "dict", "dictionary", "object"):
            raise ValueError()
        return self


class FunctionDefinitionFormat(BaseModel):
    '''Public class to validate function defintions dictionary.'''

    name: str = Field(min_length=1)
    description: str = Field(min_length=1)
    parameters: dict[str, Type] = Field(min_length=1)
    returns: Type


class PromptFormat(BaseModel):
    '''Public class to validate prompt dictionary.'''
    prompt: str = Field(min_length=6)


# ------------------------------------------------- GLOBAL VARS(file paths)

# default
DEFAULT_FUNC_DEF: str = "./data/input/functions_definition.json"
DEFAULT_INPUT: str = "./data/input/function_calling_tests.json"
DEFAULT_OUTPUT: str = "./data/output/function_calling_results.json"


class CustomArgumentParser():
    '''CustomArgumentParser class receives the arguments from the command-
    line and checks if they are valid: valid file paths, existing files.
    If the argument does not contain a valid file path, the program will
    be terminated, if an output file is missing, is given the choice to
    create a new one.
    '''
    def __init__(self) -> None:
        '''Appends additional arguments required to run the program.

        This function creates an object from CustomArgumentParses,
        which contains an error message when the argument presents
        invalid, that inherits from ArgumentParse. ArgumentParser
        is an object for parsing command line strings into Python
        objects.

        --function_definition:
            argument representing path to input file containing
            function definition in JSON format.

        --input:
            argument representing path to input file containing
            natural language prompts in JSON format.

        --output:
            argument representing path to output file containing
            the solution of the process in JSON format.
        '''
        parser: argparse.ArgumentParser = \
            argparse.ArgumentParser(description='Get path to input data,'
                                    'function calls and path to write'
                                    'output to.')

        parser.add_argument(
            "--functions_definition",
            type=self._check_valid_path,
            default=DEFAULT_FUNC_DEF,
            help=(
                f"Path to input file containing prompts in JSON format."
                f"(default: {DEFAULT_FUNC_DEF})"
            ),
        )

        parser.add_argument(
            "--input",
            type=self._check_valid_path,
            default=DEFAULT_INPUT,
            help=(
                f"Path to input file containing prompts in JSON format."
                f"(default: {DEFAULT_INPUT})"
            ),
        )

        parser.add_argument(
            "--output",
            type=self._check_valid_path,
            default=DEFAULT_OUTPUT,
            help=(
                f"Path to input file containing prompts in JSON format."
                f"(default: {DEFAULT_OUTPUT})"
            ),
        )

        self.args = parser.parse_args()

    def parse_arguments(self, file_path: str, input: bool) \
            -> list[dict[str, str | dict[str, str]]]:
        '''Converts a file containing JSON formatting into a python dictionary.

        The function receives a string representing the file path, it will
        check if the file that the path leads to, contains valid JSON
        formatting, returning a python dictionary.

        Then it will check whether the contents of the dictionary is valid,
        specifying where in the file the error can be found.
        '''
        with open(file_path, "r") as data_file:
            file_content: str = data_file.read()
            try:
                data_dct: list[dict[str, str | dict[str, str]]] = \
                    json.loads(file_content)
                self._check_dict_content(data_dct, input)
            except (json.JSONDecodeError) as e:
                sys.exit(f"\nInvalid JSON format: {e}")
            except ValidationError as e:
                if input:
                    print("\nFunctions definitions file formatting error.\n")
                else:
                    print("\nPrompt file formatting error.\n")
                for error in e.errors():
                    msg: str = f"Field: '{'.'.join(map(str, error['loc']))}' "\
                               f"{''.join(error['type'])}\n" \
                               f"Error: {error['msg']}\n"
                    sys.exit(msg)

        return data_dct

    def _check_dict_content(self, data_dct:
                            list[dict[str, str | dict[str, str]]],
                            input: bool) -> None:
        '''Checks contents of prompt and functions definitons dictionaries.'''

        if input:
            for item in data_dct:
                FunctionDefinitionFormat.model_validate(item)
        else:
            for item in data_dct:
                PromptFormat.model_validate(item)

    def _check_valid_path(self, file_path: str) -> str:
        '''
        Checks if the path (str) provided contains an existing file.

        The function checks is the string provided, which represents a path,
        contains an existing file.

        Return Value:
            str: path to file
            or
            ArgumentTypeError will be raised.
        '''
        if not os.path.isfile(file_path):
            if DEFAULT_OUTPUT in file_path:
                self._create_output_file(f"\n'{file_path}' is not a "
                                         "valid file path.")
            else:
                sys.exit(f"\n'{file_path}' is not a valid file path.")
        return file_path

    def _create_output_file(self, err_msg: str) -> None:
        '''Creates output file based on user input.

        This function gives the user the power to create an
        output file 'function_calling_results' when it does not
        exist yet, or create a file with a chosen name.

            user input 'Yes':
                option 'Default' or 'New', leading to
                creation of new file.

            user input 'No':
                file will not be created, program
                terminates.

            user input other:
                question will be prompted again.
        '''
        print(err_msg, "\n")
        ans: str = input("Would you like to create an output file? Y/n ")
        while True:
            if ans.lower().startswith("y"):
                self._yes_answer()
                return
            elif ans.lower().startswith("n"):
                sys.exit("No output file created. Program has been "
                         "terminated.")
            else:
                print("Choose either 'Y/Yes' or 'N/No'.")

    def _yes_answer(self) -> None:
        '''Asks the user if they would like to create the default
        file or a file with a chosen name as the output file for the
        json string containing the prompt, chosen function and its extrac-
        ted paremeters.

        If none of these options are choses the program will be terminated.
        '''

        directory: str = "./data/output"
        ans2: str = input("Would you like to create the default output file "
                          "or a new file? D/N ")

        if ans2.lower().startswith("d"):
            os.makedirs(directory, exist_ok=True)
            with open(DEFAULT_OUTPUT, "x"):
                print("'function_calling_results.json' been created. "
                      "Program continues.",
                      file=sys.stderr)
            return
        elif ans2.lower().startswith("n"):
            os.makedirs(directory, exist_ok=True)
            self._create_custom_file()
        else:
            print("Choose either 'D'or 'N'.")

    def _create_custom_file(self) -> None:
        '''Creates a customized output file and checks for a .json suffix.'''

        while True:
            new_file = input("Enter new file name (when left empty, "
                             "the program stops): ")
            if Path(new_file).suffix != ".json":
                if new_file == "":
                    sys.exit("Program has been terminated.")
                else:
                    print("Make sure the file name ends with a"
                          "'.json. suffix.")
                    continue
            elif Path(new_file).suffix == ".json":
                with open(f"./data/output/{new_file}.txt", "x"):
                    print(f"'{new_file}' has been created. Program continues.",
                          file=sys.stderr)
                return
