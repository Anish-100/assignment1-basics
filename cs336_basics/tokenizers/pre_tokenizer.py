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
