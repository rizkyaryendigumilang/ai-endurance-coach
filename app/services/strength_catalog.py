# -*- coding: utf-8 -*-
"""
Database & Katalog 24 Gerakan Inti Latihan Beban (Gym) Pelari Maraton Goalie.
Menerapkan 4 Pilar Gerakan Fisiologis:
1. Unilateral Lower Body (Keseimbangan Pelvis & Kekuatan Bilateral)
2. Soleus & Achilles Complex (Penyerapan Impak 6.5–8x Berat Badan)
3. Plyometrics & Elastic Recoil (Kekakuan Pegas Tendon / Running Economy)
4. Anti-Rotation & Pelvic Stability (Pencegahan Form Hancur KM 30+)

Semua gerakan terkunci secara deterministik dengan batasan 2–3 RIR (Repetitions in Reserve)
dan aturan jeda steril 48–72 jam sebelum Long Run serta cutoff H-10 sebelum Race Day.
"""

from typing import Dict, List, Optional

_PILLAR_NAMES = {
    "unilateral_lower_body": "Unilateral Lower Body",
    "soleus_achilles_complex": "Soleus & Achilles Complex",
    "plyometrics_elastic_recoil": "Plyometrics & Elastic Recoil",
    "anti_rotation_pelvic_stability": "Anti-Rotation & Pelvic Stability",
}


def _ex(
    eid: str, pillar: str, name: str, muscles: str, sets_reps: str,
    rir: str, tempo: str, adaptation: str, cues: List[str], buffer_rule: str, icon: str
) -> Dict:
    return {
        "id": eid,
        "pillar": pillar,
        "pillar_name": _PILLAR_NAMES[pillar],
        "name": name,
        "target_muscles": muscles,
        "sets_reps": sets_reps,
        "rir_rule": rir,
        "tempo": tempo,
        "primary_adaptation": adaptation,
        "form_cues": cues,
        "safety_buffer_rule": buffer_rule,
        "svg_icon": icon,
    }


_CATALOG_ROWS = [
    # PILAR 1: UNILATERAL LOWER BODY (6 GERAKAN)
    ("bulgarian_split_squat", "unilateral_lower_body", "Bulgarian Split Squat",
     "Quadriceps, Gluteus Medius, Adductors", "3 set x 8-10 repetisi / sisi",
     "2-3 RIR (Berhenti 2-3 repetisi sebelum failure)",
     "3-1-1 (3 detik deselerasi turun, 1 detik tahan, 1 detik dorong)",
     "Keseimbangan daya dorong bilateral; mencegah overstriding dan asimetri langkah.",
     ["Letakkan kaki belakang di bangku setinggi lutut.",
      "Condongkan dada sedikit ke depan (15 derajat) untuk memfokuskan beban pada gluteus.",
      "Jaga lutut depan sejajar dengan jari kaki kedua, jangan biarkan menekuk ke dalam (valgus)."],
     "Wajib selesai minimal 48 jam sebelum Long Run akhir pekan.", "squat"),
    ("deficit_reverse_lunge", "unilateral_lower_body", "Deficit Reverse Lunge",
     "Gluteus Maximus, Hamstring, Hip Extensors", "3 set x 8-10 repetisi / sisi",
     "2-3 RIR", "2-1-1",
     "Meningkatkan rentang gerak ekstensi panggul tanpa tekanan berlebih pada patella.",
     ["Berdiri di atas bumper plate setinggi 5-10 cm.",
      "Langkah kaki ke belakang secara terkontrol sampai lutut belakang menyentuh lantai.",
      "Tolak lantai dengan tumit kaki depan untuk kembali ke posisi berdiri."],
     "Aman dilakukan 48 jam sebelum sesi interval/tempo.", "lunge"),
    ("weighted_box_step_up", "unilateral_lower_body", "Weighted Box Step-Up",
     "Gluteus Medius, Quadriceps, Ankle Stabilizers", "3 set x 8-10 repetisi / sisi",
     "2-3 RIR", "2-1-2",
     "Simulasi langsung fase stance (dorongan satu kaki) saat mendaki tanjakan.",
     ["Gunakan box setinggi tulang kering sampai bawah lutut.",
      "Hindari mendorong dengan jari kaki belakang; biarkan kaki depan menanggung 100% beban.",
      "Kunci posisi panggul agar sejajar saat berdiri tegak di atas box."],
     "Sangat efektif disatukan di hari yang sama pasca interval pagi.", "step"),
    ("single_leg_rdl", "unilateral_lower_body", "Single-Leg Romanian Deadlift (RDL)",
     "Hamstring, Gluteus, Intrinsic Foot Muscles", "3 set x 8-10 repetisi / sisi",
     "2-3 RIR", "3-1-1",
     "Daya tahan rantai posterior dan stabilitas proprioseptif telapak kaki.",
     ["Engselkan pinggul ke belakang dengan punggung lurus netral.",
      "Kaki belakang lurus memanjang ke belakang sebagai penyeimbang seperti timbangan.",
      "Tekuk sedikit lutut kaki tumpu, rasakan regangan di hamstring sebelum kembali tegak."],
     "Minimal 72 jam sebelum Long Run jika menggunakan beban berat.", "deadlift"),
    ("curtsy_lunge", "unilateral_lower_body", "Curtsy Lunge",
     "Gluteus Medius & Minimus, Tensor Fasciae Latae", "3 set x 10 repetisi / sisi",
     "2-3 RIR", "2-1-1",
     "Mencegah Iliotibial Band Syndrome (ITBS) dan drop panggul (Trendelenburg sign).",
     ["Langkahkan satu kaki menyilang diagonal ke belakang kaki tumpu.",
      "Pertahankan dada dan pinggul tetap menghadap lurus ke depan.",
      "Turunkan badan secara terkontrol sampai lutut belakang hampir menyentuh lantai."],
     "Gunakan beban ringan untuk menjaga kesehatan sendi panggul.", "lunge"),
    ("skater_squat", "unilateral_lower_body", "Skater Squat (Supported)",
     "Quadriceps, Glutes, Core Bracing", "3 set x 6-8 repetisi / sisi",
     "2 RIR", "3-1-1",
     "Kekuatan satu kaki tanpa kompresi spinal tulang belakang.",
     ["Angkat satu kaki ke belakang dengan lutut tertekuk 90 derajat.",
      "Turunkan tubuh dengan menekuk lutut depan sampai lutut belakang menyentuh matras busa.",
      "Dada tegak condong ke depan untuk mengimbangi titik gravitasi."],
     "Bisa menggunakan pegangan suspension strap jika keseimbangan masih labil.", "squat"),

    # PILAR 2: SOLEUS & ACHILLES COMPLEX (6 GERAKAN)
    ("seated_bent_knee_calf_raise", "soleus_achilles_complex", "Seated Bent-Knee Calf Raise (90°)",
     "Soleus Muscle (Otot Betis Dalam)", "4 set x 12-15 repetisi (Beban Berat)",
     "2 RIR", "3-1-2 (Tahan puncak 1 detik, deselerasi eksentrik 3 detik)",
     "Peredam impak 6.5–8x berat badan saat kaki mendarat; pelindung utama tendon Achilles.",
     ["Lutut ditekuk tepat 90 derajat untuk menginaktivasi gastrocnemius dan memaksimalkan soleus.",
      "Letakkan bantalan beban tepat di atas lutut.",
      "Turunkan tumit sedalam mungkin untuk mendapatkan regangan fasia plantar penuh."],
     "Kunci vital maraton: Soleus adalah otot ketahanan terbesar di tungkai bawah.", "calf"),
    ("standing_eccentric_heel_drop", "soleus_achilles_complex", "Standing Eccentric Heel Drop",
     "Gastrocnemius, Achilles Tendon", "3 set x 12 repetisi / sisi",
     "2-3 RIR", "4-1-1 (Fase turun 4 detik sangat lambat)",
     "Protokol Alfredson: Rekonstruksi arsitektur kolagen tendon Achilles.",
     ["Berdiri dengan bola kaki di tepi anak tangga atau balok kayu.",
      "Dorong ke atas dengan kedua kaki, lalu angkat satu kaki.",
      "Turunkan tumit satu kaki secara lambat selama 4 detik penuh di bawah level tangga."],
     "Lakukan setiap minggu untuk pencegahan tendinopati kronis.", "calf"),
    ("tibialis_anterior_wall_raise", "soleus_achilles_complex", "Tibialis Anterior Wall Raise",
     "Tibialis Anterior (Tulang Kering Depan)", "3 set x 15-20 repetisi",
     "2 RIR", "2-1-1",
     "Pencegahan cedera shin splints dan peningkatan kekuatan dorsofleksi pergelangan.",
     ["Sandarkan punggung di dinding dengan kaki berjarak 45 cm ke depan.",
      "Angkat jari dan telapak kaki setinggi mungkin ke arah tulang kering dengan tumit menempel lantai.",
      "Tahan 1 detik di puncak kontraksi sebelum menurunkan kaki kembali."],
     "Dapat dilakukan kapan saja tanpa menimbulkan kelelahan sistem saraf.", "foot"),
    ("heavy_isometric_ankle_hold", "soleus_achilles_complex", "Heavy Isometric Ankle Hold",
     "Achilles Tendon, Soleus, Plantar Fascia", "4 set x 30-45 detik tahan",
     "Isometrik Sub-Maksimal (70-80% MVC)", "Tahan Statis Tanpa Gerakan",
     "Analgesia tendon: Menghilangkan rasa ngilu tendon dan memperkuat kekakuan pegas.",
     ["Gunakan mesin Smith atau dumbel berat di kedua tangan.",
      "Angkat tumit 2-3 cm dari lantai (posisi mid-range).",
      "Tahan posisi diam membatu selama 35-45 detik dengan pernapasan teratur."],
     "Sangat aman dilakukan bahkan pada fase Tapering menjelang lomba.", "hold"),
    ("double_bounce_pogo_hops", "soleus_achilles_complex", "Double-Bounce Pogo Hops",
     "Achilles Tendon Spring, Gastrocnemius", "3 set x 20 detik",
     "Berhenti saat kontak kaki mulai lambat / berat", "Kontak Lantai Singkat (< 0.2 detik)",
     "Mempersingkat Ground Contact Time (GCT) dan melatih elastisitas pegas kaki.",
     ["Lompat vertikal menggunakan pergelangan kaki, bukan dengan menekuk lutut.",
      "Bayangkan lantai adalah wajan panas, pantulkan kaki secepat mungkin.",
      "Jaga pergelangan kaki terkunci kokoh (stiff ankle)."],
     "Jangan lakukan jika tendon Achilles sedang mengalami peradangan akut.", "hop"),
    ("farmers_toe_walk", "soleus_achilles_complex", "Farmer's Toe Walk",
     "Plantar Flexors, Core, Grip", "3 set x 30 meter",
     "2-3 RIR", "Jalan Stabil Berirama",
     "Kekuatan daya tahan telapak kaki dan stabilitas lengkung kaki (foot arch).",
     ["Pegang sepasang dumbel sedang di samping tubuh.",
      "Jinjitkan kedua tumit setinggi mungkin dari lantai.",
      "Berjalan lurus dengan langkah pendek terkontrol tanpa membiarkan tumit menyentuh lantai."],
     "Pondasi terbaik untuk pelari yang sering mengalami kram telapak kaki di atas KM 30.", "walk"),

    # PILAR 3: PLYOMETRICS & ELASTIC RECOIL (6 GERAKAN)
    ("low_amplitude_ankle_hops", "plyometrics_elastic_recoil", "Low-Amplitude Ankle Hops",
     "Tendon Stiffness, Lower Limb Elasticity", "3 set x 15-20 loncatan",
     "Reaktif Cepat (Bukan Kelelahan)", "Reaktif < 0.18 detik",
     "Meningkatkan Running Economy hingga 2-4% tanpa kenaikan konsumsi oksigen (VO2).",
     ["Ketinggian loncatan hanya 5-10 cm, fokus pada kekakuan pergelangan kaki.",
      "Jaga tubuh tetap tegak lurus dengan lengan berayun ritmis.",
      "Tangan santai, bahu rileks."],
     "Wajib dilakukan di atas permukaan rata yang menyerap impak (matras/tartan/rumput).", "hop"),
    ("lateral_bound_to_stick", "plyometrics_elastic_recoil", "Lateral Bound to Stick",
     "Gluteus Medius, Ankle Ligaments, Deceleration", "3 set x 6-8 loncatan / sisi",
     "Fokus Stabilitas Bukan Kecepatan", "Lompat cepat, tahan mendarat 2 detik",
     "Melatih deselerasi frontal dan proteksi pergelangan kaki dari cedera terkilir.",
     ["Lompat ke samping secara eksplosif dari satu kaki.",
      "Mendarat dengan satu kaki lainnya dan tahan posisi diam membatu selama 2 detik penuh.",
      "Pastikan lutut tidak goyang ke dalam saat menyerap pendaratan."],
     "Sangat penting bagi pelari half/full marathon yang berlari di tikungan jalan raya.", "bound"),
    ("broad_jump_with_reset", "plyometrics_elastic_recoil", "Broad Jump with Soft Stick",
     "Gluteus Maximus, Hamstring, Triple Extension", "3 set x 5 loncatan (Reset setiap repetisi)",
     "Eksplosif Maksimal 100% Usaha", "1 loncatan per 5 detik istirahat",
     "Rekrutmen serat otot cepat (Type IIa) untuk akselerasi finish sprint.",
     ["Ayunkan lengan ke belakang bersamaan dengan menekuk lutut.",
      "Lompat ke depan sejauh mungkin dengan ekstensi panggul penuh.",
      "Mendarat selembut mungkin seperti kucing menyerap beban ke tumit dan panggul."],
     "Hanya 5 repetisi per set untuk menghindari fatigue neuromuskular.", "jump"),
    ("depth_drop_to_vertical_spring", "plyometrics_elastic_recoil", "Depth Drop to Vertical Spring",
     "Stretch-Shortening Cycle (SSC), Fascia Springs", "3 set x 5 repetisi",
     "Kualitas Kontak Cepat", "Kontak Instan",
     "Memaksimalkan siklus peregangan-pemendekan otot (SSC) untuk efisiensi energi.",
     ["Melangkah turun dari box setinggi 20-30 cm (jangan melompat dari atas box).",
      "Begitu telapak kaki menyentuh lantai, langsung memantul ke atas setinggi mungkin.",
      "Lengan diayun ke atas untuk membantu dorongan vertikal."],
     "Hentikan jika pelari merasa lutut lemas atau pendaratan berbunyi keras.", "drop"),
    ("single_leg_linear_hops", "plyometrics_elastic_recoil", "Single-Leg Linear Hops",
     "Unilateral Tendon Stiffness, Plantar Balance", "3 set x 8 loncatan / kaki",
     "2 RIR", "Ritme Konstan",
     "Menyamakan elastisitas pegas kaki kiri dan kanan agar langkah lari simetris.",
     ["Lompat maju perlahan dengan satu kaki sejauh 30-50 cm per lompatan.",
      "Pertahankan torso tegak lurus dan ayunkan lengan berlawanan.",
      "Jangan biarkan tumit menghempas keras ke lantai."],
     "Wajib dihentikan jika ada rasa nyeri tajam di tulang kering.", "hop"),
    ("quick_feet_ladder_in_out", "plyometrics_elastic_recoil", "Quick-Feet Ladder In-and-Out",
     "Neuromuscular Cadence, Agility", "3 set x 15 detik",
     "Kecepatan Kaki Maksimal", "Cadence Cepat (> 190 langkah/menit)",
     "Membiasakan otak dan saraf kaki untuk berputar cepat pada cadence tinggi 175-185 spm.",
     ["Gunakan agility ladder atau garis ubin lantai.",
      "Gerakkan kaki masuk-keluar secepat mungkin dengan jari kaki rileks.",
      "Bahu dan rahang tetap santai tanpa menahan napas."],
     "Dapat dijadikan pemanasan dinamis sebelum latihan lari interval.", "ladder"),

    # PILAR 4: ANTI-ROTATION & PELVIC STABILITY (6 GERAKAN)
    ("banded_pallof_press", "anti_rotation_pelvic_stability", "Banded Pallof Press with Overhead Raise",
     "Transverse Abdominis, Internal/External Obliques", "3 set x 10-12 repetisi / sisi",
     "2-3 RIR", "2-1-2 (Tahan di depan dada 1 detik)",
     "Menahan torsi rotasi torso saat lelah di KM 32+, menjaga efisiensi ayunan lengan.",
     ["Kaitkan resistance band pada tiang setinggi dada.",
      "Dorong tangan lurus ke depan melawan tarikan band ke samping.",
      "Angkat tangan ke atas kepala tanpa melengkungkan punggung bawah, lalu kembali ke dada."],
     "Latihan anti-rotasi terbaik yang tidak membebani bantalan tulang belakang.", "core"),
    ("copenhagen_adductor_plank", "anti_rotation_pelvic_stability", "Copenhagen Adductor Plank",
     "Adductor Longus/Magnus, Lateral Core", "3 set x 20-30 detik tahan / sisi",
     "Isometrik Terkontrol", "Tahan Statis",
     "Mengunci stabilitas panggul dalam dan mencegah cedera selangkangan & lutut pelari.",
     ["Posisikan tubuh miring seperti side plank.",
      "Letakkan kaki atas di atas bangku, kaki bawah menggantung bebas atau menyentuh lantai.",
      "Angkat pinggul sehingga tubuh membentuk satu garis lurus kokoh."],
     "Mulai dengan tuas pendek (lutut di bangku) sebelum maju ke tuas panjang (pergelangan di bangku).", "plank"),
    ("banded_bird_dog", "anti_rotation_pelvic_stability", "Banded Bird Dog",
     "Multifidus, Erector Spinae, Gluteus Maximus", "3 set x 10 repetisi / sisi",
     "2-3 RIR", "3-2-2 (Tahan puncak 2 detik)",
     "Sinkronisasi diagonal ekstremitas atas dan bawah persis mekanika langkah lari maraton.",
     ["Posisi merangkak dengan band melingkar di telapak kaki dan tangan.",
      "Panjangkan tangan kanan ke depan dan kaki kiri ke belakang secara bersamaan.",
      "Kunci perut agar punggung tidak melengkung atau berputar miring."],
     "Sangat dianjurkan bagi pelari dengan riwayat nyeri pinggang bawah (LBP).", "core"),
    ("suitcase_farmers_carry", "anti_rotation_pelvic_stability", "Suitcase Farmer's Carry (One-Sided)",
     "Quadratus Lumborum, Obliques, Scapular Retractors", "3 set x 40 meter / sisi",
     "2-3 RIR", "Langkah Lambat Stabil",
     "Menahan kemiringan lateral panggul saat fase unweighting langkah lari.",
     ["Pegang satu dumbel/kettlebell berat hanya di satu sisi tangan (seperti membawa koper).",
      "Jaga bahu dan pinggul tetap sejajar horizontal sempurna, jangan condong ke sisi yang memegang beban.",
      "Berjalan lurus dengan langkah terkontrol dan pernapasan stabil."],
     "Lakukan di akhir sesi strength setelah gerakan unilateral selesai.", "walk"),
    ("deadbug_with_lumbar_imprint", "anti_rotation_pelvic_stability", "Deadbug with Lumbar Imprint",
     "Rectus Abdominis, Deep Psoas, Diaphragm", "3 set x 12 repetisi silang",
     "2-3 RIR", "3-1-2",
     "Menghilangkan anterior pelvic tilt yang memicu kelelahan hamstring di akhir lomba.",
     ["Berbaring terlentang dengan tangan tegak dan lutut tertekuk 90 derajat.",
      "Tekan punggung bawah menempel rapat ke lantai tanpa ada celah udara.",
      "Turunkan tangan kanan dan kaki kiri secara perlahan sambil menghembuskan napas penuh."],
     "Gerakan dasar wajib sebelum memulai program maraton intensitas tinggi.", "core"),
    ("half_kneeling_cable_chop", "anti_rotation_pelvic_stability", "Half-Kneeling Cable / Band Chop",
     "Rotary Obliques, Glute Tensors, Upper Back", "3 set x 10 repetisi / sisi",
     "2-3 RIR", "2-1-2",
     "Mentransfer tenaga kinetik dari panggul bawah ke ayunan torso atas secara hemat energi.",
     ["Berlutut satu kaki (kaki luar di depan, kaki dalam di lantai).",
      "Tarik band/kabel dari sudut tinggi diagonal melintasi tubuh ke pinggul bawah berlawanan.",
      "Pertahankan pinggul diam membatu; hanya torso atas dan pundak yang berputar."],
     "Hentikan jika merasakan kompresi berlebih pada tulang belikat.", "core"),
]

MARATHON_STRENGTH_CATALOG: List[Dict] = [_ex(*row) for row in _CATALOG_ROWS]
_EXERCISE_BY_ID: Dict[str, Dict] = {ex["id"]: ex for ex in MARATHON_STRENGTH_CATALOG}


class StrengthEngine:
    """
    Mesin Rekomendasi Latihan Beban Spesifik Maraton Goalie.
    Mengatur seleksi gerakan, aturan jeda concurrent training, dan cutoff H-10 lomba.
    """

    @staticmethod
    def get_catalog() -> List[Dict]:
        """Mengambil seluruh 24 katalog gerakan inti maraton."""
        return MARATHON_STRENGTH_CATALOG

    @staticmethod
    def get_exercises_by_pillar(pillar_key: str) -> List[Dict]:
        """Menyaring latihan berdasarkan salah satu dari 4 pilar."""
        return [ex for ex in MARATHON_STRENGTH_CATALOG if ex["pillar"] == pillar_key]

    @staticmethod
    def get_weekly_strength_session(week_number: int, days_to_race: int = 120) -> Dict:
        """
        Menghasilkan rekomendasi 2 sesi gym mingguan (Rabu & Jumat) dengan aturan:
        - 48-72 jam buffer sebelum Long Run.
        - Cutoff H-10 sebelum Race Day: hapus beban berat, ganti dengan mobilitas & isometrik ringan.
        """
        is_taper_cutoff = days_to_race <= 10
        is_late_taper = 10 < days_to_race <= 21

        if is_taper_cutoff:
            return {
                "status": "RACE_DAY_CUTOFF_ACTIVE",
                "message": "Cutoff H-10 Aktif: Hapus semua latihan angkat beban kaki demi menjaga glikogen penuh & otot segar.",
                "sessions": [
                    {
                        "day": "Rabu",
                        "title": "Taper Mobility & Light Isometric Ankle Hold",
                        "duration_min": 25,
                        "exercises": [
                            StrengthEngine.get_exercise_by_id("heavy_isometric_ankle_hold"),
                            StrengthEngine.get_exercise_by_id("tibialis_anterior_wall_raise"),
                            StrengthEngine.get_exercise_by_id("deadbug_with_lumbar_imprint")
                        ]
                    },
                    {
                        "day": "Jumat",
                        "title": "Shakeout Foam Rolling & Dynamic Stretches",
                        "duration_min": 20,
                        "exercises": [
                            StrengthEngine.get_exercise_by_id("banded_pallof_press")
                        ]
                    }
                ]
            }

        # Regular periodization: Wednesday (Unilateral + Soleus) & Friday (Core Anti-Rotation + Achilles Plyo)
        wed_ex = [
            StrengthEngine.get_exercise_by_id("bulgarian_split_squat"),
            StrengthEngine.get_exercise_by_id("weighted_box_step_up"),
            StrengthEngine.get_exercise_by_id("seated_bent_knee_calf_raise"),
            StrengthEngine.get_exercise_by_id("tibialis_anterior_wall_raise")
        ]

        fri_ex = [
            StrengthEngine.get_exercise_by_id("copenhagen_adductor_plank"),
            StrengthEngine.get_exercise_by_id("banded_pallof_press"),
            StrengthEngine.get_exercise_by_id("heavy_isometric_ankle_hold"),
            StrengthEngine.get_exercise_by_id("double_bounce_pogo_hops")
        ]

        return {
            "status": "NORMAL_PERIODIZATION",
            "message": "Patuhi aturan 2-3 RIR dan jeda minimal 6 jam setelah lari pagi.",
            "concurrent_rules": {
                "keep_hard_days_hard": "Dahulukan Lari di pagi hari, Gym di sore/malam dengan jeda minimal 6 jam.",
                "long_run_buffer": "Zona steril 48-72 jam sebelum Long Run akhir pekan.",
                "rir_target": "2-3 RIR (Jangan pernah berlatih sampai failure mekanik)."
            },
            "sessions": [
                {
                    "day": "Rabu 12:00-13:00 WIB",
                    "title": "Pilar 1 & 2: Pelvic Stance & Soleus Resilience",
                    "duration_min": 45,
                    "exercises": [e for e in wed_ex if e]
                },
                {
                    "day": "Jumat 12:00-13:00 WIB",
                    "title": "Pilar 3 & 4: Tendon Elasticity & Anti-Rotation Core",
                    "duration_min": 45,
                    "exercises": [e for e in fri_ex if e]
                }
            ]
        }

    @staticmethod
    def get_exercise_by_id(exercise_id: str) -> Optional[Dict]:
        """Mencari gerakan berdasarkan ID unik."""
        return _EXERCISE_BY_ID.get(exercise_id)
