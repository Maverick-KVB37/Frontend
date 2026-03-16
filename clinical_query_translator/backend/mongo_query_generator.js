/**
 * mongo_query_generator.js
 * Assembles the final MongoDB aggregation pipeline using the specialized engines
 */

const TrendEngine = require('./trend_engine');
const PatternEngine = require('./pattern_engine');
const CohortBuilder = require('./cohort_builder');

class MongoQueryGenerator {
  /**
   * Converts an AST into a MongoDB aggregation pipeline
   * @param {Object} ast - The parsed query Abstract Syntax Tree
   * @returns {Array} The MongoDB aggregation pipeline
   */
  static generatePipeline(ast) {
    const { type, nodes } = ast;
    let pipeline = [];

    const mapOperator = (op) => {
      const ops = { '>': '$gt', '<': '$lt', '>=': '$gte', '<=': '$lte', '=': '$eq' };
      return ops[op] || op;
    };

    if (type === 'combination') {
      return CohortBuilder.generateStages(nodes);
    }

    const condition = nodes[0];
    
    // Always start with a $match on the test_code to limit working set
    pipeline.push({ $match: { test_code: condition.test_code } });

    if (type === 'value') {
      pipeline.push({
        $match: {
          value: { [mapOperator(condition.operator)]: condition.value }
        }
      });
      pipeline.push({ $group: { _id: '$patient_id' } });
    } 
    else if (type === 'trend') {
      pipeline.push(...TrendEngine.generateStages(condition));
      pipeline.push({ $group: { _id: '$patient_id' } });
    }
    else if (type === 'pattern') {
      pipeline.push(...PatternEngine.generateStages(condition));
      pipeline.push({ $group: { _id: '$patient_id' } });
    }

    return pipeline;
  }
}

module.exports = MongoQueryGenerator;
