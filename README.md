*This project has been created as part of the 42 curriculum by eschloss.*  

# CallMeMaybe - 42 Core Curriculum  

## Description 

In this project a function calling tool has been created that translates natural language prompts, the spoken language used organically in human speech, into structured function calls.  

When a question is prompted such as 'What is the sum of 40 and 2?', the solution should not return 42, but instead provide:  

- The function name:  <code> fn_add_numbers</code>  
- The arguments:  <code> {"a": 40, "b": 2}</code>  

The implementation must use **constrained decoding** — modifying the tokens *before* token selection — to guarantee 100% valid JSON output, ensuring a **near-perfect** reliability with a small language model provided by the subject (Qwen/Qwen3-0.6B, ~500M parameters). 

For each prompt the output will look similar to the following example:  

    {
        "prompt": "What is the sum of 40 and 2?",
        "name": "fn_add_numbers",
        "parameters": {"a": 40.0, "b": 2.0}
    }

## Algorithm Explanation  

The program is split up into three sections: parsing, the algorithm and the .json output file (over)writing.  

The algorithm itself consists three sections as well: the function name selection and generation, the parameter extraction and generation and lastly, the JSON-string formatting.  

### Constrained Decoding  

For both the function name selection and parameter extraction, constrained decoding has been put in use. For the JSON-string formatting the choice of creating the output by hand instead of the model has been made, more explanation on this can be found under ['Design Decisions'](#design-decisions).  

Language models generate text one token at a time. At each step, the model produces a probability distribution (logits) over all possible next tokens. Normally, you would pick the highest probability token from this pool of logits. **Constrained Decoding** intervenes in this process by modifying the logits *before* token selection:  

1. The model produces logits for all possible tokens;  
2. You identify which tokens would maintain a valid answer generation;  
3. The logits of invalid tokens (those breaking the correct response) will be set to negative infinity OR be removed from the list — either way, the invalid tokens will be unreachable.  
4. The token with the highest probability (logit) is selected and appended to the answer. 

  
In addition I have added the following features to guide the model towards the correct answer generation:  
- **'end_token'**: In the list of 'allowed tokens' or 'valid tokens' an 'end_token' has been added. This token serves as a signal from the model that the generation has come to and end, and as an indication for the program to move on to the next step (i.e. next parameter);  

- **context prompts**: a technique where you provide the model with relevant background information, specific instructions, tone and objectives within your prompt. By doing so the model is being guided which tokens should get a higher probability for example, by giving them more attention in the prompts for instance.  

### Two-Pass Generation  

The pipeline runs two constrained generation passes per prompt:  

#### Pass 1: Function selection  
- A list of allowed tokens is constructed out of all available function names, the first token selection always corresponds with the first token of all function names, the second selection with the second token of all function names, and so on;  
- A context prompt is constructed listing all available functions, their descriptions and the initial natural language prompt given;  
- The human-readable string of the generated token is being compared to the function names, once a match (or multiple) has been found, the pool of allowed tokens consists only of these function names.  

#### Pass 2: Parameter Exraction  
- Based on the function chosen, the accompanying parameter names and types will be passed on;  
- A context prompt is constructed that contains the parameter name and type, the natural language prompt and in some cases examples of what a parameter might look like;  
- Each parameter is extracted individually, moving on to the next once the complete argument has been found;    


### Design Decisions  

- **Constrained decoding implementation**:    

First and foremost I would like to say that the 'Qwen/Qwen3-0.6B' model is somwhat difficult to work with. 

When it comes to extracting simple strings such as 'Greet John' -> string parameter: 'John' or small numbers from a prompt, the model works fine. However when you arrive at bigger numbers (above 1000), the model starts showing difficulties (while using constrained decoding!), and when trying to solve a 'regex-like' prompt the model is simply not trained enough.  

Therefore (and because of time constraints) I had to make a decision: I choose to create a function that formats the JSON-string by itself rather than using the model. I would like to say that this does not mean I have not learned anything or performed the project incorrectly (I have implemented this method for most of the project) regarding the guidance of language models, on the contrary: the project has increased my curiousity towards the inner-workings of language models and neural networks. 

- **User interaction**:  

I have decided to let the user have a say in the creation of the output file. When no file exists, the user can choose for the default file to be created: 'function_calling_results.json' or to give the file a customized name.  

- **Pydantic validation**:  
All data structures use pydantic.BaseModel for automatic validation, clear error messages, and type safety.


### Performance Analysis  

|          **Metric**         | **Target**                   |       **Achieved**               |  
|-----------------------------|------------------------------|----------------------------------|  
| Function selection accuracy | 100%                         | LLM semantic & constraint        |   
| Argument type correctness   | 90%+                         | LLM semantic & prompts stripping |   
| Valid JSON                  | 100%                         | Schema enforcement               |  
| Speed                       | < 5 min for all prompts      | ~2-10 sec/prompt on CPU          | 

### Testing Strategy  

- **Edge case prompts**: empty strings, very large numbers, names with spaces, ambiguous descriptions;  
- **Schema edge cases**: functions with no parameters, boolean parameters, integer vs number distinction;  
- **Malformed input files**: invalid JSON, missing keys, extra keys, wrong type.  

## Instructions  

### Requirements 

- Python 3.10+  
- uv package manager  
- llm_sdk package (must be placed in the same directory as src/)  

### Installation  

    # Clone the repository and enter the project directory
    git clone <repo_url>
    cd call-me-maybe

    # Install dependencies
    uv sync

### Running  

    # Default paths
    uv run python -m src

    # Custom paths
    uv run python -m src \
    '--functions_definition data/input/functions_definition.json \
    --input data/input/function_calling_tests.json \
    --output data/output/function_calls.json'  

    # Makefile  
    make run ARGS='--functions_definition path/to/file --input path/to/file --output path/to/file' 

#### Make file  

    # Make file targets  
    make help


### Example Usage  

**Input** function_calling_tests.json:  

    [
        {"prompt": "What is the sum of 2 and 3?"},
        {"prompt": "Greet shrek"},
        {"prompt": "Reverse the string 'hello'"}
    ]  


**Input** functions_definition.json:  

    [
        {
            "name": "fn_add_numbers",
            "description": "Add two numbers together and return their sum.",
            "parameters": {"a": {"type": "number"}, "b": {"type": "number"}},
            "returns": {"type": "number"}
        },
        {
            "name": "fn_greet",
            "description": "Generate a greeting message for a person by name.",
            "parameters": {"name": {"type": "string"}},
            "returns": {"type": "string"}
        },
        {
            "name": "fn_reverse_string",
            "description": "Reverse a string and return the reversed result.",
            "parameters": {"s": {"type": "string"}},
            "returns": {"type": "string"}
        }
    ]  

**Output** function_calls.json:  

    [
        {
            "prompt": "What is the sum of 2 and 3?",
            "name": "fn_add_numbers",
            "parameters": {"a": 2.0, "b": 3.0}
        },
        {
            "prompt": "Greet shrek",
            "name": "fn_greet",
            "parameters": {"name": "shrek"}
        },
        {
            "prompt": "Reverse the string 'hello'",
            "name": "fn_reverse_string",
            "parameters": {"s": "hello"}
        }
    ]  

## Project Review  

### Challenges Faced  

1. **Type coercion**: The subject specification requires number parameters to be float. A post-processing step coerces all values to their schema types after parsing.  
3. **Context prompting**: The model can respond differently even when the prompt differs by one word or character; this was a tedious process.  
2. **Model initialisation overhead**: Qwen3-0.6B requires a few seconds to load. The model is loaded once and reused for all prompts.  

## Resources  

- [Using Python environments](https://docs.astral.sh/uv/pip/environments/)  
- [Pip vs Pipx: Complete Guide to Python Package Management](https://betterstack.com/community/guides/scaling-python/pip-vs-pipx/)  
- [Python UV: The Ultimate Guide to the Fastest Python Package Manager](https://www.datacamp.com/tutorial/python-uv)  
- [Usage of __main__.py in Python](https://www.geeksforgeeks.org/python/usage-of-__main__-py-in-python/)  
- [The `__main__.py` File: The Front Door to Your Python Package](https://hrekov.com/blog/the-main-py-file)  
- [Managing dependencies](https://docs.astral.sh/uv/concepts/projects/dependencies/#dependency-sources)  
- [JSON with Python](https://www.geeksforgeeks.org/python/json-with-python/)  
- [What Is Rich? Terminal Formatting Explained](https://pythonresources.com/guides/what-is-rich/)  
- [What is an LLM (large language model)?](https://cube.nl/en/knowledge-base/llm)  
- [Function calling in LLMs](https://www.geeksforgeeks.org/artificial-intelligence/function-calling-in-llms/)  
- [Constrained Decoding](https://mbrenndoerfer.com/writing/constrained-decoding-structured-llm-output)  
- [What Is DSPy? How It Works, Use Cases, and Resources](https://www.datacamp.com/blog/dspy-introduction)  
- [Qwen3: Think Deeper, Act Faster](https://qwen.ai/blog?id=qwen3)  
- [What is NLP (natural language processing)?](https://www.ibm.com/think/topics/natural-language-processing)  
- [Command-Line Option and Argument Parsing using argparse in Python](https://www.geeksforgeeks.org/python/command-line-option-and-argument-parsing-using-argparse-in-python/)  
- [Argparse Tutorial](https://docs.python.org/3/howto/argparse.html)  
- [Python os Module](https://www.w3schools.com/python/module_os.asp)  
- [LLM Parameters](https://www.geeksforgeeks.org/artificial-intelligence/what-are-llm-parameters/)  
- [Key concepts](https://developers.openai.com/api/docs/concepts#tokens)  
- [From Tokens to Token IDs](https://blog.zakaria.lu/from-tokens-to-token-ids)  
- [Writing to file in Python](https://www.geeksforgeeks.org/python/writing-to-file-in-python/)  
- [How to print to stderr and stdout in Python?](https://www.geeksforgeeks.org/python/how-to-print-to-stderr-and-stdout-in-python/)  
- [Create A File If Not Exists In Python](https://www.geeksforgeeks.org/python/create-a-file-if-not-exists-in-python/)  
- [What is the difference between constrained decoding and function calling for structured LLM output?](https://nhimg.org/faq/what-is-the-difference-between-constrained-decoding-and-function-calling-for-str/)  
- [Constrained Decoding (SCD) Explained](https://www.emergentmind.com/topics/constrained-decoding-scd)  
- [GitHub lz811](https://github.com/lz811/CallMeMaybe-42/blob/main/final/src/__main__.py)  
- [NLP vs. LLM](https://www.geeksforgeeks.org/nlp/nlp-vs-llm/)  
- [Vector Basics](https://vectorwiki.com/math/vectors-basics)  
- [Neural Network Weights: A Comprehensive Guide](https://www.coursera.org/articles/neural-network-weights)  
- [Training Neural Networks: the Backpropagation Algorithm](https://codesignal.com/learn/courses/training-neural-networks-the-backpropagation-algorithm/lessons/updating-weights-with-stochastic-gradient-descent-sgd)  
- [Why Do We Need Non-Linearity in Neural Networks?](https://beingneuron.com/why-do-we-need-non-linearity-in-neural-networks/)  
- [Learning About LLMs — Embeddings (1): How Does a Token Get Meaning?](https://medium.com/@aayoo/learning-about-llms-embeddings-1-how-does-a-token-get-meaning-00ed011b487a)  
- [Is a LLM just a neural network?](https://wpseoai.com/blog/is-llm-just-a-neural-network/)  
- [Neural networks: Activation functions](https://developers.google.com/machine-learning/crash-course/neural-networks/activation-functions)  
- [Logistic function](https://en.wikipedia.org/wiki/Logistic_function)  
- [From Machine Learning to Deep Learning](https://apxml.com/courses/introduction-to-deep-learning/chapter-1-neural-network-foundations/ml-to-dl-transition)  
- [Schemas](https://llm.datasette.io/en/stable/schemas.html)  
- [What Is Parameter Extraction?](https://inferensys.com/glossary/context-engineering-and-prompt-architecture/function-calling-instructions/parameter-extraction)  
- [How To Significantly Enhance LLMs by Leveraging Context Engineering](https://towardsdatascience.com/how-to-significantly-enhance-llms-by-leveraging-context-engineering-2/)  
- [Extract substring with regular expression in Python [duplicate]](https://stackoverflow.com/questions/56543478/extract-substring-with-regular-expression-in-python)  
- [Constrained Decoding](https://deepwiki.com/lamalab-org/matextract-book/4.2-constrained-decoding)  
- [Constrained Decoding](https://aiunderstanding.org/learn/constrained-decoding)  
- [Qwen](https://qwen.readthedocs.io/en/latest/getting_started/concepts.html)  
- [How to Write JSON Data to a File in Python](https://pythonguides.com/write-json-data-to-a-file-in-python/)  
- [How to Use the map() Function in Python](https://pythonguides.com/map-function-in-python/)  
- [How do I get a list of all the ASCII characters using Python?](https://stackoverflow.com/questions/5891453/how-do-i-get-a-list-of-all-the-ascii-characters-using-python)  
- [Contextual Prompting](https://www.geeksforgeeks.org/artificial-intelligence/contextual-prompting/)  
- [Create a Directory in Python](https://www.geeksforgeeks.org/python/create-a-directory-in-python/)  
- [Natural language](https://en.wikipedia.org/wiki/Natural_language)  
- [How to link to part of the same document in Markdown?](https://stackoverflow.com/questions/2822089/how-to-link-to-part-of-the-same-document-in-markdown)  
- [How to Use Alternate Screen in Bash Scripts to Restore Terminal Content on Linux](https://linuxvox.com/blog/using-the-alternate-screen-in-a-bash-script/)  
- [Menu Bash Scripting Tutorial for Beginners](https://linuxconfig.org/bash-scripting-tutorial-for-beginners)  

### AI Usage

CoPilot has been used to explain concepts such as uv package management, context prompts, regex patterns and bash scripting. 
It has been used as a learner tool and support during the development of this project.  

All code has been written by a human and I take full responsibility for it.  