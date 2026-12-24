"""Idempotent database seed service for SchemeSathi.

Seeds:
- 9 Welfare Categories (EN / TE / HI)
- 19 Verified Real Telangana State & Central Government Schemes + 1 clearly labeled
  fictional expired demonstration record (to showcase Active/Expired filtering)
- Rule groups (AND / OR / Exception) and EligibilityRule entries
- Scheme documents checklists (EN / TE / HI)
- English, Telugu, and Hindi scheme translations
- Default AdminUser account (password from env or default dev credential)
"""

import json
import os
from datetime import date
from extensions import db
from models import (
    AdminUser,
    Category,
    Scheme,
    SchemeTranslation,
    EligibilityRuleGroup,
    EligibilityRule,
    SchemeDocument,
)

VERIFIED_DATE = date(2026, 12, 24)

CATEGORIES_DATA = [
    {
        "slug": "education-scholarships",
        "name_en": "Education and Scholarships",
        "name_te": "విద్య మరియు స్కాలర్‌షిప్‌లు",
        "name_hi": "शिक्षा और छात्रवृत्ति",
        "description_en": "Tuition reimbursement, merit scholarships, and financial aid for students.",
        "description_te": "విద్యార్థుల ట్యూషన్ ఫీజు రీయింబర్స్‌మెంట్ మరియు మెరిట్ స్కాలర్‌షిప్‌లు.",
        "description_hi": "छात्रों के लिए शुल्क प्रतिपूर्ति और मेरिट छात्रवृत्ति।",
        "icon": "bi-mortarboard-fill",
        "color_hex": "#1d4ed8",
        "display_order": 1,
    },
    {
        "slug": "agriculture-farmers",
        "name_en": "Agriculture and Farmers",
        "name_te": "వ్యవసాయం మరియు రైతులు",
        "name_hi": "कृषि और किसान",
        "description_en": "Investment support, direct income aid, and welfare for farmers and farm laborers.",
        "description_te": "రైతులు మరియు వ్యవసాయ కూలీలకు పెట్టుబడి సహాయం మరియు సంక్షేమ పథకాలు.",
        "description_hi": "किसानों और कृषि मजदूरों के लिए निवेश सहायता और कल्याण योजनाएं।",
        "icon": "bi-flower1",
        "color_hex": "#15803d",
        "display_order": 2,
    },
    {
        "slug": "women-child-welfare",
        "name_en": "Women and Child Welfare",
        "name_te": "మహిళా మరియు శిశు సంక్షేమం",
        "name_hi": "महिला और बाल कल्याण",
        "description_en": "Support for girl child education, marriage assistance, and women empowerment.",
        "description_te": "బాలికల విద్య, వివాహ ఆర్థిక సహాయం మరియు మహిళా సాధికారత పథకాలు.",
        "description_hi": "बालिका शिक्षा, विवाह सहायता और महिला सशक्तिकरण योजनाएं।",
        "icon": "bi-people-fill",
        "color_hex": "#be185d",
        "display_order": 3,
    },
    {
        "slug": "employment-skill-development",
        "name_en": "Employment and Skill Development",
        "name_te": "ఉపాధి మరియు నైపుణ్యాభివృద్ధి",
        "name_hi": "रोजगार और कौशल विकास",
        "description_en": "Free industry skill training, artisan support, and livelihood programs.",
        "description_te": "ఉచిత నైపుణ్య శిక్షణ, హస్తకళాకారుల సహాయం మరియు జీవనోపాధి కార్యక్రమాలు.",
        "description_hi": "निःशुल्क कौशल प्रशिक्षण, कारीगर सहायता और आजीविका कार्यक्रम।",
        "icon": "bi-briefcase-fill",
        "color_hex": "#0369a1",
        "display_order": 4,
    },
    {
        "slug": "healthcare",
        "name_en": "Healthcare",
        "name_te": "ఆరోగ్య సంరక్షణ",
        "name_hi": "स्वास्थ्य सेवा",
        "description_en": "Cashless hospital coverage and health protection schemes for families.",
        "description_te": "కుటుంబాలకు క్యాష్‌లెస్ ఆసుపత్రి వైద్య బీమా మరియు ఆరోగ్య రక్షణ పథకాలు.",
        "description_hi": "परिवारों के लिए कैशलेस अस्पताल उपचार और स्वास्थ्य सुरक्षा योजनाएं।",
        "icon": "bi-heart-pulse-fill",
        "color_hex": "#dc2626",
        "display_order": 5,
    },
    {
        "slug": "senior-citizens",
        "name_en": "Senior Citizens",
        "name_te": "సీనియర్ సిటిజన్లు",
        "name_hi": "वरिष्ठ नागरिक",
        "description_en": "Monthly social security pensions and retirement savings schemes.",
        "description_te": "నెలవారీ సామాజిక భద్రతా పెన్షన్లు మరియు పదవీ విరమణ పొదుపు పథకాలు.",
        "description_hi": "मासिक सामाजिक सुरक्षा पेंशन और सेवानिवृत्ति बचत योजनाएं।",
        "icon": "bi-person-hearts",
        "color_hex": "#7c3aed",
        "display_order": 6,
    },
    {
        "slug": "financial-assistance",
        "name_en": "Financial Assistance",
        "name_te": "ఆర్థిక సహాయం",
        "name_hi": "वित्तीय सहायता",
        "description_en": "Collateral-free micro-credit loans for small businesses and street vendors.",
        "description_te": "చిన్న వ్యాపారులు మరియు వీధి వ్యాపారులకు హామీ లేని రుణాలు.",
        "description_hi": "छोटे व्यवसायों और स्ट्रीट वेंडरों के लिए बिना गारंटी के ऋण।",
        "icon": "bi-bank2",
        "color_hex": "#b45309",
        "display_order": 7,
    },
    {
        "slug": "housing",
        "name_en": "Housing",
        "name_te": "గృహనిర్మాణం",
        "name_hi": "आवास",
        "description_en": "Subsidies and financial grants for constructing permanent pucca houses.",
        "description_te": "శాశ్వత పక్కా ఇళ్ల నిర్మాణానికి సబ్సిడీ మరియు ఆర్థిక సహాయం.",
        "description_hi": "पक्के मकान निर्माण के लिए सब्सिडी और वित्तीय अनुदान।",
        "icon": "bi-house-heart-fill",
        "color_hex": "#0f766e",
        "display_order": 8,
    },
    {
        "slug": "social-welfare",
        "name_en": "Social Welfare",
        "name_te": "సామాజిక సంక్షేమం",
        "name_hi": "सामाजिक कल्याण",
        "description_en": "Essential household relief including free electricity and clean cooking fuel.",
        "description_te": "ఉచిత విద్యుత్ మరియు శుభ్రమైన వంట గ్యాస్ వంటి గృహ సంక్షేమ సహాయం.",
        "description_hi": "मुफ्त बिजली और स्वच्छ रसोई गैस सहित आवश्यक घरेलू राहत योजनाएं।",
        "icon": "bi-shield-check",
        "color_hex": "#4338ca",
        "display_order": 9,
    },
]


def _doc(code, en, te, hi, desc_en="", desc_te="", desc_hi="", required=True):
    return {
        "doc_code": code,
        "name_en": en,
        "name_te": te,
        "name_hi": hi,
        "description_en": desc_en,
        "description_te": desc_te,
        "description_hi": desc_hi,
        "is_required": required,
    }


def _rule(field, op, val, mandatory=True, weight=10, sensitive=False, exp_en="", exp_te="", exp_hi="", miss_en="", miss_te="", miss_hi=""):
    return {
        "field_name": field,
        "operator": op,
        "expected_value": json.dumps(val) if isinstance(val, (list, bool)) else (None if val is None else str(val)),
        "is_mandatory": mandatory,
        "weight": weight,
        "is_sensitive": sensitive,
        "explanation_en": exp_en,
        "explanation_te": exp_te,
        "explanation_hi": exp_hi,
        "missing_prompt_en": miss_en,
        "missing_prompt_te": miss_te,
        "missing_prompt_hi": miss_hi,
    }


SCHEMES_DATA = [
    # 1. Telangana ePASS Post-Matric Scholarship
    {
        "code": "TG-EPASS-PMS",
        "category_slug": "education-scholarships",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Telangana Social / Tribal / BC / Minority / Disabled Welfare Departments",
        "status": "ACTIVE",
        "official_url": "https://telanganaepass.cgg.gov.in/",
        "source_url": "https://telanganaepass.cgg.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified against TS ePASS portal guidelines.",
        "translations": {
            "en": {
                "name": "Telangana ePASS Post-Matric Scholarship (PMS)",
                "short_description": "Tuition fee reimbursement (RTF) and maintenance allowance (MTF) for eligible Telangana students in post-matric courses.",
                "description": "The Telangana Electronic Payment and Application System of Scholarships (ePASS) delivers Post-Matric Scholarships covering Reimbursement of Tuition Fee (RTF) and Maintenance Charges (MTF) for SC, ST, BC, EBC, Minority, and Disabled Welfare students pursuing Intermediate, Diploma, Undergraduate, Postgraduate, and professional courses.",
                "benefits": "Full or partial tuition fee reimbursement directly to the college plus monthly maintenance charges (MTF) based on course group and day-scholar/hosteller status.",
                "eligibility_summary": "Telangana resident students enrolled in recognized post-matric courses. Annual family income limit: up to ₹2,00,000 for SC/ST and urban BC/EBC/Minority (₹1,50,000 for rural BC/EBC/Minority; ₹1,00,000 for Disabled Welfare).",
                "application_process": "1. Register fresh or renewal application on the official Telangana ePASS portal.\n2. Upload/enter Aadhaar, MeeSeva income & caste certificates, bonafide certificate, and bank passbook details.\n3. Verify application at your college principal login.\n4. Track sanction and disbursement status online on ePASS.",
            },
            "te": {
                "name": "తెలంగాణ ePASS పోస్ట్-మెట్రిక్ స్కాలర్‌షిప్",
                "short_description": "తెలంగాణ విద్యార్థులకు ట్యూషన్ ఫీజు రీయింబర్స్‌మెంట్ (RTF) మరియు మెయింటెనెన్స్ భత్యం (MTF).",
                "description": "తెలంగాణ ePASS పోర్టల్ ద్వారా ఇంటర్మీడియట్, డిప్లొమా, డిగ్రీ, పీజీ మరియు వృత్తిపరమైన కోర్సులు చదువుతున్న SC, ST, BC, EBC, మైనారిటీ మరియు దివ్యాంగ విద్యార్థులకు పోస్ట్-మెట్రిక్ స్కాలర్‌షిప్‌లు అందించబడతాయి.",
                "benefits": "కళాశాలకు నేరుగా ట్యూషన్ ఫీజు రీయింబర్స్‌మెంట్ మరియు విద్యార్థికి నెలవారీ మెయింటెనెన్స్ చార్జీలు (MTF).",
                "eligibility_summary": "తెలంగాణ నివాసితులైన విద్యార్థులు. వార్షిక కుటుంబ ఆదాయ పరిమితి: SC/ST మరియు పట్టణ BC/EBC/మైనారిటీలకు ₹2,00,000 వరకు (గ్రామీణ ₹1,50,000; దివ్యాంగులకు ₹1,00,000).",
                "application_process": "1. అధికారిక తెలంగాణ ePASS పోర్టల్‌లో కొత్త లేదా రెన్యూవల్ దరఖాస్తు నమోదు చేయండి.\n2. ఆధార్, మీసేవ ఆదాయ/కుల ధృవీకరణ పత్రాలు, బోనఫైడ్ మరియు బ్యాంక్ ఖాతా వివరాలు ఇవ్వండి.\n3. కళాశాల ప్రిన్సిపాల్ ద్వారా ధృవీకరణ పూర్తి చేయండి.\n4. ఆన్‌లైన్‌లో స్థితిని ట్రాక్ చేయండి.",
            },
            "hi": {
                "name": "तेलंगाना ePASS पोस्ट-मैट्रिक छात्रवृत्ति",
                "short_description": "तेलंगाना के छात्रों के लिए ट्यूशन फीस प्रतिपूर्ति (RTF) और रखरखाव भत्ता (MTF)।",
                "description": "तेलंगाना ePASS पोर्टल इंटरमीडिएट, डिप्लोमा, स्नातक, स्नातकोत्तर और व्यावसायिक पाठ्यक्रमों में अध्ययनरत SC, ST, BC, EBC, अल्पसंख्यक और दिव्यांग छात्रों को पोस्ट-मैट्रिक छात्रवृत्ति प्रदान करता है।",
                "benefits": "कॉलेज को ट्यूशन फीस की प्रतिपूर्ति तथा छात्रों को मासिक रखरखाव भत्ता (MTF)।",
                "eligibility_summary": "तेलंगाना के निवासी छात्र। वार्षिक पारिवारिक आय सीमा: SC/ST और शहरी BC/EBC/अल्पसंख्यक के लिए ₹2,00,000 तक (ग्रामीण ₹1,50,000; दिव्यांग के लिए ₹1,00,000)।",
                "application_process": "1. आधिकारिक तेलंगाना ePASS पोर्टल पर पंजीकरण करें।\n2. आधार, मीसेवा आय व जाति प्रमाण पत्र, बोनाफाइड और बैंक पासबुक विवरण दर्ज करें।\n3. कॉलेज प्राचार्य से सत्यापन कराएं।\n4. पोर्टल पर भुगतान स्थिति ट्रैक करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Telangana Student Residency",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Resident of Telangana and currently enrolled as a Student",
                "description_te": "తెలంగాణ నివాసి మరియు ప్రస్తుతం విద్యార్థి అయి ఉండాలి",
                "description_hi": "तेलंगाना का निवासी और वर्तमान में छात्र होना चाहिए",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 20, False, "State is Telangana", "రాష్ట్రం తెలంగాణ", "राज्य तेलंगाना है", "Select your state of residence."),
                    _rule("occupation", "EQ", "Student", True, 25, False, "Occupation is Student", "వృత్తి విద్యార్థి", "व्यवसाय छात्र है", "Confirm your current occupation."),
                ],
            },
            {
                "group_name": "Post-Matric Education Level",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Pursuing post-matric education (Intermediate, Diploma, UG, PG, or PhD)",
                "description_te": "పోస్ట్-మెట్రిక్ విద్య (ఇంటర్మీడియట్, డిప్లొమా, UG, PG, లేదా PhD)",
                "description_hi": "पोस्ट-मैट्रिक शिक्षा (इंटरमीडिएट, डिप्लोमा, UG, PG, या PhD)",
                "rules": [
                    _rule("education_level", "IN", ["Intermediate / Class 12", "ITI / Diploma", "Undergraduate", "Postgraduate", "Doctorate / PhD"], True, 20, False, "Enrolled in post-matric course", "పోస్ట్-మెట్రిక్ కోర్సులో ఉన్నారు", "पोस्ट-मैट्रिक कोर्स में नामांकित", "Provide your current education level."),
                ],
            },
            {
                "group_name": "Family Income Limit",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Annual family income does not exceed ₹2,00,000",
                "description_te": "వార్షిక కుటుంబ ఆదాయం ₹2,00,000 మించకూడదు",
                "description_hi": "वार्षिक पारिवारिक आय ₹2,00,000 से अधिक नहीं होनी चाहिए",
                "rules": [
                    _rule("annual_income", "LTE", 200000, True, 20, False, "Annual family income is within ₹2,00,000 limit", "వార్షిక ఆదాయం ₹2,00,000 లోపు ఉంది", "वार्षिक आय ₹2,00,000 सीमा के भीतर है", "Provide your annual family income range."),
                ],
            },
            {
                "group_name": "Priority Category Check",
                "logic_operator": "OR",
                "is_mandatory": False,
                "is_exception": False,
                "description_en": "Belongs to SC, ST, BC/OBC, EWS, Minority category or has disability",
                "description_te": "SC, ST, BC/OBC, EWS, మైనారిటీ వర్గం లేదా దివ్యాంగుల కేటగిరీ",
                "description_hi": "SC, ST, BC/OBC, EWS, अल्पसंख्यक वर्ग या दिव्यांग श्रेणी",
                "rules": [
                    _rule("social_category", "IN", ["SC", "ST", "BC / OBC", "EWS", "Minority"], False, 15, True, "Eligible social category selected", "అర్హమైన సామాజిక వర్గం", "पात्र सामाजिक वर्ग", "Optionally specify your social category for exact scholarship matching."),
                    _rule("has_disability", "IS_TRUE", True, False, 15, True, "Disability welfare eligibility applies", "దివ్యాంగ సంక్షేమ అర్హత వర్తిస్తుంది", "दिव्यांग कल्याण पात्रता लागू", "Optionally indicate disability status."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड", "Identity and biometric verification."),
            _doc("INCOME_CERT", "MeeSeva Income Certificate", "మీసేవ ఆదాయ ధృవీకరణ పత్రం", "मीसेवा आय प्रमाण पत्र", "Valid latest annual family income certificate."),
            _doc("CASTE_CERT", "Caste / Community Certificate", "కుల ధృవీకరణ పత్రం", "जाति प्रमाण पत्र", "Required for SC/ST/BC/Minority categories.", required=False),
            _doc("BONAFIDE", "Bonafide & Study Certificate", "బోనఫైడ్ / స్టడీ సర్టిఫికేట్", "बोनाफाइड / अध्ययन प्रमाण पत्र", "Issued by the current college/institution."),
            _doc("SSC_MEMO", "SSC / Previous Qualifying Marks Memo", "SSC / మునుపటి మార్కుల మెమో", "SSC / पिछली परीक्षा की अंकतालिका", "Proof of previous academic qualification."),
            _doc("BANK_PASSBOOK", "Student Bank Passbook", "విద్యార్థి బ్యాంక్ పాస్‌బుక్", "छात्र बैंक पासबुक", "Aadhaar-seeded savings bank account."),
        ],
    },

    # 2. Central Sector Scheme of Scholarship (PM-USP CSSS)
    {
        "code": "IN-PMUSP-CSSS",
        "category_slug": "education-scholarships",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Department of Higher Education, Ministry of Education",
        "status": "ACTIVE",
        "official_url": "https://scholarships.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pm-usp-csss",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified on NSP & myScheme portals.",
        "translations": {
            "en": {
                "name": "PM-USP Central Sector Scheme of Scholarship (CSSS)",
                "short_description": "Merit-based Central scholarship providing ₹12,000/yr (UG) and ₹20,000/yr (PG) through the National Scholarship Portal.",
                "description": "The Central Sector Scheme of Scholarship for College and University Students (now under PM-USP) supports meritorious students above the 80th percentile of Class 12 board exams from families with annual income up to ₹8 lakh pursuing regular UG/PG degree courses.",
                "benefits": "₹12,000 per annum for the first three years of graduation and ₹20,000 per annum at postgraduate level (or 4th/5th year of integrated/professional courses) via Direct Benefit Transfer.",
                "eligibility_summary": "Indian student above 80th percentile in Class 12, pursuing regular Undergraduate or Postgraduate course, family income up to ₹8,00,000/year, not receiving another scholarship.",
                "application_process": "1. Complete One-Time Registration (OTR) on the National Scholarship Portal (scholarships.gov.in).\n2. Select PM-USP Central Sector Scheme and submit academic & income details.\n3. Get verified by the institute nodal officer and state education board.\n4. Track DBT payment status on NSP/PFMS.",
            },
            "te": {
                "name": "PM-USP కేంద్ర రంగ స్కాలర్‌షిప్ పథకం (CSSS)",
                "short_description": "నేషనల్ స్కాలర్‌షిప్ పోర్టల్ ద్వారా UGకి ₹12,000/సం మరియు PGకి ₹20,000/సం మెరిట్ స్కాలర్‌షిప్.",
                "description": "12వ తరగతిలో 80వ పర్సంటైల్‌కు పైగా సాధించి, వార్షిక కుటుంబ ఆదాయం ₹8 లక్షల లోపు ఉండి, రెగ్యులర్ డిగ్రీ/పీజీ చదువుతున్న ప్రతిభావంతులైన విద్యార్థులకు కేంద్ర విద్యా మంత్రిత్వ శాఖ ఆర్థిక సహాయం అందిస్తుంది.",
                "benefits": "గ్రాడ్యుయేషన్ మొదటి 3 సంవత్సరాలకు సంవత్సరానికి ₹12,000 మరియు పోస్ట్ గ్రాడ్యుయేషన్‌కు ₹20,000 DBT ద్వారా నేరుగా బ్యాంక్ ఖాతాలో జమ.",
                "eligibility_summary": "12వ తరగతిలో 80వ పర్సంటైల్, రెగ్యులర్ UG/PG కోర్సు, వార్షిక ఆదాయం ₹8,00,000 లోపు.",
                "application_process": "1. scholarships.gov.in లో One-Time Registration (OTR) పూర్తి చేయండి.\n2. PM-USP CSSS పథకాన్ని ఎంచుకొని వివరాలు సమర్పించండి.\n3. మీ కళాశాల నోడల్ ఆఫీసర్ ధృవీకరణ పూర్తి చేయండి.",
            },
            "hi": {
                "name": "PM-USP केंद्रीय क्षेत्र छात्रवृत्ति योजना (CSSS)",
                "short_description": "नेशनल स्कॉलरशिप पोर्टल के माध्यम से स्नातक हेतु ₹12,000/वर्ष और स्नातकोत्तर हेतु ₹20,000/वर्ष छात्रवृत्ति।",
                "description": "कक्षा 12 बोर्ड में 80वें पर्सेंटाइल से ऊपर अंक प्राप्त करने वाले और ₹8 लाख तक की वार्षिक पारिवारिक आय वाले नियमित UG/PG छात्रों को शिक्षा मंत्रालय द्वारा मेरिट छात्रवृत्ति दी जाती है।",
                "benefits": "स्नातक के प्रथम तीन वर्षों में ₹12,000 प्रति वर्ष तथा स्नातकोत्तर स्तर पर ₹20,000 प्रति वर्ष DBT द्वारा।",
                "eligibility_summary": "नियमित UG/PG छात्र, कक्षा 12 में 80वां पर्सेंटाइल से ऊपर, वार्षिक पारिवारिक आय ₹8,00,000 तक।",
                "application_process": "1. scholarships.gov.in पर OTR पंजीकरण पूरा करें।\n2. PM-USP CSSS चुनकर शैक्षणिक व आय विवरण जमा करें।\n3. संस्थान नोडल अधिकारी से सत्यापन कराएं।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Higher Education Student Criteria",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Regular student pursuing Undergraduate or Postgraduate education",
                "description_te": "UG లేదా PG చదువుతున్న విద్యార్థి",
                "description_hi": "स्नातक या स्नातकोत्तर छात्र",
                "rules": [
                    _rule("occupation", "EQ", "Student", True, 25, False, "Occupation is Student", "వృత్తి విద్యార్థి", "व्यवसाय छात्र है", "Confirm if you are a student."),
                    _rule("education_level", "IN", ["Undergraduate", "Postgraduate"], True, 25, False, "Pursuing Undergraduate or Postgraduate course", "UG లేదా PG కోర్సులో ఉన్నారు", "UG या PG में अध्ययनरत", "Provide your current education level."),
                ],
            },
            {
                "group_name": "Family Income Threshold",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Annual family income does not exceed ₹8,00,000",
                "description_te": "వార్షిక కుటుంబ ఆదాయం ₹8,00,000 మించకూడదు",
                "description_hi": "वार्षिक पारिवारिक आय ₹8,00,000 से अधिक न हो",
                "rules": [
                    _rule("annual_income", "LTE", 800000, True, 20, False, "Family income is within ₹8,00,000 limit", "ఆదాయం ₹8 లక్షల లోపు ఉంది", "आय ₹8 लाख की सीमा में है", "Provide your annual family income range."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड", "Mandatory identity proof linked to bank account."),
            _doc("CLASS12_MARKSHEET", "Class 12 / Intermediate Marks Sheet", "ఇంటర్మీడియట్ / 12వ తరగతి మార్కుల మెమో", "कक्षा 12 की अंकतालिका", "Proof of 80th percentile merit requirement."),
            _doc("INCOME_CERT", "Income Certificate", "ఆదాయ ధృవీకరణ పత్రం", "आय प्रमाण पत्र", "Annual family income below ₹8,00,000."),
            _doc("BANK_PASSBOOK", "Student Bank Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक", "Aadhaar-seeded active account."),
            _doc("BONAFIDE", "College Enrollment / Bonafide Proof", "కళాశాల బోనఫైడ్ సర్టిఫికేట్", "कॉलेज बोनाफाइड प्रमाण पत्र", "Verified by Institution Nodal Officer."),
        ],
    },

    # 3. Telangana Rythu Bharosa
    {
        "code": "TG-RYTHU-BHAROSA",
        "category_slug": "agriculture-farmers",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Department of Agriculture, Government of Telangana",
        "status": "ACTIVE",
        "official_url": "https://rythubharosa.telangana.gov.in/",
        "source_url": "https://rythubharosa.telangana.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified ₹12,000/acre/year for cultivable land.",
        "translations": {
            "en": {
                "name": "Telangana Rythu Bharosa",
                "short_description": "Agricultural investment support of ₹12,000 per acre per year for landowning farmers on cultivable land.",
                "description": "Rythu Bharosa is Telangana's flagship farmer investment assistance scheme offering ₹12,000 per acre annually (split equally across Vanakalam/Kharif and Yasangi/Rabi seasons) directly to registered pattadar farmers cultivating arable agricultural land, including ROFR holders.",
                "benefits": "₹12,000 per acre per year (₹6,000 in Vanakalam + ₹6,000 in Yasangi) credited directly to the farmer's bank account via DBT.",
                "eligibility_summary": "Telangana resident landowning farmer (pattadar) with cultivable agricultural land recorded in state revenue records. Non-cultivable/industrial/real-estate layouts are excluded.",
                "application_process": "1. Ensure agricultural land records are updated in Telangana revenue records (Pattadar Passbook).\n2. Contact the local Agriculture Extension Officer (AEO) at your Rythu Vedika if verification is needed.\n3. Check guidelines and updates at rythubharosa.telangana.gov.in.",
            },
            "te": {
                "name": "తెలంగాణ రైతు భరోసా",
                "short_description": "సాగుయోగ్యమైన భూమి కలిగిన రైతులకు సంవత్సరానికి ఎకరానికి ₹12,000 పెట్టుబడి సహాయం.",
                "description": "తెలంగాణ రాష్ట్రంలోని పట్టాదారు రైతులకు వానకాలం మరియు యాసంగి సీజన్లలో రెండు విడతలుగా ఎకరానికి ₹12,000 చొప్పున ఆర్థిక పెట్టుబడి సహాయం అందించే పథకం.",
                "benefits": "ఎకరానికి సంవత్సరానికి ₹12,000 (వానకాలం ₹6,000 + యాసంగి ₹6,000) నేరుగా రైతు బ్యాంక్ ఖాతాలో DBT ద్వారా జమ.",
                "eligibility_summary": "సాగుయోగ్యమైన వ్యవసాయ భూమి కలిగిన తెలంగాణ పట్టాదారు రైతులు (ROFR హక్కుదారులతో సహా). సాగుకు పనికిరాని భూములకు వర్తించదు.",
                "application_process": "1. మీ భూమి వివరాలు రెవెన్యూ రికార్డులలో (పట్టాదార్ పాస్‌బుక్) నమోదై ఉన్నాయని నిర్ధారించుకోండి.\n2. అవసరమైతే స్థానిక రైతు వేదికలోని AEOను సంప్రదించండి.\n3. rythubharosa.telangana.gov.in లో తాజా మార్గదర్శకాలను చూడండి.",
            },
            "hi": {
                "name": "तेलंगाना रायथू भरोसा",
                "short_description": "खेती योग्य भूमि वाले तेलंगाना किसानों को प्रति एकड़ ₹12,000 प्रति वर्ष निवेश सहायता।",
                "description": "रायथू भरोसा योजना के तहत तेलंगाना के पंजीकृत भूमिधारक किसानों को खरीफ और रबी दोनों सीजन में ₹6,000-₹6,000 मिलाकर प्रति एकड़ ₹12,000 वार्षिक निवेश सहायता दी जाती है।",
                "benefits": "प्रति एकड़ ₹12,000 प्रति वर्ष सीधे किसान के बैंक खाते में DBT के माध्यम से।",
                "eligibility_summary": "तेलंगाना के स्थायी निवासी एवं खेती योग्य कृषि भूमि के मालिक (पट्टादार) किसान।",
                "application_process": "1. सुनिश्चित करें कि आपका पट्टादार पासबुक राजस्व रिकॉर्ड में अद्यतन है।\n2. आवश्यकता पड़ने पर स्थानीय रायथू वेदिका में कृषि विस्तार अधिकारी (AEO) से संपर्क करें।\n3. rythubharosa.telangana.gov.in पर दिशानिर्देश देखें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Telangana Landowning Farmer",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident farmer owning cultivable agricultural land",
                "description_te": "వ్యవసాయ భూమి కలిగిన తెలంగాణ రైతు",
                "description_hi": "कृषि भूमि के स्वामी तेलंगाना किसान",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 25, False, "Resident of Telangana", "తెలంగాణ నివాసి", "तेलंगाना निवासी", "Select your state."),
                    _rule("occupation", "EQ", "Farmer", True, 25, False, "Occupation is Farmer", "వృత్తి రైతు", "व्यवसाय किसान", "Confirm your occupation."),
                    _rule("is_landowner", "IS_TRUE", True, True, 30, False, "Owns cultivable agricultural land", "వ్యవసాయ భూమి కలిగి ఉన్నారు", "कृषि भूमि के स्वामी हैं", "Indicate whether you own agricultural land."),
                ],
            }
        ],
        "documents": [
            _doc("PATTADAR_PASSBOOK", "Pattadar Passbook / Land Record", "పట్టాదార్ పాస్‌బుక్", "पट्टादार पासबुक / भूमि रिकॉर्ड", "Cultivable agricultural land ownership record."),
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड", "Identity proof of the farmer."),
            _doc("BANK_PASSBOOK", "Bank Account Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक", "Active bank account linked with Aadhaar for DBT."),
        ],
    },

    # 4. PM-KISAN
    {
        "code": "IN-PM-KISAN",
        "category_slug": "agriculture-farmers",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Ministry of Agriculture & Farmers Welfare, Govt. of India",
        "status": "ACTIVE",
        "official_url": "https://pmkisan.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pm-kisan",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified on pmkisan.gov.in and myScheme.",
        "translations": {
            "en": {
                "name": "Pradhan Mantri Kisan Samman Nidhi (PM-KISAN)",
                "short_description": "Central income support of ₹6,000 per year in three installments to eligible landholding farmer families.",
                "description": "PM-KISAN provides direct annual financial support of ₹6,000 in three equal installments of ₹2,000 every four months to landholding farmer families across India to meet agricultural input and household needs.",
                "benefits": "₹6,000 per year (3 installments of ₹2,000 each) via Direct Benefit Transfer (DBT).",
                "eligibility_summary": "Landholding farmer families with cultivable land. Excludes income tax payers, institutional landholders, and serving/retired government employees (above specified pay grade).",
                "application_process": "1. Visit pmkisan.gov.in and click 'New Farmer Registration'.\n2. Complete Aadhaar e-KYC and enter landholding details.\n3. Verify via state nodal officer / local revenue office.\n4. Track installment status via 'Know Your Status'.",
            },
            "te": {
                "name": "ప్రధాన మంత్రి కిసాన్ సమ్మాన్ నిధి (PM-KISAN)",
                "short_description": "భూమి కలిగిన రైతు కుటుంబాలకు సంవత్సరానికి మూడు విడతల్లో ₹6,000 ఆర్థిక సహాయం.",
                "description": "దేశవ్యాప్తంగా సాగుయోగ్యమైన భూమి కలిగిన రైతు కుటుంబాలకు ప్రతి నాలుగు నెలలకు ₹2,000 చొప్పున సంవత్సరానికి ₹6,000 నేరుగా బ్యాంక్ ఖాతాలో జమ చేసే కేంద్ర ప్రభుత్వ పథకం.",
                "benefits": "సంవత్సరానికి ₹6,000 (₹2,000 చొప్పున 3 విడతలు) DBT ద్వారా జమ.",
                "eligibility_summary": "వ్యవసాయ భూమి కలిగిన రైతు కుటుంబాలు. ఆదాయపు పన్ను చెల్లింపుదారులు మరియు ప్రభుత్వ ఉద్యోగులు అనర్హులు.",
                "application_process": "1. pmkisan.gov.in లో 'New Farmer Registration' ఎంచుకోండి.\n2. ఆధార్ e-KYC మరియు భూమి వివరాలు నమోదు చేయండి.\n3. మీ స్థితిని 'Know Your Status' లో తనిఖీ చేయండి.",
            },
            "hi": {
                "name": "प्रधानमंत्री किसान सम्मान निधि (PM-KISAN)",
                "short_description": "भूमिधारक किसान परिवारों को तीन किस्तों में ₹6,000 प्रति वर्ष की प्रत्यक्ष आय सहायता।",
                "description": "पीएम-किसान योजना के तहत खेती योग्य भूमि वाले किसान परिवारों को हर चार महीने में ₹2,000 की तीन समान किस्तों में कुल ₹6,000 वार्षिक सहायता दी जाती है।",
                "benefits": "प्रति वर्ष ₹6,000 (₹2,000 की 3 किस्तें) सीधे बैंक खाते में।",
                "eligibility_summary": "भूमिधारक किसान परिवार। आयकर दाता और सरकारी कर्मचारी इस योजना के पात्र नहीं हैं।",
                "application_process": "1. pmkisan.gov.in पर 'New Farmer Registration' पर क्लिक करें।\n2. आधार e-KYC और भूमि विवरण दर्ज करें।\n3. राज्य नोडल अधिकारी से सत्यापन के बाद स्थिति ट्रैक करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Landholding Farmer Requirement",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Farmer with cultivable land ownership",
                "description_te": "వ్యవసాయ భూమి కలిగిన రైతు",
                "description_hi": "कृषि भूमि के स्वामी किसान",
                "rules": [
                    _rule("occupation", "EQ", "Farmer", True, 25, False, "Occupation is Farmer", "వృత్తి రైతు", "व्यवसाय किसान", "Confirm your occupation."),
                    _rule("is_landowner", "IS_TRUE", True, True, 30, False, "Owns cultivable agricultural land", "వ్యవసాయ భూమి ఉంది", "कृषि भूमि उपलब्ध है", "Confirm if you own cultivable agricultural land."),
                ],
            },
            {
                "group_name": "Income Tax / Govt Employee Exclusion",
                "logic_operator": "OR",
                "is_mandatory": False,
                "is_exception": True,
                "description_en": "Income tax payers and government employees are excluded",
                "description_te": "ఆదాయపు పన్ను చెల్లింపుదారులు మరియు ప్రభుత్వ ఉద్యోగులకు వర్తించదు",
                "description_hi": "आयकर दाता और सरकारी कर्मचारी अपात्र हैं",
                "rules": [
                    _rule("is_income_tax_payer", "IS_TRUE", True, True, 20, False, "Applicant pays income tax (exclusion)", "ఆదాయపు పన్ను చెల్లింపుదారు (మినహాయింపు)", "आयकर दाता (अपवाद)", "Confirm whether you pay income tax."),
                    _rule("is_government_employee", "IS_TRUE", True, True, 20, False, "Applicant is a government employee (exclusion)", "ప్రభుత్వ ఉద్యోగి (మినహాయింపు)", "सरकारी कर्मचारी (अपवाद)", "Confirm whether you are a government employee."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card (e-KYC enabled)", "ఆధార్ కార్డు (e-KYC)", "आधार कार्ड (e-KYC)", "Mandatory for DBT transfer."),
            _doc("LAND_RECORD", "Landholding Document / Pattadar Passbook", "భూమి పట్టాదార్ పాస్‌బుక్", "भूमि रिकॉर्ड / खतौनी", "Proof of cultivable agricultural land."),
            _doc("BANK_PASSBOOK", "Bank Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक", "Aadhaar-linked bank account."),
        ],
    },

    # 5. Indiramma Atmeeya Bharosa
    {
        "code": "TG-ATMEEYA-BHAROSA",
        "category_slug": "agriculture-farmers",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Panchayat Raj & Rural Development, Govt. of Telangana",
        "status": "ACTIVE",
        "official_url": "https://www.telangana.gov.in/",
        "source_url": "https://www.telangana.gov.in/",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Official state portal reference; applications processed via Gram Sabha/Mandal offices.",
        "translations": {
            "en": {
                "name": "Telangana Indiramma Atmeeya Bharosa",
                "short_description": "Annual financial aid of ₹12,000 for landless agricultural laborer households holding active MGNREGS job cards.",
                "description": "Indiramma Atmeeya Bharosa complements Rythu Bharosa by supporting landless rural agricultural laborer families who rely on daily farm wages and hold active MGNREGS job cards.",
                "benefits": "₹12,000 per year disbursed in installments via DBT to eligible landless agricultural laborer families.",
                "eligibility_summary": "Telangana permanent resident, landless agricultural laborer household (no agricultural land ownership), holding an active MGNREGS job card meeting minimum work-day criteria.",
                "application_process": "1. Verify beneficiary inclusion through your Gram Sabha / Panchayat office.\n2. Keep your MGNREGS job card and Aadhaar-linked bank passbook ready.\n3. Track updates through official Telangana state portals and MeeSeva/Mandal offices.",
            },
            "te": {
                "name": "తెలంగాణ ఇందిరమ్మ ఆత్మీయ భరోసా",
                "short_description": "MGNREGS జాబ్ కార్డ్ ఉన్న భూమిలేని వ్యవసాయ కూలీ కుటుంబాలకు ఏడాదికి ₹12,000 ఆర్థిక సహాయం.",
                "description": "వ్యవసాయ భూమి లేని గ్రామీణ కూలీ కుటుంబాలకు ఆర్థిక భరోసా కల్పించేందుకు తెలంగాణ ప్రభుత్వం ప్రవేశపెట్టిన పథకం.",
                "benefits": "అర్హులైన భూమిలేని వ్యవసాయ కూలీ కుటుంబాలకు సంవత్సరానికి ₹12,000 DBT సహాయం.",
                "eligibility_summary": "తెలంగాణ నివాసి, భూమిలేని వ్యవసాయ కూలీ, చురుకైన MGNREGS జాబ్ కార్డు కలిగి ఉండాలి.",
                "application_process": "1. గ్రామ సభ / పంచాయతీ కార్యాలయంలో లబ్ధిదారుల జాబితాను తనిఖీ చేయండి.\n2. MGNREGS జాబ్ కార్డ్ మరియు ఆధార్ లింక్ అయిన బ్యాంక్ ఖాతా సిద్ధంగా ఉంచండి.",
            },
            "hi": {
                "name": "तेलंगाना इंदिरम्मा आत्मीय भरोसा",
                "short_description": "सक्रिय MGNREGS जॉब कार्ड धारक भूमिहीन कृषि श्रमिक परिवारों को ₹12,000 वार्षिक सहायता।",
                "description": "यह योजना उन ग्रामीण भूमिहीन कृषि मजदूर परिवारों को सहायता प्रदान करती है जो मजदूरी पर निर्भर हैं और जिनके पास सक्रिय MGNREGS जॉब कार्ड है।",
                "benefits": "पात्र भूमिहीन कृषि श्रमिक परिवारों को ₹12,000 प्रति वर्ष DBT के माध्यम से।",
                "eligibility_summary": "तेलंगाना निवासी, भूमिहीन कृषि श्रमिक, सक्रिय MGNREGS जॉब कार्ड धारक।",
                "application_process": "1. ग्राम सभा / पंचायत कार्यालय में अपना विवरण सत्यापित करें।\n2. MGNREGS जॉब कार्ड और आधार-लिंक्ड बैंक खाता तैयार रखें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Landless Agricultural Laborer Criteria",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident landless agricultural laborer with MGNREGS job card",
                "description_te": "తెలంగాణ నివాసి అయిన భూమిలేని వ్యవసాయ కూలీ (MGNREGS కార్డు)",
                "description_hi": "MGNREGS कार्ड धारक भूमिहीन कृषि श्रमिक",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 20, False, "State is Telangana", "తెలంగాణ రాష్ట్రం", "तेलंगाना राज्य", "Select your state."),
                    _rule("is_farmer_laborer", "IS_TRUE", True, True, 25, False, "Landless agricultural laborer household", "భూమిలేని వ్యవసాయ కూలీ", "भूमिहीन कृषि श्रमिक", "Confirm if you are a landless agricultural laborer."),
                    _rule("has_mgnregs_card", "IS_TRUE", True, True, 25, False, "Holds active MGNREGS job card", "MGNREGS జాబ్ కార్డ్ ఉంది", "MGNREGS जॉब कार्ड उपलब्ध है", "Confirm if you have an active MGNREGS job card."),
                ],
            },
            {
                "group_name": "Landowner Exclusion",
                "logic_operator": "AND",
                "is_mandatory": False,
                "is_exception": True,
                "description_en": "Agricultural landowners are covered under Rythu Bharosa instead",
                "description_te": "వ్యవసాయ భూమి ఉన్నవారికి రైతు భరోసా వర్తిస్తుంది",
                "description_hi": "भूमि मालिक किसानों के लिए रायथू भरोसा लागू है",
                "rules": [
                    _rule("is_landowner", "IS_TRUE", True, True, 15, False, "Owns agricultural land (exclusion)", "భూమి ఉంది (మినహాయింపు)", "भूमि मालिक (अपवाद)", "Indicate whether you own agricultural land."),
                ],
            },
        ],
        "documents": [
            _doc("MGNREGS_CARD", "Active MGNREGS Job Card", "MGNREGS జాబ్ కార్డ్", "MGNREGS जॉब कार्ड", "Must meet minimum required work days."),
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("RATION_CARD", "White Ration Card / FSC", "తెల్ల రేషన్ కార్డు", "सफेद राशन कार्ड", required=False),
            _doc("BANK_PASSBOOK", "Bank Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक"),
        ],
    },

    # 6. Kalyana Lakshmi / Shaadi Mubarak
    {
        "code": "TG-KALYANA-LAKSHMI",
        "category_slug": "women-child-welfare",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "SC/ST/BC/Minority Welfare Departments, Govt. of Telangana",
        "status": "ACTIVE",
        "official_url": "https://telanganaepass.cgg.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/klp",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified ₹1,00,116 assistance via TS ePASS.",
        "translations": {
            "en": {
                "name": "Kalyana Lakshmi / Shaadi Mubarak",
                "short_description": "One-time marriage financial assistance of ₹1,00,116 (₹1,25,145 for eligible disabled brides) for Telangana families.",
                "description": "Kalyana Lakshmi Pathakam (for SC, ST, BC, and EBC communities) and Shaadi Mubarak (for Minority communities) provide one-time financial assistance towards marriage expenses of unmarried women aged 18+ from low-income Telangana families.",
                "benefits": "₹1,00,116 one-time financial grant credited via DBT (₹1,25,145 for eligible brides with disabilities irrespective of caste).",
                "eligibility_summary": "Unmarried bride who is a permanent resident of Telangana, aged 18 or above at marriage, combined parents' annual income up to ₹2,00,000.",
                "application_process": "1. Apply online via the Kalyana Lakshmi / Shaadi Mubarak section on Telangana ePASS.\n2. Upload age proof, income/caste certificates, wedding card, and mother's/bride's bank details.\n3. Submit documents for verification by the local Tahsildar/MRO.",
            },
            "te": {
                "name": "కళ్యాణ లక్ష్మి / షాదీ ముబారక్",
                "short_description": "తెలంగాణ కుటుంబాల వధువు వివాహానికి ఒకసారి ₹1,00,116 ఆర్థిక సహాయం.",
                "description": "తక్కువ ఆదాయం కలిగిన SC, ST, BC, EBC (కళ్యాణ లక్ష్మి) మరియు మైనారిటీ (షాదీ ముబారక్) కుటుంబాలలో 18 ఏళ్లు నిండిన అవివాహిత యువతుల వివాహానికి ప్రభుత్వం ఆర్థిక సహాయం అందిస్తుంది.",
                "benefits": "ఒకసారి ₹1,00,116 ఆర్థిక సహాయం (అర్హులైన దివ్యాంగ వధువులకు ₹1,25,145).",
                "eligibility_summary": "తెలంగాణ శాశ్వత నివాసి, వధువు వయస్సు 18+ సంవత్సరాలు, తల్లిదండ్రుల వార్షిక ఆదాయం ₹2,00,000 లోపు.",
                "application_process": "1. తెలంగాణ ePASS పోర్టల్‌లో ఆన్‌లైన్ దరఖాస్తు చేయండి.\n2. వయస్సు, ఆదాయం, కుల ధృవీకరణ పత్రాలు మరియు వివాహ ఆహ్వాన పత్రిక అప్‌లోడ్ చేయండి.\n3. స్థానిక తహసీల్దార్ ధృవీకరణ పొందండి.",
            },
            "hi": {
                "name": "कल्याण लक्ष्मी / शादी मुबारक",
                "short_description": "तेलंगाना के परिवारों को पुत्री के विवाह हेतु ₹1,00,116 की एकमुश्त वित्तीय सहायता।",
                "description": "SC, ST, BC, EBC (कल्याण लक्ष्मी) और अल्पसंख्यक (शादी मुबारक) समुदाय के कम आय वाले परिवारों की 18+ वर्ष की अविवाहित युवतियों के विवाह हेतु आर्थिक सहायता।",
                "benefits": "₹1,00,116 एकमुश्त अनुदान (पात्र दिव्यांग वधू के लिए ₹1,25,145)।",
                "eligibility_summary": "तेलंगाना निवासी, वधू की आयु 18 वर्ष या अधिक, माता-पिता की वार्षिक आय ₹2,00,000 तक।",
                "application_process": "1. तेलंगाना ePASS पोर्टल पर ऑनलाइन आवेदन करें।\n2. आयु, आय, जाति प्रमाण पत्र और विवाह कार्ड अपलोड करें।\n3. स्थानीय तहसीलदार द्वारा सत्यापन कराएं।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Bride Residency, Gender & Age",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident unmarried woman aged 18 years or above",
                "description_te": "తెలంగాణ నివాసి అయిన 18+ ఏళ్ల అవివాహిత మహిళ",
                "description_hi": "तेलंगाना निवासी 18+ वर्ष की अविवाहित महिला",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 20, False, "State is Telangana", "తెలంగాణ రాష్ట్రం", "तेलंगाना राज्य", "Select your state."),
                    _rule("gender", "EQ", "Female", True, 20, True, "Applicant is female", "మహిళా దరఖాస్తుదారు", "महिला आवेदक", "Optionally select gender."),
                    _rule("age", "GTE", 18, True, 20, False, "Age is 18 years or above", "వయస్సు 18 ఏళ్లు లేదా అంతకంటే ఎక్కువ", "आयु 18 वर्ष या अधिक", "Enter your age."),
                    _rule("is_unmarried", "IS_TRUE", True, True, 15, False, "Currently unmarried", "ప్రస్తుతం అవివాహిత", "अविवाहित", "Confirm marital status (optional)."),
                ],
            },
            {
                "group_name": "Parental Income Limit",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Parents' combined annual income ≤ ₹2,00,000",
                "description_te": "తల్లిదండ్రుల వార్షిక ఆదాయం ₹2,00,000 లోపు",
                "description_hi": "माता-पिता की वार्षिक आय ₹2,00,000 तक",
                "rules": [
                    _rule("annual_income", "LTE", 200000, True, 25, False, "Annual family income within ₹2,00,000", "ఆదాయం ₹2,00,000 లోపు ఉంది", "आय ₹2,00,000 सीमा के भीतर", "Provide annual family income range."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Bride & Bridegroom Aadhaar Cards", "వధువు మరియు వరుడి ఆధార్ కార్డులు", "वधू और वर के आधार कार्ड"),
            _doc("BIRTH_PROOF", "Bride Age / Birth Certificate", "వధువు వయస్సు ధృవీకరణ పత్రం", "वधू का आयु प्रमाण पत्र"),
            _doc("INCOME_CERT", "MeeSeva Income Certificate", "ఆదాయ ధృవీకరణ పత్రం", "आय प्रमाण पत्र"),
            _doc("CASTE_CERT", "Caste Certificate", "కుల ధృవీకరణ పత్రం", "जाति प्रमाण पत्र"),
            _doc("WEDDING_CARD", "Marriage Invitation / Certificate", "వివాహ పత్రిక / ధృవీకరణ పత్రం", "विवाह निमंत्रण / प्रमाण पत्र"),
            _doc("BANK_PASSBOOK", "Mother's / Bride's Bank Passbook", "తల్లి / వధువు బ్యాంక్ పాస్‌బుక్", "माता / वधू की बैंक पासबुक"),
        ],
    },

    # 7. Sukanya Samriddhi Yojana (SSY)
    {
        "code": "IN-SSY",
        "category_slug": "women-child-welfare",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Department of Economic Affairs, Ministry of Finance",
        "status": "ACTIVE",
        "official_url": "https://www.myscheme.gov.in/schemes/ssy",
        "source_url": "https://dea.gov.in/",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified on DEA & myScheme.",
        "translations": {
            "en": {
                "name": "Sukanya Samriddhi Yojana (SSY)",
                "short_description": "Government-backed small savings scheme for a girl child below 10 years with tax-exempt EEE benefits.",
                "description": "Sukanya Samriddhi Account is a flagship central savings scheme under Beti Bachao Beti Padhao enabling parents/legal guardians to build a secure education and future corpus for a girl child below age 10.",
                "benefits": "High government-notified compound interest rate (subject to quarterly Ministry of Finance revision), Section 80C tax exemption (EEE), and up to 50% partial withdrawal for higher education at age 18.",
                "eligibility_summary": "Parent/guardian of a girl child who is below 10 years of age. Maximum two accounts per family (exceptions for twins/triplets).",
                "application_process": "1. Visit any authorized Post Office or participating bank branch.\n2. Submit SSY account opening form with girl child's birth certificate and guardian KYC.\n3. Deposit minimum ₹250 to open (up to ₹1.5 lakh per financial year).",
            },
            "te": {
                "name": "సుకన్య సమృద్ధి యోజన (SSY)",
                "short_description": "10 ఏళ్ల లోపు బాలికల భవిష్యత్తు కోసం పన్ను మినహాయింపుతో కూడిన ప్రభుత్వ పొదుపు పథకం.",
                "description": "బేటీ బచావో బేటీ పడావో కింద తల్లిదండ్రులు 10 సంవత్సరాల లోపు కుమార్తె పేరుతో అధిక వడ్డీ కలిగిన ప్రభుత్వ పొదుపు ఖాతాను తెరవవచ్చు.",
                "benefits": "అధిక ప్రభుత్వ వడ్డీ రేటు, సెక్షన్ 80C కింద పన్ను మినహాయింపు (EEE), మరియు 18 ఏళ్ల తర్వాత ఉన్నత విద్య కోసం 50% వరకు ఉపసంహరణ.",
                "eligibility_summary": "10 ఏళ్ల లోపు బాలిక ఉన్న తల్లిదండ్రులు లేదా చట్టపరమైన సంరక్షకులు.",
                "application_process": "1. సమీప పోస్టాఫీసు లేదా అధీకృత బ్యాంక్ శాఖను సందర్శించండి.\n2. బాలిక జనన ధృవీకరణ పత్రం మరియు సంరక్షకుని KYC పత్రాలతో ఖాతా తెరవండి.",
            },
            "hi": {
                "name": "सुकन्या समृद्धि योजना (SSY)",
                "short_description": "10 वर्ष से कम आयु की बालिका के लिए कर-मुक्त (EEE) सरकारी बचत योजना।",
                "description": "बेटी बचाओ बेटी पढ़ाओ अभियान के अंतर्गत माता-पिता या अभिभावक 10 वर्ष से कम उम्र की बालिका की उच्च शिक्षा और भविष्य के लिए उच्च ब्याज वाला खाता खोल सकते हैं।",
                "benefits": "सरकार द्वारा अधिसूचित आकर्षक ब्याज दर, धारा 80C कर छूट (EEE), और 18 वर्ष के बाद उच्च शिक्षा हेतु 50% तक निकासी।",
                "eligibility_summary": "10 वर्ष से कम आयु की बालिका के माता-पिता या कानूनी अभिभावक।",
                "application_process": "1. किसी भी डाकघर या अधिकृत बैंक शाखा में जाएं।\n2. बालिका के जन्म प्रमाण पत्र और अभिभावक के KYC के साथ खाता खोलें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Girl Child Below Age 10",
                "logic_operator": "OR",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Parent/guardian of a girl child below 10 years (or girl child applicant under 10)",
                "description_te": "10 ఏళ్ల లోపు బాలిక ఉన్న కుటుంబం",
                "description_hi": "10 वर्ष से कम आयु की बालिका वाला परिवार",
                "rules": [
                    _rule("has_girl_child_under_10", "IS_TRUE", True, True, 35, False, "Has a girl child below age 10", "10 ఏళ్ల లోపు కుమార్తె ఉన్నారు", "10 वर्ष से कम आयु की पुत्री है", "Indicate if you have a girl child below 10 years."),
                    _rule("age", "LT", 10, True, 20, False, "Applicant is below 10 years old", "వయస్సు 10 ఏళ్ల లోపు ఉంది", "आयु 10 वर्ष से कम है", "Enter age."),
                ],
            }
        ],
        "documents": [
            _doc("BIRTH_CERT", "Girl Child Birth Certificate", "బాలిక జనన ధృవీకరణ పత్రం", "बालिका का जन्म प्रमाण पत्र"),
            _doc("PARENT_KYC", "Parent / Guardian Aadhaar & PAN", "తల్లిదండ్రుల ఆధార్ & పాన్ కార్డ్", "अभिभावक का आधार व पैन कार्ड"),
            _doc("ADDRESS_PROOF", "Address Proof", "చిరునామా ధృవీకరణ పత్రం", "पता प्रमाण पत्र"),
        ],
    },

    # 8. PMKVY 4.0
    {
        "code": "IN-PMKVY-4",
        "category_slug": "employment-skill-development",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Ministry of Skill Development & Entrepreneurship (MSDE)",
        "status": "ACTIVE",
        "official_url": "https://www.skillindiadigital.gov.in/",
        "source_url": "https://www.skillindiadigital.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified on Skill India Digital Hub.",
        "translations": {
            "en": {
                "name": "Pradhan Mantri Kaushal Vikas Yojana 4.0 (PMKVY)",
                "short_description": "Free industry-aligned short-term skill training, certification, and Recognition of Prior Learning (RPL) for youth.",
                "description": "PMKVY 4.0 equips Indian youth aged 15–45 with industry-relevant skills in both traditional and future-ready sectors (AI, EV servicing, Drones, IoT, Healthcare, Retail) through free training centers and digital certification.",
                "benefits": "Free short-term skill training (300–600 hours), nationally recognized certificate, RPL certification for experienced workers, and Kaushal Bima accidental insurance cover.",
                "eligibility_summary": "Indian citizens aged 15–45 for Short-Term Training (18+ for RPL); unemployed youth, students, dropouts, or workers seeking upskilling.",
                "application_process": "1. Register on Skill India Digital Hub (skillindiadigital.gov.in).\n2. Browse available PMKVY courses and nearby training centers.\n3. Enroll online with Aadhaar e-KYC and attend training.\n4. Complete assessment to earn official certification.",
            },
            "te": {
                "name": "ప్రధాన మంత్రి కౌశల్ వికాస్ యోజన 4.0 (PMKVY)",
                "short_description": "యువతకు ఉచిత నైపుణ్య శిక్షణ, సర్టిఫికేషన్ మరియు RPL గుర్తింపు.",
                "description": "15 నుండి 45 ఏళ్ల వయస్సు గల యువతకు AI, డ్రోన్లు, EV సర్వీసింగ్, హెల్త్‌కేర్, రిటైల్ వంటి రంగాల్లో ఉచిత నైపుణ్య శిక్షణ అందించే కేంద్ర పథకం.",
                "benefits": "ఉచిత శిక్షణ, జాతీయ గుర్తింపు పొందిన సర్టిఫికేట్ మరియు కౌశల్ బీమా ప్రమాద బీమా రక్షణ.",
                "eligibility_summary": "15–45 ఏళ్ల వయస్సు గల నిరుద్యోగ యువత, విద్యార్థులు లేదా నైపుణ్యాన్ని పెంచుకోవాలనుకునే కార్మికులు.",
                "application_process": "1. skillindiadigital.gov.in లో నమోదు చేసుకోండి.\n2. సమీప శిక్షణ కేంద్రాన్ని మరియు కోర్సును ఎంచుకోండి.\n3. ఆధార్ e-KYC పూర్తి చేసి శిక్షణకు హాజరవ్వండి.",
            },
            "hi": {
                "name": "प्रधानमंत्री कौशल विकास योजना 4.0 (PMKVY)",
                "short_description": "युवाओं के लिए निःशुल्क उद्योग-उन्मुख कौशल प्रशिक्षण और प्रमाणन।",
                "description": "PMKVY 4.0 के तहत 15–45 वर्ष के युवाओं को AI, EV, ड्रोन, स्वास्थ्य और रिटेल जैसे क्षेत्रों में निःशुल्क अल्पकालिक कौशल प्रशिक्षण और प्रमाणन प्रदान किया जाता है।",
                "benefits": "निःशुल्क प्रशिक्षण, राष्ट्रीय मान्यता प्राप्त प्रमाणपत्र, RPL प्रमाणन और दुर्घटना बीमा सुरक्षा।",
                "eligibility_summary": "15 से 45 वर्ष के भारतीय नागरिक (छात्र, बेरोजगार युवा या कार्यरत श्रमिक)।",
                "application_process": "1. skillindiadigital.gov.in पर पंजीकरण करें।\n2. नजदीकी प्रशिक्षण केंद्र और कोर्स चुनें।\n3. आधार e-KYC कर प्रशिक्षण और मूल्यांकन पूरा करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Age Group for Skill Training",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Aged between 15 and 45 years",
                "description_te": "15 నుండి 45 సంవత్సరాల మధ్య వయస్సు",
                "description_hi": "आयु 15 से 45 वर्ष के बीच",
                "rules": [
                    _rule("age", "BETWEEN", [15, 45], True, 30, False, "Age is within 15–45 training bracket", "వయస్సు 15–45 పరిధిలో ఉంది", "आयु 15–45 वर्ष के भीतर है", "Enter your age."),
                ],
            },
            {
                "group_name": "Target Learner Profile",
                "logic_operator": "OR",
                "is_mandatory": False,
                "is_exception": False,
                "description_en": "Youth seeking skills (Student, Unemployed, or Worker)",
                "description_te": "విద్యార్థి, నిరుద్యోగి లేదా నైపుణ్యాభివృద్ధి కోరే కార్మికుడు",
                "description_hi": "छात्र, बेरोजगार युवा या कुशल श्रमिक",
                "rules": [
                    _rule("occupation", "IN", ["Student", "Unemployed", "Self-Employed / Entrepreneur", "Unorganized Sector Worker", "Artisan / Craftsperson"], False, 20, False, "Profile aligns strongly with skill upskilling programs", "నైపుణ్యాభివృద్ధికి అనుకూలమైన వృత్తి", "कौशल प्रशिक्षण हेतु उपयुक्त प्रोफाइल"),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("EDU_PROOF", "Educational Qualification Proof (if applicable)", "విద్యార్హత పత్రం", "शैक्षणिक प्रमाण पत्र", required=False),
            _doc("BANK_PASSBOOK", "Bank Account Details", "బ్యాంక్ ఖాతా వివరాలు", "बैंक खाता विवरण", required=False),
        ],
    },

    # 9. PM Vishwakarma
    {
        "code": "IN-PM-VISHWAKARMA",
        "category_slug": "employment-skill-development",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Ministry of Micro, Small & Medium Enterprises (MSME)",
        "status": "ACTIVE",
        "official_url": "https://www.pmvishwakarma.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pm-v",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified on pmvishwakarma.gov.in.",
        "translations": {
            "en": {
                "name": "PM Vishwakarma Scheme",
                "short_description": "Recognition, ₹15,000 toolkit grant, ₹500/day training stipend, and 5% collateral-free loans up to ₹3 lakh for traditional artisans.",
                "description": "End-to-end support scheme for traditional artisans and craftspeople working with hands and tools across 18 recognized trades (carpenter, blacksmith, potter, goldsmith, tailor, cobbler, mason, etc.).",
                "benefits": "PM Vishwakarma certificate & ID, ₹500/day training stipend, up to ₹15,000 toolkit e-voucher, collateral-free loans up to ₹3 lakh at 5% concessional interest, and digital transaction incentives.",
                "eligibility_summary": "Self-employed artisan/craftsperson aged 18+ in one of the 18 traditional trades. One member per family; government employees and their family members are ineligible.",
                "application_process": "1. Visit a nearby Common Service Centre (CSC) with Aadhaar and bank details.\n2. Register on pmvishwakarma.gov.in via biometric verification.\n3. Complete 3-step verification (Gram Panchayat/ULB, District Committee, Screening Committee).",
            },
            "te": {
                "name": "PM విశ్వకర్మ పథకం",
                "short_description": "సంప్రదాయ హస్తకళాకారులకు ₹15,000 టూల్‌కిట్ గ్రాంట్, శిక్షణ భత్యం మరియు 5% వడ్డీతో ₹3 లక్షల రుణం.",
                "description": "18 సంప్రదాయ వృత్తులలో పనిచేసే వడ్రంగి, కమ్మరి, కుమ్మరి, స్వర్ణకారుడు, టైలర్, తాపీమేస్త్రి వంటి కళాకారులకు సమగ్ర మద్దతు అందించే పథకం.",
                "benefits": "గుర్తింపు పత్రం, రోజుకు ₹500 శిక్షణ భత్యం, ₹15,000 టూల్‌కిట్ వోచర్ మరియు 5% వడ్డీతో ₹3 లక్షల వరకు హామీ లేని రుణం.",
                "eligibility_summary": "18+ ఏళ్ల స్వయం ఉపాధి హస్తకళాకారుడు. ప్రభుత్వ ఉద్యోగులకు వర్తించదు.",
                "application_process": "1. ఆధార్ మరియు బ్యాంక్ వివరాలతో సమీప CSC కేంద్రాన్ని సందర్శించండి.\n2. pmvishwakarma.gov.in లో నమోదు చేయండి.",
            },
            "hi": {
                "name": "पीएम विश्वकर्मा योजना",
                "short_description": "पारंपरिक कारीगरों को ₹15,000 टूलकिट अनुदान, प्रशिक्षण भत्ता और 5% ब्याज पर ₹3 लाख तक ऋण।",
                "description": "बढ़ई, लोहार, कुम्हार, सुनार, दर्जी, राजमिस्त्री सहित 18 पारंपरिक व्यवसायों में लगे कारीगरों और शिल्पकारों के लिए समग्र सहायता योजना।",
                "benefits": "प्रमाण पत्र व आईडी, ₹500/दिन प्रशिक्षण स्टाइपेंड, ₹15,000 टूलकिट ई-वाउचर और 5% रियायती ब्याज पर ₹3 लाख तक का ऋण।",
                "eligibility_summary": "18 वर्ष से अधिक आयु के स्व-नियोजित पारंपरिक कारीगर। सरकारी कर्मचारी अपात्र हैं।",
                "application_process": "1. आधार व बैंक विवरण के साथ नजदीकी CSC केंद्र जाएं।\n2. pmvishwakarma.gov.in पर बायोमेट्रिक पंजीकरण करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Artisan Eligibility",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Adult (18+) traditional artisan or craftsperson",
                "description_te": "18+ ఏళ్ల సంప్రదాయ కళాకారుడు",
                "description_hi": "18+ वर्ष का पारंपरिक कारीगर",
                "rules": [
                    _rule("age", "GTE", 18, True, 20, False, "Age is 18 years or above", "వయస్సు 18+ ఏళ్లు", "आयु 18+ वर्ष", "Enter your age."),
                    _rule("is_artisan", "IS_TRUE", True, True, 35, False, "Engaged in a traditional artisan/craft trade", "సంప్రదాయ కళాకారుల వృత్తి", "पारंपरिक कारीगर व्यवसाय", "Indicate if you work in a traditional artisan trade."),
                ],
            },
            {
                "group_name": "Government Employee Exclusion",
                "logic_operator": "AND",
                "is_mandatory": False,
                "is_exception": True,
                "description_en": "Government employees are not eligible",
                "description_te": "ప్రభుత్వ ఉద్యోగులు అనర్హులు",
                "description_hi": "सरकारी कर्मचारी पात्र नहीं हैं",
                "rules": [
                    _rule("is_government_employee", "IS_TRUE", True, True, 20, False, "Government employee (exclusion)", "ప్రభుత్వ ఉద్యోగి (మినహాయింపు)", "सरकारी कर्मचारी (अपवाद)", "Confirm if you are a government employee."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("BANK_PASSBOOK", "Bank Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक"),
            _doc("RATION_CARD", "Ration Card (Family Verification)", "రేషన్ కార్డు", "राशन कार्ड", required=False),
        ],
    },

    # 10. Telangana Rajiv Aarogyasri
    {
        "code": "TG-RAJIV-AAROGYASRI",
        "category_slug": "healthcare",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Rajiv Aarogyasri Health Care Trust, Govt. of Telangana",
        "status": "ACTIVE",
        "official_url": "https://www.rajivaarogyasri.telangana.gov.in/",
        "source_url": "https://www.rajivaarogyasri.telangana.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Enhanced coverage up to ₹10 lakh/year verified.",
        "translations": {
            "en": {
                "name": "Telangana Rajiv Aarogyasri",
                "short_description": "Cashless tertiary healthcare coverage up to ₹10 lakh per family per year at empanelled hospitals.",
                "description": "Rajiv Aarogyasri Health Care Trust protects BPL families holding White Ration / Food Security Cards in Telangana with cashless treatment for major critical ailments and surgeries across network public and private hospitals.",
                "benefits": "Up to ₹10,00,000 per family per year in cashless hospitalization, diagnostic, surgical, and follow-up care across empanelled hospitals.",
                "eligibility_summary": "Telangana resident families holding a valid White Ration Card / Food Security Card (BPL).",
                "application_process": "1. Visit any empanelled network hospital and meet the Aarogyamithra help desk.\n2. Present your White Ration Card / Food Security Card and Aadhaar card.\n3. Pre-authorization is raised online directly by the hospital for cashless treatment.",
            },
            "te": {
                "name": "తెలంగాణ రాజీవ్ ఆరోగ్యశ్రీ",
                "short_description": "నెట్‌వర్క్ ఆసుపత్రులలో కుటుంబానికి ఏడాదికి ₹10 లక్షల వరకు క్యాష్‌లెస్ వైద్య బీమా.",
                "description": "తెల్ల రేషన్ కార్డు (ఫుడ్ సెక్యూరిటీ కార్డు) కలిగిన తెలంగాణ కుటుంబాలకు తీవ్రమైన వ్యాధులు మరియు శస్త్రచికిత్సలకు ఉచిత వైద్యం అందించే పథకం.",
                "benefits": "ఏడాదికి కుటుంబానికి ₹10,00,000 వరకు క్యాష్‌లెస్ ఆసుపత్రి వైద్యం మరియు శస్త్రచికిత్సలు.",
                "eligibility_summary": "తెలంగాణ నివాసితులు మరియు తెల్ల రేషన్ కార్డు / ఫుడ్ సెక్యూరిటీ కార్డు ఉన్న కుటుంబాలు.",
                "application_process": "1. నెట్‌వర్క్ ఆసుపత్రిలోని ఆరోగ్యమిత్ర డెస్క్‌ను సంప్రదించండి.\n2. తెల్ల రేషన్ కార్డ్ మరియు ఆధార్ కార్డు చూపించి క్యాష్‌లెస్ చికిత్స పొందండి.",
            },
            "hi": {
                "name": "तेलंगाना राजीव आरोग्यश्री",
                "short_description": "सूचीबद्ध अस्पतालों में प्रति परिवार ₹10 लाख प्रति वर्ष तक कैशलेस स्वास्थ्य उपचार।",
                "description": "तेलंगाना में सफेद राशन कार्ड (फूड सिक्योरिटी कार्ड) धारक परिवारों को गंभीर बीमारियों और सर्जरी के लिए कैशलेस चिकित्सा सुरक्षा प्रदान की जाती है।",
                "benefits": "प्रति परिवार ₹10,00,000 प्रति वर्ष तक कैशलेस अस्पताल उपचार।",
                "eligibility_summary": "तेलंगाना के निवासी और वैध सफेद राशन कार्ड धारक परिवार।",
                "application_process": "1. किसी भी सूचीबद्ध अस्पताल में आरोग्यमित्र डेस्क पर संपर्क करें।\n2. सफेद राशन कार्ड और आधार कार्ड प्रस्तुत करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Telangana White Ration Card Holder",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident with White Ration / Food Security Card",
                "description_te": "తెల్ల రేషన్ కార్డు ఉన్న తెలంగాణ నివాసి",
                "description_hi": "सफेद राशन कार्ड धारक तेलंगाना निवासी",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 25, False, "State is Telangana", "తెలంగాణ రాష్ట్రం", "तेलंगाना राज्य", "Select your state."),
                    _rule("has_white_ration_card", "IS_TRUE", True, True, 35, False, "Holds White Ration Card / FSC", "తెల్ల రేషన్ కార్డ్ ఉంది", "सफेद राशन कार्ड उपलब्ध है", "Indicate whether your household holds a White Ration / Food Security Card."),
                ],
            }
        ],
        "documents": [
            _doc("RATION_CARD", "White Ration Card / Food Security Card", "తెల్ల రేషన్ కార్డు / FSC", "सफेद राशन कार्ड / FSC"),
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
        ],
    },

    # 11. Ayushman Bharat PM-JAY
    {
        "code": "IN-PMJAY",
        "category_slug": "healthcare",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "National Health Authority (NHA), Ministry of Health & Family Welfare",
        "status": "ACTIVE",
        "official_url": "https://beneficiary.nha.gov.in/",
        "source_url": "https://pmjay.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Includes PM-JAY 70+ senior citizen universal coverage.",
        "translations": {
            "en": {
                "name": "Ayushman Bharat PM-JAY",
                "short_description": "Health cover of ₹5 lakh per family per year for eligible households and ALL senior citizens aged 70+.",
                "description": "Pradhan Mantri Jan Arogya Yojana provides cashless secondary and tertiary hospitalization cover across empanelled public and private hospitals nationwide, including universal coverage for all senior citizens aged 70 years and above regardless of income.",
                "benefits": "Up to ₹5,00,000 per family per year for cashless hospitalization, medicines, diagnostics, and pre/post-hospitalization care.",
                "eligibility_summary": "Vulnerable families under SECC/NFSA/AAY criteria (White Ration Card households) OR any Indian senior citizen aged 70 years and above.",
                "application_process": "1. Check eligibility on beneficiary.nha.gov.in using mobile OTP and Aadhaar.\n2. Complete e-KYC to download your Ayushman Card / Vay Vandana Card (70+).\n3. Present the card at any empanelled hospital for cashless admission.",
            },
            "te": {
                "name": "ఆయుష్మాన్ భారత్ PM-JAY",
                "short_description": "అర్హులైన కుటుంబాలకు మరియు 70+ ఏళ్ల సీనియర్ సిటిజన్లందరికీ ₹5 లక్షల వరకు ఆరోగ్య బీమా.",
                "description": "దేశవ్యాప్తంగా ఎంపానెల్ చేయబడిన ప్రభుత్వ మరియు ప్రైవేట్ ఆసుపత్రులలో క్యాష్‌లెస్ చికిత్స అందించే కేంద్ర ప్రభుత్వ ఆరోగ్య పథకం.",
                "benefits": "కుటుంబానికి ఏడాదికి ₹5,00,000 వరకు క్యాష్‌లెస్ వైద్య బీమా.",
                "eligibility_summary": "తెల్ల రేషన్ కార్డ్ / BPL కుటుంబాలు లేదా 70 సంవత్సరాలు మరియు అంతకంటే ఎక్కువ వయస్సు గల పౌరులందరూ.",
                "application_process": "1. beneficiary.nha.gov.in లో ఆధార్ ద్వారా అర్హత తనిఖీ చేయండి.\n2. e-KYC పూర్తి చేసి ఆయుష్మాన్ కార్డ్ డౌన్‌లోడ్ చేసుకోండి.",
            },
            "hi": {
                "name": "आयुष्मान भारत PM-JAY",
                "short_description": "पात्र परिवारों और 70+ वर्ष के सभी वरिष्ठ नागरिकों के लिए ₹5 लाख प्रति वर्ष स्वास्थ्य बीमा।",
                "description": "प्रधानमंत्री जन आरोग्य योजना देशभर के सूचीबद्ध अस्पतालों में कैशलेस द्वितीयक और तृतीयक उपचार कवर प्रदान करती है। 70+ वर्ष के सभी नागरिकों के लिए आय-निरपेक्ष कवरेज उपलब्ध है।",
                "benefits": "प्रति परिवार ₹5,00,000 प्रति वर्ष तक कैशलेस अस्पताल उपचार।",
                "eligibility_summary": "पात्र BPL/राशन कार्ड परिवार या 70 वर्ष और उससे अधिक आयु के सभी वरिष्ठ नागरिक।",
                "application_process": "1. beneficiary.nha.gov.in पर मोबाइल OTP व आधार से पात्रता जांचें।\n2. e-KYC कर आयुष्मान / वय वंदना कार्ड डाउनलोड करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Eligible Household OR Senior Citizen 70+",
                "logic_operator": "OR",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Senior citizen aged 70+ OR White Ration Card / eligible low-income household",
                "description_te": "70+ ఏళ్ల సీనియర్ సిటిజన్ లేదా తెల్ల రేషన్ కార్డ్ కుటుంబం",
                "description_hi": "70+ वरिष्ठ नागरिक या सफेद राशन कार्ड धारक परिवार",
                "rules": [
                    _rule("age", "GTE", 70, True, 35, False, "Universal coverage applies for age 70+", "70+ ఏళ్ల వారికి యూనివర్సల్ కవరేజ్ వర్తిస్తుంది", "70+ आयु के लिए सार्वभौमिक कवरेज", "Enter your age."),
                    _rule("has_white_ration_card", "IS_TRUE", True, True, 30, False, "Holds White Ration / NFSA Card", "తెల్ల రేషన్ కార్డ్ ఉంది", "सफेद राशन कार्ड उपलब्ध है", "Confirm if your family has a White Ration Card."),
                ],
            }
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("RATION_CARD", "Ration Card / NFSA Family Card", "రేషన్ కార్డు", "राशन कार्ड", required=False),
        ],
    },

    # 12. Telangana Cheyutha / Aasara Pension
    {
        "code": "TG-AASARA-CHEYUTHA",
        "category_slug": "senior-citizens",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Society for Elimination of Rural Poverty (SERP) / Panchayat Raj, Telangana",
        "status": "ACTIVE",
        "official_url": "https://aasara.telangana.gov.in/",
        "source_url": "https://aasara.telangana.gov.in/",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified on aasara.telangana.gov.in.",
        "translations": {
            "en": {
                "name": "Telangana Cheyutha / Aasara Social Security Pension",
                "short_description": "Monthly social security pension support for elderly citizens, widows/single women, and persons with disabilities in Telangana.",
                "description": "Telangana's social security pension framework provides reliable monthly financial assistance to senior citizens, widows, persons with disabilities, and vulnerable occupational groups from low-income households.",
                "benefits": "Guaranteed monthly social security pension credited directly to the beneficiary's bank/post office account.",
                "eligibility_summary": "Telangana resident with annual household income ≤ ₹1,50,000 (rural) or ₹2,00,000 (urban), meeting vulnerability category (senior citizen, widow/single woman, or person with disability).",
                "application_process": "1. Apply through your local Gram Panchayat / Municipal Ward office or Praja Palana / MeeSeva center.\n2. Submit Aadhaar, age proof, income certificate, and category certificate (SADAREM for disability).\n3. Track status via aasara.telangana.gov.in.",
            },
            "te": {
                "name": "తెలంగాణ చేయూత / ఆసరా పెన్షన్ పథకం",
                "short_description": "తెలంగాణలోని వృద్ధులు, వితంతువులు మరియు దివ్యాంగులకు నెలవారీ సామాజిక భద్రతా పెన్షన్.",
                "description": "తక్కువ ఆదాయ కుటుంబాల వృద్ధులు, వితంతువులు, ఒంటరి మహిళలు మరియు దివ్యాంగులకు నెలవారీ ఆర్థిక భరోసా అందించే రాష్ట్ర ప్రభుత్వ పెన్షన్ పథకం.",
                "benefits": "లబ్ధిదారుని బ్యాంక్/పోస్టాఫీస్ ఖాతాలో ప్రతి నెలా పెన్షన్ జమ.",
                "eligibility_summary": "తెలంగాణ నివాసి, వార్షిక కుటుంబ ఆదాయం గ్రామీణంలో ₹1,50,000 (పట్టణంలో ₹2,00,000) లోపు ఉండి, సీనియర్ సిటిజన్/వితంతువు/దివ్యాంగ అర్హత ఉండాలి.",
                "application_process": "1. గ్రామ పంచాయతీ / మున్సిపల్ వార్డ్ ఆఫీస్ లేదా మీసేవలో దరఖాస్తు చేయండి.\n2. ఆధార్, వయస్సు, ఆదాయ పత్రాలు సమర్పించండి.",
            },
            "hi": {
                "name": "तेलंगाना चेयूथा / आसरा पेंशन योजना",
                "short_description": "तेलंगाना के वरिष्ठ नागरिकों, विधवाओं और दिव्यांगजनों हेतु मासिक सामाजिक सुरक्षा पेंशन।",
                "description": "कम आय वाले परिवारों के बुजुर्गों, विधवाओं, एकल महिलाओं और दिव्यांग व्यक्तियों को मासिक वित्तीय सुरक्षा देने वाली राज्य पेंशन योजना।",
                "benefits": "लाभार्थी के बैंक या डाकघर खाते में मासिक पेंशन सहायता।",
                "eligibility_summary": "तेलंगाना निवासी, वार्षिक आय ₹1,50,000 (ग्रामीण) या ₹2,00,000 (शहरी) तक, तथा वरिष्ठ नागरिक/विधवा/दिव्यांग श्रेणी।",
                "application_process": "1. ग्राम पंचायत / वार्ड कार्यालय या मीसेवा केंद्र में आवेदन करें।\n2. आधार, आयु और आय प्रमाण पत्र जमा करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Telangana Residency & Income",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident with household income ≤ ₹2,00,000",
                "description_te": "₹2,00,000 లోపు ఆదాయం కలిగిన తెలంగాణ నివాసి",
                "description_hi": "₹2,00,000 तक आय वाला तेलंगाना निवासी",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 20, False, "State is Telangana", "తెలంగాణ రాష్ట్రం", "तेलंगाना राज्य", "Select your state."),
                    _rule("annual_income", "LTE", 200000, True, 20, False, "Annual income within pension limit", "ఆదాయం పెన్షన్ పరిమితిలో ఉంది", "आय पेंशन सीमा के भीतर है", "Provide annual family income range."),
                ],
            },
            {
                "group_name": "Vulnerability Category (OR)",
                "logic_operator": "OR",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Senior citizen (57+), Widow/single woman, or Person with disability",
                "description_te": "సీనియర్ సిటిజన్ (57+), వితంతువు లేదా దివ్యాంగులు",
                "description_hi": "वरिष्ठ नागरिक (57+), विधवा या दिव्यांग",
                "rules": [
                    _rule("age", "GTE", 57, True, 25, False, "Meets senior citizen age threshold", "వయస్సు అర్హత నెరవేరింది", "आयु पात्रता पूरी होती है", "Enter your age."),
                    _rule("is_widow", "IS_TRUE", True, True, 25, True, "Widow / single woman category", "వితంతువు / ఒంటరి మహిళ", "विधवा / एकल महिला", "Optionally indicate widow/single woman status."),
                    _rule("has_disability", "IS_TRUE", True, True, 25, True, "Person with disability", "దివ్యాంగుల కేటగిరీ", "दिव्यांग श्रेणी", "Optionally indicate disability status."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("AGE_PROOF", "Age / Birth Proof", "వయస్సు ధృవీకరణ పత్రం", "आयु प्रमाण पत्र"),
            _doc("INCOME_CERT", "Income Certificate", "ఆదాయ ధృవీకరణ పత్రం", "आय प्रमाण पत्र"),
            _doc("SADAREM", "SADAREM Disability Certificate (if applicable)", "సదరం ధృవీకరణ పత్రం", "सदरम दिव्यांग प्रमाण पत्र", required=False),
            _doc("BANK_PASSBOOK", "Bank / Post Office Passbook", "బ్యాంక్ / పోస్టాఫీస్ పాస్‌బుక్", "बैंक / डाकघर पासबुक"),
        ],
    },

    # 13. Atal Pension Yojana
    {
        "code": "IN-APY",
        "category_slug": "senior-citizens",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "PFRDA / Department of Financial Services, Ministry of Finance",
        "status": "ACTIVE",
        "official_url": "https://www.myscheme.gov.in/schemes/apy",
        "source_url": "https://jansuraksha.gov.in/",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified age 18-40 & non-taxpayer rule.",
        "translations": {
            "en": {
                "name": "Atal Pension Yojana (APY)",
                "short_description": "Government-guaranteed monthly pension of ₹1,000 to ₹5,000 starting at age 60 for non-taxpaying citizens aged 18–40.",
                "description": "Atal Pension Yojana enables unorganized sector workers and non-taxpaying citizens aged 18–40 to build a guaranteed retirement pension starting at age 60, with spousal pension and corpus return to nominees.",
                "benefits": "Guaranteed monthly pension of ₹1,000, ₹2,000, ₹3,000, ₹4,000, or ₹5,000 after age 60 depending on contribution, plus spouse continuation and nominee corpus return.",
                "eligibility_summary": "Indian citizen aged 18 to 40 years with a savings bank account. Income tax payers are NOT eligible to join (effective Oct 1, 2022).",
                "application_process": "1. Visit your savings bank branch or post office (or use net banking / mobile banking APY option).\n2. Choose desired monthly pension slab (₹1,000–₹5,000) and nominate a beneficiary.\n3. Enable auto-debit from your savings account.",
            },
            "te": {
                "name": "అటల్ పెన్షన్ యోజన (APY)",
                "short_description": "18–40 ఏళ్ల పన్ను చెల్లించని పౌరులకు 60 ఏళ్ల తర్వాత ₹1,000–₹5,000 నెలవారీ పెన్షన్.",
                "description": "అసంఘటిత రంగ కార్మికులు మరియు తక్కువ ఆదాయ పౌరులకు 60 ఏళ్ల తర్వాత స్థిరమైన పెన్షన్ అందించే కేంద్ర ప్రభుత్వ పథకం.",
                "benefits": "60 ఏళ్ల తర్వాత ₹1,000 నుండి ₹5,000 వరకు నెలవారీ గ్యారెంటీ పెన్షన్.",
                "eligibility_summary": "18 నుండి 40 సంవత్సరాల వయస్సు మరియు సేవింగ్స్ బ్యాంక్ ఖాతా. ఆదాయపు పన్ను చెల్లింపుదారులు అనర్హులు.",
                "application_process": "1. మీ బ్యాంక్ శాఖ లేదా నెట్ బ్యాంకింగ్ ద్వారా APY ఎంచుకోండి.\n2. పెన్షన్ మొత్తం మరియు నామినీ వివరాలను నమోదు చేయండి.",
            },
            "hi": {
                "name": "अटल पेंशन योजना (APY)",
                "short_description": "18–40 वर्ष के गैर-आयकरदाता नागरिकों के लिए 60 वर्ष की आयु से ₹1,000–₹5,000 मासिक पेंशन।",
                "description": "असंगठित क्षेत्र के श्रमिकों के लिए सुरक्षित सेवानिवृत्ति पेंशन योजना जिसमें 60 वर्ष के बाद निश्चित मासिक पेंशन मिलती है।",
                "benefits": "60 वर्ष की आयु से ₹1,000 से ₹5,000 प्रति माह गारंटीकृत पेंशन।",
                "eligibility_summary": "18 से 40 वर्ष की आयु और बचत बैंक खाता। आयकर दाता पात्र नहीं हैं।",
                "application_process": "1. अपने बैंक या डाकघर शाखा अथवा मोबाइल बैंकिंग से APY के लिए आवेदन करें।\n2. पेंशन स्लैब और नॉमिनी चुनें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Enrollment Age Window",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Aged between 18 and 40 years",
                "description_te": "18 నుండి 40 సంవత్సరాల మధ్య వయస్సు",
                "description_hi": "आयु 18 से 40 वर्ष के बीच",
                "rules": [
                    _rule("age", "BETWEEN", [18, 40], True, 35, False, "Age is between 18 and 40 years", "వయస్సు 18–40 పరిధిలో ఉంది", "आयु 18–40 वर्ष के बीच है", "Enter your age."),
                ],
            },
            {
                "group_name": "Income Tax Payer Exclusion",
                "logic_operator": "AND",
                "is_mandatory": False,
                "is_exception": True,
                "description_en": "Income tax payers are not eligible to join APY",
                "description_te": "ఆదాయపు పన్ను చెల్లింపుదారులు అనర్హులు",
                "description_hi": "आयकर दाता APY में शामिल नहीं हो सकते",
                "rules": [
                    _rule("is_income_tax_payer", "IS_TRUE", True, True, 25, False, "Pays income tax (exclusion)", "ఆదాయపు పన్ను చెల్లింపుదారు (మినహాయింపు)", "आयकर दाता (अपवाद)", "Confirm whether you pay income tax."),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("BANK_PASSBOOK", "Savings Bank / Post Office Account", "సేవింగ్స్ బ్యాంక్ ఖాతా", "बचत बैंक / डाकघर खाता"),
        ],
    },

    # 14. PMMY Mudra Yojana
    {
        "code": "IN-PMMY-MUDRA",
        "category_slug": "financial-assistance",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Department of Financial Services, Ministry of Finance",
        "status": "ACTIVE",
        "official_url": "https://www.jansamarth.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pmmy",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Includes Shishu, Kishore, Tarun & Tarun Plus tiers.",
        "translations": {
            "en": {
                "name": "Pradhan Mantri Mudra Yojana (PMMY)",
                "short_description": "Collateral-free micro-enterprise loans up to ₹10 lakh (up to ₹20 lakh under Tarun Plus) for small businesses.",
                "description": "PMMY extends collateral-free institutional credit through banks, MFIs, and NBFCs for non-farm micro and small businesses across manufacturing, trading, and services.",
                "benefits": "Shishu: up to ₹50,000 | Kishore: ₹50,001–₹5 lakh | Tarun: ₹5–₹10 lakh | Tarun Plus: up to ₹20 lakh for successful Tarun repayers.",
                "eligibility_summary": "Indian citizens aged 18+ owning or planning a non-farm micro/small enterprise or self-employment venture.",
                "application_process": "1. Apply online via the JanSamarth portal (jansamarth.in) or directly at any commercial bank / RRB / MFI branch.\n2. Submit business plan, KYC, and quotation details.\n3. Receive digital sanction and loan disbursement.",
            },
            "te": {
                "name": "ప్రధాన మంత్రి ముద్రా యోజన (PMMY)",
                "short_description": "చిన్న వ్యాపారులకు హామీ లేకుండా ₹10 లక్షల వరకు (తరుణ్ ప్లస్‌లో ₹20 లక్షలు) ముద్రా రుణాలు.",
                "description": "తయారీ, వ్యాపారం మరియు సేవా రంగాలలోని సూక్ష్మ మరియు చిన్న వ్యాపారాలకు హామీ లేని సంస్థాగత రుణాలను అందించే పథకం.",
                "benefits": "శిశు: ₹50,000 వరకు | కిషోర్: ₹5 లక్షల వరకు | తరుణ్: ₹10 లక్షల వరకు | తరుణ్ ప్లస్: ₹20 లక్షల వరకు.",
                "eligibility_summary": "18+ ఏళ్ల స్వయం ఉపాధి లేదా చిన్న వ్యాపారం ప్రారంభించే భారతీయ పౌరులు.",
                "application_process": "1. jansamarth.in ద్వారా లేదా బ్యాంక్ శాఖలో దరఖాస్తు చేయండి.\n2. వ్యాపార ప్రణాళిక మరియు KYC పత్రాలు సమర్పించండి.",
            },
            "hi": {
                "name": "प्रधानमंत्री मुद्रा योजना (PMMY)",
                "short_description": "लघु व्यवसायों के लिए बिना गारंटी ₹10 लाख (तरुण प्लस में ₹20 लाख) तक के ऋण।",
                "description": "गैर-कृषि सूक्ष्म और लघु उद्यमों (विनिर्माण, व्यापार, सेवा) के लिए बैंकों व वित्तीय संस्थानों के माध्यम से बिना कोलेटरल ऋण सुविधा।",
                "benefits": "शिशु: ₹50,000 तक | किशोर: ₹5 लाख तक | तरुण: ₹10 लाख तक | तरुण प्लस: ₹20 लाख तक।",
                "eligibility_summary": "18+ वर्ष के स्व-नियोजित व्यक्ति या लघु व्यवसाय शुरू करने वाले उद्यमी।",
                "application_process": "1. jansamarth.in पोर्टल या बैंक शाखा में आवेदन करें।\n2. व्यवसाय योजना और KYC दस्तावेज जमा करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Adult Micro-Entrepreneur",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Aged 18+ and engaged in small business / self-employment / artisan activity",
                "description_te": "18+ ఏళ్ల స్వయం ఉపాధి లేదా చిన్న వ్యాపారస్తుడు",
                "description_hi": "18+ वर्ष का उद्यमी / स्व-नियोजित व्यक्ति",
                "rules": [
                    _rule("age", "GTE", 18, True, 20, False, "Age is 18 or above", "వయస్సు 18+ ఏళ్లు", "आयु 18+ वर्ष", "Enter your age."),
                    _rule("occupation", "IN", ["Self-Employed / Entrepreneur", "Street Vendor", "Artisan / Craftsperson", "Unorganized Sector Worker"], True, 35, False, "Occupation suits micro-enterprise credit", "వ్యాపార / స్వయం ఉపాధి వృత్తి", "लघु व्यवसाय / स्व-रोजगार प्रोफाइल", "Confirm your occupation."),
                ],
            }
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card & PAN Card", "ఆధార్ మరియు పాన్ కార్డ్", "आधार एवं पैन कार्ड"),
            _doc("BUSINESS_PLAN", "Business Plan / Activity Proof", "వ్యాపార ప్రణాళిక", "व्यवसाय योजना"),
            _doc("BANK_STATEMENT", "Bank Statement (last 6 months)", "బ్యాంక్ స్టేట్‌మెంట్", "बैंक स्टेटमेंट", required=False),
        ],
    },

    # 15. PM SVANidhi
    {
        "code": "IN-PM-SVANIDHI",
        "category_slug": "financial-assistance",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Ministry of Housing & Urban Affairs (MoHUA)",
        "status": "ACTIVE",
        "official_url": "https://pmsvanidhi.mohua.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pmsvanidhi",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified on pmsvanidhi.mohua.gov.in.",
        "translations": {
            "en": {
                "name": "PM SVANidhi (Street Vendor's AtmaNirbhar Nidhi)",
                "short_description": "Collateral-free working capital loans of ₹10,000, ₹20,000 and ₹50,000 with 7% interest subsidy for urban street vendors.",
                "description": "Special micro-credit facility supporting urban street vendors to resume and grow their livelihoods with escalating working capital loans and digital cashback incentives.",
                "benefits": "Collateral-free working capital loans (₹10k → ₹20k → ₹50k), 7% annual interest subsidy on timely repayment, and up to ₹100/month digital cashback.",
                "eligibility_summary": "Urban street vendors holding Certificate of Vending (CoV), ULB ID card, or Letter of Recommendation (LoR).",
                "application_process": "1. Apply online at pmsvanidhi.mohua.gov.in or via a nearby CSC / bank.\n2. Verify Certificate of Vending or Letter of Recommendation.\n3. Receive digital loan sanction directly into your bank account.",
            },
            "te": {
                "name": "PM స్వనిధి (వీధి వ్యాపారుల రుణ పథకం)",
                "short_description": "పట్టణ వీధి వ్యాపారులకు 7% వడ్డీ రాయితీతో ₹10,000 / ₹20,000 / ₹50,000 హామీ లేని రుణాలు.",
                "description": "పట్టణ ప్రాంతాల్లోని వీధి వ్యాపారులకు వర్కింగ్ క్యాపిటల్ రుణాలు మరియు డిజిటల్ లావాదేవీలపై క్యాష్‌బ్యాక్ అందించే పథకం.",
                "benefits": "₹10,000 నుండి ₹50,000 వరకు హామీ లేని రుణం, సకాలంలో చెల్లిస్తే 7% వడ్డీ సబ్సిడీ.",
                "eligibility_summary": "పట్టణ ప్రాంతాలలో పనిచేసే వీధి వ్యాపారులు.",
                "application_process": "1. pmsvanidhi.mohua.gov.in లో ఆన్‌లైన్ దరఖాస్తు చేయండి.\n2. వెండింగ్ సర్టిఫికేట్ లేదా LoR ధృవీకరించండి.",
            },
            "hi": {
                "name": "पीएम स्वनिधि (स्ट्रीट वेंडर आत्मनिर्भर निधि)",
                "short_description": "शहरी स्ट्रीट वेंडरों के लिए 7% ब्याज सब्सिडी के साथ ₹10,000 से ₹50,000 तक बिना गारंटी कार्यशील पूंजी ऋण।",
                "description": "शहरी रेहड़ी-पटरी विक्रेताओं को व्यवसाय बढ़ाने हेतु सरल ऋण और डिजिटल भुगतान कैशबैक प्रोत्साहन प्रदान करने की योजना।",
                "benefits": "₹10,000, ₹20,000 और ₹50,000 तक क्रमिक ऋण, समय पर भुगतान पर 7% ब्याज सब्सिडी।",
                "eligibility_summary": "शहरी क्षेत्रों में कार्यरत स्ट्रीट वेंडर।",
                "application_process": "1. pmsvanidhi.mohua.gov.in पर ऑनलाइन आवेदन करें।\n2. वेंडिंग प्रमाण पत्र या LoR सत्यापित कराएं।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Urban Street Vendor",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Street vendor operating in an urban area",
                "description_te": "పట్టణ ప్రాంత వీధి వ్యాపారి",
                "description_hi": "शहरी क्षेत्र का स्ट्रीट वेंडर",
                "rules": [
                    _rule("is_street_vendor", "IS_TRUE", True, True, 35, False, "Works as a street vendor", "వీధి వ్యాపారి", "स्ट्रीट वेंडर हैं", "Confirm if you are a street vendor."),
                    _rule("residence_type", "EQ", "Urban", True, 20, False, "Operates in an urban area", "పట్టణ ప్రాంతం", "शहरी क्षेत्र", "Select your residence type (Rural/Urban)."),
                ],
            }
        ],
        "documents": [
            _doc("COV_LOR", "Certificate of Vending / ULB ID / LoR", "వెండింగ్ సర్టిఫికేట్ / ID కార్డ్", "वेंडिंग प्रमाण पत्र / LoR"),
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("BANK_PASSBOOK", "Bank Account Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक"),
        ],
    },

    # 16. Telangana Indiramma Indlu
    {
        "code": "TG-INDIRAMMA-INDLU",
        "category_slug": "housing",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Telangana Housing Board / Department of Housing",
        "status": "ACTIVE",
        "official_url": "https://indirammaindlu.telangana.gov.in/",
        "source_url": "https://indirammaindlu.telangana.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified ₹5,00,000 housing grant on official portal.",
        "translations": {
            "en": {
                "name": "Telangana Indiramma Indlu Housing Scheme",
                "short_description": "Financial assistance of ₹5,00,000 to build a permanent pucca house (plus house site for eligible landless poor).",
                "description": "Indiramma Indlu supports homeless and low-income families living in kutcha or unsafe houses across Telangana with ₹5,00,000 phased construction assistance to build a permanent pucca home.",
                "benefits": "₹5,00,000 construction grant in stages; free house plot allotment for eligible landless poor families.",
                "eligibility_summary": "Permanent resident family of Telangana who does not own a pucca house and belongs to a low-income/economically weaker household.",
                "application_process": "1. Verify survey/application status on indirammaindlu.telangana.gov.in.\n2. Contact Gram Panchayat / Municipal Ward office for Praja Palana verification.\n3. Receive phase-wise DBT releases as construction progresses.",
            },
            "te": {
                "name": "తెలంగాణ ఇందిరమ్మ ఇండ్లు పథకం",
                "short_description": "పక్కా ఇల్లు లేని తెలంగాణ కుటుంబాలకు ఇంటి నిర్మాణానికి ₹5,00,000 ఆర్థిక సహాయం.",
                "description": "నిరుపేద మరియు పక్కా ఇల్లు లేని కుటుంబాలకు శాశ్వత ఇల్లు నిర్మించుకోవడానికి దశలవారీగా ₹5,00,000 అందించే పథకం.",
                "benefits": "ఇంటి నిర్మాణానికి ₹5,00,000 ఆర్థిక సహాయం; భూమిలేని పేదలకు ఇంటి స్థలం కేటాయింపు.",
                "eligibility_summary": "తెలంగాణ నివాసితులు మరియు ఇప్పటికే పక్కా ఇల్లు లేని కుటుంబాలు.",
                "application_process": "1. indirammaindlu.telangana.gov.in లో దరఖాస్తు స్థితిని తనిఖీ చేయండి.\n2. గ్రామ సభ / మున్సిపల్ కార్యాలయంలో ధృవీకరణ పూర్తి చేయండి.",
            },
            "hi": {
                "name": "तेलंगाना इंदिरम्मा इंडलु आवास योजना",
                "short_description": "बेघर और कम आय वाले तेलंगाना परिवारों को पक्का मकान बनाने हेतु ₹5,00,000 वित्तीय सहायता।",
                "description": "तेलंगाना में जिनके पास पक्का घर नहीं है, उन्हें चरणबद्ध रूप से ₹5,00,000 निर्माण सहायता और पात्र भूमिहीन परिवारों को आवासीय भूखंड प्रदान करने की योजना।",
                "benefits": "पक्का घर निर्माण हेतु ₹5,00,000 अनुदान और भूमिहीनों को मुफ्त भूखंड।",
                "eligibility_summary": "तेलंगाना निवासी जिनके पास पहले से पक्का मकान नहीं है।",
                "application_process": "1. indirammaindlu.telangana.gov.in पर आवेदन स्थिति जांचें।\n2. ग्राम पंचायत / वार्ड कार्यालय में सत्यापन कराएं।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Telangana Homeless / No Pucca House",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident who does not own a pucca house",
                "description_te": "పక్కా ఇల్లు లేని తెలంగాణ నివాసి",
                "description_hi": "बिना पक्के घर वाला तेलंगाना निवासी",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 25, False, "State is Telangana", "తెలంగాణ రాష్ట్రం", "तेलंगाना राज्य", "Select your state."),
                    _rule("has_pucca_house", "IS_FALSE", False, True, 35, False, "Does not currently own a pucca house", "పక్కా ఇల్లు లేదు", "पक्का घर नहीं है", "Indicate whether your family already owns a pucca house."),
                ],
            },
            {
                "group_name": "Existing Pucca House Exclusion",
                "logic_operator": "AND",
                "is_mandatory": False,
                "is_exception": True,
                "description_en": "Families already owning a pucca house are excluded",
                "description_te": "ఇప్పటికే పక్కా ఇల్లు ఉన్నవారు అనర్హులు",
                "description_hi": "पहले से पक्का मकान रखने वाले परिवार अपात्र हैं",
                "rules": [
                    _rule("has_pucca_house", "IS_TRUE", True, True, 20, False, "Already owns a pucca house (exclusion)", "ఇప్పటికే పక్కా ఇల్లు ఉంది (మినహాయింపు)", "पक्का घर पहले से उपलब्ध (अपवाद)"),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("RATION_CARD", "White Ration Card / FSC", "తెల్ల రేషన్ కార్డు", "सफेद राशन कार्ड"),
            _doc("INCOME_CERT", "Income Certificate", "ఆదాయ ధృవీకరణ పత్రం", "आय प्रमाण पत्र"),
            _doc("LAND_DOC", "Plot Ownership Document (if owning land)", "స్థలం పత్రం (ఉంటే)", "भूखंड दस्तावेज (यदि हो)", required=False),
        ],
    },

    # 17. PMAY-U 2.0
    {
        "code": "IN-PMAY-U",
        "category_slug": "housing",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Ministry of Housing & Urban Affairs (MoHUA)",
        "status": "ACTIVE",
        "official_url": "https://pmaymis.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pmay",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified on pmaymis.gov.in.",
        "translations": {
            "en": {
                "name": "Pradhan Mantri Awas Yojana – Urban (PMAY-U 2.0)",
                "short_description": "Central housing subsidy and construction assistance for eligible urban EWS, LIG, and MIG families without a pucca house.",
                "description": "PMAY-Urban supports urban households belonging to Economically Weaker Sections (EWS), Low Income Groups (LIG), and Middle Income Groups (MIG) to construct, purchase, or access affordable pucca housing.",
                "benefits": "Financial assistance / interest subsidy ranging from ₹1.5 lakh to ₹2.5 lakh depending on the applicable scheme vertical and income category.",
                "eligibility_summary": "Urban household without a pucca house anywhere in India, meeting EWS/LIG/MIG annual income limits.",
                "application_process": "1. Visit pmaymis.gov.in and select citizen assessment / PMAY-U 2.0 application.\n2. Verify Aadhaar and family details.\n3. Upload income proof and property declaration.",
            },
            "te": {
                "name": "ప్రధాన మంత్రి ఆవాస్ యోజన – అర్బన్ (PMAY-U 2.0)",
                "short_description": "పట్టణ ప్రాంతాల్లో పక్కా ఇల్లు లేని కుటుంబాలకు గృహ నిర్మాణ / వడ్డీ సబ్సిడీ.",
                "description": "పట్టణ EWS, LIG మరియు MIG కుటుంబాలకు సొంత పక్కా ఇల్లు నిర్మించుకోవడానికి కేంద్ర ప్రభుత్వం అందించే ఆర్థిక సహాయం.",
                "benefits": "వర్గాన్ని బట్టి ₹1.5 లక్షల నుండి ₹2.5 లక్షల వరకు సహాయం / వడ్డీ రాయితీ.",
                "eligibility_summary": "భారతదేశంలో ఎక్కడా పక్కా ఇల్లు లేని పట్టణ కుటుంబాలు.",
                "application_process": "1. pmaymis.gov.in లో ఆన్‌లైన్ దరఖాస్తు చేయండి.\n2. ఆధార్ మరియు ఆదాయ ధృవీకరణ పత్రాలు అప్‌లోడ్ చేయండి.",
            },
            "hi": {
                "name": "प्रधानमंत्री आवास योजना – शहरी (PMAY-U 2.0)",
                "short_description": "शहरी EWS, LIG और MIG परिवारों को पक्का मकान हेतु सब्सिडी और निर्माण सहायता।",
                "description": "जिन शहरी परिवारों के पास देश में कहीं भी पक्का मकान नहीं है, उन्हें आवास निर्माण या खरीद के लिए वित्तीय सहायता प्रदान की जाती है।",
                "benefits": "योजना घटक के अनुसार ₹1.5 लाख से ₹2.5 लाख तक की सब्सिडी / वित्तीय सहायता।",
                "eligibility_summary": "भारत में कहीं भी पक्का मकान न रखने वाले शहरी परिवार।",
                "application_process": "1. pmaymis.gov.in पर ऑनलाइन आवेदन करें।\n2. आधार, आय प्रमाण और स्व-घोषणा पत्र जमा करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Urban Family Without Pucca House",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Urban household without an existing pucca house",
                "description_te": "పక్కా ఇల్లు లేని పట్టణ కుటుంబం",
                "description_hi": "बिना पक्के घर वाला शहरी परिवार",
                "rules": [
                    _rule("residence_type", "EQ", "Urban", True, 25, False, "Resides in an urban area", "పట్టణ నివాసం", "शहरी निवास", "Select Rural or Urban residence."),
                    _rule("has_pucca_house", "IS_FALSE", False, True, 35, False, "Does not own a pucca house", "పక్కా ఇల్లు లేదు", "पक्का घर नहीं है", "Indicate whether you own a pucca house."),
                ],
            }
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Cards of Family Members", "కుటుంబ సభ్యుల ఆధార్ కార్డులు", "परिवार के सभी सदस्यों के आधार कार्ड"),
            _doc("INCOME_CERT", "Income Certificate", "ఆదాయ ధృవీకరణ పత్రం", "आय प्रमाण पत्र"),
            _doc("NO_HOUSE_AFFIDAVIT", "Self-Declaration of No Pucca House", "పక్కా ఇల్లు లేదని స్వీయ ధృవీకరణ", "पक्का मकान न होने का स्व-घोषणा पत्र"),
        ],
    },

    # 18. Telangana Gruha Jyothi
    {
        "code": "TG-GRUHA-JYOTHI",
        "category_slug": "social-welfare",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "Department of Energy / TGSPDCL & TGNPDCL, Govt. of Telangana",
        "status": "ACTIVE",
        "official_url": "https://www.tgsspdcl.com/",
        "source_url": "https://www.telangana.gov.in/",
        "application_deadline": None,
        "is_featured": True,
        "is_verified": True,
        "verification_note": "Verified up to 200 units free electricity for eligible white ration card households.",
        "translations": {
            "en": {
                "name": "Telangana Gruha Jyothi (Free Electricity Scheme)",
                "short_description": "Zero electricity bill for up to 200 units per month for eligible Telangana domestic households.",
                "description": "Under Telangana's Six Guarantees, Gruha Jyothi provides up to 200 units of free domestic electricity per month to eligible households holding valid White Ration / Food Security Cards.",
                "benefits": "Up to 200 units of free domestic electricity per month (zero electricity bill within the eligible consumption slab).",
                "eligibility_summary": "Telangana resident domestic electricity consumer holding a valid White Ration Card / Food Security Card.",
                "application_process": "1. Ensure your Praja Palana application and electricity meter (USCNO) are linked to your White Ration Card.\n2. Visit local MeeSeva / MPDO / electricity revenue office if linking is pending.\n3. Verify bill status via TGSPDCL/TGNPDCL portals.",
            },
            "te": {
                "name": "తెలంగాణ గృహ జ్యోతి (ఉచిత విద్యుత్ పథకం)",
                "short_description": "తెల్ల రేషన్ కార్డ్ ఉన్న కుటుంబాలకు నెలకు 200 యూనిట్ల వరకు ఉచిత గృహ విద్యుత్.",
                "description": "తెలంగాణ ఆరు గ్యారంటీలలో భాగంగా అర్హులైన కుటుంబాలకు ప్రతి నెలా 200 యూనిట్ల వరకు జీరో విద్యుత్ బిల్లు అందించే పథకం.",
                "benefits": "నెలకు 200 యూనిట్ల వరకు ఉచిత విద్యుత్.",
                "eligibility_summary": "తెలంగాణ నివాసి మరియు చెల్లుబాటు అయ్యే తెల్ల రేషన్ కార్డు కలిగి ఉండాలి.",
                "application_process": "1. మీ విద్యుత్ మీటర్ నంబర్ (USCNO) ను తెల్ల రేషన్ కార్డుతో అనుసంధానించండి.\n2. TGSPDCL/TGNPDCL పోర్టల్‌లో బిల్లు స్థితిని తనిఖీ చేయండి.",
            },
            "hi": {
                "name": "तेलंगाना गृह ज्योति (मुफ्त बिजली योजना)",
                "short_description": "पात्र तेलंगाना परिवारों को प्रति माह 200 यूनिट तक मुफ्त घरेलू बिजली।",
                "description": "तेलंगाना की छह गारंटियों के तहत सफेद राशन कार्ड धारक पात्र परिवारों को 200 यूनिट तक शून्य बिजली बिल सुविधा दी जाती है।",
                "benefits": "प्रति माह 200 यूनिट तक मुफ्त घरेलू बिजली।",
                "eligibility_summary": "तेलंगाना निवासी एवं वैध सफेद राशन कार्ड धारक।",
                "application_process": "1. अपना बिजली मीटर नंबर (USCNO) सफेद राशन कार्ड से लिंक कराएं।\n2. TGSPDCL/TGNPDCL पोर्टल पर बिल स्थिति देखें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Telangana White Ration Card Household",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Telangana resident with White Ration / Food Security Card",
                "description_te": "తెల్ల రేషన్ కార్డు ఉన్న తెలంగాణ నివాసి",
                "description_hi": "सफेद राशन कार्ड धारक तेलंगाना निवासी",
                "rules": [
                    _rule("state", "EQ", "Telangana", True, 25, False, "State is Telangana", "తెలంగాణ రాష్ట్రం", "तेलंगाना राज्य", "Select your state."),
                    _rule("has_white_ration_card", "IS_TRUE", True, True, 35, False, "Holds White Ration Card / FSC", "తెల్ల రేషన్ కార్డ్ ఉంది", "सफेद राशन कार्ड उपलब्ध है", "Indicate whether you hold a White Ration Card."),
                ],
            }
        ],
        "documents": [
            _doc("RATION_CARD", "White Ration Card / FSC", "తెల్ల రేషన్ కార్డు", "सफेद राशन कार्ड"),
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("ELECTRICITY_BILL", "Domestic Electricity Meter Bill (USCNO)", "విద్యుత్ మీటర్ బిల్లు", "बिजली मीटर बिल"),
        ],
    },

    # 19. PM Ujjwala Yojana
    {
        "code": "IN-PMUY",
        "category_slug": "social-welfare",
        "scheme_type": "CENTRAL",
        "state": "ALL",
        "department": "Ministry of Petroleum & Natural Gas (MoPNG)",
        "status": "ACTIVE",
        "official_url": "https://pmuy.gov.in/",
        "source_url": "https://www.myscheme.gov.in/schemes/pmuy",
        "application_deadline": None,
        "is_featured": False,
        "is_verified": True,
        "verification_note": "Verified on pmuy.gov.in.",
        "translations": {
            "en": {
                "name": "Pradhan Mantri Ujjwala Yojana (PMUY)",
                "short_description": "Deposit-free LPG cooking gas connection with first refill and stove free for eligible adult women without an existing LPG connection.",
                "description": "PMUY safeguards the health of women and families in economically weaker households by providing clean cooking fuel (LPG connections) free of security deposit.",
                "benefits": "Deposit-free LPG connection (₹1,600 support for 14.2 kg or ₹1,150 for 5 kg cylinder), free first refill, and free hot plate (stove).",
                "eligibility_summary": "Adult woman (18+) belonging to an eligible poor/BPL/SC/ST/AAY/PMAY household that does not already have an LPG connection.",
                "application_process": "1. Apply online at pmuy.gov.in or visit a nearby Indane, HP Gas, or Bharat Gas distributor.\n2. Submit KYC form, Aadhaar, ration card, and bank account details.\n3. After verification, collect the LPG connection, stove, and first refill.",
            },
            "te": {
                "name": "ప్రధాన మంత్రి ఉజ్వల యోజన (PMUY)",
                "short_description": "LPG కనెక్షన్ లేని అర్హులైన మహిళలకు ఉచిత గ్యాస్ కనెక్షన్, స్టవ్ మరియు మొదటి రీఫిల్.",
                "description": "ఆర్థికంగా వెనుకబడిన కుటుంబాల మహిళలకు శుభ్రమైన వంట ఇంధనాన్ని అందించే కేంద్ర ప్రభుత్వ పథకం.",
                "benefits": "డిపాజిట్ లేని LPG కనెక్షన్, ఉచిత స్టవ్ మరియు మొదటి గ్యాస్ రీఫిల్.",
                "eligibility_summary": "18+ ఏళ్ల మహిళ మరియు ఇంట్లో ఇప్పటికే LPG కనెక్షన్ లేని BPL/అర్హులైన కుటుంబం.",
                "application_process": "1. pmuy.gov.in లో లేదా సమీప గ్యాస్ డిస్ట్రిబ్యూటర్ వద్ద దరఖాస్తు చేయండి.\n2. ఆధార్, రేషన్ కార్డ్ మరియు బ్యాంక్ వివరాలు ఇవ్వండి.",
            },
            "hi": {
                "name": "प्रधानमंत्री उज्ज्वला योजना (PMUY)",
                "short_description": "बिना LPG कनेक्शन वाली पात्र वयस्क महिलाओं को निःशुल्क गैस कनेक्शन, चूल्हा और पहला रिफिल।",
                "description": "आर्थिक रूप से कमजोर परिवारों की महिलाओं को स्वच्छ रसोई ईंधन उपलब्ध कराने हेतु जमा-मुक्त LPG कनेक्शन प्रदान करने की योजना।",
                "benefits": "जमा-मुक्त LPG कनेक्शन (₹1,600 सहायता), मुफ्त स्टोव और पहला रिफिल।",
                "eligibility_summary": "18+ वर्ष की वयस्क महिला जिसके परिवार में पहले से LPG कनेक्शन नहीं है।",
                "application_process": "1. pmuy.gov.in पर या नजदीकी गैस वितरक के पास आवेदन करें।\n2. आधार, राशन कार्ड और बैंक पासबुक जमा करें।",
            },
        },
        "rule_groups": [
            {
                "group_name": "Adult Woman Without Existing LPG",
                "logic_operator": "AND",
                "is_mandatory": True,
                "is_exception": False,
                "description_en": "Adult woman (18+) in an eligible household without an LPG connection",
                "description_te": "LPG కనెక్షన్ లేని 18+ ఏళ్ల మహిళ",
                "description_hi": "बिना LPG कनेक्शन वाली 18+ वर्ष की महिला",
                "rules": [
                    _rule("gender", "EQ", "Female", True, 20, True, "Applicant is a woman", "మహిళా దరఖాస్తుదారు", "महिला आवेदक", "Optionally select gender."),
                    _rule("age", "GTE", 18, True, 15, False, "Age is 18 or above", "వయస్సు 18+ ఏళ్లు", "आयु 18+ वर्ष", "Enter your age."),
                    _rule("has_lpg_connection", "IS_FALSE", False, True, 30, False, "No existing domestic LPG connection", "ప్రస్తుతం LPG కనెక్షన్ లేదు", "वर्तमान में LPG कनेक्शन नहीं है", "Indicate whether your household already has an LPG connection."),
                ],
            },
            {
                "group_name": "Existing LPG Exclusion",
                "logic_operator": "AND",
                "is_mandatory": False,
                "is_exception": True,
                "description_en": "Households with an existing LPG connection are excluded",
                "description_te": "ఇప్పటికే LPG కనెక్షన్ ఉన్న కుటుంబాలు అనర్హులు",
                "description_hi": "पहले से LPG कनेक्शन वाले परिवार अपात्र",
                "rules": [
                    _rule("has_lpg_connection", "IS_TRUE", True, True, 20, False, "Already has LPG connection (exclusion)", "ఇప్పటికే LPG కనెక్షన్ ఉంది (మినహాయింపు)", "पहले से LPG कनेक्शन (अपवाद)"),
                ],
            },
        ],
        "documents": [
            _doc("AADHAAR", "Aadhaar Card", "ఆధార్ కార్డు", "आधार कार्ड"),
            _doc("RATION_CARD", "Ration Card (Family Composition Proof)", "రేషన్ కార్డు", "राशन कार्ड"),
            _doc("BANK_PASSBOOK", "Bank Account Passbook", "బ్యాంక్ పాస్‌బుక్", "बैंक पासबुक"),
        ],
    },

    # 20. CLEARLY LABELED FICTIONAL EXPIRED DEMONSTRATION RECORD
    {
        "code": "DEMO-EXPIRED-SAMPLE",
        "category_slug": "employment-skill-development",
        "scheme_type": "STATE",
        "state": "Telangana",
        "department": "[DEMO / FICTIONAL] Demonstration Record Only",
        "status": "EXPIRED",
        "official_url": "https://www.telangana.gov.in/",
        "source_url": "https://www.telangana.gov.in/",
        "application_deadline": date(2024, 3, 31),
        "is_featured": False,
        "is_verified": False,
        "verification_note": "FICTIONAL DEMONSTRATION DATA ONLY — included solely to demonstrate Expired status filtering and Admin archival workflow.",
        "translations": {
            "en": {
                "name": "[DEMO / FICTIONAL] Expired Digital Youth Grant 2023",
                "short_description": "Unverified fictional demonstration record showcasing expired scheme filtering and deadline tracking.",
                "description": "THIS IS NOT A REAL GOVERNMENT SCHEME. It is a clearly labeled fictional sample record included only to demonstrate how SchemeSathi separates EXPIRED schemes from ACTIVE recommendations and displays expired badges on the Explore page.",
                "benefits": "Demonstration data only — no real financial benefit exists.",
                "eligibility_summary": "Fictional demonstration entry (Expired — excluded from recommendations).",
                "application_process": "Applications closed (fictional demonstration entry).",
            },
            "te": {
                "name": "[డెమో / కల్పితం] గడువు ముగిసిన యూత్ గ్రాంట్ 2023",
                "short_description": "ఇది నిజమైన ప్రభుత్వ పథకం కాదు. గడువు ముగిసిన పథకాల ఫిల్టర్‌ను చూపించడానికి మాత్రమే చేర్చబడింది.",
                "description": "ఇది కేవలం ప్రదర్శన కోసం మాత్రమే చేర్చబడిన కల్పిత రికార్డ్. స్కీమ్‌సాథి గడువు ముగిసిన పథకాలను చురుకైన సిఫార్సుల నుండి ఎలా వేరు చేస్తుందో ఇది చూపిస్తుంది.",
                "benefits": "డెమో డేటా మాత్రమే.",
                "eligibility_summary": "గడువు ముగిసిన కల్పిత డెమో ఎంట్రీ.",
                "application_process": "దరఖాస్తులు ముగిశాయి (డెమో).",
            },
            "hi": {
                "name": "[डेमो / काल्पनिक] समाप्त युवा अनुदान 2023",
                "short_description": "यह वास्तविक सरकारी योजना नहीं है। केवल समाप्त स्थिति फ़िल्टर दिखाने के लिए काल्पनिक डेमो रिकॉर्ड।",
                "description": "यह केवल प्रदर्शन के लिए जोड़ा गया एक काल्पनिक रिकॉर्ड है जो दिखाता है कि स्कीमसाथी समाप्त योजनाओं को सक्रिय सुझावों से कैसे अलग रखता है।",
                "benefits": "केवल डेमो डेटा।",
                "eligibility_summary": "काल्पनिक समाप्त डेमो प्रविष्टि।",
                "application_process": "आवेदन बंद (डेमो)।",
            },
        },
        "rule_groups": [],
        "documents": [
            _doc("DEMO_ID", "Sample Identity Proof (Demo)", "నమూనా గుర్తింపు పత్రం", "नमूना पहचान पत्र", required=False),
        ],
    },
]


def seed_all() -> dict:
    """Seed categories, schemes, rules, docs, translations, and default admin idempotently."""
    created_counts = {"categories": 0, "schemes": 0, "admins": 0}

    # 1. Seed Categories
    cat_map = {}
    for cdata in CATEGORIES_DATA:
        cat = Category.query.filter_by(slug=cdata["slug"]).first()
        if not cat:
            cat = Category(**cdata)
            db.session.add(cat)
            db.session.flush()
            created_counts["categories"] += 1
        cat_map[cdata["slug"]] = cat

    # 2. Seed Schemes
    for sdata in SCHEMES_DATA:
        existing = Scheme.query.filter_by(code=sdata["code"]).first()
        if existing:
            continue

        cat = cat_map[sdata["category_slug"]]
        scheme = Scheme(
            code=sdata["code"],
            category_id=cat.id,
            scheme_type=sdata["scheme_type"],
            state=sdata["state"],
            department=sdata["department"],
            status=sdata["status"],
            official_url=sdata["official_url"],
            source_url=sdata.get("source_url"),
            application_deadline=sdata.get("application_deadline"),
            last_verified_date=VERIFIED_DATE if sdata.get("is_verified") else None,
            is_featured=sdata.get("is_featured", False),
            is_verified=sdata.get("is_verified", True),
            verification_note=sdata.get("verification_note"),
        )
        db.session.add(scheme)
        db.session.flush()

        # Translations
        for lang_code, tr_data in sdata["translations"].items():
            db.session.add(
                SchemeTranslation(
                    scheme_id=scheme.id,
                    language_code=lang_code,
                    **tr_data,
                )
            )

        # Rule groups & rules
        for order_idx, gdata in enumerate(sdata.get("rule_groups", [])):
            group = EligibilityRuleGroup(
                scheme_id=scheme.id,
                group_name=gdata["group_name"],
                logic_operator=gdata.get("logic_operator", "AND"),
                is_mandatory=gdata.get("is_mandatory", True),
                is_exception=gdata.get("is_exception", False),
                description_en=gdata.get("description_en"),
                description_te=gdata.get("description_te"),
                description_hi=gdata.get("description_hi"),
                display_order=order_idx,
            )
            db.session.add(group)
            db.session.flush()
            for rdata in gdata.get("rules", []):
                db.session.add(EligibilityRule(group_id=group.id, **rdata))

        # Documents
        for d_idx, ddata in enumerate(sdata.get("documents", [])):
            db.session.add(
                SchemeDocument(
                    scheme_id=scheme.id,
                    display_order=d_idx,
                    **ddata,
                )
            )

        created_counts["schemes"] += 1

    # 3. Seed Default Admin
    admin_username = os.environ.get("ADMIN_DEFAULT_USERNAME", "admin")
    admin_email = os.environ.get("ADMIN_DEFAULT_EMAIL", "admin@schemesathi.gov.in")
    admin_password = os.environ.get("ADMIN_DEFAULT_PASSWORD", "Admin@12345")

    if not AdminUser.query.filter_by(username=admin_username).first():
        admin = AdminUser(
            username=admin_username,
            email=admin_email,
            full_name="SchemeSathi Administrator",
            role="SUPER_ADMIN",
            is_active=True,
        )
        admin.set_password(admin_password)
        db.session.add(admin)
        created_counts["admins"] += 1

    db.session.commit()
    return created_counts
