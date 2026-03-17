class TrendEngine:
    @staticmethod
    def generate_stages(condition: dict) -> list:
        test_code = condition.get("test_code")
        trend_type = condition.get("trend_type")
        window = condition.get("window")
        
        # Base window field partitioning by patient and sorting by time
        base_window = {
            "partitionBy": "$patient_id",
            "sortBy": { "timestamp_date": 1 }
        }
        
        date_conversion_stage = {
            "$set": {
                "timestamp_date": { "$toDate": "$timestamp" }
            }
        }

        if trend_type == "moving_average":
            return [
                date_conversion_stage,
                {
                    "$setWindowFields": {
                        **base_window,
                        "output": {
                            f"{test_code}_moving_avg_{window}": {
                                "$avg": "$value",
                                "window": {
                                    "documents": [-(window - 1), "current"]
                                }
                            }
                        }
                    }
                }
            ]

        if trend_type == "rate_of_change":
            return [
                date_conversion_stage,
                {
                    "$setWindowFields": {
                        **base_window,
                        "output": {
                            f"{test_code}_rate_of_change": {
                                "$derivative": {
                                    "input": "$value",
                                    "unit": "day" # Calculates the change per day
                                },
                                "window": {
                                    "documents": [-(window - 1), "current"]
                                }
                            }
                        }
                    }
                }
            ]

        # Return empty list if the trend_type is not handled here
        return []
