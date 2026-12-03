
def info_display(prompts: list[dict[str, str | dict[str, str]]],
                 function_defs: list[dict[str, str | dict[str, str]]]) -> None:
    '''Displays the amount of prompts and available functions.'''

    nb_p = str(len(prompts))
    nb_f = str(len(function_defs))
    i_p = nb_p + " prompt(s) provided"
    i_f = nb_f + " function(s) provided"

    print("\n")
    print("═"*145)
    print(i_p.center(30, " "))
    print(i_f.center(28, " "))
    print("═"*145)
