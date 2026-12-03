#!/bin/bash

WHITE='\033[1;97m'
RESET='\033[0m'
WHITE_I='\033[3;3;97m'
WHITE_S='\033[0;97m'
ORANGE='\033[1;2;91m'

header() {
    tput cup 0 0
    echo -e "\n"
    echo -e "\n"
    echo -e "\n"
    echo -e "${WHITE}      ░██████             ░██ ░██ ░███     ░███            ░███     ░███                       ░██                   "
    echo -e "${WHITE}     ░██   ░██            ░██ ░██ ░████   ░████            ░████   ░████                       ░██                   "
    echo -e "${WHITE}    ░██         ░██████   ░██ ░██ ░██░██ ░██░██  ░███████  ░██░██ ░██░██  ░██████   ░██    ░██ ░████████   ░███████  "
    echo -e "${WHITE}    ░██              ░██  ░██ ░██ ░██ ░████ ░██ ░██    ░██ ░██ ░████ ░██       ░██  ░██    ░██ ░██    ░██ ░██    ░██ "
    echo -e "${WHITE}    ░██         ░███████  ░██ ░██ ░██  ░██  ░██ ░█████████ ░██  ░██  ░██  ░███████  ░██    ░██ ░██    ░██ ░█████████ "
    echo -e "${WHITE}     ░██   ░██ ░██   ░██  ░██ ░██ ░██       ░██ ░██        ░██       ░██ ░██   ░██  ░██   ░███ ░███   ░██ ░██        "
    echo -e "${WHITE}      ░██████   ░█████░██ ░██ ░██ ░██       ░██  ░███████  ░██       ░██  ░█████░██  ░█████░██ ░██░█████   ░███████  "
    echo -e "${WHITE}                                                                                           ░██                       "
    echo -e "${WHITE}                                                                                     ░███████                     "
    echo -e "                                                                                                         by eschloss      "
    echo -e "\n"
    echo -e "${WHITE}☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰☰\n"
    echo -e "${WHITE}   To run program with customized paths:${RESET}"
	echo -e "${WHITE_I}     Flags can be used individually.\n${RESET}"
	echo -e "	${WHITE_I}      make run ${ORANGE}ARGS='--functions_definition path/to/file --input path/to/file" \
		"--output path/to/file'${RESET}${WHITE_S}\n"
    echo -e "\n"
}

clear
header

uv run python -m src $ARGS