/**
 * api_routes.js
 * Express routes for the Clinical Query Translator
 */
const express = require('express');
const router = express.Router();
const crypto = require('crypto');

const QueryParser = require('./query_parser');
const MongoQueryGenerator = require('./mongo_query_generator');

const LabResult = require('./models/LabResult');
const PatientCohort = require('./models/PatientCohort');
const LabQuery = require('./models/LabQuery');

// POST /lab-query
// Executes an on-the-fly analytical query defined in the JSON body
router.post('/lab-query', async (req, res) => {
  try {
    const start = Date.now();
    
    // 1. Parse and validate the query payload
    const ast = QueryParser.parse(req.body);
    
    // 2. Generate MongoDB Pipeline mapped from AST
    const pipeline = MongoQueryGenerator.generatePipeline(ast);
    
    // 3. Execute Pipeline against LabResult collection
    const results = await LabResult.aggregate(pipeline);
    const patientIds = results.map(r => r._id);
    
    const executionMs = Date.now() - start;

    // Optional Validation: Hash and Log query execution for auditing
    const queryHash = crypto.createHash('sha256').update(JSON.stringify(req.body)).digest('hex');
    await LabQuery.create({
      query_hash: queryHash,
      raw_query: req.body,
      executed_by: req.user ? req.user.id : 'anonymous',
      execution_time_ms: executionMs,
      result_count: patientIds.length
    });

    res.json({
      status: 'success',
      count: patientIds.length,
      patients: patientIds,
      execution_ms: executionMs
    });
  } catch (error) {
    res.status(400).json({ status: 'error', message: error.message });
  }
});

// GET /patients/cohort
// Retrieves a previously saved cohort
router.get('/patients/cohort', async (req, res) => {
  try {
    const { criteria_hash } = req.query;
    if (!criteria_hash) {
      return res.status(400).json({ status: 'error', message: 'criteria_hash is required' });
    }

    const cohort = await PatientCohort.findOne({ criteria_hash });
    if (!cohort) {
      return res.status(404).json({ status: 'error', message: 'Cohort not found or auto-expired by TTL.' });
    }

    res.json({
      status: 'success',
      cohort_name: cohort.cohort_name,
      count: cohort.patient_ids.length,
      patients: cohort.patient_ids
    });
  } catch (error) {
    res.status(500).json({ status: 'error', message: error.message });
  }
});

// GET /alerts/critical
// Fetches patients with recent critical spikes using pre-defined patterns
router.get('/alerts/critical', async (req, res) => {
  try {
    const { test_code } = req.query;
    if (!test_code) {
      return res.status(400).json({ status: 'error', message: 'test_code is required' });
    }

    // Programmatically trigger a critical spike query
    const ast = QueryParser.parse({
      query_type: 'pattern',
      conditions: [{ type: 'pattern', test_code, pattern_type: 'critical_spike' }]
    });

    const pipeline = MongoQueryGenerator.generatePipeline(ast);
    const results = await LabResult.aggregate(pipeline);
    
    res.json({
      status: 'success',
      count: results.length,
      patients: results.map(r => r._id)
    });
  } catch (error) {
    res.status(500).json({ status: 'error', message: error.message });
  }
});

module.exports = router;
