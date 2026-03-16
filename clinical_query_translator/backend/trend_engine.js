/**
 * trend_engine.js
 * Generates $setWindowFields stages for slope, rate of change, and moving averages
 */

class TrendEngine {
  /**
   * Generates MongoDB aggregation stages for a trend condition
   * @param {Object} condition - AST node for a trend query
   * @returns {Array} List of MongoDB aggregation stages
   */
  static generateStages(condition) {
    const { test_code, trend_type, window } = condition;
    
    // Base window field partitioning by patient and sorting by time
    const baseWindow = {
      partitionBy: "$patient_id",
      sortBy: { timestamp: 1 }
    };

    if (trend_type === 'moving_average') {
      return [
        {
          $setWindowFields: {
            ...baseWindow,
            output: {
              [`${test_code}_moving_avg_${window}`]: {
                $avg: "$value",
                window: {
                  documents: [-(window - 1), "current"]
                }
              }
            }
          }
        }
      ];
    }

    if (trend_type === 'rate_of_change') {
      return [
        {
          $setWindowFields: {
            ...baseWindow,
            output: {
              [`${test_code}_rate_of_change`]: {
                $derivative: {
                  input: "$value",
                  unit: "day" // Calculates the change per day
                }
              }
            }
          }
        }
      ];
    }

    // Return empty array if the trend_type is not handled here
    // (e.g., if it should be handled by the PatternEngine instead)
    return [];
  }
}

module.exports = TrendEngine;
