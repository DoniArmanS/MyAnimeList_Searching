/* ==========================================================================
   MAL SEARCH ENGINE — PREMIUM FRONTEND LOGIC & ANALYTICS INTERACTION
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    // === DOM ELEMENTS ===
    const searchForm = document.getElementById('search-form');
    const queryInput = document.getElementById('query-input');
    const toggleButtons = document.querySelectorAll('.btn-toggle');
    const topNSlider = document.getElementById('top-n-slider');
    const sliderValue = document.getElementById('slider-value');
    
    // Panels & Containers
    const analyticsPanel = document.getElementById('analytics-panel');
    const searchModeBadge = document.getElementById('search-mode-badge');
    const nlpOriginal = document.getElementById('nlp-query-original');
    const nlpPreprocessed = document.getElementById('nlp-query-preprocessed');
    const nlpStepThesaurus = document.getElementById('nlp-step-thesaurus');
    const nlpSynonymsList = document.getElementById('nlp-synonyms-list');
    const combinationPanel = document.getElementById('combination-panel');
    const combinationTags = document.getElementById('combination-tags');
    
    const resultsMeta = document.getElementById('results-meta');
    const resultsCountTitle = document.getElementById('results-count-title');
    const resultsStats = document.getElementById('results-stats');
    const resultsGrid = document.getElementById('results-grid');
    
    // States
    const loader = document.getElementById('loader');
    const noResults = document.getElementById('no-results');
    const initialState = document.getElementById('initial-state');
    
    // Modal
    const detailModal = document.getElementById('detail-modal');
    const modalClose = document.getElementById('modal-close');
    const modalContent = document.getElementById('modal-content');
    
    // Demo Queries
    const demoButtons = document.querySelectorAll('.btn-demo');

    // === APPLICATION STATE ===
    let currentMode = 'normal'; // 'normal' or 'expanded'
    let searchResultsData = []; // Store current results data locally for modal retrieval

    // === EVENT LISTENERS ===
    
    // 1. Toggle Mode Buttons
    toggleButtons.forEach(button => {
        button.addEventListener('click', (e) => {
            toggleButtons.forEach(btn => btn.classList.remove('active'));
            button.classList.add('active');
            currentMode = button.getAttribute('data-mode');
            
            // Highlight search mode indicator in placeholder
            if (currentMode === 'expanded') {
                queryInput.placeholder = "Masukkan kata kunci (Sastrawi + Sinonim diaktifkan, misal: petualangan)...";
            } else {
                queryInput.placeholder = "Masukkan kata kunci pencarian (misal: petualangan pedang, iblis)...";
            }
        });
    });

    // 2. Top N Slider Change
    topNSlider.addEventListener('input', (e) => {
        sliderValue.textContent = e.target.value;
    });

    // 3. Form Submit (Execute Search)
    searchForm.addEventListener('submit', (e) => {
        e.preventDefault();
        const query = queryInput.value.trim();
        if (query) {
            executeSearch(query, currentMode, topNSlider.value);
        }
    });

    // 4. Modal Close
    modalClose.addEventListener('click', closeModal);
    detailModal.addEventListener('click', (e) => {
        if (e.target === detailModal) closeModal();
    });
    
    // Keyboard support for Modal
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape' && !detailModal.classList.contains('hidden')) {
            closeModal();
        }
    });

    // 5. Demo Buttons Click
    demoButtons.forEach(btn => {
        btn.addEventListener('click', () => {
            queryInput.value = btn.textContent;
            executeSearch(btn.textContent, currentMode, topNSlider.value);
        });
    });


    // === CORE FUNCTIONS ===

    /**
     * Executes the search by calling the Flask search API.
     */
    async function executeSearch(query, mode, topN) {
        // Toggle view states
        initialState.classList.add('hidden');
        noResults.classList.add('hidden');
        resultsMeta.classList.add('hidden');
        resultsGrid.innerHTML = '';
        loader.classList.remove('hidden');
        analyticsPanel.classList.add('hidden');

        try {
            const url = `/api/search?q=${encodeURIComponent(query)}&mode=${mode}&top_n=${topN}`;
            const response = await fetch(url);
            
            if (!response.ok) {
                throw new Error(`API error: ${response.status}`);
            }

            const data = await response.json();
            
            if (data.status === 'success') {
                searchResultsData = data.results;
                renderPipelineAndResults(data, query, mode);
            } else {
                showError("Terjadi kegagalan pemrosesan data.");
            }
        } catch (error) {
            console.error("Search failed:", error);
            showError("Tidak dapat terhubung ke server Flask.");
        } finally {
            loader.classList.add('hidden');
        }
    }

    /**
     * Renders both the NLP Preprocessing Pipeline details and Search Results Cards.
     */
    function renderPipelineAndResults(data, originalQuery, mode) {
        // 1. Render Preprocessing Pipeline Panel
        analyticsPanel.classList.remove('hidden');
        nlpOriginal.textContent = originalQuery;
        nlpPreprocessed.innerHTML = data.query_processed ? `<code>${data.query_processed}</code>` : '<span class="text-dark">kosong</span>';

        if (mode === 'expanded') {
            searchModeBadge.textContent = "Thesaurus Mode";
            searchModeBadge.style.color = "var(--secondary)";
            searchModeBadge.style.borderColor = "rgba(6, 182, 212, 0.3)";
            searchModeBadge.style.background = "rgba(6, 182, 212, 0.1)";
            
            nlpStepThesaurus.classList.remove('step-disabled');
            
            // Format synonyms list
            const synonymKeys = Object.keys(data.synonym_map);
            if (synonymKeys.length > 0) {
                let html = '<div class="step-content-synonyms">';
                synonymKeys.forEach(word => {
                    const syns = data.synonym_map[word];
                    html += `
                        <div class="synonym-pill-group">
                            <span class="syn-root">${word}:</span>
                            ${syns.slice(1).map(s => `<span class="syn-val">${s}</span>`).join('') || '<span class="text-dark">tidak ada sinonim</span>'}
                        </div>
                    `;
                });
                html += '</div>';
                nlpSynonymsList.innerHTML = html;
            } else {
                nlpSynonymsList.innerHTML = '<span class="text-dark">—</span>';
            }

            // Show combinations
            if (data.combinations && data.combinations.length > 0) {
                combinationPanel.classList.remove('hidden');
                combinationTags.innerHTML = data.combinations.map(comb => `<span class="tag-combo">${comb}</span>`).join('');
            } else {
                combinationPanel.classList.add('hidden');
            }
        } else {
            searchModeBadge.textContent = "Normal Mode";
            searchModeBadge.style.color = "var(--primary)";
            searchModeBadge.style.borderColor = "rgba(139, 92, 246, 0.3)";
            searchModeBadge.style.background = "rgba(139, 92, 246, 0.1)";
            
            nlpStepThesaurus.classList.add('step-disabled');
            nlpSynonymsList.innerHTML = '<span class="text-dark">—</span>';
            combinationPanel.classList.add('hidden');
        }

        // 2. Render Results Card list
        if (!data.results || data.results.length === 0) {
            noResults.classList.remove('hidden');
            return;
        }

        resultsMeta.classList.remove('hidden');
        resultsCountTitle.textContent = "Hasil Pencarian";
        resultsStats.textContent = `Menampilkan ${data.count_returned} dari ${data.count_results} anime relevan (Cosine Sim > 0)`;

        resultsGrid.innerHTML = '';
        data.results.forEach((item, index) => {
            const card = document.createElement('div');
            card.className = 'result-card card-glass animate-slide-up';
            card.setAttribute('data-rank', item.rank);
            card.style.animationDelay = `${index * 0.08}s`;
            
            // Format genre tags HTML
            const genreTags = item.genres.split(',')
                .map(g => `<span class="genre-tag">${g.trim()}</span>`)
                .join('');

            // Highlight query words in Indonesian context synopsis
            let highlightedContext = item.synopsis_context;
            const queryWordsList = item.matched_query_expanded.split(' ');
            queryWordsList.forEach(w => {
                if (w.length > 2) {
                    const regex = new RegExp(`(${w})`, 'gi');
                    highlightedContext = highlightedContext.replace(regex, '<strong>$1</strong>');
                }
            });

            card.innerHTML = `
                <div class="card-top">
                    <div class="anime-meta">
                        <span class="rank-badge ${item.rank > 3 ? 'rank-badge-default' : ''}">#${item.rank} Rekomendasi</span>
                        <a href="${item.url}" target="_blank" class="anime-title" onclick="event.stopPropagation();">${item.title}</a>
                        <div class="anime-genres">${genreTags}</div>
                    </div>
                    <div class="score-bubbles">
                        <div class="similarity-bubble">
                            <span class="sim-pct">${item.cosine_pct.toFixed(4)}%</span>
                            <span class="sim-lbl">Cosine Sim</span>
                        </div>
                        <div class="mal-score-bubble">
                            <span class="mal-val">${item.score_mal}</span>
                            <span class="mal-lbl">Score</span>
                        </div>
                    </div>
                </div>
                <div class="anime-context-snippet">${highlightedContext}</div>
                <div class="card-bottom">
                    <div class="stats-row">
                        <div class="stat-item">
                            <i class="fa-solid fa-calculator"></i>
                            <span>BOW Freq: <strong>${item.bow_freq}</strong></span>
                        </div>
                        <div class="stat-item">
                            <i class="fa-solid fa-file-lines"></i>
                            <span>Total Kata: <strong>${item.total_words}</strong></span>
                        </div>
                    </div>
                    ${mode === 'expanded' ? `
                        <div class="expansion-source-info">
                            <i class="fa-solid fa-arrow-turn-up text-glow"></i> Kecocokan kueri: <span>"${item.matched_query_expanded}"</span>
                        </div>
                    ` : ''}
                    <span class="click-hint">Analisis Detail <i class="fa-solid fa-chevron-right animate-pulse"></i></span>
                </div>
            `;

            // Click card to open modal detail analysis
            card.addEventListener('click', () => {
                openDetailModal(item);
            });

            resultsGrid.appendChild(card);
        });
    }

    /**
     * Opens the detail modal containing analytical tables of TF, IDF, and TF-IDF for document.
     */
    function openDetailModal(item) {
        detailModal.classList.remove('hidden');
        document.body.style.overflow = 'hidden'; // Prevent body scroll

        // Genre formatting
        const genreTags = item.genres.split(',')
            .map(g => `<span class="genre-tag">${g.trim()}</span>`)
            .join('');

        // Generate analytical table rows
        const wordsInQuery = Object.keys(item.word_metrics);
        let tableRowsHtml = '';
        
        wordsInQuery.forEach(qw => {
            const metrics = item.word_metrics[qw];
            const isMatched = metrics.frequency > 0;
            tableRowsHtml += `
                <tr class="${isMatched ? 'row-matched' : ''}">
                    <td class="td-term">${qw}</td>
                    <td class="${isMatched ? 'td-highlight' : ''}">${metrics.frequency}</td>
                    <td>${metrics.tf.toFixed(6)}</td>
                    <td>${metrics.idf.toFixed(4)}</td>
                    <td class="${isMatched ? 'td-highlight' : ''}">${metrics.tfidf.toFixed(6)}</td>
                </tr>
            `;
        });

        modalContent.innerHTML = `
            <div class="modal-title-area">
                <div class="modal-title-header">
                    <div>
                        <span class="rank-badge ${item.rank > 3 ? 'rank-badge-default' : ''}">#${item.rank} Rekomendasi</span>
                        <h2>${item.title}</h2>
                        <a href="${item.url}" target="_blank" class="modal-mal-link"><i class="fa-solid fa-arrow-up-right-from-square"></i> Lihat di MyAnimeList</a>
                    </div>
                    <div class="score-bubbles">
                        <div class="similarity-bubble">
                            <span class="sim-pct">${item.cosine_pct.toFixed(4)}%</span>
                            <span class="sim-lbl">Cosine Sim</span>
                        </div>
                        <div class="mal-score-bubble">
                            <span class="mal-val">${item.score_mal}</span>
                            <span class="mal-lbl">Score</span>
                        </div>
                    </div>
                </div>
                <div class="anime-genres" style="margin-top: 0.75rem;">${genreTags}</div>
            </div>

            <!-- Side-by-Side Synopsis Section -->
            <div class="synopsis-grid">
                <div class="synopsis-card">
                    <div class="synopsis-card-title"><i class="fa-solid fa-language"></i> Sinopsis Asli (Indonesia)</div>
                    <p class="synopsis-text">${item.synopsis_indo || '<span class="text-dark">Tidak ada data</span>'}</p>
                </div>
                <div class="synopsis-card">
                    <div class="synopsis-card-title"><i class="fa-solid fa-broom"></i> Sinopsis Bersih (Noise Removed)</div>
                    <p class="synopsis-text">${item.sinopsis_indo_clean || '<span class="text-dark">Tidak ada data</span>'}</p>
                </div>
            </div>

            <!-- Mathematical Breakdown Section -->
            <div class="modal-analysis-section">
                <h4><i class="fa-solid fa-chart-simple"></i> Detail Perhitungan Nilai Bobot TF-IDF</h4>
                <p class="tagline" style="text-align: left; font-size: 0.85rem; margin-bottom: 1rem; max-width: 100%;">
                    Kueri kecocokan yang dievaluasi: <strong>"${item.matched_query_expanded}"</strong>. Total kata preprocessed pada dokumen: <strong>${item.total_words} kata</strong>.
                </p>
                <div class="table-wrapper">
                    <table class="metrics-table">
                        <thead>
                            <tr>
                                <th>Kata Kunci</th>
                                <th>Frekuensi (BOW)</th>
                                <th>TF (Term Frequency)</th>
                                <th>IDF (Inverse Document Freq)</th>
                                <th>TF-IDF Score</th>
                            </tr>
                        </thead>
                        <tbody>
                            ${tableRowsHtml || '<tr><td colspan="5" style="text-align:center;">Tidak ada kata kunci untuk dievaluasi</td></tr>'}
                        </tbody>
                    </table>
                </div>
            </div>
        `;
    }

    function closeModal() {
        detailModal.classList.add('hidden');
        document.body.style.overflow = ''; // Restore body scroll
    }

    function showError(message) {
        resultsMeta.classList.add('hidden');
        resultsGrid.innerHTML = `
            <div class="no-results card-glass animate-fade-in" style="border-color: rgba(239, 68, 68, 0.3);">
                <i class="fa-solid fa-triangle-exclamation icon-large animate-pulse" style="color: var(--accent);"></i>
                <h3>Gagal Memuat Hasil</h3>
                <p>${message}</p>
            </div>
        `;
    }
});
