class QueryParser:
    @staticmethod
    def parse(query: dict) -> dict:
        if not query or not isinstance(query, dict):
            raise ValueError("Invalid query format. Expected a JSON object.")
        
        query_type = query.get("query_type")
        conditions = query.get("conditions", [])

        valid_types = ["value", "trend", "pattern", "combination"]
        if query_type not in valid_types:
            raise ValueError(f"Invalid query_type. Must be one of: {', '.join(valid_types)}")

        if not isinstance(conditions, list) or len(conditions) == 0:
            raise ValueError("Conditions must be a non-empty list.")

        # AST Structure
        ast = {
            "type": query_type,
            "nodes": []
        }

        for index, cond in enumerate(conditions):
            # Common validation
            if "test_code" not in cond:
                raise ValueError(f"Condition at index {index} is missing test_code.")
            
            cond_type = cond.get("type")
            if cond_type not in ["value", "trend", "pattern"]:
                raise ValueError(f"Condition at index {index} has invalid or missing 'type'.")

            # Specific validation based on condition type
            if cond_type == "value":
                if "operator" not in cond or "value" not in cond:
                    raise ValueError(f"Value condition at index {index} must have operator and value.")
            elif cond_type == "trend":
                if "trend_type" not in cond or "window" not in cond:
                    raise ValueError(f"Trend condition at index {index} must have trend_type and window.")
            elif cond_type == "pattern":
                if "pattern_type" not in cond:
                    raise ValueError(f"Pattern condition at index {index} must have pattern_type.")

            # Normalize test_code to uppercase for consistency
            normalized_cond = cond.copy()
            normalized_cond["test_code"] = cond["test_code"].upper()
            ast["nodes"].append(normalized_cond)

        return ast
