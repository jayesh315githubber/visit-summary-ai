import { Request, Response, NextFunction } from 'express';
import axios from 'axios';

export function errorHandler(
  err: unknown,
  _req: Request,
  res: Response,
  _next: NextFunction,
): void {
  console.error('[error]', err);

  // Axios error from Python service
  if (axios.isAxiosError(err)) {
    const status = err.response?.status || 502;
    const detail = err.response?.data?.detail || err.message;
    res.status(status).json({ error: detail });
    return;
  }

  // Generic error
  const message = err instanceof Error ? err.message : 'Internal server error';
  res.status(500).json({ error: message });
}
