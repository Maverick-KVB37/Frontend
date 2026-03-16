/**
 * db_connection.js
 * Manages the MongoDB connection for the Clinical Query Translator backend
 */
const mongoose = require('mongoose');

const connectDB = async () => {
  const MONGO_URI = process.env.MONGO_URI || 'mongodb://localhost:27017/clinical_db';
  
  try {
    const conn = await mongoose.connect(MONGO_URI);
    console.log(`[MongoDB] Connected safely to: ${conn.connection.host}`);
    return conn;
  } catch (error) {
    console.error('[MongoDB] Connection failed:', error.message);
    process.exit(1);
  }
};

module.exports = connectDB;
