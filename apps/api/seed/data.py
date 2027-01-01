"""Seed content. Every fact below is tied to a source that was read on VERIFIED_ON.

Rules for editing this file (PROMPT.md section 4):
- No fee, limit, rule or contact without a source. Unknown values stay None and get a
  `needs_verification` note instead.
- Drafted and source-checked by the build team; a human editor must review before launch.
"""

from datetime import date

VERIFIED_ON = date(2027, 1, 1)
SEED_AUTHOR = "seed:build-team"
OMR = 1000  # baisa per rial

SOURCES = {
    "riyada_card_h1_2026": {
        "url": "https://timesofoman.com/article/174866-over-19000-entrepreneurship-cards-issued-during-first-half-of-2026",
        "publisher": "Times of Oman",
        "title": "Over 19,000 Entrepreneurship Cards issued during first half of 2026",
        "is_official": False,
    },
    "riyada_2026_plan": {
        "url": "https://timesofoman.com/article/168140-riyada-showcases-support-policies-enabling-programmes-for-smes",
        "publisher": "Times of Oman",
        "title": "Riyada showcases support policies, enabling programmes for SMEs",
        "is_official": False,
    },
    "riyada_h1_2026_muscat_daily": {
        "url": "https://www.muscatdaily.com/2026/07/26/oman-issues-over-19000-entrepreneurship-cards-in-h1-2026/",
        "publisher": "Muscat Daily",
        "title": "Oman issues over 19,000 Entrepreneurship Cards in H1 2026",
        "is_official": False,
    },
    "riyada_app": {
        "url": "https://apps.apple.com/om/app/riyada/id6751162076",
        "publisher": "Small and Medium Enterprises Development Authority (App Store listing)",
        "title": "Riyada app",
        "is_official": True,
    },
    "theqa_app": {
        "url": "https://apps.apple.com/app/id6747373748",
        "publisher": "MTCIT (App Store listing)",
        "title": "Theqa digital identity app",
        "is_official": True,
    },
    "mol_sso": {
        "url": "https://identity.mol.gov.om/",
        "publisher": "Ministry of Labour",
        "title": "Ministry of Labour Single Sign-On Portal",
        "is_official": True,
    },
    "obp_services_ona": {
        "url": "https://omannews.gov.om/topics/en/80/show/124908",
        "publisher": "Oman News Agency",
        "title": "Oman Business Platform services",
        "is_official": True,
    },
    "mociip_registration": {
        "url": "https://tejarah.gov.om/en/media/news/kapdeds6capkqqvm4ufoayp1",
        "publisher": "Ministry of Commerce, Industry and Investment Promotion",
        "title": "Registering a business on the Oman Business Platform",
        "is_official": True,
    },
    "obp_ecommerce_licence": {
        "url": "https://www.zawya.com/en/economy/gcc/obtaining-an-e-commerce-licence-made-easier-via-oman-business-platform-800828",
        "publisher": "Zawya",
        "title": "Obtaining an e-commerce licence made easier via Oman Business Platform",
        "is_official": False,
    },
    "sanad_centres": {
        "url": "https://timesofoman.com/article/160082-commerce-ministry-launches-several-digital-platforms-for-empowering-investors",
        "publisher": "Times of Oman",
        "title": "Commerce Ministry launches several digital platforms for empowering investors",
        "is_official": False,
    },
    "alt_lending_2026": {
        "url": "https://www.zawya.com/en/business/omans-alternative-lending-sources-growing-rapidly-in-supporting-smes-464782",
        "publisher": "Zawya",
        "title": "Oman's alternative lending sources growing rapidly in supporting SMEs",
        "is_official": False,
    },
    "riyada_tender_financing": {
        "url": "https://www.omanobserver.om/article/1125276/oman/financing-programme-launched-to-empower-smes-to-get-tenders",
        "publisher": "Oman Observer",
        "title": "Financing programme launched to empower SMEs to get tenders",
        "is_official": False,
    },
    "riyada_banks_2026": {
        "url": "https://www.zawya.com/en/economy/gcc/riyada-signs-cooperation-pact-with-commercial-banks-twvtf1t3",
        "publisher": "Zawya",
        "title": "Riyada signs cooperation pact with commercial banks",
        "is_official": False,
    },
    "acca_2026": {
        "url": "https://abmagazine.accaglobal.com/content/abmagazine/global/articles/2026/may/business/smes-drive-oman-s-diversification.html",
        "publisher": "ACCA AB Magazine",
        "title": "SMEs drive Oman's diversification",
        "is_official": False,
    },
    "riyada_plus": {
        "url": "https://timesofoman.com/article/176277-cooperation-agreement-signed-to-implement-riyada-plus-programme",
        "publisher": "Times of Oman",
        "title": "Cooperation agreement signed to implement Riyada Plus programme",
        "is_official": False,
    },
    "riyada_financing_range": {
        "url": "https://www.omanobserver.om/article/1119621/business/riyada-reaffirms-funding-support-for-omani-smes",
        "publisher": "Oman Observer",
        "title": "Riyada reaffirms funding support for Omani SMEs",
        "is_official": False,
    },
    "riyada_portfolio_2025": {
        "url": "https://www.omanobserver.om/article/1188100/business/ro-454-million-finances-521-sme-projects",
        "publisher": "Oman Observer",
        "title": "RO 45.4 million finances 521 SME projects",
        "is_official": False,
    },
    "pdpl_enforcement": {
        "url": "https://cms.law/en/omn/blogs/law-now-blog/oman-personal-data-protection-law-entering-the-enforcement-phase",
        "publisher": "CMS",
        "title": "Oman personal data protection law: entering the enforcement phase",
        "is_official": False,
    },
    "pdpl_amendment_2026": {
        "url": "https://www.bakermckenzie.com/en/insight/publications/2026/09/oman-strengthening-its-data-protection-regime",
        "publisher": "Baker McKenzie",
        "title": "Oman: strengthening its data protection regime",
        "is_official": False,
    },
}

GOVERNORATES = [
    ("muscat", "مسقط", "Muscat"),
    ("dhofar", "ظفار", "Dhofar"),
    ("musandam", "مسندم", "Musandam"),
    ("al_buraimi", "البريمي", "Al Buraimi"),
    ("ad_dakhiliyah", "الداخلية", "Ad Dakhiliyah"),
    ("north_al_batinah", "شمال الباطنة", "North Al Batinah"),
    ("south_al_batinah", "جنوب الباطنة", "South Al Batinah"),
    ("south_ash_sharqiyah", "جنوب الشرقية", "South Ash Sharqiyah"),
    ("north_ash_sharqiyah", "شمال الشرقية", "North Ash Sharqiyah"),
    ("ad_dhahirah", "الظاهرة", "Ad Dhahirah"),
    ("al_wusta", "الوسطى", "Al Wusta"),
]
# Wilayats are left for an editor to load from an official list (NEEDS_VERIFICATION).

SECTORS = [
    ("retail_trade", "التجارة والبيع بالتجزئة", "Retail and trade"),
    ("food_beverage", "الأغذية والمشروبات", "Food and beverage"),
    ("ecommerce_tech", "التجارة الإلكترونية والتقنية", "E-commerce and technology"),
    ("fintech", "التقنية المالية", "Financial technology"),
    ("crafts_creative", "الحرف والصناعات الإبداعية", "Crafts and creative industries"),
    ("manufacturing", "التصنيع", "Manufacturing"),
    ("logistics", "الخدمات اللوجستية", "Logistics"),
    ("tourism_hospitality", "السياحة والضيافة", "Tourism and hospitality"),
    ("construction", "البناء والمقاولات", "Construction and contracting"),
    ("agriculture_fisheries", "الزراعة والثروة السمكية", "Agriculture and fisheries"),
    ("professional_services", "الخدمات المهنية", "Professional services"),
    ("other", "قطاع آخر", "Other"),
]

ORGANISATIONS = [
    {
        "slug": "riyada",
        "kind": "government",
        "website_url": None,
        "needs_verification": ["Official website address"],
        "sources": ["riyada_app", "riyada_h1_2026_muscat_daily"],
        "ar": (
            "هيئة تنمية المؤسسات الصغيرة والمتوسطة (ريادة)",
            "الجهة الحكومية المعنية بتنمية المؤسسات الصغيرة والمتوسطة ورواد الأعمال، "
            "وتصدر بطاقة ريادة وتقدم برامج تمويل واستشارات.",
        ),
        "en": (
            "SME Development Authority (Riyada)",
            "The government body that develops small and medium enterprises. It issues the "
            "Riyada Entrepreneurship Card and runs financing and advisory programmes.",
        ),
    },
    {
        "slug": "mociip",
        "kind": "government",
        "website_url": "https://tejarah.gov.om",
        "needs_verification": [],
        "sources": ["obp_services_ona", "mociip_registration"],
        "ar": (
            "وزارة التجارة والصناعة وترويج الاستثمار",
            "تدير منصة عُمان للأعمال، وهي البوابة الرسمية للسجل التجاري والتراخيص.",
        ),
        "en": (
            "Ministry of Commerce, Industry and Investment Promotion",
            "Runs the Oman Business Platform, the official service for commercial "
            "registration and licences.",
        ),
    },
    {
        "slug": "mtcit",
        "kind": "government",
        "website_url": None,
        "needs_verification": ["Official website address"],
        "sources": ["theqa_app"],
        "ar": (
            "وزارة النقل والاتصالات وتقنية المعلومات",
            "تشغّل تطبيق «ثقة» للهوية الرقمية الوطنية.",
        ),
        "en": (
            "Ministry of Transport, Communications and Information Technology",
            "Operates Theqa, the national digital identity app.",
        ),
    },
    {
        "slug": "development-bank",
        "kind": "bank",
        "website_url": None,
        "needs_verification": ["Official website address"],
        "sources": ["alt_lending_2026"],
        "ar": (
            "بنك التنمية",
            "بنك حكومي يموّل المشاريع الصغيرة والمتوسطة، ويعمل مع ريادة على برامج التمويل.",
        ),
        "en": (
            "Development Bank",
            "A state bank that lends to micro, small and medium projects and runs "
            "financing programmes with Riyada.",
        ),
    },
    {
        "slug": "future-fund-oman",
        "kind": "fund",
        "website_url": None,
        "needs_verification": ["Official website address", "How SMEs apply"],
        "sources": ["alt_lending_2026", "acca_2026"],
        "ar": (
            "صندوق عُمان المستقبل",
            "صندوق استثماري يخصص جزءاً من رأس ماله للمؤسسات الصغيرة والمتوسطة والشركات الناشئة.",
        ),
        "en": (
            "Future Fund Oman",
            "An investment fund that sets aside part of its capital for SMEs and startups.",
        ),
    },
    {
        "slug": "credit-oman",
        "kind": "insurer",
        "website_url": None,
        "needs_verification": ["Official website address"],
        "sources": ["acca_2026"],
        "ar": ("ائتمان عُمان", "تقدم تأمين الائتمان التجاري للمؤسسات."),
        "en": ("Credit Oman", "Provides trade credit insurance to businesses."),
    },
    {
        "slug": "bank-muscat",
        "kind": "bank",
        "website_url": None,
        "needs_verification": ["Official website address"],
        "sources": ["acca_2026"],
        "ar": ("بنك مسقط", "بنك تجاري يقدم برنامج «الوثبة» للمؤسسات الصغيرة والمتوسطة."),
        "en": ("Bank Muscat", "A commercial bank that runs the Al Wathbah programme for SMEs."),
    },
    {
        "slug": "crowdfunding-platforms",
        "kind": "other",
        "website_url": None,
        "needs_verification": ["List of licensed platforms and their regulator"],
        "sources": ["alt_lending_2026"],
        "ar": (
            "منصات التمويل الجماعي المرخّصة",
            "منصات مرخّصة تقدم تمويلاً قصير الأجل لرأس المال العامل.",
        ),
        "en": (
            "Licensed crowdfunding platforms",
            "Licensed platforms that provide short-term working capital.",
        ),
    },
    {
        "slug": "sanad",
        "kind": "other",
        "website_url": None,
        "needs_verification": ["Official directory of Sanad centres"],
        "sources": ["sanad_centres"],
        "ar": ("مراكز سند", "مراكز خدمة تساعد في إنجاز الخدمات الحكومية الإلكترونية حضورياً."),
        "en": (
            "Sanad centres",
            "Service centres that help people complete government e-services in person.",
        ),
    },
]

PROGRAMMES = [
    {
        "slug": "development-bank-micro-loans",
        "organisation": "development-bank",
        "kind": "loan",
        "min": None,
        "max": 20_000 * OMR,
        "islamic": None,
        "purposes": ["start", "equipment", "working_capital", "expansion"],
        "stages": ["idea", "starting", "operating", "growing"],
        "official_url": None,
        "rules": {},
        "rules_verified": False,
        "needs_verification": [
            "Full eligibility criteria",
            "Repayment period and profit rate",
            "Whether an Islamic financing option is offered",
            "Official application link",
        ],
        "sources": ["alt_lending_2026", "acca_2026"],
        "ar": {
            "name": "قروض المشاريع متناهية الصغر من بنك التنمية",
            "summary": "يقرض بنك التنمية المشاريع متناهية الصغر حتى 20,000 ريال عماني.",
            "details": "يموّل البنك أيضاً قطاعات تتجنبها البنوك التجارية عادةً. "
            "لم نتحقق بعد من شروط الأهلية الكاملة أو مدة السداد.",
            "how_to_apply": "تواصل مع بنك التنمية مباشرةً للتأكد من الشروط والمستندات المطلوبة.",
        },
        "en": {
            "name": "Development Bank micro-project loans",
            "summary": "The Development Bank lends up to OMR 20,000 to micro projects.",
            "details": "The bank also finances sectors that commercial banks often avoid. We "
            "have not yet verified the full eligibility criteria or repayment terms.",
            "how_to_apply": "Contact the Development Bank directly to confirm the criteria "
            "and documents.",
        },
    },
    {
        "slug": "development-bank-sme-loans",
        "organisation": "development-bank",
        "kind": "loan",
        "min": None,
        "max": 250_000 * OMR,
        "islamic": None,
        "purposes": ["start", "equipment", "working_capital", "expansion"],
        "stages": ["starting", "operating", "growing"],
        "official_url": None,
        "rules": {},
        "rules_verified": False,
        "needs_verification": [
            "Full eligibility criteria",
            "Repayment period and profit rate",
            "Whether an Islamic financing option is offered",
            "Official application link",
        ],
        "sources": ["alt_lending_2026"],
        "ar": {
            "name": "قروض المؤسسات الصغيرة والمتوسطة من بنك التنمية",
            "summary": "يقرض بنك التنمية المؤسسات الصغيرة والمتوسطة حتى 250,000 ريال عماني.",
            "details": "يموّل البنك قطاعات تتجنبها البنوك التجارية عادةً. "
            "لم نتحقق بعد من شروط الأهلية الكاملة.",
            "how_to_apply": "تواصل مع بنك التنمية للتأكد من الشروط قبل التقديم.",
        },
        "en": {
            "name": "Development Bank SME loans",
            "summary": "The Development Bank lends up to OMR 250,000 to small and medium "
            "enterprises.",
            "details": "The bank finances sectors that commercial banks often avoid. We have "
            "not yet verified the full eligibility criteria.",
            "how_to_apply": "Contact the Development Bank to confirm the criteria before applying.",
        },
    },
    {
        "slug": "riyada-financing-programmes",
        "organisation": "riyada",
        "kind": "loan",
        "min": 15_000 * OMR,
        "max": 250_000 * OMR,
        "islamic": None,
        "purposes": ["start", "equipment", "working_capital", "expansion", "contract", "export"],
        "stages": ["starting", "operating", "growing"],
        "official_url": "https://apps.apple.com/om/app/riyada/id6751162076",
        "rules": {},
        "rules_verified": False,
        "needs_verification": [
            "The OMR 15,000 to 250,000 range comes from an older article; confirm current "
            "limits with Riyada",
            "Eligibility criteria for each of the financing programmes",
        ],
        "sources": ["riyada_financing_range", "riyada_portfolio_2025"],
        "ar": {
            "name": "برامج تمويل ريادة",
            "summary": "تدير ريادة مع بنك التنمية عدة برامج تمويل للمؤسسات الصغيرة والمتوسطة، "
            "منها تمويل العقود والتمويل الطارئ وتمويل التصدير.",
            "details": "أطلقت الهيئة عشرة برامج تمويل تغطي قطاعات واحتياجات متنوعة، منها "
            "تمويل العقود، والتمويل الطارئ، وتمويل الصادرات، وتمويل مشاريع مدينة "
            "خزائن الاقتصادية. وذكر مقال سابق أن مبالغ التمويل تتراوح بين 15,000 "
            "و250,000 ريال عماني، ولم نتحقق بعد من الحدود الحالية.",
            "how_to_apply": "اطّلع على البرامج عبر تطبيق ريادة الرسمي، ثم تحقق من الشروط مع الهيئة.",
        },
        "en": {
            "name": "Riyada financing programmes",
            "summary": "Riyada runs several financing programmes with the Development Bank, "
            "including contract, emergency and export financing.",
            "details": "The authority has launched ten financing programmes covering many "
            "sectors and needs, including contract financing, emergency financing, "
            "export financing and funding for projects in Khazaen Economic City. An "
            "older article put amounts between OMR 15,000 and OMR 250,000; we have "
            "not yet confirmed the current limits.",
            "how_to_apply": "Browse the programmes in Riyada's official app, then confirm the "
            "criteria with the authority.",
        },
    },
    {
        "slug": "riyada-tender-financing",
        "organisation": "riyada",
        "kind": "loan",
        "min": None,
        "max": None,
        "islamic": None,
        "purposes": ["contract"],
        "stages": ["starting", "operating", "growing"],
        "official_url": None,
        "rules": {
            "all": [
                {
                    "field": "completed_riyada_readiness",
                    "op": "is_true",
                    "explain": "readiness_programme",
                },
            ]
        },
        "rules_verified": False,
        "needs_verification": [
            "Financing limits",
            "Other eligibility criteria",
            "Official application link",
        ],
        "sources": ["riyada_tender_financing"],
        "ar": {
            "name": "تمويل المناقصات من ريادة",
            "summary": "برنامج تمويل يساعد المؤسسات الصغيرة والمتوسطة على الفوز بالمناقصات "
            "وتنفيذها.",
            "details": "يجتاز رائد العمل أولاً برنامج جاهزية، ثم يقدّم طلب التمويل عبر "
            "الرابط الذي يوفره بنك التنمية.",
            "how_to_apply": "أكمل برنامج الجاهزية لدى ريادة، ثم قدّم الطلب عبر رابط بنك "
            "التنمية المذكور في صفحة البرنامج الرسمية.",
        },
        "en": {
            "name": "Riyada tender financing",
            "summary": "A financing programme that helps SMEs win and carry out tenders.",
            "details": "The entrepreneur first passes a readiness programme, then applies "
            "through a link provided by the Development Bank.",
            "how_to_apply": "Complete Riyada's readiness programme, then apply through the "
            "Development Bank link on the official programme page.",
        },
    },
    {
        "slug": "riyada-bank-cooperation-programme",
        "organisation": "riyada",
        "kind": "loan",
        "min": None,
        "max": None,
        "islamic": True,
        "purposes": ["start", "working_capital", "equipment", "expansion"],
        "stages": ["starting", "operating", "growing"],
        "official_url": None,
        "rules": {},
        "rules_verified": False,
        "needs_verification": ["Products and criteria at each participating bank"],
        "sources": ["riyada_banks_2026"],
        "ar": {
            "name": "برنامج التعاون بين ريادة والبنوك",
            "summary": "برنامج وُقّع في أبريل 2026 مع عشرة بنوك تجارية وإسلامية لتصميم "
            "منتجات تمويل تناسب المؤسسات في مراحل نموها المختلفة.",
            "details": "البنوك المشاركة: بنك مسقط، وصحار الدولي، والبنك الوطني العماني، "
            "وبنك ظفار، وبنك عمان العربي، والبنك الأهلي، والأهلي الإسلامي، "
            "وبنك نزوى، والعز الإسلامي، وستاندرد تشارترد (عُمان). ويشمل البرنامج "
            "حلولاً مالية وغير مالية. يتوفر خيار التمويل الإسلامي عبر البنوك "
            "الإسلامية المشاركة.",
            "how_to_apply": "اسأل بنكك أو أحد البنوك المشاركة عن منتجات هذا البرنامج.",
        },
        "en": {
            "name": "Riyada bank cooperation programme",
            "summary": "A programme signed in April 2026 with ten conventional and Islamic "
            "banks to design finance products for SMEs at different stages.",
            "details": "Participating banks: Bank Muscat, Sohar International, National Bank "
            "of Oman, Bank Dhofar, Oman Arab Bank, Ahli Bank, Ahli Islamic Bank, "
            "Bank Nizwa, Alizz Islamic Bank and Standard Chartered Bank (Oman). It "
            "covers financial and non-financial support. Islamic finance is "
            "available through the participating Islamic banks.",
            "how_to_apply": "Ask your bank, or any participating bank, about products under "
            "this programme.",
        },
    },
    {
        "slug": "bank-muscat-al-wathbah",
        "organisation": "bank-muscat",
        "kind": "loan",
        "min": None,
        "max": None,
        "islamic": None,
        "purposes": ["start", "working_capital", "equipment", "expansion"],
        "stages": ["starting", "operating", "growing"],
        "official_url": None,
        "rules": {},
        "rules_verified": False,
        "needs_verification": ["Limits and criteria", "Official programme page"],
        "sources": ["acca_2026"],
        "ar": {
            "name": "برنامج الوثبة من بنك مسقط",
            "summary": "برنامج يقدم تمويلاً دون ضمانات ومنتجات أخرى للمؤسسات الصغيرة والمتوسطة.",
            "details": "لم نتحقق بعد من الحدود والشروط التفصيلية.",
            "how_to_apply": "تواصل مع بنك مسقط للاستفسار عن البرنامج.",
        },
        "en": {
            "name": "Bank Muscat Al Wathbah",
            "summary": "A programme offering collateral-free lending and other products for SMEs.",
            "details": "We have not yet verified the limits or detailed criteria.",
            "how_to_apply": "Contact Bank Muscat to ask about the programme.",
        },
    },
    {
        "slug": "credit-oman-trade-credit-insurance",
        "organisation": "credit-oman",
        "kind": "insurance",
        "min": None,
        "max": None,
        "islamic": None,
        "purposes": ["export", "working_capital"],
        "stages": ["operating", "growing"],
        "official_url": None,
        "rules": {},
        "rules_verified": False,
        "needs_verification": ["Eligibility criteria and cost", "Official product page"],
        "sources": ["acca_2026"],
        "ar": {
            "name": "تأمين الائتمان التجاري من ائتمان عُمان",
            "summary": "يحمي المؤسسات التي تبيع بالآجل من خطر عدم السداد.",
            "details": "مناسب للمؤسسات التي تبيع لعملاء بالآجل داخل عُمان أو خارجها.",
            "how_to_apply": "تواصل مع ائتمان عُمان لمعرفة الشروط والتكلفة.",
        },
        "en": {
            "name": "Credit Oman trade credit insurance",
            "summary": "Protects businesses that sell on credit against customers not paying.",
            "details": "Suited to businesses that sell to customers on credit in Oman or abroad.",
            "how_to_apply": "Contact Credit Oman to learn the criteria and cost.",
        },
    },
    {
        "slug": "future-fund-oman",
        "organisation": "future-fund-oman",
        "kind": "equity",
        "min": None,
        "max": None,
        "islamic": None,
        "purposes": ["expansion"],
        "stages": ["operating", "growing"],
        "official_url": None,
        "rules": {
            "all": [
                {
                    "field": "stage",
                    "op": "in",
                    "value": ["operating", "growing"],
                    "required": False,
                    "explain": "stage_growth_capital",
                },
            ]
        },
        "rules_verified": False,
        "needs_verification": ["How SMEs and startups apply", "Investment criteria"],
        "sources": ["alt_lending_2026", "acca_2026"],
        "ar": {
            "name": "صندوق عُمان المستقبل",
            "summary": "صندوق استثماري برأس مال ملياري ريال عماني على خمس سنوات، يخصص 7٪ "
            "للمؤسسات الصغيرة والمتوسطة و3٪ للشركات الناشئة.",
            "details": "يستثمر الصندوق في ملكية الشركات ولا يقدم قروضاً. "
            "لم نتحقق بعد من طريقة التقديم ومعايير الاستثمار.",
            "how_to_apply": "تابع القنوات الرسمية للصندوق لمعرفة طريقة التقديم.",
        },
        "en": {
            "name": "Future Fund Oman",
            "summary": "An investment fund with OMR 2 billion to invest over five years. It "
            "sets aside 7% for SMEs and 3% for startups.",
            "details": "The fund invests in company equity; it does not lend. We have not yet "
            "verified how to apply or the investment criteria.",
            "how_to_apply": "Follow the fund's official channels for how to apply.",
        },
    },
    {
        "slug": "riyada-plus-electricity-support",
        "organisation": "riyada",
        "kind": "support",
        "min": None,
        "max": None,
        "islamic": None,
        "purposes": ["working_capital"],
        "stages": ["starting", "operating", "growing"],
        "official_url": None,
        "rules": {
            "all": [
                {"field": "has_riyada_card", "op": "is_true", "explain": "needs_riyada_card"},
            ]
        },
        "rules_verified": False,
        "needs_verification": ["Other eligibility conditions", "How to apply"],
        "sources": ["riyada_plus"],
        "ar": {
            "name": "برنامج ريادة بلس لفواتير الكهرباء",
            "summary": "حلول دفع مرنة تساعد حاملي بطاقة ريادة على تسوية مستحقات الكهرباء "
            "والحفاظ على استمرارية أعمالهم.",
            "details": "برنامج تعاون بين ريادة وشركة نماء لتزويد الكهرباء، أُعلن في أغسطس 2026.",
            "how_to_apply": "تواصل مع ريادة أو مع مزوّد الكهرباء للتأكد من طريقة الاستفادة.",
        },
        "en": {
            "name": "Riyada Plus electricity support",
            "summary": "Flexible payment options that help Riyada card holders settle "
            "electricity dues and keep trading.",
            "details": "A cooperation between Riyada and Nama Electricity Supply Company, "
            "announced in August 2026.",
            "how_to_apply": "Contact Riyada or your electricity supplier to confirm how to "
            "take part.",
        },
    },
    {
        "slug": "licensed-crowdfunding",
        "organisation": "crowdfunding-platforms",
        "kind": "crowdfunding",
        "min": None,
        "max": None,
        "islamic": None,
        "purposes": ["working_capital"],
        "stages": ["operating", "growing"],
        "official_url": None,
        "rules": {},
        "rules_verified": False,
        "needs_verification": ["Which platforms are licensed, and by whom", "Typical costs"],
        "sources": ["alt_lending_2026"],
        "ar": {
            "name": "التمويل الجماعي المرخّص",
            "summary": "تقدم منصات التمويل الجماعي المرخّصة تمويلاً قصير الأجل لرأس المال العامل.",
            "details": "تأكد دائماً من أن المنصة مرخّصة قبل التعامل معها.",
            "how_to_apply": "اختر منصة مرخّصة وراجع شروطها وتكاليفها بعناية.",
        },
        "en": {
            "name": "Licensed crowdfunding",
            "summary": "Licensed crowdfunding platforms provide short-term working capital.",
            "details": "Always confirm that a platform is licensed before using it.",
            "how_to_apply": "Choose a licensed platform and review its terms and costs carefully.",
        },
    },
]

OBP_URL = "https://www.business.gov.om"
RIYADA_APP = "https://apps.apple.com/om/app/riyada/id6751162076"
THEQA_APP = "https://apps.apple.com/app/id6747373748"

STEPS = [
    {
        "slug": "theqa-digital-id",
        "stage": "plan",
        "organisation": "mtcit",
        "official_url": THEQA_APP,
        "sort": 10,
        "applies_if": {
            "all": [
                {
                    "field": "owner_status",
                    "op": "in",
                    "value": ["omani", "resident"],
                    "explain": "resident_or_omani",
                }
            ]
        },
        "depends_on": [],
        "needs_verification": [],
        "sources": ["theqa_app", "mol_sso"],
        "ar": {
            "title": "فعّل هويتك الرقمية «ثقة»",
            "purpose": "تستخدم كثير من الخدمات الحكومية الإلكترونية هوية «ثقة» الرقمية لتسجيل "
            "الدخول والتوقيع الإلكتروني.",
            "how": "نزّل تطبيق «ثقة» الرسمي، وسجّل باستخدام بطاقتك الشخصية عبر خاصية NFC "
            "والتحقق من الوجه.",
            "documents": ["البطاقة الشخصية أو بطاقة الإقامة العمانية", "هاتف ذكي يدعم خاصية NFC"],
        },
        "en": {
            "title": "Activate your Theqa digital ID",
            "purpose": "Many government e-services use the Theqa digital identity to sign in "
            "and to sign documents.",
            "how": "Download the official Theqa app and register with your Oman ID card, using "
            "NFC and face verification.",
            "documents": ["Oman ID card or resident card", "A smartphone with NFC"],
        },
    },
    {
        "slug": "foreign-investor-account",
        "stage": "plan",
        "organisation": "mociip",
        "official_url": OBP_URL,
        "sort": 11,
        "applies_if": {
            "all": [
                {
                    "field": "owner_status",
                    "op": "eq",
                    "value": "foreign_investor",
                    "explain": "foreign_investor",
                }
            ]
        },
        "depends_on": [],
        "needs_verification": ["Full list of documents for foreign investors"],
        "sources": ["obp_services_ona", "mociip_registration"],
        "ar": {
            "title": "أنشئ حساباً على منصة عُمان للأعمال",
            "purpose": "يسجّل المستثمرون الأجانب في المنصة باستخدام البريد الإلكتروني.",
            "how": "افتح منصة عُمان للأعمال واختر التسجيل بالبريد الإلكتروني. تتضمن الخطوات "
            "مطابقة الوجه مع وثيقة الهوية.",
            "documents": ["جواز السفر", "عنوان بريد إلكتروني"],
        },
        "en": {
            "title": "Create an Oman Business Platform account",
            "purpose": "Foreign investors register on the platform with an email address.",
            "how": "Open the Oman Business Platform and choose email registration. The steps "
            "include matching your face to your identity document.",
            "documents": ["Passport", "Email address"],
        },
    },
    {
        "slug": "choose-activity-and-name",
        "stage": "launch",
        "organisation": "mociip",
        "official_url": OBP_URL,
        "sort": 20,
        "applies_if": {"all": [{"field": "has_cr", "op": "is_false", "explain": "no_cr_yet"}]},
        "depends_on": ["theqa-digital-id", "foreign-investor-account"],
        "needs_verification": ["Trade name reservation fee"],
        "sources": ["obp_services_ona"],
        "ar": {
            "title": "اختر نشاطك واحجز الاسم التجاري",
            "purpose": "يحدد النشاط التجاري التراخيص التي ستحتاجها، ويحمي حجز الاسم اسم "
            "مؤسستك قبل التسجيل.",
            "how": "ابحث عن النشاط المناسب واحجز الاسم التجاري عبر منصة عُمان للأعمال.",
            "documents": ["ثلاثة أسماء تجارية مقترحة على الأقل (نصيحة)"],
        },
        "en": {
            "title": "Choose your activity and reserve a trade name",
            "purpose": "Your business activity decides which licences you need, and reserving "
            "a name protects it before you register.",
            "how": "Search for the right activity and reserve your trade name on the Oman "
            "Business Platform.",
            "documents": ["At least three name ideas (a tip, not a rule)"],
        },
    },
    {
        "slug": "commercial-registration",
        "stage": "launch",
        "organisation": "mociip",
        "official_url": OBP_URL,
        "sort": 30,
        "applies_if": {"all": [{"field": "has_cr", "op": "is_false", "explain": "no_cr_yet"}]},
        "depends_on": ["choose-activity-and-name"],
        "needs_verification": ["Registration fees by legal form", "Typical processing time"],
        "sources": ["mociip_registration", "obp_services_ona"],
        "ar": {
            "title": "سجّل نشاطك التجاري (السجل التجاري)",
            "purpose": "السجل التجاري هو الوثيقة التي تثبت قانونية نشاطك، وتطلبها البنوك "
            "والجهات الأخرى.",
            "how": "قدّم الطلب عبر منصة عُمان للأعمال وادفع الرسوم. بعد مراجعة الطلب يصدر "
            "السجل التجاري إلكترونياً.",
            "documents": ["الهوية الرقمية أو حساب المنصة", "الاسم التجاري المحجوز"],
        },
        "en": {
            "title": "Register your business (commercial registration)",
            "purpose": "The commercial registration (CR) proves your business is legal. Banks "
            "and other bodies ask for it.",
            "how": "Apply on the Oman Business Platform and pay the fees. Once the application "
            "is reviewed, the CR certificate is issued electronically.",
            "documents": ["Digital ID or platform account", "Your reserved trade name"],
        },
    },
    {
        "slug": "activity-licences",
        "stage": "launch",
        "organisation": "mociip",
        "official_url": OBP_URL,
        "sort": 40,
        "applies_if": {},
        "depends_on": ["commercial-registration"],
        "needs_verification": ["Which activities need prior approval"],
        "sources": ["obp_services_ona", "obp_ecommerce_licence"],
        "ar": {
            "title": "استخرج تراخيص النشاط",
            "purpose": "تحتاج بعض الأنشطة إلى ترخيص قبل بدء العمل. تُرخَّص 89٪ من الأنشطة "
            "التجارية تلقائياً دون موافقة مسبقة.",
            "how": "في منصة عُمان للأعمال اذهب إلى: إدارة الأعمال ← التراخيص ← تراخيص "
            "سجلي التجاري، ثم اختر سجلك.",
            "documents": ["رقم السجل التجاري"],
        },
        "en": {
            "title": "Get your activity licences",
            "purpose": "Some activities need a licence before you start trading. 89% of "
            "commercial activities are licensed automatically, without prior approval.",
            "how": "On the Oman Business Platform go to Manage a Business > Licences > My CR "
            "Licences, then choose your registration.",
            "documents": ["Your CR number"],
        },
    },
    {
        "slug": "riyada-card",
        "stage": "launch",
        "organisation": "riyada",
        "official_url": RIYADA_APP,
        "sort": 50,
        "applies_if": {
            "all": [
                {"field": "has_riyada_card", "op": "is_false", "explain": "no_riyada_card_yet"},
                {
                    "field": "owner_status",
                    "op": "ne",
                    "value": "foreign_investor",
                    "explain": "not_foreign_investor",
                },
            ]
        },
        "depends_on": ["commercial-registration"],
        "needs_verification": ["Exact eligibility conditions for the card", "Any fee"],
        "sources": ["riyada_card_h1_2026", "riyada_banks_2026", "riyada_app"],
        "ar": {
            "title": "اطلب بطاقة ريادة",
            "purpose": "تمنح بطاقة ريادة حاملها مزايا وتسهيلات من جهات حكومية وخاصة، منها "
            "برامج مثل «ريادة بلس».",
            "how": "قدّم الطلب عبر تطبيق ريادة الرسمي. حاملو البطاقة هم أصحاب مؤسسات "
            "يديرونها بدوام كامل.",
            "documents": ["السجل التجاري"],
        },
        "en": {
            "title": "Apply for the Riyada Entrepreneurship Card",
            "purpose": "The card gives holders benefits and facilities from government and "
            "private bodies, including schemes such as Riyada Plus.",
            "how": "Apply through Riyada's official app. Card holders are owners who run their "
            "business full time.",
            "documents": ["Commercial registration"],
        },
    },
    {
        "slug": "explore-funding",
        "stage": "grow",
        "organisation": None,
        "official_url": None,
        "sort": 60,
        "related_programme_kind": "loan",
        "applies_if": {
            "all": [
                {
                    "field": "funding_purpose",
                    "op": "ne",
                    "value": "none",
                    "explain": "needs_funding",
                }
            ]
        },
        "depends_on": ["commercial-registration"],
        "needs_verification": [],
        "sources": ["alt_lending_2026", "riyada_banks_2026"],
        "ar": {
            "title": "قارن خيارات التمويل",
            "purpose": "تتوفر قروض وتأمين ائتمان واستثمار وتمويل جماعي، ولكل منها شروط مختلفة.",
            "how": "افتح أداة البحث عن التمويل في مسار لترى البرامج التي قد تناسبك ولماذا.",
            "documents": ["تقدير للمبلغ الذي تحتاجه والغرض منه"],
        },
        "en": {
            "title": "Compare funding options",
            "purpose": "Loans, credit insurance, equity and crowdfunding are available, each "
            "with different conditions.",
            "how": "Open Masar's funding finder to see which programmes may suit you and why.",
            "documents": ["An estimate of how much you need and what for"],
        },
    },
    {
        "slug": "tender-readiness",
        "stage": "grow",
        "organisation": "riyada",
        "official_url": None,
        "sort": 65,
        "applies_if": {
            "all": [
                {
                    "field": "funding_purpose",
                    "op": "eq",
                    "value": "contract",
                    "explain": "purpose_contract",
                }
            ]
        },
        "depends_on": ["commercial-registration"],
        "needs_verification": ["Readiness programme schedule and registration link"],
        "sources": ["riyada_tender_financing"],
        "ar": {
            "title": "اجتز برنامج الجاهزية للمناقصات",
            "purpose": "يشترط برنامج تمويل المناقصات من ريادة اجتياز برنامج جاهزية قبل التقديم.",
            "how": "سجّل في برنامج الجاهزية لدى ريادة، ثم قدّم طلب التمويل عبر رابط بنك التنمية.",
            "documents": ["السجل التجاري"],
        },
        "en": {
            "title": "Complete the tender readiness programme",
            "purpose": "Riyada's tender financing requires you to pass a readiness programme "
            "before applying.",
            "how": "Register for Riyada's readiness programme, then apply for financing through "
            "the Development Bank link.",
            "documents": ["Commercial registration"],
        },
    },
    {
        "slug": "riyada-advisory",
        "stage": "manage",
        "organisation": "riyada",
        "official_url": RIYADA_APP,
        "sort": 70,
        "applies_if": {
            "all": [
                {
                    "field": "owner_status",
                    "op": "ne",
                    "value": "foreign_investor",
                    "explain": "not_foreign_investor",
                }
            ]
        },
        "depends_on": [],
        "needs_verification": ["How to book an advisory session"],
        "sources": ["riyada_h1_2026_muscat_daily"],
        "ar": {
            "title": "استفد من استشارات ريادة",
            "purpose": "تقدم ريادة استشارات متخصصة في الجوانب الإدارية والمالية والقانونية "
            "والتسويقية والفنية.",
            "how": "اطلب استشارة عبر القنوات الرسمية لريادة.",
            "documents": [],
        },
        "en": {
            "title": "Use Riyada's advisory services",
            "purpose": "Riyada offers specialised advice on administrative, financial, legal, "
            "marketing and technical matters.",
            "how": "Request advice through Riyada's official channels.",
            "documents": [],
        },
    },
    {
        "slug": "data-protection-basics",
        "stage": "manage",
        "organisation": None,
        "official_url": None,
        "sort": 80,
        "applies_if": {
            "all": [
                {
                    "field": "stage",
                    "op": "in",
                    "value": ["starting", "operating", "growing"],
                    "explain": "stage_operating",
                }
            ]
        },
        "depends_on": [],
        "needs_verification": [],
        "sources": ["pdpl_enforcement", "pdpl_amendment_2026"],
        "ar": {
            "title": "تعرّف على قانون حماية البيانات الشخصية",
            "purpose": "إذا جمعت بيانات العملاء أو الموظفين فأنت ملزم بقانون حماية البيانات "
            "الشخصية، وهو نافذ بالكامل منذ 5 فبراير 2026 وعُدّل في سبتمبر 2026.",
            "how": "اقرأ دليل مسار عن القانون، واستشر مختصاً قانونياً في الحالات الخاصة. "
            "هذه معلومات عامة وليست استشارة قانونية.",
            "documents": [],
        },
        "en": {
            "title": "Learn the basics of the data protection law",
            "purpose": "If you collect customer or staff data, the Personal Data Protection Law "
            "applies to you. It has been fully enforceable since 5 February 2026 and "
            "was amended in September 2026.",
            "how": "Read Masar's guide to the law and ask a lawyer about your situation. This "
            "is general information, not legal advice.",
            "documents": [],
        },
    },
    {
        "slug": "sanad-help",
        "stage": "plan",
        "organisation": "sanad",
        "official_url": None,
        "sort": 90,
        "applies_if": {},
        "depends_on": [],
        "needs_verification": ["Official Sanad centre locator"],
        "sources": ["sanad_centres"],
        "ar": {
            "title": "احصل على مساعدة حضورية في مركز سند",
            "purpose": "إذا فضّلت المساعدة وجهاً لوجه، تقدم مراكز سند مئات الخدمات الحكومية "
            "الإلكترونية في أنحاء السلطنة.",
            "how": "زر أقرب مركز سند ومعك وثائقك. في منتصف 2025 كان في عُمان نحو 920 مركزاً "
            "تقدم نحو 377 خدمة.",
            "documents": ["البطاقة الشخصية"],
        },
        "en": {
            "title": "Get in-person help at a Sanad centre",
            "purpose": "If you prefer face-to-face help, Sanad centres offer hundreds of "
            "government e-services across Oman.",
            "how": "Visit your nearest Sanad centre with your documents. In mid-2025 Oman had "
            "about 920 centres offering about 377 services.",
            "documents": ["ID card"],
        },
    },
]
