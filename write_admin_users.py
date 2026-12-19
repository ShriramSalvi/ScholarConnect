users_html = """{% extends "base.html" %}

{% block content %}
<div class="bg-slate-100 py-8 border-b border-slate-200">
    <div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div class="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4">
            <div>
                <a href="{{ url_for('admin.dashboard') }}" class="text-xs font-bold text-blue-600 hover:underline flex items-center gap-1 mb-1">
                    &larr; Back to Admin Dashboard
                </a>
                <h1 class="text-2xl sm:text-3xl font-black text-slate-900">Registered Students Directory</h1>
                <p class="text-xs text-slate-600 mt-0.5">Central database of all registered students, profile credentials, verification statuses, and awarded grant histories.</p>
            </div>

            <div class="flex items-center gap-3">
                <span class="px-3 py-1 bg-blue-100 text-blue-800 text-xs font-black rounded-xl border border-blue-200">
                    Total Registered: {{ total_registered }}
                </span>
                <span class="px-3 py-1 bg-emerald-100 text-emerald-800 text-xs font-black rounded-xl border border-emerald-200">
                    Awardees: {{ total_awardees }}
                </span>
            </div>
        </div>
    </div>
</div>

<div class="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-8 space-y-6">
    
    <!-- Filter Tabs & Search Header -->
    <div class="bg-white p-4 rounded-3xl border border-slate-200 shadow-sm flex flex-col md:flex-row justify-between items-center gap-4">
        <!-- Filter Tabs -->
        <div class="flex flex-wrap gap-2 text-xs">
            <a href="{{ url_for('admin.registered_users', filter='all') }}" class="px-3.5 py-1.5 rounded-xl font-bold transition {% if filter_type == 'all' %}bg-blue-600 text-white{% else %}bg-slate-100 text-slate-700 hover:bg-slate-200{% endif %}">
                All Registered ({{ total_registered }})
            </a>
            <a href="{{ url_for('admin.registered_users', filter='applied') }}" class="px-3.5 py-1.5 rounded-xl font-bold transition {% if filter_type == 'applied' %}bg-indigo-600 text-white{% else %}bg-slate-100 text-slate-700 hover:bg-slate-200{% endif %}">
                Active Applicants ({{ total_applicants }})
            </a>
            <a href="{{ url_for('admin.registered_users', filter='awarded') }}" class="px-3.5 py-1.5 rounded-xl font-bold transition {% if filter_type == 'awarded' %}bg-emerald-600 text-white{% else %}bg-slate-100 text-slate-700 hover:bg-slate-200{% endif %}">
                Successful Awardees ({{ total_awardees }})
            </a>
            <a href="{{ url_for('admin.registered_users', filter='no_docs') }}" class="px-3.5 py-1.5 rounded-xl font-bold transition {% if filter_type == 'no_docs' %}bg-amber-500 text-white{% else %}bg-slate-100 text-slate-700 hover:bg-slate-200{% endif %}">
                Pending Documents
            </a>
        </div>

        <!-- Search input -->
        <form action="{{ url_for('admin.registered_users') }}" method="GET" class="w-full md:w-auto flex items-center gap-2">
            {% if filter_type %}<input type="hidden" name="filter" value="{{ filter_type }}">{% endif %}
            <input type="text" name="q" value="{{ search_query }}" placeholder="Search by name, PRN, email, or college..." class="px-3.5 py-1.5 text-xs rounded-xl border border-slate-300 focus:ring-2 focus:ring-blue-500 focus:outline-none w-full md:w-72">
            <button type="submit" class="px-3.5 py-1.5 bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold rounded-xl transition">
                Search
            </button>
        </form>
    </div>

    <!-- Users Table -->
    <div class="bg-white rounded-3xl border border-slate-200 shadow-md overflow-hidden">
        {% if users %}
            <div class="overflow-x-auto">
                <table class="w-full text-left text-xs">
                    <thead>
                        <tr class="bg-slate-50 text-slate-400 font-bold uppercase border-b border-slate-200">
                            <th class="py-3.5 px-4">Student Profile</th>
                            <th class="py-3.5 px-4">Academic & PRN</th>
                            <th class="py-3.5 px-4">Category & Income</th>
                            <th class="py-3.5 px-4">Docs</th>
                            <th class="py-3.5 px-4">Applications Status</th>
                            <th class="py-3.5 px-4">Disbursed Total</th>
                            <th class="py-3.5 px-4">Registered Date</th>
                        </tr>
                    </thead>
                    <tbody class="divide-y divide-slate-100">
                        {% for u in users %}
                            <tr class="hover:bg-slate-50 transition">
                                <td class="py-4 px-4">
                                    <div class="flex items-center gap-2.5">
                                        <div class="w-8 h-8 rounded-full bg-blue-100 text-blue-700 font-bold flex items-center justify-center text-xs flex-shrink-0">
                                            {{ u.name[0] }}
                                        </div>
                                        <div>
                                            <strong class="text-slate-900 text-sm block">{{ u.name }}</strong>
                                            <span class="text-[11px] text-slate-500">{{ u.email }}</span>
                                            <span class="text-[10px] text-slate-400 block">{{ u.phone }}</span>
                                        </div>
                                    </div>
                                </td>

                                <td class="py-4 px-4 text-slate-700">
                                    <span class="font-mono font-bold text-blue-700 block">{{ u.prn_no or 'PRN Pending' }}</span>
                                    <span class="text-[11px] text-slate-600 block">{{ u.course_branch or u.current_education_level or 'Undergraduate' }}</span>
                                    <span class="text-[10px] text-slate-400 max-w-[180px] truncate block">{{ u.college_name or "JSPM's RSCOE Pune" }}</span>
                                </td>

                                <td class="py-4 px-4 text-slate-700">
                                    <div class="flex items-center gap-1.5 mb-1">
                                        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-purple-100 text-purple-800">{{ u.category or 'General' }}</span>
                                        <span class="px-2 py-0.5 rounded text-[10px] font-bold bg-emerald-100 text-emerald-800">{{ u.rural_urban or 'Rural' }}</span>
                                    </div>
                                    <span class="text-[11px] text-slate-600 font-semibold block">Income: ₹{{ "{:,.0f}".format(u.annual_income or 0) }}/yr</span>
                                    <span class="text-[10px] text-slate-500">Marks: <strong>{{ u.marks_current or 0 }}%</strong></span>
                                </td>

                                <td class="py-4 px-4">
                                    <span class="px-2.5 py-1 rounded-full text-[10px] font-bold {% if u.total_documents > 0 %}bg-blue-100 text-blue-800{% else %}bg-amber-100 text-amber-800{% endif %}">
                                        {{ u.total_documents }} Uploaded
                                    </span>
                                </td>

                                <td class="py-4 px-4">
                                    <span class="font-bold text-slate-900 block">{{ u.total_applications }} Submitted</span>
                                    <span class="text-[11px] font-semibold text-emerald-700">{{ u.successful_applications }} Approved/Disbursed</span>
                                </td>

                                <td class="py-4 px-4">
                                    {% if u.total_awarded_amount > 0 %}
                                        <span class="font-black text-emerald-700 text-sm">₹{{ "{:,.2f}".format(u.total_awarded_amount) }}</span>
                                        <span class="text-[10px] text-teal-600 font-bold block">DBT Completed</span>
                                    {% else %}
                                        <span class="text-slate-400 font-medium">₹0.00</span>
                                    {% endif %}
                                </td>

                                <td class="py-4 px-4 text-slate-500 text-[11px]">
                                    <div>{{ u.created_at.split()[0] if u.created_at else '2026-08-20' }}</div>
                                    <span class="text-[10px] text-slate-400">Last login: {{ u.last_login_at.split()[0] if u.last_login_at else 'Active' }}</span>
                                </td>
                            </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        {% else %}
            <div class="p-12 text-center text-slate-400">
                <i data-lucide="user-x" class="w-12 h-12 mx-auto mb-2 text-slate-300"></i>
                <p class="text-sm font-semibold">No registered students found matching the query.</p>
            </div>
        {% endif %}
    </div>
</div>
{% endblock %}
"""

with open("templates/admin/users.html", "w", encoding="utf-8") as f:
    f.write(users_html)
print("templates/admin/users.html written successfully!")
