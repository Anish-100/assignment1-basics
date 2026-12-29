from cs336_basics.tokenizers.pre_tokenizer import pre_tokenize, get_file_text
from collections import Counter



def replace_most_common_byte(most_common_byte_pair, words:dict[bytes], special_tokens = set()):
    ''' Replaces the most common pair with a new byte_pair '''
    if most_common_byte_pair in special_tokens:
        return words
    new_byte_words = Counter()
    if most_common_byte_pair is None:
        return None
    most_common_byte_text = b''.join(most_common_byte_pair)
    for tup_byte_word in words:
        new_byte_list = []
        len_n = len(tup_byte_word)
        i = 0
        while i < len_n:
            # special case if final character is not part of most_common_byte_pair
            if tup_byte_word[i:i+2] == most_common_byte_pair and i != len_n-1 :
                new_byte_list.append(most_common_byte_text)
                i+=2
            else:
                new_byte_list.append(tup_byte_word[i])
                i+=1
        new_tup_byte_word = tuple(new_byte_list)
        new_byte_words[new_tup_byte_word] +=  words[tup_byte_word] 
    
    return new_byte_words


def get_byte_pair_map(bytes_map,special_toks=set()):
    ''' Converts a tuple of bytes into a tuple of byte-pairs'''
    byte_pair_map = Counter()
    for byte_word in bytes_map.keys():
        if byte_word in special_toks: 
            continue
        freq = bytes_map[byte_word]
        for i in range(len(byte_word)):
            if i != len(byte_word)-1:
                byte_pair = byte_word[i:i+2]
                byte_pair_map[byte_pair]+=freq
    return byte_pair_map


def take_most_freq_byte(byte_pair_map, special_tokens):
    ''' Finds the most common byte-pair and removes it from the dictionary'''
    max_val = None
    max_key = None
    for tok in special_tokens:
        byte_pair_map.pop(tok, None)
    for key,val in byte_pair_map.items():
        if max_val is None or val > max_val:
            max_key = key
            max_val = val
        elif max_val == val:
            if key > max_key:
                max_key = key
    return max_key

def _get_corpus(raw_text,special_tokens):
    ''' Takes in a raw scanner object obtained from doing re.finditer() and replaces 
    returns all the text it gets from it. '''
    filtered_text = pre_tokenize(raw_text)
    text_list = []
    for i in filtered_text:
        text_list.append(i.group())
    final_byte_text = Counter()
    for word in text_list:
        final_byte_text[tuple(bytes([x]) for x in str.encode(word))]+=1
    final_byte_text.update(_encode_tokens(special_tokens))
    return final_byte_text

def _encode_tokens(tokens)->list:
    ''' Takes in tokens and converts it to list of tup[bytes]'''
    res = set()
    for token in tokens:
        res.add(tuple(bytes([x]) for x in str.encode(token)))
    return res

def create_initial_vocab_and_corpus(input_path, special_tokens=[]):
    ''' 
    Taking a path and special tokens, returns corpus and vocab
    Corpus: all words returned from pretokenizer
    '''
    corpus = _get_corpus(get_file_text(input_path), special_tokens)
    vocab = {i: bytes([i]) for i in range(256)}

    for i,tok in enumerate(special_tokens):
        vocab[256+i] = str.encode(tok)
    return corpus,vocab


def run(input_path: str =None, vocab_size: int = 0, special_tokens: list[str] = []):
    corpus, vocab = create_initial_vocab_and_corpus(input_path, special_tokens)
    merges = []
    enc_tokens = _encode_tokens(special_tokens)
    count = len(vocab)
    while count < vocab_size:
        byte_pair_map  = get_byte_pair_map(corpus, enc_tokens)
        most_common_pair = take_most_freq_byte(byte_pair_map,enc_tokens)
        vocab[count] = b''.join(most_common_pair)
        count+=1
        merges.append(most_common_pair)
        tmp = replace_most_common_byte(most_common_pair,corpus,enc_tokens)
        if tmp is None:
            break
        corpus = tmp
    return vocab,merges

if __name__ == '__main__':
    run('cs336_basics/tokenizers/example_2.txt',special_tokens=['<|endoftext|>'])
