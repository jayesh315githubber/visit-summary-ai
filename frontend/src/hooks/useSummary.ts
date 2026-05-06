import { useState } from 'react';
import { SummaryRequest, SummaryResponse, GraphStep } from '../types';

const INITIAL_STEPS: GraphStep[] = [
  { label: 'Validating input', status: 'idle' },
  { label: 'Detecting intent', status: 'idle' },
  { label: 'Extracting medical entities', status: 'idle' },
  { label: 'Fetching patient data', status: 'idle' },
  { label: 'Generating SOAP note', status: 'idle' },
  { label: 'Validating output', status: 'idle' },
];

export function useSummary() {
  const [result, setResult] = useState<SummaryResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [steps, setSteps] = useState<GraphStep[]>(INITIAL_STEPS);

  const updateStep = (index: number, status: GraphStep['status']) => {
    setSteps(prev => prev.map((s, i) => (i === index ? { ...s, status } : s)));
  };

  const generate = async (request: SummaryRequest) => {
    setLoading(true);
    setError(null);
    setResult(null);
    setSteps(INITIAL_STEPS.map(s => ({ ...s, status: 'idle' })));

    // Simulate step-by-step progress during the LLM call
    const stepTimings = [500, 1500, 3000, 4500, 6000, 8000];
    stepTimings.forEach((delay, i) => {
      setTimeout(() => {
        updateStep(i, 'running');
        if (i > 0) updateStep(i - 1, 'done');
      }, delay);
    });

    try {
      const response = await fetch('/api/summarize', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(request),
      });

      if (!response.ok) {
        const err = await response.json();
        throw new Error(err.error || 'Request failed');
      }

      const data: SummaryResponse = await response.json();

      // Mark all steps done
      setSteps(INITIAL_STEPS.map(s => ({ ...s, status: 'done' })));
      setResult(data);
    } catch (err) {
      setSteps(prev => prev.map(s => s.status === 'running' ? { ...s, status: 'error' } : s));
      setError(err instanceof Error ? err.message : 'Unknown error');
    } finally {
      setLoading(false);
    }
  };

  return { result, loading, error, steps, generate };
}
