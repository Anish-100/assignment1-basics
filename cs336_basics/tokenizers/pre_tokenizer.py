from pathlib import Path
from collections import Counter
import regex as re
from collections.abc import Iterable

PAT = r"""'(?:[sdmt]|ll|ve|re)| ?\p{L}+| ?\p{N}+| ?[^\s\p{L}\p{N}]+|\s+(?!\S)|\s+"""


def pre_tokenize(words,special_tokens)-> Iterable:
    ''' Uses regex to pre-tokenize words and removes special tokens from the corpus'''
    pat2 = '|'.join([re.escape(x) for x in special_tokens])
    
    removed_special = re.split(pat2, words)
    filtered_text = []
    for chnk in removed_special:
        match_objects =  re.finditer(PAT,chnk)
        for i in match_objects:
            filtered_text.append(i.group())
    return filtered_text

def get_file_text(file_path:str)-> str:
    ''' Takes in a file path and a string results of all words'''
    with open(file_path, 'r') as f:
        text =  f.read()
    return text
