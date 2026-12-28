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

def _get_corpus(raw_text):
    ''' Takes in a raw scanner object obtained from doing re.finditer() and replaces 
    returns all the text it gets from it. '''
    filtered_text = pre_tokenize(raw_text)
    text_list = []
    for i in filtered_text:
        text_list.append(i.group())
    return text_list
    
def _get_vocab(text_list:Counter, special_tokens=[]):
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

def create_inital_vocab_and_corpus(input_path, special_tokens=[]):
    ''' 
    Taking a path and special tokens, returns corpus and vocab
    Corpus: all words returned from pretokenizer
    Vocab: Returns a counter of of byte-words
    '''
    corpus = _get_corpus(get_file_text(input_path))

    vocab = _get_vocab(corpus, special_tokens)

    return vocab, corpus


def run(input_path: str =None, vocab_size: int = 15, special_tokens: list[str] = []):
    vocab, _ = create_inital_vocab_and_corpus(input_path, special_tokens)

    enc_tokens = _encode_tokens(special_tokens)
    while len(vocab) != vocab_size:
        byte_pair_map  = get_byte_pair_map(vocab, enc_tokens)
        most_common_pair = take_most_freq_byte(byte_pair_map,enc_tokens)
        #print(most_common_pair)
        tmp = replace_most_common_byte(most_common_pair,vocab,enc_tokens)
        if tmp is None:
            break
        vocab = tmp

if __name__ == '__main__':
    run('cs336_basics/tokenizers/example_2.txt',special_tokens=['<|endoftext|>'])
