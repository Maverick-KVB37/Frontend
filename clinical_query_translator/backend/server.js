const express = require('express');
const connectDB = require('./db_connection');
const { routes } = require('./index');

const app = express();
app.use(express.json());

// Mount the clinical query translator routes
app.use('/analytics', routes);

const PORT = process.env.PORT || 3000;

// Connect to MongoDB and start the server
connectDB().then(() => {
  app.listen(PORT, () => {
    console.log(`[Server] Clinical Query Translator running on port ${PORT}`);
  });
});
