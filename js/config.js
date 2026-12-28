// Branding and global settings. Change these to rebrand the simulator.
window.APP_CONFIG = {
  name: 'ExamSim',
  tagline: 'Computer-based exam simulator',
  // Shown on the agreement step before every exam.
  agreement: [
    'I will take this exam on my own, without help from other people, notes or other websites.',
    'I will not copy, photograph, record or share any of the questions or answers.',
    'My answers are saved as I go, and I cannot change them after I submit.',
    'My result is for practice only and does not predict my result in the official exam.'
  ],
  // Domain performance bands (percent correct) used on the score report.
  ratingBands: [
    { min: 80, label: 'Above Target', cls: 'above' },
    { min: 65, label: 'Target', cls: 'target' },
    { min: 50, label: 'Below Target', cls: 'below' },
    { min: 0,  label: 'Needs Improvement', cls: 'needs' }
  ],
  // How many past attempts to keep in this browser.
  historyLimit: 25,

  // Student dashboard: help contacts and the store pages of the exam simulators
  // (shown as "Get a simulator" links for the ones the student does not have yet).
  support: { whatsapp: '+974 7079 7089', email: 'info@teamacademy.net', website: 'https://teamacademy.qa' },
  policies: [
    { label: 'Refund policy', url: 'https://teamacademy.qa/pages/refund-policy' },
    { label: 'Privacy policy', url: 'https://teamacademy.qa/pages/privacy-policy' },
    { label: 'Terms and conditions', url: 'https://teamacademy.qa/pages/terms-and-conditions' }
  ],
  shopSimulators: [
    { examId: 'pmp-exam-simulator', title: 'PMP Exam Simulator', url: 'https://teamacademy.qa/products/pmp-certification-exam-simulator' },
    { examId: 'capm-exam-simulator', title: 'CAPM Exam Simulator', url: 'https://teamacademy.qa/products/capm-exam-simulator' },
    { examId: 'pmi-acp-exam-simulator', title: 'PMI-ACP Exam Simulator', url: 'https://teamacademy.qa/products/pmi-acp-exam-simulator' },
    { examId: 'itil-5-foundation-exam-simulator', title: 'ITIL 5 Foundation Exam Simulator', url: 'https://teamacademy.qa/products/itil-5-foundation-exam-simulator' },
    { examId: 'pgmp-exam-simulator', title: 'PgMP Exam Simulator', url: 'https://teamacademy.qa/products/pgmp-exam-simulator' },
    { examId: 'pmi-rmp-exam-simulator', title: 'PMI-RMP Exam Simulator', url: 'https://teamacademy.qa/products/pmi-rmp-exam-simulator' },
    { examId: 'pmi-pba-exam-simulator', title: 'PMI-PBA Exam Simulator', url: 'https://teamacademy.qa/products/pmi-pba-exam-simulator' },
    { examId: 'cbap-exam-simulator', title: 'CBAP Exam Simulator', url: 'https://teamacademy.qa/products/cbap-certification-exam-simulator' },
    { examId: 'ecba-exam-simulator', title: 'ECBA Exam Simulator', url: 'https://teamacademy.qa/products/ecba-exam-simulator' },
    { examId: 'pl-300-exam-simulator', title: 'PL-300 Exam Simulator', url: 'https://teamacademy.qa/products/pl-300-exam-simulator' },
    { examId: 'dp-600-exam-simulator', title: 'DP-600 Exam Simulator', url: 'https://teamacademy.qa/products/dp-600-exam-simulator' },
    { examId: 'dp-700-exam-simulator', title: 'DP-700 Exam Simulator', url: 'https://teamacademy.qa/products/dp-700-exam-simulator' },
    { examId: 'dp-900-exam-simulator', title: 'DP-900 Exam Simulator', url: 'https://teamacademy.qa/products/dp-900-exam-simulator' },
    { examId: 'pl-900-exam-simulator', title: 'PL-900 Exam Simulator', url: 'https://teamacademy.qa/products/pl-900-exam-simulator' },
    { examId: 'mo-210-exam-simulator', title: 'MO-210 Exam Simulator', url: 'https://teamacademy.qa/products/mo-210-exam-simulator' },
    { examId: 'pmi-cpmai-exam-simulator', title: 'PMI-CPMAI™ Exam Simulator', url: 'https://teamacademy.qa/products/pmi-cpmai-exam-simulator' },
    { examId: 'ai-901-exam-simulator', title: 'AI-901 Exam Simulator', url: 'https://teamacademy.qa/products/ai-901-exam-simulator' },
    { examId: 'ai-103-exam-simulator', title: 'AI-103 Exam Simulator', url: 'https://teamacademy.qa/products/ai-103-exam-simulator' },
    { examId: 'ai-300-exam-simulator', title: 'AI-300 Exam Simulator', url: 'https://teamacademy.qa/products/ai-300-exam-simulator' },
    { examId: 'ab-730-exam-simulator', title: 'AB-730 Exam Simulator', url: 'https://teamacademy.qa/products/ab-730-exam-simulator' },
    { examId: 'aws-aif-c01-exam-simulator', title: 'AWS AI Practitioner (AIF-C01) Exam Simulator', url: 'https://teamacademy.qa/products/aws-aif-c01-exam-simulator' },
    { examId: 'google-generative-ai-leader-exam-simulator', title: 'Google Generative AI Leader Exam Simulator', url: 'https://teamacademy.qa/products/google-generative-ai-leader-exam-simulator' },
    { examId: 'google-pmle-exam-simulator', title: 'Google Professional ML Engineer Exam Simulator', url: 'https://teamacademy.qa/products/google-pmle-exam-simulator' },
    { examId: 'comptia-data-plus-exam-simulator', title: 'CompTIA Data+ Exam Simulator', url: 'https://teamacademy.qa/products/comptia-data-plus-exam-simulator' },
    { examId: 'aws-clf-c02-exam-simulator', title: 'AWS Cloud Practitioner (CLF-C02) Exam Simulator', url: 'https://teamacademy.qa/products/aws-cloud-practitioner-clf-c02-exam-simulator' },
    { examId: 'itil-4-foundation-exam-simulator', title: 'ITIL 4 Foundation Exam Simulator', url: 'https://teamacademy.qa/products/itil-4-foundation-exam-simulator' },
    { examId: 'comptia-security-plus-sy0-801-exam-simulator', title: 'CompTIA Security+ V8 (SY0-801) Exam Simulator', url: 'https://teamacademy.qa/products/comptia-security-v8-sy0-801-exam-simulator' },
    { examId: 'comptia-security-plus-sy0-701-exam-simulator', title: 'CompTIA Security+ V7 (SY0-701) Exam Simulator', url: 'https://teamacademy.qa/products/comptia-security-v7-sy0-701-exam-simulator' },
    { examId: 'ceh-v13-exam-simulator', title: 'CEH v13 Exam Simulator', url: 'https://teamacademy.qa/products/ceh-v13-exam-simulator' },
    { examId: 'ccna-200-301-exam-simulator', title: 'CCNA 200-301 v2.0 Exam Simulator', url: 'https://teamacademy.qa/products/ccna-200-301-v2-0-exam-simulator' },
    { examId: 'cissp-exam-simulator', title: 'CISSP Exam Simulator', url: 'https://teamacademy.qa/products/cissp-exam-simulator' },
    { examId: 'cphq-exam-simulator', title: 'CPHQ Exam Simulator', url: 'https://teamacademy.qa/products/cphq-exam-simulator' },
    { examId: 'cpps-exam-simulator', title: 'CPPS Exam Simulator', url: 'https://teamacademy.qa/products/cpps-exam-simulator' },
    { examId: 'ifma-cfm-exam-simulator', title: 'IFMA CFM Exam Simulator', url: 'https://teamacademy.qa/products/ifma-cfm-exam-simulator' },
    { examId: 'pecb-iso-9001-lead-auditor-exam-simulator', title: 'PECB ISO 9001 Lead Auditor Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-9001-lead-auditor-exam-simulator' },
    { examId: 'pecb-iso-45001-lead-auditor-exam-simulator', title: 'PECB ISO 45001 Lead Auditor Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-45001-lead-auditor-exam-simulator' },
    { examId: 'pecb-iso-14001-lead-auditor-exam-simulator', title: 'PECB ISO 14001 Lead Auditor Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-14001-lead-auditor-exam-simulator' },
    { examId: 'pecb-iso-iec-27001-lead-implementer-exam-simulator', title: 'PECB ISO/IEC 27001 Lead Implementer Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-iec-27001-lead-implementer-exam-simulator' },
    { examId: 'pecb-iso-iec-42001-lead-implementer-exam-simulator', title: 'PECB ISO/IEC 42001 Lead Implementer Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-iec-42001-lead-implementer-exam-simulator' },
    { examId: 'pecb-iso-31000-risk-manager-exam-simulator', title: 'PECB ISO 31000 Risk Manager Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-31000-risk-manager-exam-simulator' },
    { examId: 'pecb-iso-31000-lead-risk-manager-exam-simulator', title: 'PECB ISO 31000 Lead Risk Manager Exam Simulator', url: 'https://teamacademy.qa/products/pecb-iso-31000-lead-risk-manager-exam-simulator' },
    { examId: 'primavera-p6-1z0-1129-exam-simulator', title: 'Primavera P6 1Z0-1129 Exam Simulator', url: 'https://teamacademy.qa/products/primavera-p6-1z0-1129-exam-simulator' },
    { examId: 'pcep-30-03-python-exam-simulator', title: 'PCEP-30-03 Python Exam Simulator', url: 'https://teamacademy.qa/products/pcep-30-03-python-exam-simulator' },
    { examId: 'pcap-31-04-python-exam-simulator', title: 'PCAP-31-04 Python Exam Simulator', url: 'https://teamacademy.qa/products/pcap-31-04-python-exam-simulator' },
    { examId: 'pcpp1-32-102-python-exam-simulator', title: 'PCPP1-32-102 Python Exam Simulator', url: 'https://teamacademy.qa/products/pcpp1-32-102-python-exam-simulator' }
  ],
  trademarkNote: 'PMP®, CAPM®, PMI-ACP®, PgMP®, PMI-RMP®, PMI-PBA® and PMI® are registered marks of the Project Management Institute, Inc.; PMI-CPMAI™ is a mark of the Project Management Institute, Inc. ITIL® is a registered trademark of the PeopleCert group. CBAP®, BABOK® and IIBA® are registered trademarks, and ECBA™ is a trademark, of the International Institute of Business Analysis. Microsoft, Power BI, Microsoft Fabric, Azure, Power Platform, Microsoft Foundry, Copilot and Excel are trademarks of the Microsoft group of companies. AWS and Amazon Bedrock are trademarks of Amazon.com, Inc. or its affiliates. Google Cloud and Gemini are trademarks of Google LLC. CompTIA, CompTIA Data+ and CompTIA Security+ are trademarks or registered trademarks of CompTIA, Inc. CEH is a registered trademark of EC-Council. Cisco and CCNA are trademarks of Cisco Systems, Inc. CISSP and ISC2 are registered marks of ISC2, Inc. CPHQ is a registered mark of NAHQ. CPPS is a mark of the Institute for Healthcare Improvement. CFM is a registered mark of the International Facility Management Association (IFMA). PECB and the PECB certification names are marks of PECB; ISO and IEC are registered trademarks of the International Organization for Standardization and the International Electrotechnical Commission. Oracle and Primavera are registered trademarks of Oracle and/or its affiliates. PCEP, PCAP and PCPP1 are marks of the OpenEDG Python Institute; Python is a registered trademark of the Python Software Foundation.',

  // Show the two sample exams (PMP-style and Agile) from the /exams folder?
  // Set to false once your own exams are uploaded on the Admin page.
  showSampleExams: false
};
