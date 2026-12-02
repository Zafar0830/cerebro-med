/**
 * CEREBRO MED UMARBEK - Live Queue & Dynamic Ticket Widget
 * Features:
 * 1. Mode Switch: Instant (Tezkor) vs Preferred Time (Sizga Ma'qul Vaqt)
 * 2. Real-time Slot Availability & Conflict Resolution with 1-Click Suggestions
 * 3. Dynamic Wait Time & Real-time ETA Countdown
 * 4. Warning Notice & Auto-Sync
 */

let activeTicketId = localStorage.getItem('cerebro_active_ticket_id');
let activeTicketData = null;
let queueWs = null;
let bookingMode = 'instant'; // 'instant' | 'preferred'
let clinicConfig = {
    queue_start_time: '08:00',
    queue_end_time: '16:00',
    sunday_closed: true
};

document.addEventListener('DOMContentLoaded', () => {
    loadClinicConfig();
    loadDoctorsList();
    initWebSocket();
    initDatePicker();
    fetchLiveBoardStatus();
    initPhoneValidation();

    if (activeTicketId) {
        fetchTicketStatus(activeTicketId);
    }

    const queueForm = document.getElementById('queue-booking-form');
    if (queueForm) {
        queueForm.addEventListener('submit', handleFormSubmit);
    }

    // Periodic status refresh for dynamic ETA calculation & live board
    setInterval(() => {
        loadClinicConfig();
        fetchLiveBoardStatus();
        checkScheduleStatus();
        if (activeTicketId) {
            fetchTicketStatus(activeTicketId);
        }
    }, 15000);

    // Re-render ticket text when language changes
    window.addEventListener('languageChanged', () => {
        if (activeTicketData) {
            renderTicket(activeTicketData);
        }
    });
});

async function loadClinicConfig() {
    try {
        const res = await fetch('/api/clinic');
        if (res.ok) {
            const data = await res.json();
            if (data) {
                clinicConfig.queue_start_time = data.queue_start_time || '08:00';
                clinicConfig.queue_end_time = data.queue_end_time || '16:00';
                clinicConfig.sunday_closed = (data.sunday_closed !== false);
            }
        }
    } catch (e) {
        console.error('Failed to load clinic config', e);
    }
    checkScheduleStatus();
}

function parseTimeMinutes(timeStr, isEnd = false) {
    if (!timeStr) return isEnd ? 1440 : 480;
    timeStr = String(timeStr).trim();
    if (isEnd && (timeStr === '00:00' || timeStr === '24:00' || timeStr === '23:59')) {
        return 1440;
    }
    const parts = timeStr.split(':');
    const h = parseInt(parts[0], 10) || 0;
    const m = parseInt(parts[1], 10) || 0;
    return h * 60 + m;
}

function checkScheduleStatus() {
    const noticeEl = document.getElementById('queue-schedule-notice');
    const submitBtn = document.getElementById('btn-submit-queue');
    const dateInput = document.getElementById('booking-date-select');
    if (!noticeEl || !submitBtn) return;

    const today = new Date();
    const yyyy = today.getFullYear();
    const mm = String(today.getMonth() + 1).padStart(2, '0');
    const dd = String(today.getDate()).padStart(2, '0');
    const todayStr = `${yyyy}-${mm}-${dd}`;

    const selectedDateStr = dateInput ? (dateInput.value || todayStr) : todayStr;
    const selectedDateObj = new Date(selectedDateStr + 'T00:00:00');
    const isSelectedSunday = (selectedDateObj.getDay() === 0);
    const isToday = (selectedDateStr === todayStr);

    const startTime = clinicConfig.queue_start_time || '08:00';
    const endTime = clinicConfig.queue_end_time || '16:00';
    const displayEnd = (endTime === '00:00') ? '24:00' : endTime;

    // 1. Yakshanba Dam Olish Kuni (yakshanba kuni navbat olish bo'limi ishlamasin)
    if (isSelectedSunday && clinicConfig.sunday_closed) {
        noticeEl.classList.remove('hidden');
        noticeEl.innerHTML = `
            <div class="p-4 rounded-2xl bg-rose-950/90 border-2 border-rose-500/80 text-center shadow-xl space-y-1">
                <div class="text-3xl">🛑</div>
                <h4 class="text-sm sm:text-base font-black text-rose-300 uppercase tracking-wide">
                    Yakshanba — Dam Olish Kuni
                </h4>
                <p class="text-xs text-rose-200/90 leading-relaxed font-semibold">
                    Klinikamizda yakshanba kuni navbat olish bo'limi ishlamaydi va qabul amalga oshirilmaydi. Navbat olish dushanba kuni soat ${startTime} dan boshlanadi.
                </p>
            </div>
        `;
        submitBtn.disabled = true;
        submitBtn.className = "w-full py-4 px-6 rounded-2xl bg-slate-800 text-rose-400 font-bold text-sm sm:text-base shadow cursor-not-allowed border border-rose-800";
        submitBtn.innerHTML = `🛑 Yakshanba — Dam Olish Kuni`;
        return;
    }

    // 2. Navbat Olish Soati (faqat bugungi kun uchun tekshiriladi)
    const curMinutes = today.getHours() * 60 + today.getMinutes();
    const startM = parseTimeMinutes(startTime, false);
    let endM = parseTimeMinutes(endTime, true);
    if (endM <= startM) {
        endM = 1440;
    }

    const isWithinHours = (curMinutes >= startM && curMinutes <= endM);

    if (isToday && !isWithinHours) {
        noticeEl.classList.remove('hidden');
        noticeEl.innerHTML = `
            <div class="p-3.5 rounded-2xl bg-amber-950/80 border border-amber-500/70 text-center shadow-lg space-y-1">
                <div class="text-2xl">⏰</div>
                <h4 class="text-xs sm:text-sm font-black text-amber-300 uppercase tracking-wide">
                    Navbat Olish Soati: ${startTime} dan ${displayEnd} gacha
                </h4>
                <p class="text-xs text-amber-200/90 leading-relaxed font-medium">
                    Hozirda bugun uchun navbat olish yopiq. Boshqa ish kuniga sana tanlab navbat olishingiz mumkin.
                </p>
            </div>
        `;
        submitBtn.disabled = true;
        submitBtn.className = "w-full py-4 px-6 rounded-2xl bg-slate-800 text-amber-400 font-bold text-sm sm:text-base shadow cursor-not-allowed border border-amber-500/30";
        submitBtn.innerHTML = `⏰ Navbat Olish Yopiq (${startTime} - ${displayEnd})`;
        return;
    }

    // Navbat olish ochiq
    noticeEl.classList.add('hidden');
    submitBtn.disabled = false;
    submitBtn.className = "w-full py-4 px-6 rounded-2xl bg-gradient-to-r from-emerald-500 via-teal-500 to-cyan-500 hover:from-emerald-400 hover:to-cyan-400 text-slate-950 font-black text-base shadow-xl shadow-emerald-500/30 transition-all transform hover:-translate-y-0.5 active:translate-y-0 text-glow-green";
    submitBtn.innerHTML = `🎫 Navbat Olish (Talon Yaratish)`;
}

function switchBookingMode(mode) {
    bookingMode = mode;
    const btnInstant = document.getElementById('btn-mode-instant');
    const btnPreferred = document.getElementById('btn-mode-preferred');
    const prefBox = document.getElementById('preferred-time-box');
    const conflictAlert = document.getElementById('slot-conflict-alert');

    if (conflictAlert) conflictAlert.classList.add('hidden');

    if (mode === 'preferred') {
        if (btnInstant) btnInstant.className = 'py-2.5 px-3 rounded-xl transition text-slate-400 hover:text-white';
        if (btnPreferred) btnPreferred.className = 'py-2.5 px-3 rounded-xl transition bg-cyan-600 text-white shadow font-bold';
        if (prefBox) prefBox.classList.remove('hidden');
        loadDoctorAvailableSlots();
    } else {
        if (btnInstant) btnInstant.className = 'py-2.5 px-3 rounded-xl transition bg-cyan-600 text-white shadow font-bold';
        if (btnPreferred) btnPreferred.className = 'py-2.5 px-3 rounded-xl transition text-slate-400 hover:text-white';
        if (prefBox) prefBox.classList.add('hidden');
    }
    checkScheduleStatus();
}

async function loadDoctorsList() {
    try {
        const res = await fetch('/api/doctors');
        const doctors = await res.json();
        const selectEl = document.getElementById('doctor-select');
        if (!selectEl) return;

        selectEl.innerHTML = '';
        doctors.forEach((doc, idx) => {
            const opt = document.createElement('option');
            opt.value = doc.id;
            opt.textContent = `${doc.full_name} (${doc.room_number}) — ${doc.specialty}`;
            selectEl.appendChild(opt);
        });

        if (bookingMode === 'preferred') {
            loadDoctorAvailableSlots();
        }
    } catch (e) {
        console.error('Failed to load doctors', e);
    }
}

async function loadDoctorAvailableSlots() {
    const docSelect = document.getElementById('doctor-select');
    const slotSelect = document.getElementById('preferred-time-select');
    const dateInput = document.getElementById('booking-date-select');
    if (!docSelect || !slotSelect) return;

    const docId = docSelect.value;
    if (!docId) return;

    const today = new Date();
    const yyyy = today.getFullYear();
    const mm = String(today.getMonth() + 1).padStart(2, '0');
    const dd = String(today.getDate()).padStart(2, '0');
    const todayStr = `${yyyy}-${mm}-${dd}`;

    const dateVal = dateInput ? (dateInput.value || todayStr) : todayStr;

    try {
        const url = `/api/queue/slots/${docId}` + (dateVal ? `?date=${encodeURIComponent(dateVal)}` : '');
        const res = await fetch(url);
        if (!res.ok) return;

        const data = await res.json();
        slotSelect.innerHTML = '';

        if (data.is_closed || data.is_sunday) {
            const opt = document.createElement('option');
            opt.value = '';
            opt.textContent = "Dam olish kuni — navbat yopiq";
            slotSelect.appendChild(opt);
            return;
        }

        const available = data.available_slots || [];
        if (available.length === 0) {
            const opt = document.createElement('option');
            opt.value = '';
            opt.textContent = (dateVal === todayStr) ? "Bugun uchun barcha vaqtlar band" : "Ushbu kunga barcha vaqtlar band";
            slotSelect.appendChild(opt);
            return;
        }

        available.forEach(slot => {
            const opt = document.createElement('option');
            opt.value = slot;
            opt.textContent = `🕒 ${slot} (Bo'sh vaqt)`;
            slotSelect.appendChild(opt);
        });
    } catch (e) {
        console.error("Slots load error:", e);
    }
}

function selectRecommendedSlot(slotTime) {
    const slotSelect = document.getElementById('preferred-time-select');
    const conflictAlert = document.getElementById('slot-conflict-alert');

    if (slotSelect) {
        // Ensure option exists or add it
        let found = false;
        for (let i = 0; i < slotSelect.options.length; i++) {
            if (slotSelect.options[i].value === slotTime) {
                slotSelect.selectedIndex = i;
                found = true;
                break;
            }
        }
        if (!found) {
            const opt = document.createElement('option');
            opt.value = slotTime;
            opt.textContent = `🕒 ${slotTime} (Tanlandi)`;
            slotSelect.appendChild(opt);
            slotSelect.value = slotTime;
        }
    }

    if (conflictAlert) conflictAlert.classList.add('hidden');
}

function initDatePicker() {
    const dateInput = document.getElementById('booking-date-select');
    if (!dateInput) return;

    const today = new Date();
    const yyyy = today.getFullYear();
    const mm = String(today.getMonth() + 1).padStart(2, '0');
    const dd = String(today.getDate()).padStart(2, '0');
    const todayStr = `${yyyy}-${mm}-${dd}`;

    // 1 kun oldin (o'tgan sanaga) tanlash taqiqlanadi
    dateInput.min = todayStr;
    if (!dateInput.value) {
        dateInput.value = todayStr;
    }

    dateInput.addEventListener('change', () => {
        if (dateInput.value < todayStr) {
            dateInput.value = todayStr;
            alert("1 kun oldin (o'tgan sanaga) navbat olib bo'lmaydi! Iltimos, bugun yoki kelgusi sanani tanlang.");
        }
        checkScheduleStatus();
        if (bookingMode === 'preferred') {
            loadDoctorAvailableSlots();
        }
    });
}

function initPhoneValidation() {
    const phoneInput = document.getElementById('patient-phone');
    const errBox = document.getElementById('phone-error-msg');
    const wrapper = document.getElementById('phone-input-wrapper');
    if (!phoneInput) return;

    // Filter keydown to only allow numbers, backspace, arrows, delete
    phoneInput.addEventListener('keydown', (e) => {
        const allowed = ['Backspace', 'Delete', 'ArrowLeft', 'ArrowRight', 'Tab', 'Enter', 'Home', 'End'];
        if (allowed.includes(e.key)) return;
        if (e.ctrlKey || e.metaKey) return;
        if (!/^[0-9]$/.test(e.key)) {
            e.preventDefault();
        }
    });

    phoneInput.addEventListener('input', (e) => {
        // Strip non-digits
        let digits = e.target.value.replace(/\D/g, '');
        if (digits.length > 9) digits = digits.slice(0, 9);

        // Format: XX XXX XX XX
        let formatted = '';
        if (digits.length > 0) formatted += digits.slice(0, 2);
        if (digits.length >= 3) formatted += ' ' + digits.slice(2, 5);
        if (digits.length >= 6) formatted += ' ' + digits.slice(5, 7);
        if (digits.length >= 8) formatted += ' ' + digits.slice(7, 9);

        e.target.value = formatted;

        // Auto-clear error when 9 digits are typed
        if (digits.length === 9) {
            if (errBox) errBox.classList.add('hidden');
            if (wrapper) wrapper.classList.remove('border-rose-500', 'ring-2', 'ring-rose-500/40');
        }
    });
}

async function handleFormSubmit(e) {
    e.preventDefault();
    const btn = document.getElementById('btn-submit-queue');
    const nameInput = document.getElementById('patient-name');
    const phoneInput = document.getElementById('patient-phone');
    const docSelect = document.getElementById('doctor-select');
    const conflictAlert = document.getElementById('slot-conflict-alert');
    const conflictMsg = document.getElementById('slot-conflict-msg');
    const recContainer = document.getElementById('slot-recommendations');

    const phoneErrBox = document.getElementById('phone-error-msg');
    const phoneErrText = document.getElementById('phone-error-text');
    const phoneWrapper = document.getElementById('phone-input-wrapper');

    if (conflictAlert) conflictAlert.classList.add('hidden');

    if (!nameInput.value.trim()) {
        alert("Iltimos, ismingizni kiriting!");
        nameInput.focus();
        return;
    }

    const rawPhoneDigits = phoneInput.value.replace(/\D/g, '');
    if (rawPhoneDigits.length !== 9) {
        if (phoneErrBox) phoneErrBox.classList.remove('hidden');
        if (phoneErrText) phoneErrText.textContent = (typeof t === 'function' ? t('phone_err_len') : null) || "Faqat 9 ta raqam kiriting (masalan: 90 123 45 67)";
        if (phoneWrapper) phoneWrapper.classList.add('border-rose-500', 'ring-2', 'ring-rose-500/40');
        phoneInput.focus();
        return;
    } else {
        if (phoneErrBox) phoneErrBox.classList.add('hidden');
        if (phoneWrapper) phoneWrapper.classList.remove('border-rose-500', 'ring-2', 'ring-rose-500/40');
    }

    const origBtnText = btn.innerHTML;
    btn.disabled = true;
    btn.innerHTML = `<span class="inline-block animate-spin mr-2">⏳</span> Rasmiylashtirilmoqda...`;

    try {
        let preferredTime = null;
        if (bookingMode === 'preferred') {
            const slotSelect = document.getElementById('preferred-time-select');
            preferredTime = slotSelect ? slotSelect.value : null;
        }

        const dateInput = document.getElementById('booking-date-select');
        const bookingDate = dateInput ? dateInput.value : null;

        const payload = {
            patient_name: nameInput.value.trim(),
            patient_phone: `+998${rawPhoneDigits}`,
            doctor_id: parseInt(docSelect.value),
            source: "web",
            preferred_time: preferredTime,
            booking_date: bookingDate
        };

        const res = await fetch('/api/queue/take', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(payload)
        });

        const data = await res.json();

        if (res.status === 409 || (data.detail && data.detail.error === 'SLOT_CONFLICT')) {
            // Conflict handling with recommended slot buttons
            const errDetail = data.detail || {};
            if (conflictAlert && conflictMsg) {
                conflictMsg.textContent = errDetail.message || "Siz belgilagan vaqtingizda boshqa mijoz yozilgan.";
                
                if (recContainer && errDetail.recommended_slots) {
                    recContainer.innerHTML = errDetail.recommended_slots.map(s => `
                        <button type="button" onclick="selectRecommendedSlot('${s}')" class="px-3 py-1.5 bg-cyan-900/80 hover:bg-cyan-800 text-cyan-200 border border-cyan-500 rounded-xl text-xs font-bold transition flex items-center space-x-1">
                            <span>🕒</span>
                            <span>${s}</span>
                        </button>
                    `).join('');
                }
                conflictAlert.classList.remove('hidden');
            }
            return;
        }

        if (data.success && data.ticket) {
            activeTicketData = data.ticket;
            activeTicketId = data.ticket.id;
            localStorage.setItem('cerebro_active_ticket_id', activeTicketId);
            renderTicket(data.ticket);
        } else {
            alert("Xatolik yuz berdi: " + (data.detail || "Navbat olib bo'lmadi"));
        }
    } catch (err) {
        console.error(err);
        alert("Server bilan aloqa xatoligi");
    } finally {
        btn.disabled = false;
        btn.innerHTML = origBtnText;
    }
}

async function fetchTicketStatus(ticketId) {
    try {
        const res = await fetch(`/api/queue/ticket/${ticketId}`);
        if (!res.ok) {
            clearTicket();
            return;
        }
        const data = await res.json();
        if (data.status === 'cancelled' || data.status === 'completed') {
            clearTicket();
            return;
        }
        activeTicketData = {
            id: data.ticket_id,
            daily_number: data.daily_number,
            patient_name: data.patient_name,
            doctor_name: data.doctor_name,
            room_number: data.room_number,
            status: data.status,
            preferred_time: data.preferred_time,
            current_serving: data.current_serving,
            position: data.position,
            wait_minutes: data.wait_minutes,
            estimated_time: data.estimated_time
        };
        renderTicket(activeTicketData);
    } catch (err) {
        console.error(err);
    }
}

function renderTicket(tData) {
    activeTicketData = tData;
    const formContainer = document.getElementById('booking-form-container');
    const ticketContainer = document.getElementById('online-ticket-display');
    if (!formContainer || !ticketContainer) return;

    formContainer.classList.add('hidden');
    ticketContainer.classList.remove('hidden');

    const numEl = document.getElementById('ticket-number');
    const nameEl = document.getElementById('ticket-patient-name');
    const docEl = document.getElementById('ticket-doctor-info');
    const servingEl = document.getElementById('ticket-current-serving');
    const aheadEl = document.getElementById('ticket-people-ahead');
    const etaEl = document.getElementById('ticket-eta');
    const waitEl = document.getElementById('ticket-wait-mins');

    if (numEl) numEl.textContent = `№ ${tData.daily_number}`;
    if (nameEl) nameEl.textContent = tData.patient_name;
    if (docEl) docEl.textContent = `${tData.doctor_name} (${tData.room_number})`;

    const notStartedText = typeof t === 'function' ? t('status_not_started') : 'Boshlanmagan';
    if (servingEl) servingEl.textContent = tData.current_serving ? `№ ${tData.current_serving}` : notStartedText;

    const peopleWord = typeof t === 'function' ? t('unit_people') : 'kishi';
    const minsWord = typeof t === 'function' ? t('unit_minutes') : 'daqiqa';

    const ahead = Math.max(0, (tData.position || 1) - 1);
    if (aheadEl) aheadEl.textContent = `${ahead} ${peopleWord}`;
    
    // Display either preferred appointment time or dynamically calculated ETA
    if (etaEl) {
        etaEl.textContent = tData.preferred_time ? `🕒 ${tData.preferred_time}` : (tData.estimated_time || '--:--');
    }
    if (waitEl) {
        waitEl.textContent = `~${tData.wait_minutes || 0} ${minsWord}`;
    }

    // Update Floating Navbar Pill
    const navPill = document.getElementById('nav-ticket-pill');
    const navNum = document.getElementById('nav-ticket-num');
    if (navPill && navNum) {
        navNum.textContent = tData.daily_number;
        navPill.classList.remove('hidden');
        navPill.classList.add('flex');
    }
}

function clearTicket() {
    localStorage.removeItem('cerebro_active_ticket_id');
    activeTicketId = null;
    activeTicketData = null;

    const formContainer = document.getElementById('booking-form-container');
    const ticketContainer = document.getElementById('online-ticket-display');
    if (formContainer && ticketContainer) {
        formContainer.classList.remove('hidden');
        ticketContainer.classList.add('hidden');
    }

    const navPill = document.getElementById('nav-ticket-pill');
    if (navPill) {
        navPill.classList.add('hidden');
        navPill.classList.remove('flex');
    }
}

async function fetchLiveBoardStatus() {
    try {
        const res = await fetch('/api/queue/status-all');
        if (!res.ok) return;
        const data = await res.json();

        // 1. Current Serving
        const sNum = document.getElementById('live-board-serving-num');
        const sName = document.getElementById('live-board-serving-name');
        const sRoom = document.getElementById('live-board-serving-room');

        if (sNum) sNum.textContent = data.current_serving ? `№ ${data.current_serving}` : '№ --';
        if (sName) sName.textContent = data.current_patient ? data.current_patient.patient_name : 'KUTISH REJIMI';
        if (sRoom) sRoom.textContent = data.current_patient ? `${data.current_patient.doctor_name} (${data.current_patient.room_number})` : "Dr. Umarbek G'ulomov (1-xona)";

        // 2. Total waiting count
        const totalCount = document.getElementById('live-board-total-count');
        if (totalCount) totalCount.textContent = `Kutmoqda: ${data.total_waiting} kishi`;

        // 3. Upcoming List
        const listEl = document.getElementById('live-board-upcoming-list');
        if (listEl) {
            const upcoming = data.upcoming || [];
            if (upcoming.length === 0) {
                listEl.innerHTML = `<div class="py-6 text-center text-slate-500 text-xs">Hozirda kutish zalida navbatlar mavjud emas</div>`;
            } else {
                listEl.innerHTML = upcoming.slice(0, 10).map((u, i) => `
                    <div class="px-3.5 py-2.5 rounded-2xl bg-slate-900/90 border border-slate-800 flex items-center justify-between text-xs hover:border-slate-700 transition">
                        <div class="flex items-center space-x-2.5">
                            <span class="font-mono font-bold text-cyan-400 text-sm">№ ${u.queue_number}</span>
                            <div>
                                <div class="font-bold text-white">${u.patient_name}</div>
                                <div class="text-[10px] text-slate-400">${u.room_number}</div>
                            </div>
                        </div>
                        <div class="text-right">
                            <span class="text-cyan-300 font-mono font-semibold">${u.estimated_time || '--:--'}</span>
                            <div class="text-[10px] text-slate-400">~${u.wait_minutes} daq</div>
                        </div>
                    </div>
                `).join('');
            }
        }
    } catch (e) {
        console.error("Live board status error:", e);
    }
}

function confirmCancelTicket() {
    const modal = document.getElementById('cancel-confirm-modal');
    if (modal) modal.classList.remove('hidden');
}

function closeCancelModal() {
    const modal = document.getElementById('cancel-confirm-modal');
    if (modal) modal.classList.add('hidden');
}

async function executeCancelTicket() {
    if (!activeTicketId) return;

    try {
        const res = await fetch(`/api/queue/cancel/${activeTicketId}`, { method: 'POST' });
        if (res.ok) {
            closeCancelModal();
            clearTicket();
            fetchLiveBoardStatus();
        } else {
            alert("Bekor qilishda xatolik yuz berdi");
        }
    } catch (e) {
        alert("Server bilan aloqa xatoligi");
    }
}

function initWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;

    try {
        queueWs = new WebSocket(wsUrl);

        queueWs.onmessage = (event) => {
            try {
                const msg = JSON.parse(event.data);
                if (msg.event === 'CLINIC_CONFIG_UPDATED') {
                    if (msg.data) {
                        clinicConfig.queue_start_time = msg.data.queue_start_time || clinicConfig.queue_start_time;
                        clinicConfig.queue_end_time = msg.data.queue_end_time || clinicConfig.queue_end_time;
                        clinicConfig.sunday_closed = (msg.data.sunday_closed !== false);
                    }
                    checkScheduleStatus();
                    if (bookingMode === 'preferred') {
                        loadDoctorAvailableSlots();
                    }
                }
                if (msg.event === 'QUEUE_SYNC' || msg.event === 'PATIENT_CALLED') {
                    fetchLiveBoardStatus();
                    if (activeTicketId) {
                        fetchTicketStatus(activeTicketId);
                    }
                    if (bookingMode === 'preferred') {
                        loadDoctorAvailableSlots();
                    }
                }
            } catch (e) {
                console.error('WS Parse Error', e);
            }
        };

        queueWs.onclose = () => {
            setTimeout(initWebSocket, 3000);
        };
    } catch (err) {
        console.warn("WebSocket init deferred", err);
    }
}
