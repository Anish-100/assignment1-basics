from cs336_basics.tokenizers.pre_tokenizer import pre_tokenize, get_file_text
from collections import Counter
import resource
import time 
import sys

def update_word(pair, word):
    ''' Replaces the word with the pair given. '''
    most_common_byte_text = b''.join(pair)
    new_byte_list = []
    len_n = len(word)
    i = 0
    while i < len_n:
        # special case if final character is not part of most_common_byte_pair
        if word[i:i+2] == pair and i != len_n-1 :
            new_byte_list.append(most_common_byte_text)
            i+=2
        else:
            new_byte_list.append(word[i])
            i+=1
    new_byte_word = tuple(new_byte_list)
    return new_byte_word


def _update_pair_counts(bp_map, old_word, new_word,freq):
    '''
    Updates a byte-pair map by taking in a word and pair and removing old pairs.
    '''
    new_pairs = set()
    for i in range(len(old_word)-1):
        bp_map[old_word[i:i+2]]-=freq

    for i in range(len(new_word)-1):
        pair = new_word[i:i+2]
        bp_map[pair]+=freq   
        new_pairs.add(pair) 
    return new_pairs

def update_maps(corpus, freqs , bp_map: Counter, rev_word_map:dict, pair):
    '''
    A function to update all related functions. 

    Args:
        corpus: A list of tup[bytes] words that contain each word in tuple of bytes form
        freqs: Corresponding to each byte_word is its frequency in the text
        bp_map: A Counter of byte_pair:counts in the corpus
        rev_word_map: A dict of byte_pair:set(of words that it is in)
        pair: the current most common pair that is to be replaced. 
    
    Returns:
        bool: True or False if the updates are successful. 
    '''
    indexes = list(rev_word_map[pair])
    a = False # A token to check if atleast 1 word was updated
    for idx in indexes:
        word = corpus[idx]
        freq = freqs[idx]
        new_word = update_word(pair, word)
        if new_word == word:
            continue
        a= True
        pairs = _update_pair_counts(bp_map, word, new_word, freq)
        for p in pairs:
            if p not in rev_word_map:
                rev_word_map[p] = set()
            rev_word_map[p].add(idx)
        corpus[idx] = new_word
    if not a:
        return False
    bp_map.pop(pair)
    rev_word_map.pop(pair)
    return True


def take_most_freq_byte(byte_pair_map):
    ''' Finds the most common byte-pair and removes it from the dictionary'''
    max_val = None
    max_key = None
    for key,val in byte_pair_map.items():
        if max_val is None or val > max_val:
            max_key = key
            max_val = val
        elif max_val == val:
            if key > max_key:
                max_key = key
    return max_key

def get_byte_pair_map(corpus,freqs):
    ''' 
    Given a corpus of pre-tokenized words, returns a byte-pair list and a mapping of [pair -> index of byte-word]
    '''
    reverse_word_mapping = {}
    byte_pair_map = Counter()
    for idx, byte_word in enumerate(corpus):
        freq = freqs[idx]
        for i in range(len(byte_word)-1):
            byte_pair = byte_word[i:i+2]
            byte_pair_map[byte_pair]+=freq
            if byte_pair not in reverse_word_mapping:
                reverse_word_mapping[byte_pair] = set()
            reverse_word_mapping[byte_pair].add(idx)
    return byte_pair_map, reverse_word_mapping

def _get_corpus(raw_text,special_tokens):
    ''' Takes in a raw scanner object obtained from doing re.finditer() and replaces 
    returns two lists [words, freqs]. '''
    filtered_text = pre_tokenize(raw_text,special_tokens)
    final_byte_text = Counter()
    for word in filtered_text:
        final_byte_text[tuple(bytes([x]) for x in str.encode(word))]+=1
    words = []
    freqs = []
    for key, val in final_byte_text.items():
        words.append(key)
        freqs.append(val)
    return words, freqs

def create_initial_vocab_and_corpus(input_path, special_tokens=[]):
    ''' 
    Taking a path and special tokens, returns corpus and vocab
    Corpus: all words returned from pretokenizer
    '''
    words, freqs = _get_corpus(get_file_text(input_path), special_tokens)
    vocab = {i: bytes([i]) for i in range(256)}

    for i,tok in enumerate(special_tokens):
        vocab[256+i] = str.encode(tok)
    return words, freqs,vocab



def run(input_path: str =None, vocab_size: int = 300, special_tokens: list[str] = []):
    corpus, freqs, vocab = create_initial_vocab_and_corpus(input_path, set(special_tokens))
    merges = []
    count = len(vocab)
    bp_map, rev_word_map  = get_byte_pair_map(corpus,freqs)

    while count < vocab_size:
        most_common_pair = take_most_freq_byte(bp_map)
        if most_common_pair is None:
            break
        vocab[count] = b''.join(most_common_pair)
        count+=1
        merges.append(most_common_pair)
        if not update_maps(corpus, freqs, bp_map,rev_word_map, most_common_pair):
            break
    return vocab,merges
if __name__ == '__main__':

    start = time.perf_counter()
    file_path = ""
    vocab_size = 0
    special_tokens = []
    if len(sys.argv)  >= 2:
        file_path = sys.argv[1]
    if len(sys.argv)  >= 3:
        vocab_size = int(sys.argv[2])
    if len(sys.argv) >=4:
        for i in range(3,len(sys.argv)):
            special_tokens.append(sys.argv[i])
    res = run(file_path, vocab_size, special_tokens)
    elapsed = time.perf_counter() - start
    print(res[0])
    print(res[1])
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    divisor = 1024**3 if sys.platform == "darwin" else 1024**2  # bytes on macOS, KB on Linux
    print(f"Peak: {peak / divisor:.2f} GB")
    print(f"Time: {elapsed:.2f} s")

