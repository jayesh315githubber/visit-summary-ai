import { Router, Request, Response, NextFunction } from 'express';
import axios from 'axios';

export const summaryRouter = Router();

const PYTHON_SERVICE_URL = process.env.PYTHON_SERVICE_URL || 'http://localhost:8000';

/**
 * POST /api/summarize
 *
 * Receives request from React frontend, forwards to Python FastAPI service,
 * returns the SOAP note response.
 *
 * This mirrors EverBetter's api-gateway pattern:
 *   React → Node.js (this file) → Python service (LangGraph)
 */
summaryRouter.post('/summarize', async (req: Request, res: Response, next: NextFunction) => {
  try {
    const { patient_id, transcript, user_message, session_id } = req.body;

    // Basic validation
    if (!patient_id) {
      res.status(400).json({ error: 'patient_id is required' });
      return;
    }
    if (!transcript || !transcript.trim()) {
      res.status(400).json({ error: 'transcript is required and cannot be empty' });
      return;
    }

    console.log(`[summary] forwarding to Python service | patient=${patient_id}`);

    // Forward to Python LangGraph service
    const response = await axios.post(
      `${PYTHON_SERVICE_URL}/summarize`,
      { patient_id, transcript, user_message, session_id },
      { timeout: 120_000 }, // 2-minute timeout for LLM processing
    );

    res.json(response.data);
  } catch (error) {
    next(error);
  }
});

/**
 * GET /api/health/python
 * Proxy health check to the Python service.
 */
summaryRouter.get('/health/python', async (_req: Request, res: Response, next: NextFunction) => {
  try {
    const response = await axios.get(`${PYTHON_SERVICE_URL}/health`, { timeout: 5000 });
    res.json(response.data);
  } catch (error) {
    next(error);
  }
});
