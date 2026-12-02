/**
 * CEREBRO MED UMARBEK - Smart TV Real-Time Queue & Audio Engine
 * Features:
 * 1. Web Audio API 3-Tone Resonant Chime (C5 523Hz -> E5 659Hz -> G5 784Hz)
 * 2. Studio-Quality Neural Voice (Microsoft uz-UZ-MadinaNeural)
 * 3. Real-time Digital Clock & Clinic-wide WebSocket Sync
 * 4. High-Visibility Stage Card & Dynamic Wait Time Calculator
 */

let tvWs = null;
let audioCtx = null;
let isAudioEnabled = false;
let lastQueueData = null;

document.addEventListener('DOMContentLoaded', () => {
    startClock();
    initAudioSystem();
    initTVWebSocket();
    fetchInitialQueue();

    // Auto-polling every 2 seconds ensures TV is always 100% up-to-date
    setInterval(fetchInitialQueue, 2000);

    window.addEventListener('languageChanged', () => {
        if (lastQueueData) {
            renderQueueSync(lastQueueData);
        }
    });
});

// 1. Digital Clock
function startClock() {
    const clockEl = document.getElementById('tv-live-clock');
    const dateEl = document.getElementById('tv-live-date');

    const updateTime = () => {
        const now = new Date();
        const hrs = String(now.getHours()).padStart(2, '0');
        const mins = String(now.getMinutes()).padStart(2, '0');
        const secs = String(now.getSeconds()).padStart(2, '0');

        if (clockEl) {
            clockEl.textContent = `${hrs}:${mins}:${secs}`;
        }

        if (dateEl) {
            const lang = typeof currentLang !== 'undefined' ? currentLang : 'uz';
            let dayName = '';
            let monthName = '';

            if (lang === 'ru') {
                const daysRu = ['Воскресенье', 'Понедельник', 'Вторник', 'Среда', 'Четверг', 'Пятница', 'Суббота'];
                const monthsRu = ['Января', 'Февраля', 'Марта', 'Апреля', 'Мая', 'Июня', 'Июля', 'Августа', 'Сентября', 'Октября', 'Ноября', 'Декабря'];
                dayName = daysRu[now.getDay()];
                monthName = monthsRu[now.getMonth()];
                dateEl.textContent = `${dayName}, ${now.getDate()} ${monthName} ${now.getFullYear()}`;
            } else if (lang === 'en') {
                const daysEn = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
                const monthsEn = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
                dayName = daysEn[now.getDay()];
                monthName = monthsEn[now.getMonth()];
                dateEl.textContent = `${dayName}, ${now.getDate()} ${monthName} ${now.getFullYear()}`;
            } else if (lang === 'kr') {
                const daysKr = ['Якшанба', 'Душанба', 'Сешанба', 'Чоршанба', 'Пайшанба', 'Жума', 'Шанба'];
                const monthsKr = ['Январ', 'Феврал', 'Март', 'Апрел', 'Май', 'Июн', 'Июл', 'Август', 'Сентябр', 'Октябр', 'Ноябр', 'Декабр'];
                dayName = daysKr[now.getDay()];
                monthName = monthsKr[now.getMonth()];
                dateEl.textContent = `${dayName}, ${now.getDate()}-${monthName} ${now.getFullYear()}`;
            } else {
                const daysUz = ['Yakshanba', 'Dushanba', 'Seshanba', 'Chorshanba', 'Payshanba', 'Juma', 'Shanba'];
                const monthsUz = ['Yanvar', 'Fevral', 'Mart', 'Aprel', 'May', 'Iyun', 'Iyul', 'Avgust', 'Sentyabr', 'Oktyabr', 'Noyabr', 'Dekabr'];
                dayName = daysUz[now.getDay()];
                monthName = monthsUz[now.getMonth()];
                dateEl.textContent = `${dayName}, ${now.getDate()}-${monthName} ${now.getFullYear()}`;
            }
        }
    };

    updateTime();
    setInterval(updateTime, 1000);
}

// 2. Audio Engine & Activation
function initAudioSystem() {
    const banner = document.getElementById('audio-unlock-banner');
    const enableBtn = document.getElementById('btn-enable-audio');

    const unlock = () => {
        try {
            if (!audioCtx) {
                audioCtx = new (window.AudioContext || window.webkitAudioContext)();
            }
            if (audioCtx.state === 'suspended') {
                audioCtx.resume();
            }
            isAudioEnabled = true;

            if (banner) banner.classList.add('hidden');
            if (enableBtn) {
                const activeText = typeof t === 'function' ? t('tv_audio_active') : 'Ovoz Faol';
                enableBtn.innerHTML = `<span>🔊</span> <span>${activeText}</span>`;
                enableBtn.className = "px-3.5 py-2 bg-emerald-600 text-white rounded-xl text-xs sm:text-sm font-bold shadow-lg shadow-emerald-600/30 transition flex items-center space-x-1.5 flex-shrink-0";
            }
            playChime();
        } catch (e) {
            console.error('Audio unlock error:', e);
        }
    };

    if (banner) banner.addEventListener('click', unlock);
    if (enableBtn) enableBtn.addEventListener('click', unlock);

    document.addEventListener('click', () => {
        if (!isAudioEnabled) unlock();
    }, { once: true });
}

// 3-Tone Airport / Hospital Resonant Chime (C5 -> E5 -> G5)
function playChime() {
    try {
        if (!audioCtx) {
            audioCtx = new (window.AudioContext || window.webkitAudioContext)();
        }
        if (audioCtx.state === 'suspended') {
            audioCtx.resume();
        }

        const now = audioCtx.currentTime;

        const playTone = (freq, startTime, duration, gainVal = 0.5) => {
            const osc = audioCtx.createOscillator();
            const gain = audioCtx.createGain();
            osc.type = 'sine';
            osc.frequency.setValueAtTime(freq, startTime);
            gain.gain.setValueAtTime(gainVal, startTime);
            gain.gain.exponentialRampToValueAtTime(0.001, startTime + duration);
            osc.connect(gain);
            gain.connect(audioCtx.destination);
            osc.start(startTime);
            osc.stop(startTime + duration + 0.05);
        };

        playTone(523.25, now, 0.45, 0.45);        // C5
        playTone(659.25, now + 0.18, 0.45, 0.5);  // E5
        playTone(783.99, now + 0.36, 0.95, 0.55); // G5
    } catch (e) {
        console.warn('Chime audio error:', e);
    }
}

// Studio-Quality Neural Voice Player (uz-UZ-MadinaNeural)
function playNeuralAudioAnnouncement(data) {
    const lang = typeof currentLang !== 'undefined' ? currentLang : 'uz';
    let spokenText = '';

    if (data.is_jonli) {
        if (lang === 'ru') {
            spokenText = `Внимание! Следующий пациент из живой очереди, номер ${data.queue_number}, пройдите в кабинет ${data.room}!`;
        } else if (lang === 'en') {
            spokenText = `Attention! Next patient from the walk-in queue, ticket number ${data.queue_number}, please enter ${data.room}!`;
        } else if (lang === 'kr') {
            spokenText = `Диққат! Жонли навбатда турган ${data.queue_number}-рақамли бемор, ${data.room}га кирсин!`;
        } else {
            spokenText = data.audio_text || `Diqqat! Jonli navbatda turgan ${data.queue_number}-raqamli bemor, ${data.room}ga kirsin!`;
        }
    } else {
        if (lang === 'ru') {
            spokenText = `Внимание! Пациент номер ${data.queue_number}, ${data.patient_name}, пройдите в ${data.room} на прием к врачу!`;
        } else if (lang === 'en') {
            spokenText = `Attention! Patient number ${data.queue_number}, ${data.patient_name}, please proceed to ${data.room} for consultation!`;
        } else if (lang === 'kr') {
            spokenText = `Диққат! ${data.queue_number}-рақамли бемор ${data.patient_name}, ${data.room}га, шифокор қабулига марҳамат!`;
        } else {
            spokenText = data.audio_text || `Diqqat! Onlayn navbatdagi ${data.queue_number}-raqamli bemor ${data.patient_name}, ${data.room}ga, shifokor qabuliga marhamat!`;
        }
    }

    const targetUrl = (data.audio_url && lang === 'uz')
        ? data.audio_url
        : `/api/tts?text=${encodeURIComponent(spokenText)}&lang=${lang}`;

    const audio = new Audio(targetUrl);
    audio.volume = 1.0;

    const playPromise = audio.play();
    if (playPromise !== undefined) {
        playPromise.catch(e => {
            console.warn("Autoplay was prevented or audio failed:", e);
            const banner = document.getElementById('audio-unlock-banner');
            if (banner) banner.classList.remove('hidden');
        });
    }
}

function handlePatientCall(data) {
    // 1. Update UI Elements with High Visibility
    const numEl = document.getElementById('tv-called-number');
    const nameEl = document.getElementById('tv-called-name');
    const roomEl = document.getElementById('tv-called-room');
    const doctorEl = document.getElementById('tv-called-doctor');
    const stageCard = document.getElementById('tv-called-card');
    const srcEl = document.getElementById('tv-called-source');

    if (numEl) numEl.textContent = `№ ${data.queue_number}`;
    if (nameEl) nameEl.textContent = data.patient_name.toUpperCase();
    if (roomEl) roomEl.textContent = (data.room || "1-XONA").toUpperCase();
    if (doctorEl) doctorEl.textContent = data.doctor_name || "Dr. Umarbek G'ulomov";

    if (srcEl) {
        srcEl.classList.remove('hidden');
        if (data.is_jonli || data.source === 'reception') {
            srcEl.className = 'text-xs font-bold px-3 py-1 rounded-full bg-amber-950/90 border border-amber-600/80 text-amber-300';
            srcEl.textContent = '🏢 Jonli Navbat';
        } else {
            srcEl.className = 'text-xs font-bold px-3 py-1 rounded-full bg-cyan-950/90 border border-cyan-600/80 text-cyan-300';
            srcEl.textContent = '🌐 Onlayn Navbat';
        }
    }

    // 2. Trigger Pulsing Animation
    if (stageCard) {
        stageCard.classList.remove('tv-called-pulse');
        void stageCard.offsetWidth;
        stageCard.classList.add('tv-called-pulse');
    }

    // 3. Audio Sequence: Ding-dong chime, then Studio-Quality Neural Voice
    playChime();
    setTimeout(() => {
        playNeuralAudioAnnouncement(data);
    }, 650);
}

// User-Facing Test Button for Audio
function testAudioAnnouncement() {
    playChime();
    setTimeout(() => {
        const testData = {
            queue_number: 14,
            patient_name: "Zafar G'ulomov",
            room: "1-xona",
            doctor_name: "Dr. Umarbek G'ulomov",
            audio_text: "Diqqat! O'n to'rtinchi raqamli bemor Zafar G'ulomov, birinchi xonaga, shifokor qabuliga marhamat!"
        };
        playNeuralAudioAnnouncement(testData);
    }, 650);
}

// 3. WebSocket Real-time Sync
function initTVWebSocket() {
    const protocol = window.location.protocol === 'https:' ? 'wss:' : 'ws:';
    const wsUrl = `${protocol}//${window.location.host}/ws`;

    if (tvWs) {
        try { tvWs.close(); } catch(e){}
    }

    tvWs = new WebSocket(wsUrl);

    tvWs.onmessage = (event) => {
        try {
            if (event.data === 'pong') return;
            const msg = JSON.parse(event.data);
            if (msg.event === 'PATIENT_CALLED') {
                handlePatientCall(msg.data);
                fetchInitialQueue();
            } else if (msg.event === 'QUEUE_SYNC') {
                lastQueueData = msg.data;
                renderQueueSync(msg.data);
            }
        } catch (e) {
            console.error('TV WS error:', e);
        }
    };

    tvWs.onclose = () => {
        setTimeout(initTVWebSocket, 2000);
    };

    tvWs.onerror = () => {
        try { tvWs.close(); } catch(e){}
    };

    if (window.tvPingInterval) clearInterval(window.tvPingInterval);
    window.tvPingInterval = setInterval(() => {
        if (tvWs && tvWs.readyState === WebSocket.OPEN) {
            tvWs.send('ping');
        }
    }, 15000);
}

async function fetchInitialQueue() {
    try {
        const _t = Date.now();
        const res = await fetch(`/api/queue/status-all?_t=${_t}`, { cache: 'no-store' });
        if (res.ok) {
            const data = await res.json();
            lastQueueData = data;
            renderQueueSync(data);
        }
    } catch (e) {
        console.error('Failed to load clinic queue', e);
    }
}

function renderQueueSync(data) {
    if (data.current_patient) {
        const numEl = document.getElementById('tv-called-number');
        const nameEl = document.getElementById('tv-called-name');
        const roomEl = document.getElementById('tv-called-room');
        const doctorEl = document.getElementById('tv-called-doctor');
        const srcEl = document.getElementById('tv-called-source');

        if (numEl) numEl.textContent = `№ ${data.current_patient.queue_number}`;
        if (nameEl) nameEl.textContent = data.current_patient.patient_name.toUpperCase();
        if (roomEl && data.current_patient.room_number) {
            roomEl.textContent = data.current_patient.room_number.toUpperCase();
        }
        if (doctorEl && data.current_patient.doctor_name) {
            doctorEl.textContent = data.current_patient.doctor_name;
        }

        if (srcEl) {
            srcEl.classList.remove('hidden');
            if (data.current_patient.source === 'reception') {
                srcEl.className = 'text-xs font-bold px-3 py-1 rounded-full bg-amber-950/90 border border-amber-600/80 text-amber-300';
                srcEl.textContent = '🏢 Jonli Navbat';
            } else {
                srcEl.className = 'text-xs font-bold px-3 py-1 rounded-full bg-cyan-950/90 border border-cyan-600/80 text-cyan-300';
                srcEl.textContent = '🌐 Onlayn Navbat';
            }
        }
    }

    const allUpcoming = data.upcoming || [];
    const onlineList = data.online_upcoming || allUpcoming.filter(i => i.source !== 'reception');
    const liveList = data.live_upcoming || allUpcoming.filter(i => i.source === 'reception');

    // 1-Tablo: Onlayn Bemorlar
    const onlineContainer = document.getElementById('tv-online-list');
    const onlineCountBadge = document.getElementById('tv-online-count');
    if (onlineCountBadge) onlineCountBadge.textContent = `${onlineList.length} kishi`;

    if (onlineContainer) {
        if (onlineList.length === 0) {
            onlineContainer.innerHTML = `
                <div class="p-6 text-center text-slate-500 text-xs glass-panel rounded-2xl border border-dashed border-slate-800">
                    Onlayn navbatda bemorlar yo'q
                </div>
            `;
        } else {
            onlineContainer.innerHTML = onlineList.map(item => {
                const callBadge = item.call_count > 0
                    ? `<div class="mt-0.5"><span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-md bg-amber-500/20 border border-amber-500/70 text-amber-300 text-[9px] font-black animate-pulse">⚠️ ${item.call_count} marta chaqirilgan</span></div>`
                    : '';
                return `
                <div class="p-2.5 sm:p-3 rounded-2xl bg-slate-900/90 border-l-4 ${item.call_count > 0 ? 'border-amber-400' : 'border-cyan-400'} border-r border-t border-b border-slate-800 flex items-center justify-between transition-all hover:bg-slate-800/80 shadow-md">
                    <div class="flex items-center space-x-2.5 min-w-0 pr-1">
                        <span class="text-2xl sm:text-3xl font-black ${item.call_count > 0 ? 'text-amber-400' : 'text-cyan-400'} font-mono tracking-tight flex-shrink-0">
                            № ${item.queue_number}
                        </span>
                        <div class="min-w-0">
                            <h4 class="text-xs sm:text-sm font-bold text-white truncate">${item.patient_name}</h4>
                            <div class="text-[10px] text-cyan-300 font-semibold">${item.room_number || '1-xona'}</div>
                            ${callBadge}
                        </div>
                    </div>
                    <div class="text-right flex-shrink-0">
                        <span class="inline-block px-2 py-0.5 bg-cyan-950/80 border border-cyan-500/30 text-cyan-300 rounded-lg text-xs font-mono font-bold">
                            ${item.preferred_time ? '🕒 ' + item.preferred_time : '~' + item.estimated_time}
                        </span>
                        <div class="text-[9px] text-slate-400 mt-0.5 font-mono">~${item.wait_minutes} daq</div>
                    </div>
                </div>
            `}).join('');
        }
    }

    // 2-Tablo: Jonli Bemorlar
    const liveContainer = document.getElementById('tv-live-list');
    const liveCountBadge = document.getElementById('tv-live-count');
    if (liveCountBadge) liveCountBadge.textContent = `${liveList.length} kishi`;

    if (liveContainer) {
        if (liveList.length === 0) {
            liveContainer.innerHTML = `
                <div class="p-6 text-center text-slate-500 text-xs glass-panel rounded-2xl border border-dashed border-slate-800">
                    Jonli navbatda bemorlar yo'q
                </div>
            `;
        } else {
            liveContainer.innerHTML = liveList.map(item => {
                const callBadge = item.call_count > 0
                    ? `<div class="mt-0.5"><span class="inline-flex items-center gap-1 px-1.5 py-0.5 rounded-md bg-amber-500/20 border border-amber-500/70 text-amber-300 text-[9px] font-black animate-pulse">⚠️ ${item.call_count} marta chaqirilgan</span></div>`
                    : '';
                return `
                <div class="p-2.5 sm:p-3 rounded-2xl bg-slate-900/90 border-l-4 border-amber-400 border-r border-t border-b border-slate-800 flex items-center justify-between transition-all hover:bg-slate-800/80 shadow-md">
                    <div class="flex items-center space-x-2.5 min-w-0 pr-1">
                        <span class="text-2xl sm:text-3xl font-black text-amber-400 font-mono tracking-tight flex-shrink-0">
                            № ${item.queue_number}
                        </span>
                        <div class="min-w-0">
                            <h4 class="text-xs sm:text-sm font-bold text-white truncate">${item.patient_name}</h4>
                            <div class="text-[10px] text-amber-400/90 font-semibold">🏢 Kasalxonada kutmoqda</div>
                            ${callBadge}
                        </div>
                    </div>
                    <div class="text-right flex-shrink-0">
                        <span class="inline-block px-2 py-0.5 bg-amber-950/80 border border-amber-500/30 text-amber-300 rounded-lg text-xs font-mono font-bold">
                            ~${item.estimated_time}
                        </span>
                        <div class="text-[9px] text-slate-400 mt-0.5 font-mono">~${item.wait_minutes} daq</div>
                    </div>
                </div>
            `}).join('');
        }
    }
}
