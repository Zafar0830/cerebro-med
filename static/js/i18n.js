/**
 * CEREBRO MED UMARBEK - Multi-Language i18n Dictionary
 * Supported Languages:
 * 'uz': O'zbekcha (Lotin)
 * 'kr': Ўзбекча (Кирилл)
 * 'ru': Русский
 * 'en': English
 */

const translations = {
    uz: {
        // Nav
        nav_services: "Xizmatlar",
        nav_diagnostics: "Diagnostika",
        nav_license: "Litsenziya",
        nav_tv: "Jonli Tablo",
        nav_booking: "Navbat Olish",
        nav_contact: "Aloqa",
        nav_location: "Xarita & Manzil",
        nav_ticket_label: "Talon",
        nav_doctor: "Shifokor Paneli",
        nav_admin: "Admin Paneli",
        brand_subtitle: "UMARBEK XK",
        brand_clinic_type: "Bosh Miya va Asab Tizimi Klinikasi",

        // Hero
        hero_badge: "Yuqori Aniqlikdagi Neyrodiagnostika & Jonli Navbat Tizimi",
        hero_title_1: "Bosh Miya va Asab Tizimi Kasalliklarida",
        hero_title_2: "Aniq Diagnostika",
        hero_desc: "Qashqadaryo, Yakkabog‘da eng so‘nggi texnologiyalar, real vaqtli elektron navbat va malakali nevropatologlar nazorati.",
        btn_take_queue: "Jonli Navbat Olish",
        btn_open_tv: "Smart TV Tabloni Ochish",
        btn_yandex_nav: "Yandex Navigatsiya",
        stat_license: "Davlat Litsenziyasi",
        stat_avg_time: "O'rtacha Qabul",
        stat_avg_time_val: "~10 daqiqa",
        stat_realtime: "Elektron Navbat",
        stat_region: "Hudud",
        stat_region_val: "Yakkabog‘",
        stat_realtime_val: "100% Real-vaqt",
        phone_err_len: "Faqat 9 ta raqam kiriting (masalan: 90 123 45 67)",

        // License
        lic_badge: "Yuridik Ishonch va Rasmiy Kafolat",
        lic_title: "O‘zbekiston Respublikasi Sog‘liqni Saqlash Vazirligi Litsenziyasi",
        lic_desc: "Faoliyat to‘liq qonuniy va litsenziyalangan asosda olib boriladi.",
        lic_status: "RASMIY REESTRDA TASDIQLANGAN",
        lic_num_label: "Litsenziya Raqami",
        lic_stir_label: "STIR (INN)",
        lic_period_label: "Amal Qilish Muddati",
        lic_org_label: "Vakolatli Organ",
        lic_addr_label: "Yuridik va Faoliyat Manzili:",
        lic_qr_text: "QR Reestr Tekshiruv",
        lic_qr_sub: "Litsenziyani tekshirish →",
        lic_active_period: "Faol (5 yillik litsenziya)",
        lic_tax_reg: "Davlat soliq inspeksiyasi ro‘yxatidan o‘tgan",
        lic_reestr_num: "Reestr tartib raqami: L-29082043",

        // Services
        srv_badge: "Ixtisoslashgan Tibbiy Yo'nalishlar",
        srv_title: "Bo‘limlar va Xizmatlar Vitrinasi",
        srv_desc: "Zamonaviy neyrologik apparat diagnostikasi va yuqori samarali davolash amaliyotlari.",
        srv_consultation: "Konsultatsiya:",
        srv_eeg_exam: "EEG tekshiruvi:",
        srv_complex_treatment: "Kompleks muolaja:",
        srv_work_hours: "Ish vaqti:",
        srv_sum: "so'm",

        srv_card1_tag: "Nevrologiya",
        srv_card1_title: "Nevrologiya va Qon-tomir tizimi",
        srv_card1_desc: "Bosh miya qon aylanishi, insult reabilitatsiyasi, migren va uyqu buzilishlarini kompleks davolash.",

        srv_card2_tag: "Diagnostika",
        srv_card2_title: "Apparat Diagnostikasi",
        srv_card2_desc: "Ko'p kanalli EEG (Bosh miya ensefalografiyasi), UZI va Exokardiografiya tahlillari.",

        srv_card3_tag: "Statsionar",
        srv_card3_title: "Muolaja va Intensiv Terapiya",
        srv_card3_desc: "Kunduzgi statsionarda neyroprotektor infuzion muolajalar, fizioterapiya va blokadalar.",

        srv_card4_tag: "Shifokorlar",
        srv_card4_title: "Shifokorlar Kabinetlari",
        srv_card4_desc: "Bosh shifokor - Nevrolog Dr. Umarbek G'ulomov (1-xona) va malakali mutaxassislar qabuli.",

        // Booking
        q_badge: "Onlayn Elektron Navbat",
        q_title: "Jonli Navbat Olish",
        q_desc: "Ismingizni kiriting va darhol navbat raqami oling! Monitor va telefonda kuzatib boring.",
        f_name_label: "Bemorning F.I.SH. (To'liq Ismi) *",
        f_name_placeholder: "Masalan: Zafar G'ulomov",
        f_phone_label: "Telefon Raqami *",
        f_doctor_label: "Shifokor va Xonani Tanlang *",
        f_submit_btn: "🎫 Navbat Olish (Talon Yaratish)",
        
        // Ticket
        t_active_badge: "Sizning Elektron Taloningiz Faol",
        t_your_num: "Sizning Tartib Raqamingiz:",
        t_current_serving: "Hozir Ko‘rikda",
        t_people_ahead: "Oldingizda",
        t_eta: "Taxminiy Kirish",
        t_wait_mins: "Kutish Vaqti",
        t_cancel_btn: "Navbatni Bekor Qilish",
        t_disclaimer: "Navbatingiz kelganda zal monitorida ovozli e'lon qilinadi.",
        modal_cancel_title: "Navbatni bekor qilmoqchimisiz?",
        modal_cancel_desc: "Agar navbatingizni bekor qilsangiz, sizning o'rningizdagi barcha bemorlar oldinga suriladi. Qaytadan navbat olsangiz, navbat oxiridan yangi raqam beriladi.",
        btn_back: "Ortga qaytish",
        btn_confirm_cancel: "Ha, bekor qilish",

        // Units & Statuses
        unit_people: "kishi",
        unit_minutes: "daqiqa",
        status_not_started: "Boshlanmagan",
        queue_order: "Navbat tartibi:",
        time_left: "qoldi",

        // TV
        tv_calling: "QABULGA CHAQIRILMOQDA",
        tv_standby: "KUTISH REJIMI",
        tv_room_label: "Qabul Xonasi",
        tv_head_doctor: "Bosh Shifokor",
        tv_next_queues: "KEYINGI NAVBATLAR",
        tv_live_sync: "Real-vaqt sinxron",
        tv_audio_enable: "Ovozni Yoqish",
        tv_audio_active: "Ovoz Tizimi Faol",
        tv_announcement_label: "E'LON:",
        tv_announcement_text: "Navbatingiz kelganda shaxsiy elektron talon raqamingiz bilan shifokor xonasiga kiring! • Shoshilinch bemorlar navbatsiz qabul qilinishi mumkin • \"CEREBRO MED UMARBEK\" — Bosh miya va asab salomatligi kafolati!",
        tv_empty_queue: "Hozircha navbatda kutayotgan bemorlar yo'q",
        tts_call_template: "{number}-raqamli bemor {name}, {room}ga, shifokor qabuliga kiring!",

        // Admin & Doctor
        adm_title: "Bosh Shifokor & Admin Paneli",
        adm_login_title: "Admin Tizimiga Kirish",
        adm_username: "Login",
        adm_password: "Password",
        adm_login_btn: "Tizimga Kirish",
        adm_logout: "Chiqish",
        adm_tab_queues: "Jonli Navbatlar",
        adm_tab_doctors: "Shifokorlar",
        adm_tab_services: "Xizmatlar",
        adm_tab_clinic: "Klinika Sozlamalari",
        adm_stat_waiting: "Kutayotganlar",
        adm_stat_serving: "Ko'rikdagilar",
        adm_stat_completed: "Bugun Tugatilgan",
        adm_quick_add: "Qabulxona: Tezkor Navbat Qo'shish",
        adm_call_btn: "Chaqirish",
        adm_recall_btn: "Qayta Chaqirish",
        adm_complete_btn: "Qabul Tugadi",
        adm_cancel_btn: "Kelmadi / Bekor qilish",
        adm_actions: "Harakatlar",
        adm_patient: "Bemor",
        adm_doctor: "Shifokor",
        adm_room: "Xona",
        adm_eta: "Vaqti",
        adm_status: "Holati",
        adm_time_left: "qoldi",
        doc_panel_title: "Shifokor Ish Stoli",
        doc_avg_norm: "O'rtacha me'yor:",
        doc_duration: "Qabul Davomiyligi",
        doc_no_patient: "Bemor qabulda emas",
        doc_waiting_room: "Kutish Zalidagi Bemorlar"
    },

    kr: {
        // Nav
        nav_services: "Хизматлар",
        nav_diagnostics: "Диагностика",
        nav_license: "Лицензия",
        nav_tv: "Жонли Табло",
        nav_booking: "Навбат Олиш",
        nav_contact: "Алоқа",
        nav_location: "Харита & Манзил",
        nav_ticket_label: "Талон",
        nav_doctor: "Шифокор Панели",
        nav_admin: "Админ Панели",
        brand_subtitle: "УМАРБЕК ХК",
        brand_clinic_type: "Бош Мия ва Асаб Тизими Клиникаси",

        // Hero
        hero_badge: "Юқори Аниқликдаги Нейродиагностика & Жонли Навбат Тизими",
        hero_title_1: "Бош Мия ва Асаб Тизими Касалликларида",
        hero_title_2: "Аниқ Диагностика",
        hero_desc: "Қашқадарё, Яккабоғда энг сўнгги технологиялар, реал вақтли электрон навбат ва малакали невропатологлар назорати.",
        btn_take_queue: "Жонли Навбат Олиш",
        btn_open_tv: "Смарт ТВ Таблони Очиш",
        btn_yandex_nav: "Яндекс Навигация",
        stat_license: "Давлат Лицензияси",
        stat_avg_time: "Ўртача Қабул",
        stat_avg_time_val: "~10 дақиқа",
        stat_realtime: "Электрон Навбат",
        stat_region: "Ҳудуд",
        stat_region_val: "Яккабоғ",
        stat_realtime_val: "100% Реал-вақт",
        phone_err_len: "Фақат 9 та рақам киритинг (масалан: 90 123 45 67)",

        // License
        lic_badge: "Юридик Ишонч ва Расмий Кафолат",
        lic_title: "Ўзбекистон Республикаси Соғлиқни Сақлаш Вазирлиги Лицензияси",
        lic_desc: "Фаолият тўлиқ қонуний ва лицензияланган асосда олиб борилади.",
        lic_status: "РАСМИЙ РЕЕСТРДА ТАСДИҚЛАНГАН",
        lic_num_label: "Лицензия Рақами",
        lic_stir_label: "СТИР (ИНН)",
        lic_period_label: "Амал Қилиш Муддати",
        lic_org_label: "Ваколатли Орган",
        lic_addr_label: "Юридик ва Фаолият Манзили:",
        lic_qr_text: "QR Реестр Текширув",
        lic_qr_sub: "Лицензияни текшириш →",
        lic_active_period: "Фаол (5 йиллик лицензия)",
        lic_tax_reg: "Давлат солиқ инспекцияси рўйхатидан ўтган",
        lic_reestr_num: "Реестр тартиб рақами: L-29082043",

        // Services
        srv_badge: "Ихтисослашган Тиббий Йўналишлар",
        srv_title: "Бўлимлар ва Хизматлар Витринаси",
        srv_desc: "Замонавий нейрологик аппарат диагностикаси ва юқори самарали даволаш амалиётлари.",
        srv_consultation: "Консультация:",
        srv_eeg_exam: "ЭЭГ текшируви:",
        srv_complex_treatment: "Комплекс муолажа:",
        srv_work_hours: "Иш вақти:",
        srv_sum: "сўм",

        srv_card1_tag: "Неврология",
        srv_card1_title: "Неврология ва Қон-томир тизими",
        srv_card1_desc: "Бош мия қон айланиши, инсульт реабилитацияси, мигрен ва уйқу бузилишларини комплекс даволаш.",

        srv_card2_tag: "Диагностика",
        srv_card2_title: "Аппарат Диагностикаси",
        srv_card2_desc: "Кўп каналли ЭЭГ (Бош мия энцефалографияси), УЗИ ва Эхокардиография таҳлиллари.",

        srv_card3_tag: "Стационар",
        srv_card3_title: "Муолажа ва Интенсив Терапия",
        srv_card3_desc: "Кундузги стационарда нейропротектор инфузион муолажалар, физиотерапия ва блокадалар.",

        srv_card4_tag: "Шифокорлар",
        srv_card4_title: "Шифокорлар Кабинетлари",
        srv_card4_desc: "Бош шифокор - Невролог Др. Умарбек Ғуломов (1-хона) ва малакали мутахассислар қабули.",

        // Booking
        q_badge: "Онлайн Электрон Навбат",
        q_title: "Жонли Навбат Олиш",
        q_desc: "Иcrossingизни киритинг ва дарҳол навбат рақами олинг! Монитор ва телефонда кузатиб боринг.",
        f_name_label: "Беморнинг Ф.И.Ш. (Тўлиқ Исми) *",
        f_name_placeholder: "Масалан: Зафар Ғуломов",
        f_phone_label: "Телефон Рақами *",
        f_doctor_label: "Шифокор ва Хонани Танланг *",
        f_submit_btn: "🎫 Навбат Олиш (Талон Яратиш)",
        
        // Ticket
        t_active_badge: "Сизнинг Электрон Талонингиз Фаол",
        t_your_num: "Сизнинг Тартиб Рақамингиз:",
        t_current_serving: "Ҳозир Кўрикда",
        t_people_ahead: "Олдингизда",
        t_eta: "Тахминий Кириш",
        t_wait_mins: "Кутиш Вақти",
        t_cancel_btn: "Навбатни Бекор Қилиш",
        t_disclaimer: "Навбатингиз келганда зал мониторида овозли эълон қилинади.",
        modal_cancel_title: "Навбатни бекор қилмоқчимисиз?",
        modal_cancel_desc: "Агар навбатингизни бекор қилсангиз, сизнинг ўрнингиздаги барча беморлар олдинга сурилади. Қайтадан навбат олсангиз, навбат охиридан янги рақам берилади.",
        btn_back: "Ортга қайтиш",
        btn_confirm_cancel: "Ҳа, бекор қилиш",

        // Units & Statuses
        unit_people: "киши",
        unit_minutes: "дақиқа",
        status_not_started: "Бошланмаган",
        queue_order: "Навбат тартиби:",
        time_left: "қолди",

        // TV
        tv_calling: "ҚАБУЛГА ЧАҚИРИЛМОҚДА",
        tv_standby: "КУТИШ РЕЖИМИ",
        tv_room_label: "Қабул Хонаси",
        tv_head_doctor: "Бош Шифокор",
        tv_next_queues: "КЕЙИНГИ НАВБАТЛАР",
        tv_live_sync: "Реал-вақт синхрон",
        tv_audio_enable: "Овозни Ёқиш",
        tv_audio_active: "Овоз Тизими Фаол",
        tv_announcement_label: "ЭЪЛОН:",
        tv_announcement_text: "Навбатингиз келганда шахсий электрон талон рақамингиз билан шифокор хонасига киринг! • Шошилинч беморлар навбатсиз қабул қилиниши мумкин • \"CEREBRO MED UMARBEK\" — Бош мия ва асаб саломатлиги кафолати!",
        tv_empty_queue: "Ҳозирча навбатда кутаётган беморлар йўқ",
        tts_call_template: "{number}-рақамли бемор {name}, {room}га, шифокор қабулига киринг!",

        // Admin & Doctor
        adm_title: "Бош Шифокор & Админ Панели",
        adm_login_title: "Админ Тизимига Кириш",
        adm_username: "Логин",
        adm_password: "Парол",
        adm_login_btn: "Тизимга Кириш",
        adm_logout: "Чиқиш",
        adm_tab_queues: "Жонли Навбатлар",
        adm_tab_doctors: "Шифокорлар",
        adm_tab_services: "Хизматлар",
        adm_tab_clinic: "Клиника Созламалари",
        adm_stat_waiting: "Кутаётганлар",
        adm_stat_serving: "Кўрикдагилар",
        adm_stat_completed: "Бугун Тугатилган",
        adm_quick_add: "Қабулхона: Тезкор Навбат Қўшиш",
        adm_call_btn: "Чақириш",
        adm_recall_btn: "Қайта Чақириш",
        adm_complete_btn: "Қабул Тугади",
        adm_cancel_btn: "Келмади / Бекор қилиш",
        adm_actions: "Ҳаракатлар",
        adm_patient: "Бемор",
        adm_doctor: "Шифокор",
        adm_room: "Хона",
        adm_eta: "Вақти",
        adm_status: "Ҳолати",
        adm_time_left: "қолди",
        doc_panel_title: "Шифокор Иш Столи",
        doc_avg_norm: "Ўртача меъёр:",
        doc_duration: "Қабул Давомийлиги",
        doc_no_patient: "Бемор қабулда эмас",
        doc_waiting_room: "Кутиш Залидаги Беморлар"
    },

    ru: {
        // Nav
        nav_services: "Услуги",
        nav_diagnostics: "Диагностика",
        nav_license: "Лицензия",
        nav_tv: "Онлайн Табло",
        nav_booking: "Запись в очередь",
        nav_contact: "Контакты",
        nav_location: "Карта и Адрес",
        nav_ticket_label: "Талон",
        nav_doctor: "Панель Врача",
        nav_admin: "Панель Админа",
        brand_subtitle: "ЧП УМАРБЕК",
        brand_clinic_type: "Клиника Головного Мозга и Нервной Системы",

        // Hero
        hero_badge: "Высокоточная Нейродиагностика и Электронная Очередь",
        hero_title_1: "Точная Диагностика Заболеваний",
        hero_title_2: "Головного Мозга и Нервов",
        hero_desc: "Кашкадарья, Яккабаг: передовые технологии, электронная очередь в реальном времени и наблюдение квалифицированных неврологов.",
        btn_take_queue: "Взять Живую Очередь",
        btn_open_tv: "Открыть Смарт ТВ Табло",
        btn_yandex_nav: "Яндекс Навигация",
        stat_license: "Гос. Лицензия",
        stat_avg_time: "Средний Прием",
        stat_avg_time_val: "~10 минут",
        stat_realtime: "Электронная Очередь",
        stat_region: "Регион",
        stat_region_val: "Яккабаг",
        stat_realtime_val: "100% Real-Time",
        phone_err_len: "Введите ровно 9 цифр (например: 90 123 45 67)",

        // License
        lic_badge: "Юридическая Надежность и Официальная Гарантия",
        lic_title: "Лицензия Министерства Здравоохранения Республики Узбекистан",
        lic_desc: "Деятельность осуществляется на полностью законной и лицензированной основе.",
        lic_status: "ПОДТВЕРЖДЕНО В ОФИЦИАЛЬНОМ РЕЕСТРЕ",
        lic_num_label: "Номер Лицензии",
        lic_stir_label: "ИНН (СТИР)",
        lic_period_label: "Срок Действия",
        lic_org_label: "Орган Выдачи",
        lic_addr_label: "Юридический и Фактический Адрес:",
        lic_qr_text: "QR Проверка Реестра",
        lic_qr_sub: "Проверить лицензию →",
        lic_active_period: "Активна (5-летняя лицензия)",
        lic_tax_reg: "Зарегистрировано в Государственной налоговой инспекции",
        lic_reestr_num: "Номер в реестре: L-29082043",

        // Services
        srv_badge: "Специализированные Медицинские Направления",
        srv_title: "Витрина Отделений и Услуг",
        srv_desc: "Современная неврологическая аппаратная диагностика и высокоэффективные методы лечения.",
        srv_consultation: "Консультация:",
        srv_eeg_exam: "ЭЭГ обследование:",
        srv_complex_treatment: "Комплексное лечение:",
        srv_work_hours: "Режим работы:",
        srv_sum: "сум",

        srv_card1_tag: "Неврология",
        srv_card1_title: "Неврология и Сосудистая система",
        srv_card1_desc: "Комплексное лечение нарушений мозгового кровообращения, реабилитация после инсульта, мигрени.",

        srv_card2_tag: "Диагностика",
        srv_card2_title: "Аппаратная Диагностика",
        srv_card2_desc: "Многоканальная ЭЭГ (электроэнцефалография мозга), УЗИ и эхокардиография.",

        srv_card3_tag: "Дневной Стационар",
        srv_card3_title: "Процедуры и Интенсивная Терапия",
        srv_card3_desc: "Инфузионная нейропротекторная терапия в дневном стационаре, физиотерапия и блокады.",

        srv_card4_tag: "Врачи",
        srv_card4_title: "Кабинеты Врачей",
        srv_card4_desc: "Главный врач - невролог Др. Умарбек Гуломов (1 кабинет) и прием квалифицированных специалистов.",

        // Booking
        q_badge: "Онлайн Электронная Очередь",
        q_title: "Занять Живую Очередь",
        q_desc: "Введите имя и сразу получите талон! Следите на мониторе и в смартфоне.",
        f_name_label: "Ф.И.О. Пациента (Полное имя) *",
        f_name_placeholder: "Например: Зафар Гуломов",
        f_phone_label: "Номер Телефона *",
        f_doctor_label: "Выберите Врача и Кабинет *",
        f_submit_btn: "🎫 Получить Талон в Очередь",
        
        // Ticket
        t_active_badge: "Ваш Электронный Талон Активен",
        t_your_num: "Ваш Номер Очереди:",
        t_current_serving: "Сейчас на приеме",
        t_people_ahead: "Перед вами",
        t_eta: "Расчетное Время",
        t_wait_mins: "Время Ожидания",
        t_cancel_btn: "Отменить Очередь",
        t_disclaimer: "При наступлении очереди вас пригласят голосовым оповещением на экране зала.",
        modal_cancel_title: "Вы действительно хотите отменить очередь?",
        modal_cancel_desc: "При отмене вашей очереди следующие пациенты будут смещены вперед. При повторной записи вы получите новый номер в конец очереди.",
        btn_back: "Вернуться назад",
        btn_confirm_cancel: "Да, отменить",

        // Units & Statuses
        unit_people: "чел.",
        unit_minutes: "минут",
        status_not_started: "Не начат",
        queue_order: "Порядок в очереди:",
        time_left: "осталось",

        // TV
        tv_calling: "ПРИГЛАШАЕТСЯ НА ПРИЕМ",
        tv_standby: "РЕЖИМ ОЖИДАНИЯ",
        tv_room_label: "Кабинет",
        tv_head_doctor: "Главный Врач",
        tv_next_queues: "СЛЕДУЮЩИЕ В ОЧЕРЕДИ",
        tv_live_sync: "Синхронизация Live",
        tv_audio_enable: "Включить Звук",
        tv_audio_active: "Звук Включен",
        tv_announcement_label: "ОБЪЯВЛЕНИЕ:",
        tv_announcement_text: "При вызове вашей очереди проходите в кабинет с вашим электронным талоном! • Экстренные пациенты могут приниматься вне очереди • \"CEREBRO MED UMARBEK\" — Гарантия здоровья мозга!",
        tv_empty_queue: "В очереди ожидания пока нет пациентов",
        tts_call_template: "Пациент номер {number} {name}, пройдите в кабинет {room} на прием к врачу!",

        // Admin & Doctor
        adm_title: "Главврач & Панель Админа",
        adm_login_title: "Вход в Панель Управления",
        adm_username: "Логин",
        adm_password: "Пароль",
        adm_login_btn: "Войти в систему",
        adm_logout: "Выход",
        adm_tab_queues: "Текущие Очереди",
        adm_tab_doctors: "Врачи и Кабинеты",
        adm_tab_services: "Каталог Услуг",
        adm_tab_clinic: "Настройки Клиники",
        adm_stat_waiting: "Ожидают",
        adm_stat_serving: "На приеме",
        adm_stat_completed: "Завершено сегодня",
        adm_quick_add: "Регистратура: Быстрая Запись Пациента",
        adm_call_btn: "Вызвать",
        adm_recall_btn: "Повторить Вызов",
        adm_complete_btn: "Завершить Прием",
        adm_cancel_btn: "Не явился / Отмена",
        adm_actions: "Действия",
        adm_patient: "Пациент",
        adm_doctor: "Врач",
        adm_room: "Кабинет",
        adm_eta: "Время",
        adm_status: "Статус",
        adm_time_left: "осталось",
        doc_panel_title: "Рабочий Стол Врача",
        doc_avg_norm: "Средняя норма:",
        doc_duration: "Длительность Приема",
        doc_no_patient: "Пациента на приеме нет",
        doc_waiting_room: "Пациенты в Зале Ожидания"
    },

    en: {
        // Nav
        nav_services: "Services",
        nav_diagnostics: "Diagnostics",
        nav_license: "License",
        nav_tv: "Live TV Board",
        nav_booking: "Get Queue Ticket",
        nav_contact: "Contact",
        nav_location: "Map & Location",
        nav_ticket_label: "Ticket",
        nav_doctor: "Doctor Panel",
        nav_admin: "Admin Panel",
        brand_subtitle: "UMARBEK PE",
        brand_clinic_type: "Brain & Nervous System Clinic",

        // Hero
        hero_badge: "High-Precision Neurodiagnostics & Real-Time Queue",
        hero_title_1: "Accurate Diagnostics for",
        hero_title_2: "Brain & Nervous Disorders",
        hero_desc: "Kashkadarya, Yakkabog: cutting-edge medical technologies, real-time queue dispatcher, and qualified neurologists.",
        btn_take_queue: "Take Live Queue",
        btn_open_tv: "Open Smart TV Board",
        btn_yandex_nav: "Yandex Navigation",
        stat_license: "State License",
        stat_avg_time: "Avg Consultation",
        stat_avg_time_val: "~10 mins",
        stat_realtime: "E-Queue",
        stat_region: "Location",
        stat_region_val: "Yakkabog",
        stat_realtime_val: "100% Real-Time",
        phone_err_len: "Enter exactly 9 digits (e.g.: 90 123 45 67)",

        // License
        lic_badge: "Legal Trust and Official Warranty",
        lic_title: "License of the Ministry of Health of the Republic of Uzbekistan",
        lic_desc: "Medical activities are conducted strictly under official state licensure.",
        lic_status: "VERIFIED IN THE OFFICIAL REGISTER",
        lic_num_label: "License Number",
        lic_stir_label: "Tax ID (STIR/TIN)",
        lic_period_label: "Validity Period",
        lic_org_label: "Issuing Authority",
        lic_addr_label: "Legal and Operational Address:",
        lic_qr_text: "QR Registry Check",
        lic_qr_sub: "Verify license online →",
        lic_active_period: "Active (5-year license)",
        lic_tax_reg: "Registered with State Tax Inspection",
        lic_reestr_num: "Registry index: L-29082043",

        // Services
        srv_badge: "Specialized Medical Disciplines",
        srv_title: "Departments & Services Showcase",
        srv_desc: "State-of-the-art neurological apparatus diagnostics and high-performance therapies.",
        srv_consultation: "Consultation:",
        srv_eeg_exam: "EEG diagnostic:",
        srv_complex_treatment: "Complex therapy:",
        srv_work_hours: "Working hours:",
        srv_sum: "UZS",

        srv_card1_tag: "Neurology",
        srv_card1_title: "Neurology & Vascular System",
        srv_card1_desc: "Comprehensive treatment of cerebral blood flow, stroke rehabilitation, migraine and sleep disorders.",

        srv_card2_tag: "Diagnostics",
        srv_card2_title: "Apparatus Diagnostics",
        srv_card2_desc: "Multi-channel EEG (electroencephalography), ultrasound and echocardiography diagnostics.",

        srv_card3_tag: "Day Inpatient",
        srv_card3_title: "Procedures & Intensive Therapy",
        srv_card3_desc: "Day hospital neuroprotective infusion therapy, physiotherapy and therapeutic nerve blocks.",

        srv_card4_tag: "Doctors",
        srv_card4_title: "Doctor Consultation Rooms",
        srv_card4_desc: "Chief physician - Neurologist Dr. Umarbek Gulomov (Room 1) and expert medical specialists.",

        // Booking
        q_badge: "Online Electronic Queue",
        q_title: "Get Live Ticket",
        q_desc: "Enter your name to instantly receive your ticket! Follow on monitor and phone.",
        f_name_label: "Patient's Full Name *",
        f_name_placeholder: "E.g.: Zafar Gulomov",
        f_phone_label: "Phone Number *",
        f_doctor_label: "Select Doctor & Room *",
        f_submit_btn: "🎫 Get Queue Ticket",
        
        // Ticket
        t_active_badge: "Your Electronic Ticket is Active",
        t_your_num: "Your Queue Number:",
        t_current_serving: "Currently Serving",
        t_people_ahead: "Ahead of You",
        t_eta: "Estimated Time",
        t_wait_mins: "Wait Time",
        t_cancel_btn: "Cancel My Queue",
        t_disclaimer: "You will be notified via audio announcement on the waiting hall screen.",
        modal_cancel_title: "Do you really want to cancel your queue?",
        modal_cancel_desc: "Cancelling will move upcoming patients forward. Re-booking will place you at the end of the line.",
        btn_back: "Go back",
        btn_confirm_cancel: "Yes, cancel",

        // Units & Statuses
        unit_people: "patients",
        unit_minutes: "mins",
        status_not_started: "Not started",
        queue_order: "Queue position:",
        time_left: "left",

        // TV
        tv_calling: "CALLING FOR CONSULTATION",
        tv_standby: "STANDBY MODE",
        tv_room_label: "Consultation Room",
        tv_head_doctor: "Chief Physician",
        tv_next_queues: "UPCOMING QUEUE",
        tv_live_sync: "Live Synchronized",
        tv_audio_enable: "Enable Sound",
        tv_audio_active: "Sound Enabled",
        tv_announcement_label: "ANNOUNCEMENT:",
        tv_announcement_text: "When your number is called, proceed to the room with your ticket! • Emergency patients may be admitted immediately • \"CEREBRO MED UMARBEK\" — Brain & nervous health guarantee!",
        tv_empty_queue: "No waiting patients in the hall",
        tts_call_template: "Patient number {number} {name}, please proceed to room {room} for consultation!",

        // Admin & Doctor
        adm_title: "Chief Doctor & Admin Panel",
        adm_login_title: "Admin Portal Sign-In",
        adm_username: "Username",
        adm_password: "Password",
        adm_login_btn: "Sign In",
        adm_logout: "Log Out",
        adm_tab_queues: "Live Queue",
        adm_tab_doctors: "Doctors & Rooms",
        adm_tab_services: "Services Catalog",
        adm_tab_clinic: "Clinic Settings",
        adm_stat_waiting: "Waiting",
        adm_stat_serving: "In Consultation",
        adm_stat_completed: "Completed Today",
        adm_quick_add: "Reception: Quick Patient Entry",
        adm_call_btn: "Call",
        adm_recall_btn: "Recall",
        adm_complete_btn: "Complete",
        adm_cancel_btn: "Absent / Cancel",
        adm_actions: "Actions",
        adm_patient: "Patient",
        adm_doctor: "Doctor",
        adm_room: "Room",
        adm_eta: "Time",
        adm_status: "Status",
        adm_time_left: "left",
        doc_panel_title: "Doctor Workspace",
        doc_avg_norm: "Standard duration:",
        doc_duration: "Consultation Timer",
        doc_no_patient: "No active patient",
        doc_waiting_room: "Waiting Hall Patients"
    }
};

const langMeta = {
    uz: { code: "UZB", label: "UZB", name: "UZB" },
    kr: { code: "ЎЗБ", label: "ЎЗБ", name: "ЎЗБ" },
    ru: { code: "RUS", label: "RUS", name: "RUS" },
    en: { code: "ENG", label: "ENG", name: "ENG" }
};

let currentLang = localStorage.getItem('cerebro_lang') || 'uz';

function setLanguage(lang) {
    if (!translations[lang]) lang = 'uz';
    currentLang = lang;
    localStorage.setItem('cerebro_lang', lang);
    applyTranslations();
    updateLangSelectorUI();
    closeAllLangDropdowns();
    window.dispatchEvent(new CustomEvent('languageChanged', { detail: { lang: currentLang } }));
}

function t(key) {
    return translations[currentLang]?.[key] || translations['uz']?.[key] || key;
}

function applyTranslations() {
    document.querySelectorAll('[data-i18n]').forEach(el => {
        const key = el.getAttribute('data-i18n');
        const text = t(key);
        if (text) {
            el.textContent = text;
        }
    });

    document.querySelectorAll('[data-i18n-placeholder]').forEach(el => {
        const key = el.getAttribute('data-i18n-placeholder');
        const text = t(key);
        if (text) {
            el.setAttribute('placeholder', text);
        }
    });
}

function updateLangSelectorUI() {
    const meta = langMeta[currentLang] || langMeta['uz'];

    // Update Dropdown Current Button
    document.querySelectorAll('.lang-current-label').forEach(el => { el.textContent = meta.label; });

    // Update Dropdown Options
    document.querySelectorAll('.lang-option-btn').forEach(btn => {
        const lang = btn.getAttribute('data-lang');
        if (lang === currentLang) {
            btn.className = 'lang-option-btn w-full px-3 py-1.5 text-center text-xs font-black bg-cyan-500 text-slate-950 transition';
        } else {
            btn.className = 'lang-option-btn w-full px-3 py-1.5 text-center text-xs font-bold text-slate-300 hover:text-white hover:bg-slate-800 transition';
        }
    });

    // Backward-compatibility with pill buttons if present
    document.querySelectorAll('.lang-btn').forEach(btn => {
        if (btn.getAttribute('data-lang') === currentLang) {
            btn.className = 'lang-btn px-2.5 py-1 text-xs rounded-lg transition font-black bg-cyan-500 text-slate-950';
        } else {
            btn.className = 'lang-btn px-2.5 py-1 text-xs rounded-lg transition font-bold text-slate-300 hover:text-white bg-slate-800/80';
        }
    });

    const langSelectDropdown = document.getElementById('lang-select-dropdown');
    if (langSelectDropdown) {
        langSelectDropdown.value = currentLang;
    }
}

function closeAllLangDropdowns() {
    document.querySelectorAll('.lang-dropdown-menu').forEach(menu => {
        menu.classList.add('hidden');
    });
    document.querySelectorAll('.lang-dropdown-chevron').forEach(icon => {
        icon.classList.remove('rotate-180');
    });
}

function toggleLangDropdown(container) {
    const menu = container.querySelector('.lang-dropdown-menu');
    const chevron = container.querySelector('.lang-dropdown-chevron');
    if (!menu) return;

    const isClosed = menu.classList.contains('hidden');
    closeAllLangDropdowns();

    if (isClosed) {
        menu.classList.remove('hidden');
        if (chevron) chevron.classList.add('rotate-180');
    }
}

document.addEventListener('DOMContentLoaded', () => {
    applyTranslations();
    updateLangSelectorUI();

    // Dropdown Button Click (Toggle)
    document.querySelectorAll('.lang-dropdown-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const container = btn.closest('.lang-dropdown-container');
            if (container) toggleLangDropdown(container);
        });
    });

    // Language Option Click (Select)
    document.querySelectorAll('.lang-option-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const lang = btn.getAttribute('data-lang');
            setLanguage(lang);
        });
    });

    // Backward compatibility for pill buttons
    document.querySelectorAll('.lang-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            const lang = btn.getAttribute('data-lang');
            setLanguage(lang);
        });
    });

    // Click outside to close dropdown
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.lang-dropdown-container')) {
            closeAllLangDropdowns();
        }
    });

    // Escape key closes dropdown
    document.addEventListener('keydown', (e) => {
        if (e.key === 'Escape') {
            closeAllLangDropdowns();
        }
    });

    const langSelectDropdown = document.getElementById('lang-select-dropdown');
    if (langSelectDropdown) {
        langSelectDropdown.addEventListener('change', (e) => {
            setLanguage(e.target.value);
        });
    }
});
