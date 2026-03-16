const mongoose = require('mongoose');

const patientCohortSchema = new mongoose.Schema({
  cohort_name: { type: String, required: true },
  criteria_hash: { type: String, required: true, index: true },
  patient_ids: [{ type: String }],
  generated_at: { type: Date, default: Date.now },
  expires_at: { type: Date, required: true }
}, {
  timestamps: true,
  collection: 'patient_cohorts'
});

// TTL index to automatically remove expired cohorts
patientCohortSchema.index({ expires_at: 1 }, { expireAfterSeconds: 0 });

module.exports = mongoose.model('PatientCohort', patientCohortSchema);
