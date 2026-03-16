/**
 * index.js
 * Entry point for the Clinical Query Translator module
 */

const apiRoutes = require('./api_routes');
const QueryParser = require('./query_parser');
const MongoQueryGenerator = require('./mongo_query_generator');
const TrendEngine = require('./trend_engine');
const PatternEngine = require('./pattern_engine');
const CohortBuilder = require('./cohort_builder');

module.exports = {
  routes: apiRoutes,
  QueryParser,
  MongoQueryGenerator,
  TrendEngine,
  PatternEngine,
  CohortBuilder
};
