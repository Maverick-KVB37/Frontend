/**
 * pattern_engine.js
 * Generates $setWindowFields and $match stages for complex sequence detection
 */

class PatternEngine {
  /**
   * Generates MongoDB aggregation stages for a pattern condition
   * @param {Object} condition - AST node for a pattern query
   * @returns {Array} List of MongoDB aggregation stages
   */
  static generateStages(condition) {
    const { test_code, pattern_type, window = 3 } = condition;
    
    const baseWindow = {
      partitionBy: '$patient_id',
      sortBy: { timestamp: 1 }
    };

    if (pattern_type === 'continuous_increase' || pattern_type === 'continuous_decrease') {
      const outputFields = {};
      const matchConditions = [];
      
      // Ensure current value is not null for baseline comparison
      matchConditions.push({ $ne: ['$value', null] });

      for (let i = 1; i < window; i++) {
        outputFields[`prevValue${i}`] = { $shift: { output: '$value', by: -i } };
        matchConditions.push({ $ne: [`$prevValue${i}`, null] });
      }

      const operator = pattern_type === 'continuous_increase' ? '$gt' : '$lt';

      matchConditions.push({ [operator]: ['$value', '$prevValue1'] });
      for (let i = 1; i < window - 1; i++) {
        matchConditions.push({ [operator]: [`$prevValue${i}`, `$prevValue${i+1}`] });
      }

      return [
        {
          $setWindowFields: {
            ...baseWindow,
            output: outputFields
          }
        },
        {
          $match: {
            $expr: {
              $and: matchConditions
            }
          }
        }
      ];
    }
    
    if (pattern_type === 'critical_spike') {
         // E.g. > 50% increase from previous test
         return [
           {
             $setWindowFields: {
               ...baseWindow,
               output: {
                 prevValue: { $shift: { output: '$value', by: -1 } }
               }
             }
           },
           {
             $match: {
               $expr: {
                 $and: [
                   { $ne: ['$prevValue', null] },
                   { $gt: ['$prevValue', 0] }, // Prevent division by zero
                   { $gt: [{ $divide: [{ $subtract: ['$value', '$prevValue'] }, '$prevValue'] }, 0.5] } // > 50% spike
                 ]
               }
             }
           }
         ];
    }

    return [];
  }
}

module.exports = PatternEngine;
