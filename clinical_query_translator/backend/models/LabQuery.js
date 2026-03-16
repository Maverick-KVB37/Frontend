const mongoose = require('mongoose');

const labQuerySchema = new mongoose.Schema({
  query_hash: { type: String, required: true, index: true },
  raw_query: { type: mongoose.Schema.Types.Mixed, required: true },
  executed_by: { type: String },
  execution_time_ms: { type: Number },
  result_count: { type: Number, default: 0 }
}, { 
  timestamps: true,
  collection: 'lab_queries'
});

module.exports = mongoose.model('LabQuery', labQuerySchema);
