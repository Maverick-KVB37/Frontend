const mongoose = require('mongoose');

const patientSchema = new mongoose.Schema({
  patient_id: { type: String, required: true, unique: true, index: true },
  dob: { type: Date },
  gender: { type: String, enum: ['M', 'F', 'O', 'U'] },
  metadata: { type: mongoose.Schema.Types.Mixed, default: {} },
}, { 
  timestamps: true,
  collection: 'patients' 
});

module.exports = mongoose.model('Patient', patientSchema);
