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

  // Show the two sample exams (PMP-style and Agile) from the /exams folder?
  // Set to false once your own exams are uploaded on the Admin page.
  showSampleExams: true
};
