import json

from .argument_parsing import CustomArgumentParser
from .function_call import FunctionCall
from .extract_parameters import ExtractParameters
from .output import JSONOutput
from .user_interface import info_display

from typing import Any
from importlib import import_module


try:
    llm_sdk: Any = import_module("llm_sdk")
except ImportError as e:
    print(e)
    exit(-1)
except KeyboardInterrupt:
    print("Have some patience.")
    exit(-1)


def main() -> None:
    '''The function that calls all other processes to create the
    correct repsonse relative to the prompt given.

    'model': Utility class wrapping a lightweight Hugging Face causal-LM
    for fast, low-memory experimentation.

    'parser': Appends additional arguments required to run the program and
    checks whether they are formatted correctly. Returns an object of these
    arguments.

    'prompts': parses the file containing the prompts. Returns a list of
    dictionaries containing this data.

    'functions_defs': parses the file containing functions and their
    accompanying information. Returns a list of dictionaries containing
    this data.

    First the inforamtion regarding the amount of prompts and functions
    will be displayed.

    'json_output' is a json string that will be written into the output file.

    The function will loop through all dictionaries in the list 'prompts',
    sending each key value for 'promp' to FunctionCall(). FunctionCall will
    return an object which holds the generation function name that offers the
    solution to the prompt, its description and the parameters belonging to
    that function.

    These instances will be passed to create an 'ExtractParameters' object,
    containing the instance 'extracted_parameters' which are the extracted
    parameters from the prompt.

    Subsequently, the data generated will be passed to JSONOutput() to create
    object that will return a JSON compatible string.

    Lastly this string will be written into the output file specified in file
    path in the command line arguments.'''

    model: Any = llm_sdk.Small_LLM_Model()

    parser: Any = CustomArgumentParser()

    prompts: list[dict[str, str | dict[str, str]]] = \
        parser.parse_arguments(parser.args.input, 0)
    function_defs: list[dict[str, str | dict[str, str]]] = \
        parser.parse_arguments(parser.args.functions_definition, 1)

    info_display(prompts, function_defs)

    json_output: str = "[\n"
    for i, prompt in enumerate(prompts):
        print("\n")
        for item, key in prompt.items():
            print(f"    prompt \033[95m{i + 1}\033[0;97m/{len(prompts)}: "
                  f"{key}\n")
            if item == "prompt":
                function_call: "FunctionCall" = \
                    FunctionCall(model, str(key), function_defs)
                extraction: "ExtractParameters" = \
                    ExtractParameters(function_call.parameters, str(key),
                                      function_call.function_name,
                                      function_call.function_description,
                                      model)
                output: "JSONOutput" = \
                    JSONOutput(str(key), function_call.function_name,
                               extraction.extracted_parameters)
                json_output += output.write_to_file()
                if i != len(prompts) - 1:
                    json_output += ",\n"
                print("\n")
                print("-"*145)

    json_output += "\n]"

    try:
        with open(parser.args.output, "w", encoding="utf-8") as file:
            file.write(json_output)
        json.load(open(parser.args.output))
        print("\n\033[1;92mData succesfully written to output file.\033[00m")
    except Exception:
        print("\033[91mFile not JSON compliable.\033[0;97m")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nProgram interrupted by user.")
    except Exception as e:
        print(e)
