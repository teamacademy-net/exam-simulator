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
    { examId: 'mo-210-exam-simulator', title: 'MO-210 Exam Simulator', url: 'https://teamacademy.qa/products/mo-210-exam-simulator' }
  ],
  trademarkNote: 'PMP®, CAPM®, PMI-ACP®, PgMP®, PMI-RMP®, PMI-PBA® and PMI® are registered marks of the Project Management Institute, Inc. ITIL® is a registered trademark of the PeopleCert group. CBAP®, BABOK® and IIBA® are registered trademarks, and ECBA™ is a trademark, of the International Institute of Business Analysis. Microsoft, Power BI, Microsoft Fabric, Azure, Power Platform and Excel are trademarks of the Microsoft group of companies.',

  // Show the two sample exams (PMP-style and Agile) from the /exams folder?
  // Set to false once your own exams are uploaded on the Admin page.
  showSampleExams: false
};
