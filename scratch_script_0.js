
        const AUTH_STORAGE_KEY = 'cerebro_admin_token';
        const ROLE_STORAGE_KEY = 'cerebro_user_role';
        const TITLE_STORAGE_KEY = 'cerebro_user_title';

        const isDirectAdminUrl = window.location.pathname.startsWith('/admin');
        const isDirectQabulUrl = window.location.pathname.startsWith('/qabul');

        let adminToken = localStorage.getItem(AUTH_STORAGE_KEY);
        let userRole = localStorage.getItem(ROLE_STORAGE_KEY) || (isDirectAdminUrl ? 'admin' : 'qabul');
        let userTitle = localStorage.getItem(TITLE_STORAGE_KEY) || (userRole === 'admin' ? "Bosh Administrator" : "Qabul Bo'limi");

        if (isDirectAdminUrl && userRole !== 'admin') {
            userRole = 'admin';
            userTitle = 'Bosh Administrator';
            localStorage.setItem(ROLE_STORAGE_KEY, 'admin');
            localStorage.setItem(TITLE_STORAGE_KEY, 'Bosh Administrator');
        } else if (isDirectQabulUrl && userRole !== 'qabul') {
            userRole = 'qabul';
            userTitle = "Qabul Bo'limi";
            localStorage.setItem(ROLE_STORAGE_KEY, 'qabul');
            localStorage.setItem(TITLE_STORAGE_KEY, "Qabul Bo'limi");
        }

        let allAdminQueues = [];
        let allAdminDoctors = [];
        let allAdminServices = [];
        let currentFilter = 'all';
        let adminWs = null;

        document.addEventListener('DOMContentLoaded', () => {
            if (adminToken) {
                showDashboard();
            } else {
                showLogin();
            }

            document.getElementById('admin-quick-add-form').addEventListener('submit', handleQuickAdd);
            document.getElementById('clinic-settings-form').addEventListener('submit', handleSaveClinic);
            document.getElementById('doctor-form').addEventListener('submit', handleSaveDoctor);
            document.getElementById('service-form').addEventListener('submit', handleSaveService);

            initAdminWebSocket();

            // Auto-refresh queues every 4 seconds
            setInterval(() => {
                if (adminToken) {
                    loadAdminQueues(false);
                }
            }, 4000);
        });

        async function selectQuickAccount(username, password) {
            const uEl = document.getElementById('login-username');
            const pEl = document.getElementById('login-password');
            if (uEl) uEl.value = username;
            if (pEl) pEl.value = password;
            await doLoginRequest(username, password);
        }

        function showLogin() {
            document.getElementById('admin-login-screen').classList.remove('hidden');
            document.getElementById('admin-dashboard-app').classList.add('hidden');
        }

        function showDashboard() {
            document.getElementById('admin-login-screen').classList.add('hidden');
            document.getElementById('admin-dashboard-app').classList.remove('hidden');

            // Apply role-based visibility
            const navTabs = document.getElementById('admin-nav-tabs');
            const headerRole = document.getElementById('app-header-role-title');
            const userIcon = document.getElementById('app-user-icon');
            const userLabel = document.getElementById('app-user-label');
            const roleBtn = document.getElementById('btn-role-switcher');

            if (headerRole) headerRole.textContent = userTitle;
            if (userLabel) userLabel.textContent = userRole;

            if (userRole === 'admin') {
                // Show all management tabs
                if (navTabs) navTabs.classList.remove('hidden');
                if (userIcon) userIcon.textContent = '👑';
                if (roleBtn) {
                    roleBtn.className = "px-3 py-1.5 bg-emerald-950/80 hover:bg-emerald-900 text-emerald-300 border border-emerald-800 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 cursor-pointer shadow-sm";
                    roleBtn.innerHTML = "<span>🏢</span><span>Qabulxonaga O'tish</span>";
                }
                loadAdminDoctors();
                loadAdminServices();
                loadAdminClinic();
            } else {
                // Reception (qabul) role: Hide tabs, only show Queues & Quick Add
                if (navTabs) navTabs.classList.add('hidden');
                if (userIcon) userIcon.textContent = '🏢';
                if (roleBtn) {
                    roleBtn.className = "px-3 py-1.5 bg-cyan-950/80 hover:bg-cyan-900 text-cyan-300 border border-cyan-800 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 cursor-pointer shadow-sm";
                    roleBtn.innerHTML = "<span>👑</span><span>Bosh Admin Panelga O'tish</span>";
                }
                switchTab('queues');
                loadAdminDoctors();
            }

            loadAdminQueues(true);
        }

        async function doLoginRequest(u, p) {
            const err = document.getElementById('login-error-msg');
            const btn = document.getElementById('btn-login-submit');

            if (!u || !p) {
                if (err) {
                    err.classList.remove('hidden');
                    err.textContent = "Login va parolni kiriting!";
                }
                return false;
            }

            if (btn) {
                btn.innerHTML = `<span>⏳ Kirilmoqda...</span>`;
            }

            try {
                const res = await fetch('/api/admin/login', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({username: u, password: p})
                });
                const data = await res.json();
                if (res.ok && data.success) {
                    if (data.redirect_url) {
                        window.location.href = data.redirect_url;
                        return false;
                    }

                    adminToken = data.token;
                    userRole = data.user.role;
                    userTitle = data.user.role_title;

                    localStorage.setItem(AUTH_STORAGE_KEY, adminToken);
                    localStorage.setItem(ROLE_STORAGE_KEY, userRole);
                    localStorage.setItem(TITLE_STORAGE_KEY, userTitle);

                    if (err) err.classList.add('hidden');
                    showDashboard();
                } else {
                    if (err) {
                        err.classList.remove('hidden');
                        err.textContent = data.detail || "Login yoki parol noto'g'ri!";
                    }
                }
            } catch (err) {
                console.error(err);
                alert('Server bilan aloqa xatoligi yuz berdi!');
            } finally {
                if (btn) {
                    btn.innerHTML = `<span>Tizimga Kirish</span>`;
                }
            }
            return false;
        }

        async function handleLogin(e) {
            if (e && e.preventDefault) e.preventDefault();
            if (e && e.stopPropagation) e.stopPropagation();
            const u = (document.getElementById('login-username')?.value || '').trim().toLowerCase();
            const p = (document.getElementById('login-password')?.value || '').trim();
            return await doLoginRequest(u, p);
        }

        function toggleRoleSwitch() {
            if (userRole === 'admin') {
                switchToRole('qabul');
            } else {
                switchToRole('admin');
            }
        }

        function switchToRole(role) {
            userRole = role;
            userTitle = role === 'admin' ? 'Bosh Administrator' : "Qabul Bo'limi";
            localStorage.setItem(ROLE_STORAGE_KEY, userRole);
            localStorage.setItem(TITLE_STORAGE_KEY, userTitle);
            showDashboard();
            showToast(`${userTitle} rejimiga o'tildi`, "info");
        }

        function adminLogout() {
            localStorage.removeItem(AUTH_STORAGE_KEY);
            localStorage.removeItem(ROLE_STORAGE_KEY);
            localStorage.removeItem(TITLE_STORAGE_KEY);
            adminToken = null;
            showLogin();
        }

        function switchTab(tab) {
            ['queues', 'doctors', 'services', 'clinic'].forEach(t => {
                const content = document.getElementById(`tab-content-${t}`);
                const btn = document.getElementById(`tab-btn-${t}`);
                if (content) content.classList.add('hidden');
                if (btn) btn.className = 'py-3 border-b-2 border-transparent text-slate-400 hover:text-white flex items-center space-x-2';
            });

            const targetContent = document.getElementById(`tab-content-${tab}`);
            const targetBtn = document.getElementById(`tab-btn-${tab}`);
            if (targetContent) targetContent.classList.remove('hidden');
            if (targetBtn) targetBtn.className = 'py-3 border-b-2 border-cyan-400 text-cyan-400 flex items-center space-x-2';
        }

        // Modern Toast Notification
        function showToast(message, type = 'success') {
            const container = document.getElementById('toast-container');
            if (!container) return;
            const toast = document.createElement('div');
            const bgClass = type === 'success' 
                ? 'bg-emerald-950/95 border-emerald-500/50 text-emerald-300' 
                : 'bg-rose-950/95 border-rose-500/50 text-rose-300';
            toast.className = `px-4 py-3 rounded-2xl border text-xs sm:text-sm font-bold shadow-2xl backdrop-blur-md transition-all duration-300 transform translate-y-2 opacity-0 flex items-center space-x-2 ${bgClass}`;
            toast.innerHTML = `<span>${type === 'success' ? '✅' : '⚠️'}</span><span>${message}</span>`;
            container.appendChild(toast);
            requestAnimationFrame(() => toast.classList.remove('translate-y-2', 'opacity-0'));
            setTimeout(() => {
                toast.classList.add('opacity-0', 'translate-y-2');
                setTimeout(() => toast.remove(), 300);
            }, 3000);
        }

        async function loadAdminDoctors() {
            try {
                const res = await fetch('/api/doctors');
                allAdminDoctors = await res.json();
                
                // Populate Quick Add select
                const sel = document.getElementById('quick-doctor-select');
                if (sel) {
                    sel.innerHTML = '';
                    allAdminDoctors.forEach(d => {
                        const opt = document.createElement('option');
                        opt.value = d.id;
                        opt.textContent = `${d.full_name} (${d.room_number})`;
                        sel.appendChild(opt);
                    });
                }

                // Populate Doctors Tab table
                const tbody = document.getElementById('admin-doctors-tbody');
                if (tbody) {
                    tbody.innerHTML = allAdminDoctors.map(d => `
                        <tr class="hover:bg-slate-800/40">
                            <td class="py-3 px-4 font-bold text-white">${d.full_name}</td>
                            <td class="py-3 px-4 text-slate-300">${d.specialty}</td>
                            <td class="py-3 px-4 text-cyan-400 font-mono font-bold">${d.room_number}</td>
                            <td class="py-3 px-4 font-mono">${d.avg_consultation_minutes} daq</td>
                            <td class="py-3 px-4">
                                <span class="px-2 py-0.5 rounded-full ${d.status === 'active' ? 'bg-emerald-950 text-emerald-400' : 'bg-slate-800 text-slate-400'} text-xs font-bold">
                                    ${d.status}
                                </span>
                            </td>
                            <td class="py-3 px-4 text-center">
                                <button onclick="openDoctorModal(${d.id})" class="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-cyan-300 rounded-lg text-xs font-bold transition mr-1">
                                    ✏️ Tahrirlash
                                </button>
                                <button onclick="deleteDoctor(${d.id})" class="px-2.5 py-1 bg-rose-950 hover:bg-rose-900 text-rose-300 rounded-lg text-xs font-bold transition">
                                    🗑️ O'chirish
                                </button>
                            </td>
                        </tr>
                    `).join('');
                }
            } catch (e) {
                console.error(e);
            }
        }

        async function loadAdminServices() {
            try {
                const res = await fetch('/api/services');
                allAdminServices = await res.json();
                const tbody = document.getElementById('admin-services-tbody');
                if (tbody) {
                    tbody.innerHTML = allAdminServices.map(s => `
                        <tr class="hover:bg-slate-800/40">
                            <td class="py-3 px-4 font-bold text-cyan-300">${s.category}</td>
                            <td class="py-3 px-4 font-semibold text-white">${s.name}</td>
                            <td class="py-3 px-4 font-mono font-bold text-emerald-400">${Number(s.price).toLocaleString()} so'm</td>
                            <td class="py-3 px-4 text-center">
                                <button onclick="openServiceModal(${s.id})" class="px-2.5 py-1 bg-slate-800 hover:bg-slate-700 text-cyan-300 rounded-lg text-xs font-bold transition mr-1">
                                    ✏️ Tahrirlash
                                </button>
                                <button onclick="deleteService(${s.id})" class="px-2.5 py-1 bg-rose-950 hover:bg-rose-900 text-rose-300 rounded-lg text-xs font-bold transition">
                                    🗑️ O'chirish
                                </button>
                            </td>
                        </tr>
                    `).join('');
                }
            } catch (e) {
                console.error(e);
            }
        }

        async function loadAdminClinic() {
            try {
                const res = await fetch('/api/admin/clinic');
                const c = await res.json();
                if (c) {
                    if (document.getElementById('clinic-name')) document.getElementById('clinic-name').value = c.name || '';
                    if (document.getElementById('clinic-license-num')) document.getElementById('clinic-license-num').value = c.license_number || '';
                    if (document.getElementById('clinic-reestr-num')) document.getElementById('clinic-reestr-num').value = c.reestr_number || '';
                    if (document.getElementById('clinic-stir')) document.getElementById('clinic-stir').value = c.stir || '';
                    if (document.getElementById('clinic-phone')) document.getElementById('clinic-phone').value = c.phone_primary || '';
                    if (document.getElementById('clinic-authority')) document.getElementById('clinic-authority').value = c.issuing_authority || '';
                    if (document.getElementById('clinic-address')) document.getElementById('clinic-address').value = c.address || '';
                    if (document.getElementById('clinic-queue-start')) document.getElementById('clinic-queue-start').value = c.queue_start_time || '08:00';
                    if (document.getElementById('clinic-queue-end')) document.getElementById('clinic-queue-end').value = c.queue_end_time || '16:00';
                    if (document.getElementById('clinic-sunday-closed')) document.getElementById('clinic-sunday-closed').value = (c.sunday_closed !== false) ? 'true' : 'false';
                }
            } catch (e) {
                console.error(e);
            }
        }

        async function handleSaveClinic(e) {
            e.preventDefault();
            const payload = {
                name: document.getElementById('clinic-name').value.trim(),
                license_number: document.getElementById('clinic-license-num').value.trim(),
                reestr_number: document.getElementById('clinic-reestr-num').value.trim(),
                stir: document.getElementById('clinic-stir').value.trim(),
                phone_primary: document.getElementById('clinic-phone').value.trim(),
                issuing_authority: document.getElementById('clinic-authority').value.trim(),
                address: document.getElementById('clinic-address').value.trim(),
                queue_start_time: document.getElementById('clinic-queue-start')?.value || '08:00',
                queue_end_time: document.getElementById('clinic-queue-end')?.value || '16:00',
                sunday_closed: document.getElementById('clinic-sunday-closed')?.value === 'true'
            };

            try {
                const res = await fetch('/api/admin/clinic', {
                    method: 'PUT',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                if (res.ok) {
                    showToast("Klinika va sayt ma'lumotlari muvaffaqiyatli saqlandi!", "success");
                } else {
                    alert("Saqlashda xatolik yuz berdi");
                }
            } catch (e) {
                console.error(e);
            }
        }

        let selectedDateFilter = ''; // '' means today, or YYYY-MM-DD, or 'all'

        function onDatePickerChange() {
            const val = document.getElementById('admin-calendar-date').value;
            if (val) {
                selectedDateFilter = val;
                loadAdminQueues(true);
            }
        }

        function setQuickDate(type) {
            const dateInput = document.getElementById('admin-calendar-date');
            if (type === 'today') {
                const todayStr = new Date().toISOString().split('T')[0];
                if (dateInput) dateInput.value = todayStr;
                selectedDateFilter = todayStr;
            } else if (type === 'yesterday') {
                const y = new Date();
                y.setDate(y.getDate() - 1);
                const yStr = y.toISOString().split('T')[0];
                if (dateInput) dateInput.value = yStr;
                selectedDateFilter = yStr;
            } else if (type === 'all') {
                if (dateInput) dateInput.value = '';
                selectedDateFilter = 'all';
            }
            loadAdminQueues(true);
        }

        function printFilteredReport() {
            window.print();
        }

        function exportQueuesCSV() {
            if (!allAdminQueues || allAdminQueues.length === 0) {
                alert("Eksport qilish uchun ma'lumotlar yo'q!");
                return;
            }
            const headers = ["Talon №", "Bemor F.I.SH.", "Telefon", "Sana_Vaqt", "Shifokor", "Xona", "Turi", "Tolov_Summasi", "Tolov_Holati", "Holati"];
            const rows = allAdminQueues.map(q => [
                `№ ${q.daily_number}`,
                `"${(q.patient_name || '').replace(/"/g, '""')}"`,
                `"${q.patient_phone || ''}"`,
                `"${q.date_full || q.created_at || ''}"`,
                `"${(q.doctor_name || '').replace(/"/g, '""')}"`,
                `"${q.room_number || ''}"`,
                `"${q.source === 'reception' ? 'Jonli' : 'Onlayn'}"`,
                q.payment_amount || 0,
                `"${q.payment_status || 'unpaid'}"`,
                `"${q.status}"`
            ]);

            const csvContent = "\uFEFF" + [headers.join(","), ...rows.map(r => r.join(","))].join("\r\n");
            const blob = new Blob([csvContent], { type: 'text/csv;charset=utf-8;' });
            const link = document.createElement("a");
            const url = URL.createObjectURL(blob);
            link.setAttribute("href", url);
            link.setAttribute("download", `cerebro_hisobot_${selectedDateFilter || 'bugun'}.csv`);
            document.body.appendChild(link);
            link.click();
            document.body.removeChild(link);
        }

        async function loadAdminQueues(showLoading = false) {
            try {
                let url = '/api/admin/queues';
                if (selectedDateFilter) {
                    url += `?date_filter=${encodeURIComponent(selectedDateFilter)}`;
                }
                const res = await fetch(url);
                const data = await res.json();
                allAdminQueues = data.queues || [];

                // Stats
                const stats = data.stats || {};
                const waitEl = document.getElementById('stat-waiting-count');
                const servEl = document.getElementById('stat-serving-count');
                const compEl = document.getElementById('stat-completed-count');
                const revEl = document.getElementById('stat-revenue-count');
                const dateBadge = document.getElementById('admin-active-date-badge');

                if (waitEl) waitEl.textContent = stats.waiting || 0;
                if (servEl) servEl.textContent = stats.serving || 0;
                if (compEl) compEl.textContent = stats.completed || 0;
                if (revEl) revEl.textContent = `${Number(stats.total_revenue || 0).toLocaleString()} so'm`;
                if (dateBadge && stats.active_filter) {
                    dateBadge.textContent = `📅 ${stats.active_filter}`;
                }

                // Filter Badges
                const bAll = document.getElementById('badge-count-all');
                const bWait = document.getElementById('badge-count-waiting');
                const bServ = document.getElementById('badge-count-serving');
                const bComp = document.getElementById('badge-count-completed');
                const bCanc = document.getElementById('badge-count-cancelled');

                if (bAll) bAll.textContent = allAdminQueues.length;
                if (bWait) bWait.textContent = allAdminQueues.filter(q => q.status === 'waiting').length;
                if (bServ) bServ.textContent = allAdminQueues.filter(q => q.status === 'in_progress' || q.status === 'called').length;
                if (bComp) bComp.textContent = allAdminQueues.filter(q => q.status === 'completed').length;
                if (bCanc) bCanc.textContent = allAdminQueues.filter(q => q.status === 'cancelled').length;

                renderAdminQueuesTable();
            } catch (e) {
                console.error(e);
            }
        }

        function setQueueFilter(filter) {
            currentFilter = filter;
            ['all', 'waiting', 'serving', 'completed', 'cancelled'].forEach(f => {
                const btn = document.getElementById(`qfilter-${f}`);
                if (btn) {
                    if (f === filter) {
                        btn.className = 'qfilter-btn px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 bg-cyan-600 text-white shadow-lg shadow-cyan-600/30';
                    } else {
                        btn.className = 'qfilter-btn px-3.5 py-1.5 rounded-xl text-xs font-bold transition flex items-center space-x-1.5 bg-slate-900 hover:bg-slate-800 text-slate-300 hover:text-white border border-slate-800';
                    }
                }
            });
            renderAdminQueuesTable();
        }

        function filterAdminQueuesTable() {
            renderAdminQueuesTable();
        }

        function renderAdminQueuesTable() {
            const tbody = document.getElementById('admin-queues-tbody');
            if (!tbody) return;

            const searchVal = (document.getElementById('admin-search-input')?.value || '').toLowerCase().trim();

            let list = allAdminQueues.filter(item => {
                if (currentFilter === 'all') return true;
                if (currentFilter === 'waiting') return item.status === 'waiting';
                if (currentFilter === 'serving') return item.status === 'in_progress' || item.status === 'called';
                if (currentFilter === 'completed') return item.status === 'completed';
                if (currentFilter === 'cancelled') return item.status === 'cancelled';
                return true;
            });

            if (searchVal) {
                list = list.filter(item => 
                    item.patient_name.toLowerCase().includes(searchVal) ||
                    String(item.daily_number).includes(searchVal) ||
                    (item.patient_phone && item.patient_phone.includes(searchVal))
                );
            }

            if (list.length === 0) {
                tbody.innerHTML = `<tr><td colspan="8" class="py-8 text-center text-slate-500 text-xs">Ushbu holatda navbatlar topilmadi</td></tr>`;
                return;
            }

            tbody.innerHTML = list.map(item => {
                const amt = item.payment_amount || 0;
                const isPaid = Boolean(item.payment_status === 'paid' || amt > 0 || item.is_confirmed);
                const amtFormatted = Number(amt).toLocaleString().replace(/\s/g, '&nbsp;');

                let statusBadge = '';
                if (item.status === 'waiting') {
                    statusBadge = isPaid
                        ? `<span class="px-2.5 py-1 rounded-full bg-emerald-950 border border-emerald-600 text-emerald-300 text-[11px] font-bold whitespace-nowrap shadow-sm">✅ Tasdiqlangan</span>`
                        : `<span class="px-2.5 py-1 rounded-full bg-amber-950 border border-amber-600 text-amber-300 text-[11px] font-bold whitespace-nowrap shadow-sm animate-pulse">🟡 Jarayonda</span>`;
                } else if (item.status === 'called') {
                    statusBadge = `<span class="px-2 py-0.5 rounded-full bg-amber-950 border border-amber-800 text-amber-300 text-[11px] font-bold animate-pulse whitespace-nowrap">📢 Chaqirildi</span>`;
                } else if (item.status === 'in_progress') {
                    statusBadge = `<span class="px-2 py-0.5 rounded-full bg-emerald-950 border border-emerald-800 text-emerald-300 text-[11px] font-bold animate-pulse whitespace-nowrap">🩺 Ko'rikda</span>`;
                } else if (item.status === 'completed') {
                    statusBadge = `<span class="px-2 py-0.5 rounded-full bg-slate-900 border border-slate-700 text-slate-400 text-[11px] font-bold whitespace-nowrap">✅ Qabul qilindi</span>`;
                } else if (item.status === 'cancelled') {
                    statusBadge = `<span class="px-2 py-0.5 rounded-full bg-rose-950/80 border border-rose-800 text-rose-400 text-[11px] font-bold whitespace-nowrap">❌ Bekor qilindi</span>`;
                }

                const isJonli = (item.source === 'reception');
                const sourceBadge = isJonli
                    ? `<span class="px-2 py-0.5 rounded-full bg-amber-950 border border-amber-800/80 text-amber-300 text-[11px] font-bold font-mono">🏢 Jonli</span>`
                    : `<span class="px-2 py-0.5 rounded-full bg-cyan-950 border border-cyan-800/80 text-cyan-300 text-[11px] font-bold font-mono">🌐 Onlayn</span>`;

                const payHtml = isPaid
                    ? `<button onclick="openPaymentModal(${item.id}, '${item.patient_name.replace(/'/g, "\\'")}', ${amt}, 'paid')" class="px-3 py-1.5 rounded-full bg-emerald-950 border border-emerald-600 text-emerald-300 text-xs font-bold font-mono hover:bg-emerald-900 transition whitespace-nowrap inline-flex items-center gap-1.5 shadow-sm" title="To'lovni tahrirlash"><span>💰</span><span>${amtFormatted}&nbsp;so'm</span></button>`
                    : `<button onclick="openPaymentModal(${item.id}, '${item.patient_name.replace(/'/g, "\\'")}', 100000, 'unpaid')" class="px-3 py-1.5 rounded-full bg-rose-950/80 hover:bg-rose-900 border border-rose-800 text-rose-300 text-xs font-bold transition inline-flex items-center gap-1.5 whitespace-nowrap shadow-sm" title="To'lovni kiritish"><span>⚠️</span><span>To'lanmagan</span><span class="text-[10px] text-cyan-300 underline ml-0.5">+To'lov</span></button>`;

                const ticketDisplay = item.ticket_code || (item.source === 'reception' ? 'J-' + item.daily_number : 'O-' + item.daily_number);
                return `
                    <tr class="hover:bg-slate-800/40 transition">
                        <td class="py-3 px-3 font-mono font-black ${item.source === 'reception' ? 'text-amber-400' : 'text-cyan-400'} text-sm whitespace-nowrap min-w-[90px]">
                            №&nbsp;${ticketDisplay}
                        </td>
                        <td class="py-3 px-3">
                            <div class="font-bold text-white">${item.patient_name}</div>
                            <div class="text-[11px] text-slate-400 font-mono">${item.patient_phone || '--'}</div>
                        </td>
                        <td class="py-3 px-3 font-mono text-xs text-slate-300 whitespace-nowrap">
                            <div class="font-bold text-white">${item.created_at || '--:--'}</div>
                            <div class="text-[10px] text-slate-400 font-sans">${item.date_full ? item.date_full.split(' ')[0] : (item.booking_date || '')}</div>
                            ${item.preferred_time ? `<span class="inline-block mt-0.5 px-1.5 py-0.2 rounded bg-cyan-950 border border-cyan-800 text-[10px] text-cyan-400 font-bold">🕒 ${item.preferred_time}</span>` : ''}
                        </td>
                        <td class="py-3 px-3 text-xs text-slate-200">
                            <div class="font-bold">${item.doctor_name || 'Dr. Umarbek'}</div>
                            <div class="text-[10px] text-cyan-400">${item.room_number || '1-xona'}</div>
                        </td>
                        <td class="py-3 px-3 whitespace-nowrap">
                            ${sourceBadge}
                        </td>
                        <td class="py-3 px-3 text-right whitespace-nowrap">
                            ${payHtml}
                        </td>
                        <td class="py-3 px-3 text-center whitespace-nowrap">
                            ${statusBadge}
                        </td>
                        <td class="py-3 px-3 text-center whitespace-nowrap">
                            <div class="inline-flex items-center justify-center space-x-1.5 whitespace-nowrap">
                                <button onclick="printSingleTicket(${item.id})" class="p-1.5 bg-slate-800 hover:bg-slate-700 text-cyan-300 rounded-lg text-xs font-bold transition" title="Talonni chop etish">
                                    🖨️
                                </button>
                                ${item.status !== 'cancelled' ? `
                                    <button onclick="adminCancel(${item.id})" class="p-1.5 bg-amber-950/80 hover:bg-amber-900 text-amber-300 border border-amber-800 rounded-lg text-xs font-bold transition" title="Bekor qilish">
                                        ❌
                                    </button>
                                ` : `
                                    <button onclick="adminRestore(${item.id})" class="p-1.5 bg-blue-950 hover:bg-blue-900 text-blue-300 rounded-lg text-xs font-bold transition" title="Qayta tiklash">
                                        ♻️
                                    </button>
                                `}
                                <button onclick="adminDeleteQueue(${item.id}, '${item.patient_name.replace(/'/g, "\\'")}', '${ticketDisplay}')" class="px-2.5 py-1 bg-rose-600 hover:bg-rose-500 text-white rounded-lg text-xs font-bold transition inline-flex items-center space-x-1 shadow-sm whitespace-nowrap" title="Adashib olingan navbatni o'chirish">
                                    <span>🗑️</span>
                                    <span>O'chirish</span>
                                </button>
                            </div>
                        </td>
                    </tr>
                `;
            }).join('');
        }

        // QUICK ADD (JONLI TALON BERISH)
        async function handleQuickAdd(e) {
            e.preventDefault();
            const name = document.getElementById('quick-patient-name').value.trim();
            const docId = parseInt(document.getElementById('quick-doctor-select').value);
            const amt = parseFloat(document.getElementById('quick-payment-amount').value) || 0;
            const pStatus = document.getElementById('quick-payment-status')?.value || (amt > 0 ? "paid" : "unpaid");

            if (!name) {
                alert("Bemor ism-familiyasini kiriting!");
                return;
            }

            try {
                const res = await fetch('/api/admin/queues/quick-add', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({
                        patient_name: name,
                        patient_phone: "",
                        doctor_id: docId,
                        payment_amount: amt,
                        payment_status: pStatus,
                        source: "reception"
                    })
                });
                const data = await res.json();
                if (res.ok && data.success) {
                    showToast(`№ ${data.daily_number} talon muvaffaqiyatli berildi!`, 'success');
                    document.getElementById('quick-patient-name').value = '';
                    document.getElementById('quick-patient-name').focus();
                    
                    showTicketModal(data.ticket);
                    await loadAdminQueues(false);
                } else {
                    alert(data.detail || "Xatolik yuz berdi");
                }
            } catch (err) {
                console.error(err);
            }
        }

        function showTicketModal(ticket) {
            if (!ticket) return;
            const tCode = ticket.ticket_code || ticket.queue_number || (ticket.source === 'reception' ? 'J-' + ticket.daily_number : 'O-' + ticket.daily_number);
            document.getElementById('modal-ticket-num').textContent = `№ ${tCode}`;
            document.getElementById('modal-ticket-patient').textContent = ticket.patient_name;
            document.getElementById('modal-ticket-doctor').textContent = `${ticket.doctor_name || 'Dr. Umarbek'} (${ticket.room_number || '1-xona'})`;
            document.getElementById('modal-ticket-time').textContent = ticket.created_at || 'Bugun';
            const amt = ticket.payment_amount || 0;
            document.getElementById('modal-ticket-payment').textContent = amt > 0 ? `${Number(amt).toLocaleString()} so'm (To'langan)` : `To'lanmagan`;
            document.getElementById('ticket-modal').classList.remove('hidden');
        }

        function printSingleTicket(id) {
            const item = allAdminQueues.find(q => q.id === id);
            if (!item) return;
            showTicketModal({
                daily_number: item.daily_number,
                ticket_code: item.ticket_code || item.queue_number,
                patient_name: item.patient_name,
                doctor_name: item.doctor_name,
                room_number: item.room_number,
                created_at: item.created_at,
                payment_amount: item.payment_amount
            });
        }

        function closeTicketModal() {
            document.getElementById('ticket-modal').classList.add('hidden');
        }

        // PAYMENT MODAL CONTROLS
        function openPaymentModal(queueId, patientName, defaultAmount = 100000, currentStatus = 'paid') {
            document.getElementById('pay-update-queue-id').value = queueId;
            document.getElementById('pay-update-patient-name').textContent = patientName;
            document.getElementById('pay-update-amount').value = defaultAmount || 100000;
            document.getElementById('pay-update-status').value = currentStatus === 'unpaid' ? 'unpaid' : 'paid';
            document.getElementById('payment-modal').classList.remove('hidden');
        }

        function closePaymentModal() {
            document.getElementById('payment-modal').classList.add('hidden');
        }

        async function submitPaymentUpdate() {
            const queueId = document.getElementById('pay-update-queue-id').value;
            const amount = parseFloat(document.getElementById('pay-update-amount').value) || 0;
            const status = document.getElementById('pay-update-status').value;

            try {
                const res = await fetch(`/api/admin/queues/${queueId}/payment`, {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({ amount: amount, status: status })
                });
                if (res.ok) {
                    closePaymentModal();
                    showToast("To'lov saqlandi!", "success");
                    await loadAdminQueues(false);
                } else {
                    alert("To'lovni saqlashda xatolik yuz berdi!");
                }
            } catch (e) {
                console.error(e);
            }
        }

        // ONE-CLICK CALL NEXT (1 Jonli / 1 Onlayn)
        async function adminCallNextAuto() {
            try {
                const res = await fetch('/api/queue/call-next', {
                    method: 'POST',
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify({})
                });
                const data = await res.json();
                if (res.ok && data.success) {
                    showToast(`Bemor № ${data.data.queue_number} qabulga chaqirildi!`, 'success');
                    await loadAdminQueues(false);
                } else {
                    alert(data.detail || "Kutish zalida bemorlar yo'q!");
                }
            } catch (e) {
                console.error(e);
            }
        }

        async function adminRecallActive() {
            const serving = allAdminQueues.find(q => q.status === 'called' || q.status === 'in_progress');
            if (!serving) {
                alert("Hozirda chaqirilgan bemor mavjud emas!");
                return;
            }
            await fetch(`/api/queue/recall/${serving.id}`, { method: 'POST' });
            showToast(`№ ${serving.daily_number} qayta chaqirildi!`, 'success');
        }

        async function adminCallSpecific(queueId) {
            await fetch(`/api/queue/call/${queueId}`, { method: 'POST' });
            await loadAdminQueues(false);
        }

        async function adminComplete(queueId) {
            await fetch(`/api/queue/complete/${queueId}`, { method: 'POST' });
            await loadAdminQueues(false);
        }

        async function adminCancel(queueId) {
            if (confirm("Ushbu navbatni bekor qilmoqchimisiz?")) {
                await fetch(`/api/queue/cancel/${queueId}`, { method: 'POST' });
                await loadAdminQueues(false);
            }
        }

        async function adminRestore(queueId) {
            await fetch(`/api/queue/restore/${queueId}`, { method: 'POST' });
            await loadAdminQueues(false);
        }

        async function adminDeleteQueue(queueId, patientName, ticketCode) {
            if (confirm(`Rostdan ham № ${ticketCode} (${patientName}) ning navbatini butunlay O'CHIRIB tashlamoqchimisiz?\n(Ba'zilar adashib navbat olib qo'yganda qabul bo'limidan o'chirish uchun)`)) {
                try {
                    const res = await fetch(`/api/admin/queues/${queueId}`, { method: 'DELETE' });
                    if (res.ok) {
                        showToast(`№ ${ticketCode} (${patientName}) navbati muvaffaqiyatli o'chirildi!`, 'success');
                        await loadAdminQueues(false);
                    } else {
                        alert("O'chirishda xatolik yuz berdi");
                    }
                } catch (e) {
                    console.error(e);
                    alert("Aloqa xatosi");
                }
            }
        }

        // DOCTORS CRUD
        function openDoctorModal(docId = null) {
            document.getElementById('modal-doc-id').value = docId || '';
            if (docId) {
                const doc = allAdminDoctors.find(d => d.id === docId);
                if (doc) {
                    document.getElementById('doctor-modal-title').textContent = "Shifokorni Tahrirlash";
                    document.getElementById('modal-doc-name').value = doc.full_name;
                    document.getElementById('modal-doc-specialty').value = doc.specialty;
                    document.getElementById('modal-doc-room').value = doc.room_number;
                    document.getElementById('modal-doc-avg').value = doc.avg_consultation_minutes;
                    document.getElementById('modal-doc-status').value = doc.status;
                }
            } else {
                document.getElementById('doctor-modal-title').textContent = "Yangi Shifokor Qo'shish";
                document.getElementById('modal-doc-name').value = '';
                document.getElementById('modal-doc-specialty').value = '';
                document.getElementById('modal-doc-room').value = '1-xona';
                document.getElementById('modal-doc-avg').value = '10.0';
                document.getElementById('modal-doc-status').value = 'active';
            }
            document.getElementById('doctor-modal').classList.remove('hidden');
        }

        function closeDoctorModal() {
            document.getElementById('doctor-modal').classList.add('hidden');
        }

        async function handleSaveDoctor(e) {
            e.preventDefault();
            const id = document.getElementById('modal-doc-id').value;
            const payload = {
                full_name: document.getElementById('modal-doc-name').value.trim(),
                specialty: document.getElementById('modal-doc-specialty').value.trim(),
                room_number: document.getElementById('modal-doc-room').value.trim(),
                avg_consultation_minutes: parseFloat(document.getElementById('modal-doc-avg').value) || 10.0,
                status: document.getElementById('modal-doc-status').value
            };

            const url = id ? `/api/admin/doctors/${id}` : '/api/admin/doctors';
            const method = id ? 'PUT' : 'POST';

            try {
                const res = await fetch(url, {
                    method: method,
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                if (res.ok) {
                    closeDoctorModal();
                    showToast("Shifokor ma'lumotlari saqlandi!", "success");
                    await loadAdminDoctors();
                } else {
                    alert("Shifokorni saqlashda xatolik");
                }
            } catch (err) {
                console.error(err);
            }
        }

        async function deleteDoctor(id) {
            if (confirm("Ushbu shifokorni o'chirmoqchimisiz?")) {
                await fetch(`/api/admin/doctors/${id}`, { method: 'DELETE' });
                showToast("Shifokor o'chirildi", "success");
                await loadAdminDoctors();
            }
        }

        // SERVICES CRUD
        function openServiceModal(svcId = null) {
            document.getElementById('modal-svc-id').value = svcId || '';
            if (svcId) {
                const svc = allAdminServices.find(s => s.id === svcId);
                if (svc) {
                    document.getElementById('service-modal-title').textContent = "Xizmatni Tahrirlash";
                    document.getElementById('modal-svc-cat').value = svc.category;
                    document.getElementById('modal-svc-name').value = svc.name;
                    document.getElementById('modal-svc-price').value = svc.price;
                    document.getElementById('modal-svc-desc').value = svc.description || '';
                }
            } else {
                document.getElementById('service-modal-title').textContent = "Yangi Xizmat Qo'shish";
                document.getElementById('modal-svc-cat').value = 'Nevrologiya';
                document.getElementById('modal-svc-name').value = '';
                document.getElementById('modal-svc-price').value = '150000';
                document.getElementById('modal-svc-desc').value = '';
            }
            document.getElementById('service-modal').classList.remove('hidden');
        }

        function closeServiceModal() {
            document.getElementById('service-modal').classList.add('hidden');
        }

        async function handleSaveService(e) {
            e.preventDefault();
            const id = document.getElementById('modal-svc-id').value;
            const payload = {
                category: document.getElementById('modal-svc-cat').value.trim(),
                name: document.getElementById('modal-svc-name').value.trim(),
                price: parseFloat(document.getElementById('modal-svc-price').value) || 0,
                description: document.getElementById('modal-svc-desc').value.trim(),
                image_url: 'https://images.unsplash.com/photo-1559757175-5700dde675bc'
            };

            const url = id ? `/api/admin/services/${id}` : '/api/admin/services';
            const method = id ? 'PUT' : 'POST';

            try {
                const res = await fetch(url, {
                    method: method,
                    headers: {'Content-Type': 'application/json'},
                    body: JSON.stringify(payload)
                });
                if (res.ok) {
                    closeServiceModal();
                    showToast("Xizmat ma'lumotlari saqlandi!", "success");
                    await loadAdminServices();
                } else {
                    alert("Xizmatni saqlashda xatolik");
                }
            } catch (err) {
                console.error(err);
            }
        }

        async function deleteService(id) {
            if (confirm("Ushbu xizmatni o'chirmoqchimisiz?")) {
                await fetch(`/api/admin/services/${id}`, { method: 'DELETE' });
                showToast("Xizmat o'chirildi", "success");
                await loadAdminServices();
            }
        }

        // WEBSOCKET FOR REAL-TIME SYNC
        function initAdminWebSocket() {
            const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
            const wsUrl = `${protocol}//${window.location.host}/ws`;

            adminWs = new WebSocket(wsUrl);
            adminWs.onmessage = (event) => {
                try {
                    const msg = JSON.parse(event.data);
                    if (msg.event === 'QUEUE_SYNC' || msg.event === 'PATIENT_CALLED') {
                        loadAdminQueues(false);
                    }
                } catch (e) {
                    console.error(e);
                }
            };

            adminWs.onclose = () => {
                setTimeout(initAdminWebSocket, 3000);
            };
        }
    