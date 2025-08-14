class DruidTreeFortuneApp {
    constructor() {
        this.initializeElements();
        this.bindEvents();
        this.loadCurrentPeriod();
    }

    initializeElements() {
        // Birth date elements
        this.birthDateInput = document.getElementById('birthDate');
        this.getTreeBtn = document.getElementById('getTreeBtn');
        
        // Compatibility elements
        this.compatibilitySection = document.getElementById('compatibilitySection');
        this.partnerBirthDateInput = document.getElementById('partnerBirthDate');
        this.checkCompatibilityBtn = document.getElementById('checkCompatibilityBtn');
        
        // Result elements
        this.treeResultSection = document.getElementById('treeResultSection');
        this.treeInfo = document.getElementById('treeInfo');
        this.treeCharacteristics = document.getElementById('treeCharacteristics');
        this.aiFortuneSection = document.getElementById('aiFortuneSection');
        this.aiFortuneText = document.getElementById('aiFortuneText');
        
        // Compatibility result elements
        this.compatibilityResultSection = document.getElementById('compatibilityResultSection');
        this.compatibilityDisplay = document.getElementById('compatibilityDisplay');
        
        // Control elements
        this.newReadingBtn = document.getElementById('newReadingBtn');
        this.viewTreesBtn = document.getElementById('viewTreesBtn');
        this.treesGrid = document.getElementById('treesGrid');
        this.currentPeriod = document.getElementById('currentPeriod');
    }

    bindEvents() {
        // Get tree button
        this.getTreeBtn.addEventListener('click', () => this.getTreeFortune());
        
        // Enter key on birth date input
        this.birthDateInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter') {
                this.getTreeFortune();
            }
        });
        
        // Compatibility check
        this.checkCompatibilityBtn.addEventListener('click', () => this.checkCompatibility());
        
        // New reading button
        this.newReadingBtn.addEventListener('click', () => this.resetApp());
        
        // View all trees button
        this.viewTreesBtn.addEventListener('click', () => this.toggleTreesView());
    }

    async getTreeFortune() {
        const birthDate = this.birthDateInput.value;
        
        if (!birthDate) {
            alert('Lütfen doğum tarihinizi girin.');
            return;
        }
        
        this.setLoadingState(this.getTreeBtn, true);
        
        try {
            const response = await fetch('/tree-fortune', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    birth_date: birthDate
                })
            });
            
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'API request failed');
            }
            
            const data = await response.json();
            
            if (!data.success) {
                throw new Error('Tree fortune reading failed');
            }
            
            this.displayTreeResult(data);
            this.showCompatibilityOption();
            
        } catch (error) {
            console.error('Tree Fortune API error:', error);
            alert('Ağaç falı alınırken bir hata oluştu: ' + error.message);
        } finally {
            this.setLoadingState(this.getTreeBtn, false);
        }
    }

    async checkCompatibility() {
        const birthDate1 = this.birthDateInput.value;
        const birthDate2 = this.partnerBirthDateInput.value;
        
        if (!birthDate1 || !birthDate2) {
            alert('Lütfen her iki doğum tarihini de girin.');
            return;
        }
        
        this.setLoadingState(this.checkCompatibilityBtn, true);
        
        try {
            const formData = new FormData();
            formData.append('birth_date1', birthDate1);
            formData.append('birth_date2', birthDate2);
            
            const response = await fetch('/compatibility', {
                method: 'POST',
                body: formData
            });
            
            if (!response.ok) {
                const errorData = await response.json();
                throw new Error(errorData.detail || 'Compatibility check failed');
            }
            
            const data = await response.json();
            this.displayCompatibilityResult(data);
            
        } catch (error) {
            console.error('Compatibility API error:', error);
            alert('Uyumluluk kontrolü sırasında hata: ' + error.message);
        } finally {
            this.setLoadingState(this.checkCompatibilityBtn, false);
        }
    }

    displayTreeResult(data) {
        const tree = data.tree;
        const characteristics = data.characteristics;
        const ageInfluence = data.age_influence;
        
        // Display tree information
        this.treeInfo.innerHTML = `
            <div class="tree-header mb-6">
                <div class="text-6xl mb-4">${tree.symbol}</div>
                <h3 class="text-3xl font-bold text-primary">${tree.name}</h3>
                <p class="text-xl text-gray-600">${tree.english_name}</p>
                <div class="tree-details mt-4 grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
                    <div class="bg-green-100 rounded-lg p-3">
                        <div class="text-green-800 font-semibold">Element</div>
                        <div class="text-lg font-bold text-green-600">${tree.element}</div>
                    </div>
                    <div class="bg-amber-100 rounded-lg p-3">
                        <div class="text-amber-800 font-semibold">Anlam</div>
                        <div class="text-lg font-bold text-amber-600">${tree.meaning}</div>
                    </div>
                    <div class="bg-purple-100 rounded-lg p-3">
                        <div class="text-purple-800 font-semibold">Yaş Dönemi</div>
                        <div class="text-lg font-bold text-purple-600">${ageInfluence.phase}</div>
                    </div>
                </div>
            </div>
        `;
        
        // Display characteristics
        this.treeCharacteristics.innerHTML = `
            <div class="characteristics-grid grid grid-cols-1 md:grid-cols-2 gap-6">
                <div class="personality-section">
                    <h4 class="text-lg font-bold text-primary mb-3">🎭 Kişilik Özellikleri</h4>
                    <ul class="list-disc list-inside space-y-1">
                        ${characteristics.personality.map(trait => `<li class="text-gray-700">${trait}</li>`).join('')}
                    </ul>
                </div>
                
                <div class="strengths-section">
                    <h4 class="text-lg font-bold text-primary mb-3">💪 Güçlü Yönler</h4>
                    <ul class="list-disc list-inside space-y-1">
                        ${characteristics.strengths.map(strength => `<li class="text-gray-700">${strength}</li>`).join('')}
                    </ul>
                </div>
                
                <div class="career-section">
                    <h4 class="text-lg font-bold text-primary mb-3">💼 Kariyer</h4>
                    <p class="text-gray-700">${characteristics.career}</p>
                </div>
                
                <div class="love-section">
                    <h4 class="text-lg font-bold text-primary mb-3">❤️ Aşk Hayatı</h4>
                    <p class="text-gray-700">${characteristics.love}</p>
                </div>
                
                <div class="lucky-section">
                    <h4 class="text-lg font-bold text-primary mb-3">🍀 Şanslı Unsurlar</h4>
                    <p class="text-gray-700">
                        <strong>Renkler:</strong> ${characteristics.lucky_colors.join(', ')}<br>
                        <strong>Sayılar:</strong> ${characteristics.lucky_numbers.join(', ')}
                    </p>
                </div>
                
                <div class="health-section">
                    <h4 class="text-lg font-bold text-primary mb-3">🏥 Sağlık</h4>
                    <p class="text-gray-700">${characteristics.health}</p>
                </div>
            </div>
        `;
        
        // Display AI fortune
        if (data.ai_fortune) {
            this.aiFortuneText.textContent = data.ai_fortune;
        }
        
        // Show result section
        this.treeResultSection.classList.remove('hidden');
        this.treeResultSection.scrollIntoView({ behavior: 'smooth' });
    }

    displayCompatibilityResult(data) {
        const person1 = data.person1;
        const person2 = data.person2;
        const compatibility = data.compatibility;
        
        this.compatibilityDisplay.innerHTML = `
            <div class="compatibility-header text-center mb-6">
                <div class="couples-trees flex justify-center items-center gap-8 mb-4">
                    <div class="person-tree text-center">
                        <div class="text-4xl mb-2">${person1.tree.symbol}</div>
                        <div class="font-semibold">${person1.tree.name}</div>
                        <div class="text-sm text-gray-600">${person1.birth_date}</div>
                    </div>
                    <div class="heart text-4xl">💕</div>
                    <div class="person-tree text-center">
                        <div class="text-4xl mb-2">${person2.tree.symbol}</div>
                        <div class="font-semibold">${person2.tree.name}</div>
                        <div class="text-sm text-gray-600">${person2.birth_date}</div>
                    </div>
                </div>
            </div>
            
            <div class="compatibility-score text-center mb-6">
                <div class="score-circle mx-auto w-24 h-24 rounded-full flex items-center justify-center text-2xl font-bold text-white mb-3
                    ${compatibility.score >= 85 ? 'bg-green-500' : compatibility.score >= 70 ? 'bg-yellow-500' : 'bg-orange-500'}">
                    ${compatibility.score}%
                </div>
                <div class="compatibility-level text-xl font-semibold">
                    ${compatibility.compatibility === 'perfect' ? '🌟 Mükemmel Uyum' : 
                      compatibility.compatibility === 'high' ? '💖 Yüksek Uyum' : '💛 Orta Uyum'}
                </div>
                <p class="text-gray-700 mt-2">${compatibility.description}</p>
            </div>
        `;
        
        this.compatibilityResultSection.classList.remove('hidden');
        this.compatibilityResultSection.scrollIntoView({ behavior: 'smooth' });
    }

    showCompatibilityOption() {
        this.compatibilitySection.classList.remove('hidden');
    }

    async toggleTreesView() {
        if (this.treesGrid.classList.contains('hidden')) {
            await this.loadAllTrees();
            this.treesGrid.classList.remove('hidden');
            this.viewTreesBtn.textContent = '📖 Ağaç Takvimini Gizle';
        } else {
            this.treesGrid.classList.add('hidden');
            this.viewTreesBtn.textContent = '📖 Ağaç Takvimini Görüntüle';
        }
    }

    async loadAllTrees() {
        try {
            const response = await fetch('/all-trees');
            const data = await response.json();
            
            if (data.success) {
                this.displayAllTrees(data.trees);
            }
        } catch (error) {
            console.error('Failed to load trees:', error);
        }
    }

    displayAllTrees(trees) {
        this.treesGrid.innerHTML = `
            <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
                ${trees.map(treeData => {
                    const tree = treeData.tree;
                    const char = treeData.characteristics;
                    return `
                        <div class="tree-card bg-white rounded-xl p-4 shadow-md border border-green-200 hover:shadow-lg transition-shadow">
                            <div class="text-center mb-3">
                                <div class="text-3xl mb-2">${tree.symbol}</div>
                                <h5 class="font-bold text-primary">${tree.name}</h5>
                                <p class="text-sm text-gray-600">${tree.english_name}</p>
                                <p class="text-xs text-gray-500 mt-1">
                                    ${tree.start[1]}/${tree.start[0]} - ${tree.end[1]}/${tree.end[0]}
                                </p>
                            </div>
                            <div class="text-sm">
                                <p class="text-gray-700 mb-2"><strong>Element:</strong> ${tree.element}</p>
                                <p class="text-gray-700 mb-2"><strong>Anlam:</strong> ${tree.meaning}</p>
                                <p class="text-gray-700"><strong>Kişilik:</strong> ${char.personality[0]}</p>
                            </div>
                        </div>
                    `;
                }).join('')}
            </div>
        `;
    }

    async loadCurrentPeriod() {
        try {
            const today = new Date();
            const response = await fetch('/tree-fortune', {
                method: 'POST',
                headers: {
                    'Content-Type': 'application/json',
                },
                body: JSON.stringify({
                    birth_date: today.toISOString().split('T')[0]
                })
            });
            
            if (response.ok) {
                const data = await response.json();
                const tree = data.tree;
                this.currentPeriod.innerHTML = `
                    <div class="current-tree-info">
                        <div class="text-3xl mb-2">${tree.symbol}</div>
                        <div class="font-semibold text-lg">${tree.name} Dönemi</div>
                        <div class="text-sm text-gray-600">${tree.english_name}</div>
                        <div class="mt-2 text-sm">
                            <strong>Element:</strong> ${tree.element} | <strong>Anlam:</strong> ${tree.meaning}
                        </div>
                    </div>
                `;
            }
        } catch (error) {
            console.error('Failed to load current period:', error);
            this.currentPeriod.innerHTML = `
                <p class="text-gray-600">
                    🌳 Bugün Kelt ağaç takviminde özel bir dönemdeyiz.
                </p>
            `;
        }
    }

    setLoadingState(button, loading) {
        if (loading) {
            button.disabled = true;
            button.classList.add('opacity-75', 'cursor-not-allowed');
            button.textContent = '⏳ Yükleniyor...';
        } else {
            button.disabled = false;
            button.classList.remove('opacity-75', 'cursor-not-allowed');
            if (button === this.getTreeBtn) {
                button.textContent = '🌳 Ağacımı Keşfet';
            } else if (button === this.checkCompatibilityBtn) {
                button.textContent = '💕 Uyumluluğu Kontrol Et';
            }
        }
    }

    resetApp() {
        // Reset all inputs
        this.birthDateInput.value = '';
        this.partnerBirthDateInput.value = '';
        
        // Hide all result sections
        this.treeResultSection.classList.add('hidden');
        this.compatibilitySection.classList.add('hidden');
        this.compatibilityResultSection.classList.add('hidden');
        this.treesGrid.classList.add('hidden');
        
        // Reset view trees button
        this.viewTreesBtn.textContent = '📖 Ağaç Takvimini Görüntüle';
        
        // Scroll to top
        window.scrollTo({ top: 0, behavior: 'smooth' });
    }
}

// Initialize the Druid Tree Fortune app when the page loads
document.addEventListener('DOMContentLoaded', () => {
    new DruidTreeFortuneApp();
});
