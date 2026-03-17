from trend_engine import TrendEngine
from pattern_engine import PatternEngine
from cohort_builder import CohortBuilder

class MongoQueryGenerator:
    @staticmethod
    def generate_pipeline(ast: dict) -> list:
        ast_type = ast.get("type")
        nodes = ast.get("nodes", [])
        pipeline = []

        def map_operator(op):
            ops = { ">": "$gt", "<": "$lt", ">=": "$gte", "<=": "$lte", "=": "$eq" }
            return ops.get(op, op)

        if ast_type == "combination":
            return CohortBuilder.generate_stages(nodes)

        condition = nodes[0]
        
        # Always start with a $match on the test_code to limit working set
        pipeline.append({ "$match": { "test_code": condition.get("test_code") } })

        if ast_type == "value":
            pipeline.append({
                "$match": {
                    "value": { map_operator(condition.get("operator")): condition.get("value") }
                }
            })
            pipeline.append({ "$group": { "_id": "$patient_id" } })
            
        elif ast_type == "trend":
            pipeline.extend(TrendEngine.generate_stages(condition))
            pipeline.append({ "$group": { "_id": "$patient_id" } })
            
        elif ast_type == "pattern":
            pipeline.extend(PatternEngine.generate_stages(condition))
            pipeline.append({ "$group": { "_id": "$patient_id" } })

        return pipeline
