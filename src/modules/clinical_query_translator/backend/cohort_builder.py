class CohortBuilder:
    @staticmethod
    def generate_stages(conditions: list) -> list:
        test_codes = [c.get("test_code") for c in conditions]
        
        # Group all latest results and arrays by patient for cross-test evaluation
        group_stage = {
            "$group": {
                "_id": "$patient_id"
            }
        }
        
        final_match_stage = { "$match": {} }
        
        def map_operator(op):
            ops = { ">": "$gt", "<": "$lt", ">=": "$gte", "<=": "$lte", "=": "$eq" }
            return ops.get(op, op)

        for c in conditions:
            test_code = c.get("test_code")
            c_type = c.get("type")

            # Accumulate latest values for each test code
            group_stage["$group"][f"{test_code}_latest"] = {
                "$last": { "$cond": [{ "$eq": ["$test_code", test_code] }, "$value", "$$REMOVE"] }
            }
            
            # Also accumulate all values to an array if trend/pattern logic is needed
            if c_type in ["trend", "pattern"]:
                group_stage["$group"][f"{test_code}_tests"] = {
                    "$push": { "$cond": [{ "$eq": ["$test_code", test_code] }, "$value", "$$REMOVE"] }
                }

            # Add corresponding match logic based on condition
            if c_type == "value":
                operator = c.get("operator")
                value = c.get("value")
                final_match_stage["$match"][f"{test_code}_latest"] = { 
                    map_operator(operator): value 
                }
            elif c_type == "trend" and c.get("trend_type") == "continuous_increase":
                tests_arr = f"${test_code}_tests"
                
                if "$expr" not in final_match_stage["$match"]:
                    final_match_stage["$match"]["$expr"] = { "$and": [] }
                elif "$and" not in final_match_stage["$match"]["$expr"]:
                    existing = final_match_stage["$match"]["$expr"]
                    final_match_stage["$match"]["$expr"] = { "$and": [existing] }
                
                # crude global upward trend logic for cohort sets: last test value > first test value broadly
                final_match_stage["$match"]["$expr"]["$and"].append({
                    "$gt": [
                        { "$arrayElemAt": [tests_arr, -1] },
                        { "$arrayElemAt": [tests_arr, 0] }
                    ]
                })

        return [
            { "$match": { "test_code": { "$in": test_codes } } },
            { "$sort": { "timestamp": 1 } },
            group_stage,
            final_match_stage
        ]
