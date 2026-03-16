const mongoose = require('mongoose');

const labResultSchema = new mongoose.Schema({
  patient_id: { type: String, required: true },
  test_code: { type: String, required: true },
  test_name: { type: String },
  value: { type: Number, required: true },
  unit: { type: String },
  timestamp: { type: Date, required: true },
  is_abnormal: { type: Boolean, default: false }
}, {
  timeseries: {
    timeField: 'timestamp',
    metaField: 'patient_id',
    granularity: 'hours'
  },
  collection: 'lab_results'
});

// Compound index to support aggregate window functions effectively:
// partitioning by patient_id, test_code, and sorting by timestamp implicitly defined
// mostly but helps with explicit lookups.
labResultSchema.index({ patient_id: 1, test_code: 1, timestamp: 1 });
labResultSchema.index({ test_code: 1, value: 1 }); // Value-based rapid lookups

module.exports = mongoose.model('LabResult', labResultSchema);
