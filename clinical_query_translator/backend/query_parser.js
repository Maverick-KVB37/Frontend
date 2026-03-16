/**
 * query_parser.js
 * Validates incoming JSON queries and constructs an internal Abstract Syntax Tree (AST).
 */

class QueryParser {
  /**
   * Parse and validate a raw JSON request body representing a lab query
   * @param {Object} query - The incoming JSON query
   * @returns {Object} A normalized AST
   */
  static parse(query) {
    if (!query || typeof query !== 'object') {
      throw new Error('Invalid query format. Expected a JSON object.');
    }

    const { query_type, conditions } = query;

    const validTypes = ['value', 'trend', 'pattern', 'combination'];
    if (!validTypes.includes(query_type)) {
      throw new Error(`Invalid query_type. Must be one of: ${validTypes.join(', ')}`);
    }

    if (!Array.isArray(conditions) || conditions.length === 0) {
      throw new Error('Conditions must be a non-empty array.');
    }

    // AST Structure
    const ast = {
      type: query_type,
      nodes: []
    };

    conditions.forEach((cond, index) => {
      // Common validation
      if (!cond.test_code) {
        throw new Error(`Condition at index ${index} is missing test_code.`);
      }
      if (!['value', 'trend', 'pattern'].includes(cond.type)) {
        throw new Error(`Condition at index ${index} has invalid or missing 'type'.`);
      }

      // Specific validation based on condition type
      if (cond.type === 'value') {
        if (!cond.operator || cond.value === undefined) {
          throw new Error(`Value condition at index ${index} must have operator and value.`);
        }
      } else if (cond.type === 'trend') {
        if (!cond.trend_type || !cond.window) {
          throw new Error(`Trend condition at index ${index} must have trend_type and window.`);
        }
      } else if (cond.type === 'pattern') {
        if (!cond.pattern_type) {
          throw new Error(`Pattern condition at index ${index} must have pattern_type.`);
        }
      }

      // Normalize test_code to uppercase for consistency
      const normalizedCond = { ...cond, test_code: cond.test_code.toUpperCase() };
      ast.nodes.push(normalizedCond);
    });

    return ast;
  }
}

module.exports = QueryParser;
