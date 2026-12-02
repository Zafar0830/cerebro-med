new_services_html = """<section id="services" class="py-16 sm:py-24 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 relative overflow-hidden">
        
        <!-- Ambient Glowing Background Orbs -->
        <div class="absolute top-1/2 left-4 w-96 h-96 bg-cyan-500/10 rounded-full blur-3xl pointer-events-none -translate-y-1/2 animate-pulse"></div>
        <div class="absolute top-1/2 right-4 w-96 h-96 bg-blue-600/10 rounded-full blur-3xl pointer-events-none -translate-y-1/2 animate-pulse" style="animation-delay: 2.5s;"></div>

        <div class="text-center max-w-3xl mx-auto mb-14 relative z-10">
            <span class="text-xs font-bold text-cyan-400 uppercase tracking-widest px-4 py-1.5 bg-cyan-950/80 border border-cyan-800/80 rounded-full shadow-lg shadow-cyan-950/40 inline-flex items-center space-x-2">
                <span class="w-2 h-2 rounded-full bg-cyan-400 animate-ping inline-block"></span>
                <span data-i18n="srv_badge">Ixtisoslashgan Tibbiy Yo'nalishlar</span>
            </span>
            <h2 class="text-2xl sm:text-3xl lg:text-4xl font-extrabold text-white mt-4 tracking-tight" data-i18n="srv_title">
                Bo‘limlar va Xizmatlar Vitrinasi
            </h2>
            <p class="text-slate-400 text-xs sm:text-sm mt-3 max-w-2xl mx-auto leading-relaxed" data-i18n="srv_desc">
                Zamonaviy neyrologik apparat diagnostikasi va yuqori samarali davolash amaliyotlari.
            </p>
        </div>

        <div class="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 relative z-10">
            
            <!-- Card 1: Nevrologiya -->
            <div class="showcase-card card-theme-cyan flex flex-col h-full group" data-department="nevrologiya">
                <div class="showcase-spotlight"></div>
                <div class="showcase-glow-orb"></div>
                <div class="showcase-sheen"></div>
                
                <div class="showcase-img-box">
                    <img src="https://images.unsplash.com/photo-1559757175-5700dde675bc?auto=format&fit=crop&w=800&q=80" alt="Nevrologiya" loading="lazy">
                    <div class="absolute inset-0 bg-gradient-to-t from-[#0a1124] via-[#0a1124]/40 to-transparent"></div>
                    <span class="badge-float absolute top-3.5 left-3.5 px-3 py-1 rounded-full bg-slate-950/85 backdrop-blur-md text-cyan-300 text-xs font-extrabold border border-cyan-500/40 shadow-lg flex items-center space-x-1.5 z-10">
                        <span class="relative flex h-2 w-2 mr-0.5">
                            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-cyan-400 opacity-75"></span>
                            <span class="relative inline-flex rounded-full h-2 w-2 bg-cyan-400"></span>
                        </span>
                        <span data-i18n="srv_card1_tag">Nevrologiya</span>
                    </span>
                    <span class="showcase-icon-badge text-cyan-300">🧠</span>
                </div>

                <div class="p-5 sm:p-6 flex-1 flex flex-col justify-between relative z-10">
                    <div>
                        <h3 class="text-base sm:text-lg font-black text-white group-hover:text-cyan-300 transition-colors flex items-center justify-between" data-i18n="srv_card1_title">
                            <span>Nevrologiya va Qon-tomir tizimi</span>
                            <span class="text-cyan-400 text-sm transform transition-transform duration-300 group-hover:translate-x-1">→</span>
                        </h3>
                        <p class="text-slate-400 text-xs mt-2.5 leading-relaxed" data-i18n="srv_card1_desc">
                            Bosh miya qon aylanishi, insult reabilitatsiyasi, migren va uyqu buzilishlarini kompleks davolash.
                        </p>
                    </div>
                    <div class="mt-5 pt-3.5 border-t border-slate-800/80 flex items-center justify-between text-xs">
                        <div>
                            <span class="text-slate-400 font-medium block text-[11px]" data-i18n="srv_consultation">Konsultatsiya:</span>
                            <span class="text-cyan-400 font-extrabold font-mono text-sm">250 000 <span class="text-xs font-sans" data-i18n="srv_sum">so'm</span></span>
                        </div>
                        <span class="showcase-action-pill px-3 py-1.5 rounded-xl bg-cyan-950/90 border border-cyan-500/40 text-cyan-300 text-xs font-bold hover:bg-cyan-900 transition flex items-center space-x-1 shadow-sm">
                            <span>Qabulga</span>
                            <span>&rarr;</span>
                        </span>
                    </div>
                </div>
            </div>

            <!-- Card 2: Apparat Diagnostikasi -->
            <div id="diagnostics" class="showcase-card card-theme-blue flex flex-col h-full group" data-department="diagnostika">
                <div class="showcase-spotlight"></div>
                <div class="showcase-glow-orb"></div>
                <div class="showcase-sheen"></div>
                
                <div class="showcase-img-box">
                    <img src="https://images.unsplash.com/photo-1516549655169-df83a0774514?auto=format&fit=crop&w=800&q=80" alt="Apparat Diagnostikasi" loading="lazy">
                    <div class="absolute inset-0 bg-gradient-to-t from-[#0a1124] via-[#0a1124]/40 to-transparent"></div>
                    <span class="badge-float absolute top-3.5 left-3.5 px-3 py-1 rounded-full bg-slate-950/85 backdrop-blur-md text-blue-300 text-xs font-extrabold border border-blue-500/40 shadow-lg flex items-center space-x-1.5 z-10">
                        <span class="relative flex h-2 w-2 mr-0.5">
                            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-blue-400 opacity-75"></span>
                            <span class="relative inline-flex rounded-full h-2 w-2 bg-blue-400"></span>
                        </span>
                        <span data-i18n="srv_card2_tag">Diagnostika</span>
                    </span>
                    <span class="showcase-icon-badge text-blue-300">🔬</span>
                </div>

                <div class="p-5 sm:p-6 flex-1 flex flex-col justify-between relative z-10">
                    <div>
                        <h3 class="text-base sm:text-lg font-black text-white group-hover:text-blue-300 transition-colors flex items-center justify-between" data-i18n="srv_card2_title">
                            <span>Apparat Diagnostikasi</span>
                            <span class="text-blue-400 text-sm transform transition-transform duration-300 group-hover:translate-x-1">→</span>
                        </h3>
                        <p class="text-slate-400 text-xs mt-2.5 leading-relaxed" data-i18n="srv_card2_desc">
                            Ko'p kanalli EEG (Bosh miya ensefalografiyasi), UZI va Exokardiografiya tahlillari.
                        </p>
                    </div>
                    <div class="mt-5 pt-3.5 border-t border-slate-800/80 flex items-center justify-between text-xs">
                        <div>
                            <span class="text-slate-400 font-medium block text-[11px]" data-i18n="srv_eeg_exam">EEG tekshiruvi:</span>
                            <span class="text-blue-400 font-extrabold font-mono text-sm">180 000 <span class="text-xs font-sans" data-i18n="srv_sum">so'm</span></span>
                        </div>
                        <span class="showcase-action-pill px-3 py-1.5 rounded-xl bg-blue-950/90 border border-blue-500/40 text-blue-300 text-xs font-bold hover:bg-blue-900 transition flex items-center space-x-1 shadow-sm">
                            <span>Qabulga</span>
                            <span>&rarr;</span>
                        </span>
                    </div>
                </div>
            </div>

            <!-- Card 3: Muolaja va Intensiv Terapiya -->
            <div class="showcase-card card-theme-emerald flex flex-col h-full group" data-department="statsionar">
                <div class="showcase-spotlight"></div>
                <div class="showcase-glow-orb"></div>
                <div class="showcase-sheen"></div>
                
                <div class="showcase-img-box">
                    <img src="https://images.unsplash.com/photo-1579684385127-1ef15d508118?auto=format&fit=crop&w=800&q=80" alt="Muolaja va Terapiya" loading="lazy">
                    <div class="absolute inset-0 bg-gradient-to-t from-[#0a1124] via-[#0a1124]/40 to-transparent"></div>
                    <span class="badge-float absolute top-3.5 left-3.5 px-3 py-1 rounded-full bg-slate-950/85 backdrop-blur-md text-emerald-300 text-xs font-extrabold border border-emerald-500/40 shadow-lg flex items-center space-x-1.5 z-10">
                        <span class="relative flex h-2 w-2 mr-0.5">
                            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                            <span class="relative inline-flex rounded-full h-2 w-2 bg-emerald-400"></span>
                        </span>
                        <span data-i18n="srv_card3_tag">Statsionar</span>
                    </span>
                    <span class="showcase-icon-badge text-emerald-300">🏥</span>
                </div>

                <div class="p-5 sm:p-6 flex-1 flex flex-col justify-between relative z-10">
                    <div>
                        <h3 class="text-base sm:text-lg font-black text-white group-hover:text-emerald-300 transition-colors flex items-center justify-between" data-i18n="srv_card3_title">
                            <span>Muolaja va Intensiv Terapiya</span>
                            <span class="text-emerald-400 text-sm transform transition-transform duration-300 group-hover:translate-x-1">→</span>
                        </h3>
                        <p class="text-slate-400 text-xs mt-2.5 leading-relaxed" data-i18n="srv_card3_desc">
                            Kunduzgi statsionarda neyroprotektor infuzion muolajalar, fizioterapiya va blokadalar.
                        </p>
                    </div>
                    <div class="mt-5 pt-3.5 border-t border-slate-800/80 flex items-center justify-between text-xs">
                        <div>
                            <span class="text-slate-400 font-medium block text-[11px]" data-i18n="srv_complex_treatment">Kompleks:</span>
                            <span class="text-emerald-400 font-extrabold font-mono text-sm">200 000 <span class="text-xs font-sans" data-i18n="srv_sum">so'm</span></span>
                        </div>
                        <span class="showcase-action-pill px-3 py-1.5 rounded-xl bg-emerald-950/90 border border-emerald-500/40 text-emerald-300 text-xs font-bold hover:bg-emerald-900 transition flex items-center space-x-1 shadow-sm">
                            <span>Qabulga</span>
                            <span>&rarr;</span>
                        </span>
                    </div>
                </div>
            </div>

            <!-- Card 4: Shifokorlar Kabinetlari -->
            <div class="showcase-card card-theme-purple flex flex-col h-full group" data-department="shifokorlar">
                <div class="showcase-spotlight"></div>
                <div class="showcase-glow-orb"></div>
                <div class="showcase-sheen"></div>
                
                <div class="showcase-img-box">
                    <img src="https://images.unsplash.com/photo-1622253692010-333f2da6031d?auto=format&fit=crop&w=800&q=80" alt="Shifokorlar Kabinetlari" loading="lazy">
                    <div class="absolute inset-0 bg-gradient-to-t from-[#0a1124] via-[#0a1124]/40 to-transparent"></div>
                    <span class="badge-float absolute top-3.5 left-3.5 px-3 py-1 rounded-full bg-slate-950/85 backdrop-blur-md text-purple-300 text-xs font-extrabold border border-purple-500/40 shadow-lg flex items-center space-x-1.5 z-10">
                        <span class="relative flex h-2 w-2 mr-0.5">
                            <span class="animate-ping absolute inline-flex h-full w-full rounded-full bg-purple-400 opacity-75"></span>
                            <span class="relative inline-flex rounded-full h-2 w-2 bg-purple-400"></span>
                        </span>
                        <span data-i18n="srv_card4_tag">Shifokorlar</span>
                    </span>
                    <span class="showcase-icon-badge text-purple-300">👨‍⚕️</span>
                </div>

                <div class="p-5 sm:p-6 flex-1 flex flex-col justify-between relative z-10">
                    <div>
                        <h3 class="text-base sm:text-lg font-black text-white group-hover:text-purple-300 transition-colors flex items-center justify-between" data-i18n="srv_card4_title">
                            <span>Shifokorlar Kabinetlari</span>
                            <span class="text-purple-400 text-sm transform transition-transform duration-300 group-hover:translate-x-1">→</span>
                        </h3>
                        <p class="text-slate-400 text-xs mt-2.5 leading-relaxed" data-i18n="srv_card4_desc">
                            Bosh shifokor - Nevrolog Dr. Umarbek G'ulomov (1-xona) va malakali mutaxassislar qabuli.
                        </p>
                    </div>
                    <div class="mt-5 pt-3.5 border-t border-slate-800/80 flex items-center justify-between text-xs">
                        <div>
                            <span class="text-slate-400 font-medium block text-[11px]" data-i18n="srv_work_hours">Ish vaqti:</span>
                            <span class="text-purple-300 font-extrabold font-mono text-sm">08:00 — 18:00</span>
                        </div>
                        <span class="showcase-action-pill px-3 py-1.5 rounded-xl bg-purple-950/90 border border-purple-500/40 text-purple-300 text-xs font-bold hover:bg-purple-900 transition flex items-center space-x-1 shadow-sm">
                            <span>Qabulga</span>
                            <span>&rarr;</span>
                        </span>
                    </div>
                </div>
            </div>

        </div>

    </section>"""

with open('templates/index.html', 'r', encoding='utf-8') as f:
    text = f.read()

start = text.find('id="services"')
section_start = text.rfind('<section', 0, start)
section_end = text.find('</section>', start) + len('</section>')

text = text[:section_start] + new_services_html + text[section_end:]

# Bump asset versions to v=6.0 to avoid caching
text = text.replace('style.css?v=5.0', 'style.css?v=6.0')
text = text.replace('tilt.js?v=5.0', 'tilt.js?v=6.0')

with open('templates/index.html', 'w', encoding='utf-8') as f:
    f.write(text)

print("Updated index.html successfully!")

