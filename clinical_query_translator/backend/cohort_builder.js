/**
 * cohort_builder.js
 * Generates aggregation stages for combination queries (mixing tests)
 */
class CohortBuilder {
  /**
   * Generates MongoDB aggregation stages for a combination query
   * @param {Array} conditions - Array of AST nodes
   * @returns {Array} List of MongoDB aggregation stages
   */
  static generateStages(conditions) {
    const testCodes = conditions.map(c => c.test_code);
    
    // Group all latest results and arrays by patient for cross-test evaluation
    const groupStage = {
      $group: {
        _id: '$patient_id'
      }
    };
    
    const finalMatchStage = { $match: {} };
    
    conditions.forEach(c => {
      // Accumulate latest values for each test code
      groupStage.$group[`${c.test_code}_latest`] = {
        $last: { $cond: [{ $eq: ['$test_code', c.test_code] }, '$value', '$$REMOVE'] }
      };
      
      // Also accumulate all values to an array if trend/pattern logic is needed
      if (c.type === 'trend' || c.type === 'pattern') {
        groupStage.$group[`${c.test_code}_tests`] = {
          $push: { $cond: [{ $eq: ['$test_code', c.test_code] }, '$value', '$$REMOVE'] }
        };
      }

      // Add corresponding match logic based on condition
      const mapOperator = (op) => {
          const ops = { '>': '$gt', '<': '$lt', '>=': '$gte', '<=': '$lte', '=': '$eq' };
          return ops[op] || op;
      };

      if (c.type === 'value') {
        finalMatchStage.$match[`${c.test_code}_latest`] = { 
          [mapOperator(c.operator)]: c.value 
        };
      } else if (c.type === 'trend' && c.trend_type === 'continuous_increase') {
        const testsArr = `$${c.test_code}_tests`;
        finalMatchStage.$match.$expr = finalMatchStage.$match.$expr || { $and: [] };
        // crude global upward trend logic for cohort sets: last test value > first test value broadly
        finalMatchStage.$match.$expr.$and.push({
          $gt: [
            { $arrayElemAt: [testsArr, -1] },
            { $arrayElemAt: [testsArr, 0] }
          ]
        });
      }
    });

    return [
      { $match: { test_code: { $in: testCodes } } },
      groupStage,
      finalMatchStage
    ];
  }
}

module.exports = CohortBuilder;
