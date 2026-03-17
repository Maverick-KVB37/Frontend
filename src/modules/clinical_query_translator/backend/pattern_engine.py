class PatternEngine:
    @staticmethod
    def generate_stages(condition: dict) -> list:
        test_code = condition.get("test_code")
        pattern_type = condition.get("pattern_type")
        window = condition.get("window", 3)
        
        base_window = {
            "partitionBy": "$patient_id",
            "sortBy": { "timestamp": 1 }
        }

        if pattern_type in ["continuous_increase", "continuous_decrease"]:
            output_fields = {}
            match_conditions = []
            
            # Ensure current value is not null for baseline comparison
            match_conditions.append({ "$ne": ["$value", None] })

            for i in range(1, window):
                output_fields[f"prevValue{i}"] = { "$shift": { "output": "$value", "by": -i } }
                match_conditions.append({ "$ne": [f"$prevValue{i}", None] })

            operator = "$gt" if pattern_type == "continuous_increase" else "$lt"

            match_conditions.append({ operator: ["$value", "$prevValue1"] })
            for i in range(1, window - 1):
                match_conditions.append({ operator: [f"$prevValue{i}", f"$prevValue{i+1}"] })

            return [
                {
                    "$setWindowFields": {
                        **base_window,
                        "output": output_fields
                    }
                },
                {
                    "$match": {
                        "$expr": {
                            "$and": match_conditions
                        }
                    }
                }
            ]
        
        if pattern_type == "critical_spike":
            # E.g. > 50% increase from previous test
            return [
                {
                    "$setWindowFields": {
                        **base_window,
                        "output": {
                            "prevValue": { "$shift": { "output": "$value", "by": -1 } }
                        }
                    }
                },
                {
                    "$match": {
                        "$expr": {
                            "$and": [
                                { "$ne": ["$prevValue", None] },
                                { "$gt": ["$prevValue", 0] }, # Prevent division by zero
                                { "$gt": [{ "$divide": [{ "$subtract": ["$value", "$prevValue"] }, "$prevValue"] }, 0.5] } # > 50% spike
                            ]
                        }
                    }
                }
            ]

        return []
