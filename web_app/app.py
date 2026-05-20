import os
import re
import string
import pickle
import itertools
import urllib.parse
import urllib.request
from bs4 import BeautifulSoup
import numpy as np
import pandas as pd
from flask import Flask, jsonify, request, render_template
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from Sastrawi.StopWordRemover.StopWordRemoverFactory import StopWordRemoverFactory
from Sastrawi.Stemmer.StemmerFactory import StemmerFactory

app = Flask(__name__)

# === PATH CONFIGURATION ===
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
BASE_DIR = os.path.dirname(CURRENT_DIR)

THESAURUS_PKL = os.path.join(BASE_DIR, "Thesaurus_Data", "pickle", "thesaurus_anime.pkl")
KALIMAT_CSV = os.path.join(BASE_DIR, "Tokenisasi_Data", "hasil_kalimat.csv")
NOISE_REMOVAL_CSV = os.path.join(BASE_DIR, "Noise_Removal", "hasil_noise_removal.csv")

# === INITIALIZE SASTRAWI ===
stopword_factory = StopWordRemoverFactory()
stopword = stopword_factory.create_stop_word_remover()
stemmer = StemmerFactory().create_stemmer()

# === LOAD OFFLINE DATA ===
thesaurus = {}
if os.path.exists(THESAURUS_PKL):
    try:
        with open(THESAURUS_PKL, 'rb') as f:
            thesaurus = pickle.load(f)
        print(f"✅ Loaded Thesaurus: {len(thesaurus)} words.")
    except Exception as e:
        print(f"⚠️ Failed to load thesaurus pickle: {e}")
else:
    print(f"⚠️ Thesaurus pickle not found at {THESAURUS_PKL}, will fetch online when needed.")

corpus_preprocessed = []
if os.path.exists(KALIMAT_CSV):
    try:
        df_kalimat = pd.read_csv(KALIMAT_CSV)
        corpus_preprocessed = df_kalimat.iloc[:, 0].fillna('').astype(str).tolist()
        print(f"✅ Loaded Preprocessed Corpus: {len(corpus_preprocessed)} documents.")
    except Exception as e:
        print(f"⚠️ Failed to load kalimat CSV: {e}")
else:
    print(f"❌ Preprocessed Corpus CSV not found at {KALIMAT_CSV}!")

df_anime = pd.DataFrame()
if os.path.exists(NOISE_REMOVAL_CSV):
    try:
        df_anime = pd.read_csv(NOISE_REMOVAL_CSV)
        print(f"✅ Loaded Anime Clean Data: {len(df_anime)} documents.")
    except Exception as e:
        print(f"⚠️ Failed to load clean anime CSV: {e}")
else:
    print(f"❌ Clean Anime CSV not found at {NOISE_REMOVAL_CSV}!")


# === HELPER FUNCTIONS ===
def preprocess_query(query_text):
    """Preprocess query mirroring the notebook steps: lowercase, remove punctuation, remove stopword, stem."""
    if not query_text:
        return []
    q = query_text.lower()
    q = q.translate(dict((ord(c), None) for c in string.punctuation))
    q = stopword.remove(q)
    words = [stemmer.stem(w) for w in q.split() if w.strip()]
    return words


def get_synonyms(word):
    """Retrieve synonyms from local thesaurus or scrap from Sinonimkata.com as a fallback."""
    if word in thesaurus:
        return thesaurus[word]
    try:
        # Fallback to online scraper if not found locally
        data = {"q": word}
        enc = urllib.parse.urlencode(data).encode("utf-8")
        req = urllib.request.Request(
            "http://www.sinonimkata.com/search.php",
            data=enc,
            headers={'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64)'}
        )
        with urllib.request.urlopen(req, timeout=5) as response:
            content = response.read()
        soup = BeautifulSoup(content, 'html.parser')
        syn = soup.find('td', attrs={'width': '90%'}).find_all('a')
        syn_list = [s.getText().strip() for s in syn if s.getText().strip()]
        if syn_list:
            thesaurus[word] = [word] + syn_list
            # Try saving the new synonym back to pickle if writable
            try:
                os.makedirs(os.path.dirname(THESAURUS_PKL), exist_ok=True)
                with open(THESAURUS_PKL, 'wb') as f:
                    pickle.dump(thesaurus, f)
            except Exception as save_err:
                print(f"Could not save updated thesaurus: {save_err}")
            return thesaurus[word]
    except Exception as e:
        print(f"Failed online synonym search for '{word}': {e}")
    
    return [word]


# === ROUTES ===
@app.route('/')
def home():
    return render_template('index.html')


@app.route('/api/search', methods=['GET'])
def search_api():
    query_text = request.args.get('q', '').strip()
    mode = request.args.get('mode', 'normal').lower()
    top_n = request.args.get('top_n', 5, type=int)

    if not query_text:
        return jsonify({
            'status': 'error',
            'message': 'Query string is required.'
        }), 400

    if df_anime.empty or not corpus_preprocessed:
        return jsonify({
            'status': 'error',
            'message': 'Search engine data not initialized.'
        }), 500

    # 1. Preprocess Query
    query_words = preprocess_query(query_text)
    if not query_words:
        return jsonify({
            'status': 'success',
            'query': query_text,
            'query_processed': '',
            'results': [],
            'count': 0
        })

    preprocessed_query_str = " ".join(query_words)

    # Variables for results
    max_scores = {}  # doc_index -> { 'cosine_sim': float, 'matched_query': str }
    synonym_map = {} # query_word -> synonyms list
    combinations_list = []

    # 2. Search Modes
    if mode == 'expanded':
        # Retrieve synonyms for each query word
        list_syn = []
        for w in query_words:
            syns = get_synonyms(w)
            list_syn.append(syns)
            synonym_map[w] = syns

        # Generate all combination queries
        # Note: we stem all synonyms to align with preprocessed corpus
        combos = list(itertools.product(*list_syn))
        qs = []
        for combo in combos:
            stemmed_combo = [stemmer.stem(w) for w in combo]
            qs.append(' '.join(stemmed_combo))

        combinations_list = qs
        
        # Calculate TF-IDF + Cosine Similarity for each expanded query combination
        vec = TfidfVectorizer(use_idf=True)
        
        for q_comb in qs:
            all_docs = [q_comb] + corpus_preprocessed
            try:
                mat = vec.fit_transform(all_docs)
                cos_sim = cosine_similarity(mat[1:], mat[0]).flatten()
                
                for idx, sim_val in enumerate(cos_sim):
                    if sim_val > 0:
                        if idx not in max_scores or sim_val > max_scores[idx]['cosine_sim']:
                            max_scores[idx] = {
                                'cosine_sim': float(sim_val),
                                'matched_query': q_comb
                            }
            except Exception as vec_err:
                print(f"Error fitting TfidfVectorizer for combo '{q_comb}': {vec_err}")
                continue
    else:
        # Normal search: search using the exact preprocessed query
        vec = TfidfVectorizer(use_idf=True)
        all_docs = [preprocessed_query_str] + corpus_preprocessed
        try:
            mat = vec.fit_transform(all_docs)
            cos_sim = cosine_similarity(mat[1:], mat[0]).flatten()
            
            for idx, sim_val in enumerate(cos_sim):
                if sim_val > 0:
                    max_scores[idx] = {
                        'cosine_sim': float(sim_val),
                        'matched_query': preprocessed_query_str
                    }
        except Exception as vec_err:
            return jsonify({
                'status': 'error',
                'message': f"TF-IDF calculation failed: {vec_err}"
            }), 500

    # 3. Calculate detailed metrics (BOW, TF, IDF, TF-IDF) for top matching documents
    results = []
    
    # Sort document indices by similarity score descending
    sorted_doc_indices = sorted(max_scores.keys(), key=lambda x: max_scores[x]['cosine_sim'], reverse=True)
    
    # We want to fit a TF-IDF vectorizer over the corpus to get stable IDF values for query words
    # mirroring the notebook behavior where all words from query are evaluated.
    # To get proper IDF, we can fit a general TF-IDF on the entire corpus.
    global_vec = TfidfVectorizer(use_idf=True)
    global_mat = global_vec.fit_transform(corpus_preprocessed)
    global_feature_names = global_vec.get_feature_names_out().tolist()
    global_idf_vals = global_vec.idf_

    for rank, doc_idx in enumerate(sorted_doc_indices[:top_n], 1):
        score_info = max_scores[doc_idx]
        sim_val = score_info['cosine_sim']
        matched_q = score_info['matched_query']
        matched_q_words = matched_q.split()

        row = df_anime.iloc[doc_idx]
        title = row.get('title', 'N/A')
        url = row.get('url', '#')
        score_mal = row.get('score', 'N/A')
        genres = row.get('genres', 'N/A')
        synopsis_original = row.get('synopsis', 'N/A')
        synopsis_indo = row.get('sinopsis_indo', 'N/A')
        synopsis_clean = row.get('synopsis_clean', 'N/A')
        sinopsis_indo_clean = row.get('sinopsis_indo_clean', 'N/A')

        # Document words (preprocessed)
        doc_preprocessed_str = corpus_preprocessed[doc_idx]
        doc_words = doc_preprocessed_str.split()
        total_doc_words = len(doc_words)

        # Count manual BOW Frequency for matched query terms
        bow_freq = sum(doc_words.count(qw) for qw in matched_q_words)

        # Detailed word-level metrics
        word_metrics = {}
        for qw in matched_q_words:
            freq = doc_words.count(qw)
            tf = freq / total_doc_words if total_doc_words > 0 else 0
            
            idf = 0.0
            if qw in global_feature_names:
                feature_idx = global_feature_names.index(qw)
                idf = float(global_idf_vals[feature_idx])
                
            tfidf = tf * idf
            word_metrics[qw] = {
                'tf': float(tf),
                'idf': float(idf),
                'tfidf': float(tfidf),
                'frequency': freq
            }

        # Context snippet extraction (Indonesian)
        syn_lower = synopsis_indo.lower()
        context = "—"
        for qw in matched_q_words:
            # We search for words matching synonyms or preprocessed words in Indonesian synopsis
            pos = syn_lower.find(qw)
            if pos != -1:
                start = max(0, pos - 40)
                end = min(len(synopsis_indo), pos + len(qw) + 40)
                context = ("..." if start > 0 else "") + synopsis_indo[start:end] + ("..." if end < len(synopsis_indo) else "")
                break

        results.append({
            'rank': rank,
            'index': int(doc_idx),
            'title': title,
            'url': url,
            'score_mal': score_mal,
            'genres': genres,
            'synopsis_original': synopsis_original,
            'synopsis_indo': synopsis_indo,
            'synopsis_clean': synopsis_clean,
            'sinopsis_indo_clean': sinopsis_indo_clean,
            'cosine_sim': sim_val,
            'cosine_pct': sim_val * 100,
            'bow_freq': int(bow_freq),
            'total_words': total_doc_words,
            'matched_query_expanded': matched_q,
            'word_metrics': word_metrics,
            'synopsis_context': context
        })

    # Prepare response
    return jsonify({
        'status': 'success',
        'query': query_text,
        'query_processed': preprocessed_query_str,
        'mode': mode,
        'results': results,
        'count_results': len(sorted_doc_indices),
        'count_returned': len(results),
        'synonym_map': synonym_map if mode == 'expanded' else {},
        'combinations': combinations_list[:50]  # limit combinations sent in response
    })


if __name__ == '__main__':
    # Start the Flask app
    app.run(host='0.0.0.0', port=5000, debug=True)
