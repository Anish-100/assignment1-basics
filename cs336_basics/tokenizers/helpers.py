from pathlib import Path
from collections import Counter
import regex as re
from collections.abc import Iterable

PAT = r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""


def pre_tokenize(words)-> Iterable:
    ''' Uses regex to pre-tokenize words'''
    return re.finditer(PAT, words)


def get_file_text(file_path:str)-> str:
    ''' Takes in a file path and a string results of all words'''
    with open(file_path, 'r') as f:
        text =  f.read()
    return text


def get_counter_from_file_path(file_path)->Counter:
    ''' Takes in a raw scanner object obtained from doing re.finditer() and replaces 
    returns all the text it gets from it. '''

    raw_text = (get_file_text(file_path))
    filtered_text = pre_tokenize(raw_text)
    text_list = []
    for i in filtered_text:
        text_list.append(i.group())
    return (Counter(text_list))