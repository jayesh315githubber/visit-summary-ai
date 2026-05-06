import express from 'express';
import cors from 'cors';
import dotenv from 'dotenv';
import { summaryRouter } from './routes/summary';
import { errorHandler } from './middleware/errorHandler';

dotenv.config();

const app = express();
const PORT = process.env.PORT || 3001;

app.use(cors({ origin: 'http://localhost:5173' })); // React Vite dev server
app.use(express.json());

// Health check
app.get('/health', (_req, res) => {
  res.json({ status: 'ok', service: 'node-backend', version: '1.0.0' });
});

// Routes
app.use('/api', summaryRouter);

// Global error handler
app.use(errorHandler);

app.listen(PORT, () => {
  console.log(`Node.js backend running on http://localhost:${PORT}`);
  console.log(`Python service URL: ${process.env.PYTHON_SERVICE_URL}`);
});
