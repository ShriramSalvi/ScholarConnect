// Main JavaScript for AI Scholarship Portal

// Multilingual Dictionary (English, Hindi, Marathi)
const translations = {
    en: {
        portal_title: "AI-Powered Scholarship Portal",
        portal_subtitle: "Empowering Rural & Underprivileged Students for Higher Education",
        nav_home: "Home",
        nav_scholarships: "Explore Scholarships",
        nav_calculator: "Eligibility Calculator",
        nav_faq: "FAQ & Guidance",
        nav_login: "Login",
        nav_register: "Register",
        hero_title: "Discover Scholarships Tailored to Your Profile",
        hero_desc: "Intelligent AI-powered matching based on your marks, family income, rural category, and stream.",
        btn_find_scholarships: "Find Matching Scholarships",
        btn_apply_now: "Apply Now",
        ai_match_score: "AI Compatibility Match"
    },
    hi: {
        portal_title: "एआई-संचालित छात्रवृत्ति पोर्टल",
        portal_subtitle: "ग्रामीण और वंचित छात्रों के उच्च शिक्षा के लिए सशक्तिकरण",
        nav_home: "मुख्य पृष्ठ",
        nav_scholarships: "छात्रवृत्तियां खोजें",
        nav_calculator: "पात्रता कैलकुलेटर",
        nav_faq: "मार्गदर्शन व प्रश्न",
        nav_login: "लॉग इन",
        nav_register: "पंजीकरण",
        hero_title: "अपनी प्रोफाइल के अनुसार छात्रवृत्तियां खोजें",
        hero_desc: "अंकों, पारिवारिक आय, ग्रामीण श्रेणी और पाठ्यक्रम के आधार पर स्मार्ट एआई मिलान।",
        btn_find_scholarships: "छात्रवृत्ति खोजें",
        btn_apply_now: "आवेदन करें",
        ai_match_score: "एआई अनुकूलता स्कोर"
    },
    mr: {
        portal_title: "एआय-सक्षम शिष्यवृत्ती पोर्टल",
        portal_subtitle: "ग्रामीण व वंचित विद्यार्थ्यांच्या उच्च शिक्षणासाठी सक्षमीकरण",
        nav_home: "मुख्यपृष्ठ",
        nav_scholarships: "शिष्यवृत्ती शोधा",
        nav_calculator: "पात्रता कॅल्क्युलेटर",
        nav_faq: "मार्गदर्शन व प्रश्न",
        nav_login: "लॉगिन",
        nav_register: "नोंदणी करा",
        hero_title: "तुमच्या शैक्षणिक प्रोफाइलनुसार योग्य शिष्यवृत्ती मिळवा",
        hero_desc: "गुण, कौटुंबिक उत्पन्न, ग्रामीण वर्ग आणि शिक्षण शाखानिहाय अचूक एआय शिफारसी.",
        btn_find_scholarships: "शिष्यवृत्ती शोधा",
        btn_apply_now: "अर्ज करा",
        ai_match_score: "एआय सुसंगतता स्कोअर"
    }
};

function changeLanguage(lang) {
    localStorage.setItem('portal_lang', lang);
    const dict = translations[lang] || translations.en;
    
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        if (dict[key]) {
            el.innerText = dict[key];
        }
    });
    
    // Update select element if present
    const langSelect = document.getElementById('language-switcher');
    if (langSelect) langSelect.value = lang;
}

document.addEventListener('DOMContentLoaded', () => {
    const savedLang = localStorage.getItem('portal_lang') || 'en';
    const langSelect = document.getElementById('language-switcher');
    if (langSelect) {
        langSelect.value = savedLang;
        langSelect.addEventListener('change', (e) => changeLanguage(e.target.value));
    }
    if (savedLang !== 'en') {
        changeLanguage(savedLang);
    }
    
    // Flash alerts auto-dismiss
    setTimeout(() => {
        const alerts = document.querySelectorAll('.flash-alert');
        alerts.forEach(a => {
            a.style.transition = 'opacity 0.5s ease';
            a.style.opacity = '0';
            setTimeout(() => a.remove(), 500);
        });
    }, 5000);
});

// Live Eligibility Calculator Modal AJAX
async function calculateLiveMatch(event) {
    if (event) event.preventDefault();
    const marks = document.getElementById('calc_marks')?.value || 75;
    const income = document.getElementById('calc_income')?.value || 200000;
    const category = document.getElementById('calc_category')?.value || 'General';
    const eduLevel = document.getElementById('calc_edu')?.value || 'Undergraduate';
    const state = document.getElementById('calc_state')?.value || 'Maharashtra';
    const rural = document.getElementById('calc_rural')?.value || 'Rural';
    
    const resultsContainer = document.getElementById('calc_results');
    if (!resultsContainer) return;
    
    resultsContainer.innerHTML = '<div class="text-center py-6"><div class="inline-block animate-spin rounded-full h-8 w-8 border-4 border-blue-600 border-t-transparent"></div><p class="mt-2 text-sm text-gray-600">Analyzing criteria with AI Engine...</p></div>';
    
    try {
        const response = await fetch('/api/live-match', {
            method: 'POST',
            headers: {'Content-Type': 'application/json'},
            body: JSON.stringify({
                marks: marks,
                income: income,
                category: category,
                education_level: eduLevel,
                state: state,
                rural_urban: rural
            })
        });
        
        const data = await response.json();
        if (data.status === 'success' && data.results.length > 0) {
            let html = '<div class="space-y-3 mt-4">';
            data.results.forEach(s => {
                const badgeBg = s.ai_match.badge_color === 'green' ? 'bg-emerald-100 text-emerald-800' :
                               s.ai_match.badge_color === 'blue' ? 'bg-blue-100 text-blue-800' : 'bg-amber-100 text-amber-800';
                html += `
                    <div class="p-4 border border-slate-200 rounded-xl hover:border-blue-400 transition bg-white shadow-sm flex flex-col md:flex-row md:items-center justify-between gap-3">
                        <div>
                            <span class="inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold ${badgeBg}">
                                ${s.ai_match.badge}
                            </span>
                            <h4 class="font-bold text-slate-800 mt-1">${s.title}</h4>
                            <p class="text-xs text-slate-500">${s.provider} • Award: <span class="font-semibold text-emerald-600">${s.award_amount}</span></p>
                        </div>
                        <a href="/scholarship/${s.slug}" class="px-4 py-2 bg-blue-600 hover:bg-blue-700 text-white text-xs font-semibold rounded-lg text-center transition">
                            View & Apply &rarr;
                        </a>
                    </div>
                `;
            });
            html += '</div>';
            resultsContainer.innerHTML = html;
        } else {
            resultsContainer.innerHTML = '<p class="text-center text-sm text-gray-500 py-4">No matching scholarships found for this criteria.</p>';
        }
    } catch (err) {
        resultsContainer.innerHTML = '<p class="text-center text-sm text-red-500 py-4">Error calculating live eligibility.</p>';
    }
}
