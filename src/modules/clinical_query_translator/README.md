# Clinical Query Translator

A full-stack architecture for translating high-level clinical lab queries into optimized MongoDB aggregation pipelines.

## Project Structure

```
clinical_query_translator/
├── backend/                  # Python Query Translation Logic
│   ├── db_connection.py      # PyMongo connection
│   ├── cohort_builder.py     # Combination query logic
│   ├── mongo_query_generator.py # Assembles the final pipeline
│   ├── pattern_engine.py     # $shift sequence logic
│   ├── query_parser.py       # Input JSON validation
│   └── trend_engine.py       # $setWindowFields mathematical trends
├── database/
│   └── sample_data.json      # Mock lab results to import
└── frontend/
    └── streamlit_app.py      # Streamlit UI
```

## Running the System

You can run the entire system (MongoDB, Python dependencies, and the Streamlit app) simply by executing the provided launch script in your terminal:

```bash
chmod +x run.sh
./run.sh
```

*(Note: The script may ask for your `sudo` password to verify the MongoDB background service is running).*
