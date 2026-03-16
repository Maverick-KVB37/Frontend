# Clinical Query Translator

A full-stack architecture for translating high-level clinical lab queries into optimized MongoDB aggregation pipelines.

## Project Structure

```
clinical_query_translator/
├── backend/                  # Node.js + Express API
│   ├── api_routes.js         # REST endpoints
│   ├── cohort_builder.js     # Combination query logic
│   ├── db_connection.js      # Mongoose connection
│   ├── index.js              # Module exports
│   ├── models/               # Mongoose Schemas (Patient, LabResult, etc)
│   ├── mongo_query_generator.js # Assembles the final pipeline
│   ├── pattern_engine.js     # $shift sequence logic
│   ├── query_parser.js       # Input JSON validation
│   ├── server.js             # Express start script
│   └── trend_engine.js       # $setWindowFields mathematical trends
├── database/
│   └── sample_data.json      # Mock lab results to import
└── frontend/
    └── streamlit_app.py      # Python UI to interact with the API
```

## Running the System

You will need three separate terminal windows to run all components of this architecture.

### 1. Start MongoDB
Ensure MongoDB is running locally on the default port (`27017`).
```bash
# On Linux using systemd
sudo systemctl start mongod

# Or using Docker
docker run -d -p 27017:27017 --name clinical-mongo mongo
```

### 2. Seed the Database (Optional)
Import the sample data into your local MongoDB to test the queries.
```bash
mongoimport --db clinical_db --collection lab_results --file database/sample_data.json --jsonArray
```

### 3. Start the Node.js Backend
Navigate to the `backend` directory, install dependencies if you haven't, and start the API.
```bash
cd clinical_query_translator/backend
npm install
npm start
```

### 4. Start the Streamlit Frontend
Navigate to the `frontend` directory and run the Streamlit app.
```bash
cd clinical_query_translator/frontend
pip install streamlit requests pandas plotly
streamlit run streamlit_app.py
```
