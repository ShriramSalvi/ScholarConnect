base_html = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{{ title or "ScholarConnect - JSPM RSCOE Pune E&TC | AI Scholarship Platform" }}</title>
    <!-- Tailwind CSS CDN -->
    <script src="https://cdn.tailwindcss.com"></script>
    <script>
        tailwind.config = {
            theme: {
                extend: {
                    colors: {
                        primary: '#1e40af',
                        secondary: '#059669',
                        brand: {
                            50: '#eff6ff',
                            100: '#dbeafe',
                            500: '#3b82f6',
                            600: '#2563eb',
                            700: '#1d4ed8',
                            900: '#1e3a8a',
                        }
                    }
                }
            }
        }
    </script>
    <!-- Lucide Icons -->
    <script src="https://unpkg.com/lucide@latest"></script>
    <link rel="stylesheet" href="{{ url_for('static', filename='css/styles.css') }}">
</head>
<body class="bg-slate-50 text-slate-800 flex flex-col min-h-screen font-sans antialiased">

    <!-- Top Branding Notification Bar -->
    <div class="bg-gradient-to-r from-blue-950 via-slate-900 to-indigo-950 text-white text-xs py-2 px-4 shadow-sm border-b border-slate-800">
        <div class="max-w-7xl mx-auto flex justify-between items-center">
            <div class="flex items-center space-x-2">
                <span class="bg-amber-400 text-slate-900 px-2 py-0.5 rounded font-black uppercase text-[10px] tracking-wider">AI Powered</span>
                <span class="font-semibold text-slate-200">ScholarConnect - JSPM RSCOE Pune E&TC</span>
                <span class="hidden md:inline text-slate-400">• Empowering Rural & Underprivileged Students</span>
            </div>
            
            <div class="flex items-center space-x-4">
                <!-- Session Expiration Timer (If Logged In) -->
                {% if current_user %}
                    <div id="session-timer-badge" class="hidden sm:flex items-center gap-1.5 bg-blue-900/60 border border-blue-700/60 text-blue-200 px-2.5 py-0.5 rounded-full text-[11px] font-mono font-medium">
                        <i data-lucide="clock" class="w-3 h-3 text-amber-400"></i>
                        <span>Session: <span id="session-countdown">30:00</span></span>
                    </div>
                {% endif %}

                <!-- Language Switcher -->
                <div class="flex items-center space-x-1">
                    <i data-lucide="globe" class="w-3.5 h-3.5 text-slate-400"></i>
                    <select id="language-switcher" class="bg-transparent text-white text-xs border-none focus:ring-0 cursor-pointer font-medium">
                        <option value="en" class="text-slate-900">English</option>
                        <option value="hi" class="text-slate-900">हिन्दी (Hindi)</option>
                        <option value="mr" class="text-slate-900">मराठी (Marathi)</option>
                    </select>
                </div>
            </div>
        </div>
    </div>

    <!-- Main Navigation Header -->
    <header class="bg-white border-b border-slate-200 sticky top-0 z-50 shadow-sm">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="flex justify-between h-16">
                <!-- Brand Logo -->
                <div class="flex items-center">
                    <a href="{{ url_for('public.index') }}" class="flex items-center space-x-3">
                        <div class="w-10 h-10 rounded-xl bg-gradient-to-tr from-blue-700 to-indigo-600 flex items-center justify-center text-white font-black text-xl shadow-md">
                            S
                        </div>
                        <div>
                            <span class="font-extrabold text-lg text-slate-900 tracking-tight flex items-center gap-1.5">
                                Scholar<span class="text-blue-600">Connect</span>
                                <span class="bg-blue-100 text-blue-800 text-[10px] font-bold px-1.5 py-0.5 rounded">AI</span>
                            </span>
                            <span class="block text-[10px] text-slate-500 font-semibold -mt-1">JSPM RSCOE Pune E&TC</span>
                        </div>
                    </a>
                    
                    <!-- Desktop Navigation Links -->
                    <nav class="hidden md:flex ml-8 space-x-6">
                        <a href="{{ url_for('public.index') }}" class="text-slate-600 hover:text-blue-600 px-3 py-2 text-sm font-semibold transition" data-i18n="nav_home">Home</a>
                        <a href="{{ url_for('public.scholarship_list') }}" class="text-slate-600 hover:text-blue-600 px-3 py-2 text-sm font-semibold transition" data-i18n="nav_scholarships">Scholarships</a>
                        <a href="{{ url_for('public.faq') }}" class="text-slate-600 hover:text-blue-600 px-3 py-2 text-sm font-semibold transition" data-i18n="nav_faq">Guidance & FAQ</a>
                        <a href="{{ url_for('public.about') }}" class="text-slate-600 hover:text-blue-600 px-3 py-2 text-sm font-semibold transition">About Project</a>
                    </nav>
                </div>

                <!-- Right Action Buttons & User Menu -->
                <div class="flex items-center space-x-3">
                    {% if current_user %}
                        {% if current_user.role == 'student' %}
                            <!-- Notifications Bell Dropdown -->
                            <div class="relative" id="notification-container">
                                <button onclick="toggleNotificationDropdown()" class="relative p-2 rounded-xl text-slate-600 hover:text-blue-600 hover:bg-slate-100 transition" title="Scholarship Eligibility Alerts">
                                    <i data-lucide="bell" class="w-5 h-5"></i>
                                    {% if unread_notifications > 0 %}
                                        <span class="absolute top-1 right-1 w-4 h-4 bg-rose-500 text-white rounded-full text-[10px] font-black flex items-center justify-center animate-pulse">
                                            {{ unread_notifications }}
                                        </span>
                                    {% endif %}
                                </button>

                                <!-- Dropdown panel -->
                                <div id="notification-dropdown" class="hidden absolute right-0 mt-2 w-80 sm:w-96 bg-white rounded-2xl shadow-2xl border border-slate-200 py-3 z-50">
                                    <div class="px-4 pb-2 border-b border-slate-100 flex justify-between items-center">
                                        <span class="font-extrabold text-xs text-slate-800 uppercase tracking-wider flex items-center gap-1.5">
                                            <i data-lucide="sparkles" class="w-3.5 h-3.5 text-emerald-600"></i>
                                            AI Eligibility Alerts
                                        </span>
                                        <button onclick="markNotificationsRead()" class="text-[11px] font-bold text-blue-600 hover:underline">Mark all read</button>
                                    </div>
                                    <div class="max-h-72 overflow-y-auto divide-y divide-slate-100 text-xs px-2" id="notification-list">
                                        <a href="{{ url_for('student.recommendations') }}" class="p-3 block rounded-xl hover:bg-slate-50 transition">
                                            <strong class="text-slate-900 block font-bold">✨ Personalized Match Ready</strong>
                                            <p class="text-slate-600 text-[11px] mt-0.5">Click to view all high-compatibility scholarships recommended for you.</p>
                                        </a>
                                    </div>
                                </div>
                            </div>

                            <a href="{{ url_for('student.recommendations') }}" class="hidden sm:inline-flex items-center gap-1.5 bg-gradient-to-r from-emerald-600 to-teal-600 hover:from-emerald-700 hover:to-teal-700 text-white px-3.5 py-1.5 rounded-xl text-xs font-bold shadow transition">
                                <i data-lucide="sparkles" class="w-3.5 h-3.5"></i>
                                AI Matches
                            </a>

                            <a href="{{ url_for('student.dashboard') }}" class="inline-flex items-center gap-2 text-slate-700 hover:text-blue-600 text-sm font-semibold px-3 py-1.5 rounded-xl hover:bg-slate-100 transition">
                                <div class="w-7 h-7 rounded-full bg-blue-100 text-blue-700 flex items-center justify-center font-bold text-xs">
                                    {{ current_user.name[0] }}
                                </div>
                                <span class="hidden md:inline">{{ current_user.name.split()[0] }}</span>
                            </a>
                        {% elif current_user.role == 'admin' %}
                            <a href="{{ url_for('admin.registered_users') }}" class="inline-flex items-center gap-1.5 bg-slate-100 hover:bg-slate-200 text-slate-800 px-3 py-1.5 rounded-xl text-xs font-bold border border-slate-300 transition">
                                <i data-lucide="users" class="w-3.5 h-3.5 text-blue-600"></i>
                                Registered Users
                            </a>
                            <a href="{{ url_for('admin.dashboard') }}" class="inline-flex items-center gap-1.5 bg-purple-600 hover:bg-purple-700 text-white px-3.5 py-1.5 rounded-xl text-xs font-bold shadow transition">
                                <i data-lucide="shield-check" class="w-4 h-4"></i>
                                Admin Panel
                            </a>
                        {% endif %}
                        <a href="{{ url_for('auth.logout') }}" class="text-slate-500 hover:text-rose-600 p-2 rounded-xl hover:bg-rose-50 transition" title="Secure Logout">
                            <i data-lucide="log-out" class="w-4 h-4"></i>
                        </a>
                    {% else %}
                        <a href="{{ url_for('auth.login') }}" class="text-slate-700 hover:text-blue-600 px-3.5 py-2 text-sm font-semibold transition" data-i18n="nav_login">Login</a>
                        <a href="{{ url_for('auth.register') }}" class="bg-blue-600 hover:bg-blue-700 text-white px-4 py-2 rounded-xl text-sm font-bold shadow-md shadow-blue-500/20 transition" data-i18n="nav_register">
                            Register Free
                        </a>
                    {% endif %}
                </div>
            </div>
        </div>
    </header>

    <!-- Flash Alert Messages -->
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% if messages %}
            <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 mt-4 space-y-2">
                {% for category, message in messages %}
                    <div class="flash-alert p-4 rounded-2xl flex items-center justify-between shadow-sm border {% if category == 'success' %}bg-emerald-50 border-emerald-200 text-emerald-800{% elif category == 'danger' %}bg-rose-50 border-rose-200 text-rose-800{% elif category == 'warning' %}bg-amber-50 border-amber-200 text-amber-800{% else %}bg-blue-50 border-blue-200 text-blue-800{% endif %}">
                        <div class="flex items-center space-x-3">
                            {% if category == 'success' %}
                                <i data-lucide="check-circle-2" class="w-5 h-5 text-emerald-600 flex-shrink-0"></i>
                            {% elif category == 'danger' %}
                                <i data-lucide="alert-circle" class="w-5 h-5 text-rose-600 flex-shrink-0"></i>
                            {% elif category == 'warning' %}
                                <i data-lucide="alert-triangle" class="w-5 h-5 text-amber-600 flex-shrink-0"></i>
                            {% else %}
                                <i data-lucide="info" class="w-5 h-5 text-blue-600 flex-shrink-0"></i>
                            {% endif %}
                            <span class="text-sm font-medium">{{ message }}</span>
                        </div>
                        <button onclick="this.parentElement.remove()" class="text-slate-400 hover:text-slate-600">
                            <i data-lucide="x" class="w-4 h-4"></i>
                        </button>
                    </div>
                {% endfor %}
            </div>
        {% endif %}
    {% endwith %}

    <!-- Main Body Content -->
    <main class="flex-grow">
        {% block content %}{% endblock %}
    </main>

    <!-- Footer -->
    <footer class="bg-slate-900 text-slate-300 pt-12 pb-8 border-t border-slate-800 mt-16">
        <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div class="grid grid-cols-1 md:grid-cols-4 gap-8 mb-8">
                <div>
                    <div class="flex items-center space-x-2 mb-3">
                        <div class="w-8 h-8 rounded-lg bg-blue-600 flex items-center justify-center text-white font-bold">S</div>
                        <span class="font-bold text-white text-lg">ScholarConnect <span class="text-blue-400">AI</span></span>
                    </div>
                    <p class="text-xs text-slate-400 leading-relaxed mb-4">
                        A personalized scholarship facilitation and recommendation platform engineered for rural and underprivileged students.
                    </p>
                    <p class="text-[11px] text-slate-500">
                        Department of Electronics & Telecommunication Engineering<br>
                        <strong>JSPM's Rajarshi Shahu College of Engineering, Pune</strong>
                    </p>
                </div>
                
                <div>
                    <h4 class="font-bold text-white text-sm mb-3">Explore Schemes</h4>
                    <ul class="space-y-2 text-xs text-slate-400">
                        <li><a href="{{ url_for('public.scholarship_list', provider_type='Government') }}" class="hover:text-white transition">Government Scholarships</a></li>
                        <li><a href="{{ url_for('public.scholarship_list', provider_type='Corporate / CSR') }}" class="hover:text-white transition">Corporate & CSR Grants</a></li>
                        <li><a href="{{ url_for('public.scholarship_list', gender='Female') }}" class="hover:text-white transition">Girls Tech / Pragati Scholarships</a></li>
                        <li><a href="{{ url_for('public.scholarship_list', category='OBC') }}" class="hover:text-white transition">Reserved & Rural Quota Grants</a></li>
                    </ul>
                </div>

                <div>
                    <h4 class="font-bold text-white text-sm mb-3">System Flow (Fig 3.1)</h4>
                    <ul class="space-y-1.5 text-xs text-slate-400">
                        <li class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 bg-blue-500 rounded-full"></span> 1. Student Login / Signup</li>
                        <li class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 bg-blue-500 rounded-full"></span> 2. Profile & Doc Upload</li>
                        <li class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 bg-blue-500 rounded-full"></span> 3. AI Scholarship Matching</li>
                        <li class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 bg-blue-500 rounded-full"></span> 4. Application Submission</li>
                        <li class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 bg-blue-500 rounded-full"></span> 5. Verification & Approval</li>
                        <li class="flex items-center gap-1.5"><span class="w-1.5 h-1.5 bg-blue-500 rounded-full"></span> 6. Fund Disbursement (DBT)</li>
                    </ul>
                </div>

                <div>
                    <h4 class="font-bold text-white text-sm mb-3">Project Contributors</h4>
                    <p class="text-xs text-slate-400 mb-2">Project Team Members:</p>
                    <ul class="text-xs text-slate-300 space-y-1">
                        <li>• Purva Deshmukh (PRN: RBT23ET052)</li>
                        <li>• Anand Ankade (PRN: RBT23ET003)</li>
                        <li>• Shriram Salvi (PRN: RBT23ET080)</li>
                    </ul>
                    <p class="text-[11px] text-slate-500 mt-2">Under Guide: Dr. Swati Bhisikar</p>
                </div>
            </div>
            
            <div class="border-t border-slate-800 pt-6 flex flex-col sm:flex-row justify-between items-center text-xs text-slate-500">
                <p>&copy; {{ now_year }} ScholarConnect - JSPM RSCOE Pune E&TC. All rights reserved.</p>
                <div class="flex space-x-4 mt-2 sm:mt-0">
                    <a href="{{ url_for('public.faq') }}" class="hover:text-slate-400">Student Guide</a>
                    <a href="{{ url_for('public.scholarship_list') }}" class="hover:text-slate-400">All Scholarships</a>
                    <a href="{{ url_for('auth.login') }}" class="hover:text-slate-400">Portal Login</a>
                </div>
            </div>
        </div>
    </footer>

    <!-- Session Countdown & Notification Script -->
    <script>
        // Session Expiration Countdown Timer (30 mins)
        let expireTime = {{ session.get('session_expires_timestamp', 0) }};
        if (expireTime > 0) {
            function updateSessionTimer() {
                const nowSec = Math.floor(Date.now() / 1000);
                const remaining = expireTime - nowSec;
                const timerElem = document.getElementById('session-countdown');
                if (timerElem) {
                    if (remaining <= 0) {
                        timerElem.innerText = "00:00";
                        window.location.href = "{{ url_for('auth.logout') }}";
                    } else {
                        const m = Math.floor(remaining / 60);
                        const s = remaining % 60;
                        timerElem.innerText = `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
                    }
                }
            }
            setInterval(updateSessionTimer, 1000);
            updateSessionTimer();
        }

        // Notification Toggle
        function toggleNotificationDropdown() {
            const dropdown = document.getElementById('notification-dropdown');
            if (dropdown) dropdown.classList.toggle('hidden');
        }

        async function markNotificationsRead() {
            try {
                await fetch("{{ url_for('student.mark_all_notifications_read') }}", {method: 'POST'});
                const badge = document.querySelector('#notification-container span');
                if (badge) badge.remove();
            } catch(e) {}
        }
    </script>
    <script src="{{ url_for('static', filename='js/main.js') }}"></script>
    <script>
        lucide.createIcons();
    </script>
</body>
</html>
"""

with open("templates/base.html", "w", encoding="utf-8") as f:
    f.write(base_html)
print("templates/base.html updated with ScholarConnect theme, session countdown, and notification bell!")
