import axios, { AxiosInstance } from 'axios';

// --- Type Definitions ---

/**
 * The sources used for a grounding check.
 */
export interface Source {
  id: string;
  text: string;
}

/**
 * The parameters for submitting an evaluation.
 */
export interface EvaluationParams {
  prompt: string;
  response: string;
  model_name: string;
  domain: string;
  context?: {
    latency_ms?: number;
    sources?: Source[];
  };
}

/**
 * The initial response after submitting an evaluation.
 */
export interface EvaluationSubmissionResponse {
  run_id: string;
  status: 'pending' | 'completed';
}

/**
 * A single metric from an evaluation result.
 */
export interface MetricResult {
  metric_name: string;
  score: number;
  passed: boolean;
}

/**
 * The full result of a completed evaluation.
 */
export interface EvaluationResult {
  run_id: string;
  status: 'completed';
  prompt: string;
  response: string;
  metrics: MetricResult[];
}

/**
 * The result of a drift check.
 */
export interface DriftCheckResult {
  drift_detected: boolean;
  z_score: number;
}


// --- CevalClient Class ---

/**
 * A TypeScript client for interacting with the CEval REST API.
 */
export class CevalClient {
  private apiClient: AxiosInstance;

  /**
   * Creates a new CevalClient.
   * @param baseURL The base URL of the CEval server (e.g., http://localhost:8000)
   */
  constructor(baseURL: string) {
    this.apiClient = axios.create({
      baseURL,
      headers: {
        'Content-Type': 'application/json',
      },
    });
  }

  /**
   * Submits a new evaluation to the CEval server.
   * @param params The parameters for the evaluation.
   * @returns The initial submission response with a run_id.
   */
  async evaluate(params: EvaluationParams): Promise<EvaluationSubmissionResponse> {
    try {
      const response = await this.apiClient.post<EvaluationSubmissionResponse>('/api/v1/evaluate', params);
      return response.data;
    } catch (error) {
      console.error('Failed to submit evaluation:', error);
      throw error;
    }
  }

  /**
   * Retrieves the results of a specific evaluation run.
   * @param runId The ID of the evaluation run (obtained from the evaluate method).
   * @returns The full evaluation result.
   */
  async getEvaluationResult(runId: string): Promise<EvaluationResult> {
    try {
      const response = await this.apiClient.get<EvaluationResult>(`/api/v1/evaluate/${runId}`);
      return response.data;
    } catch (error) {
      console.error(`Failed to get results for run ${runId}:`, error);
      throw error;
    }
  }

  /**
   * Checks for statistical drift in a given metric.
   * @param metricName The name of the metric to check (e.g., 'hallucination_score').
   * @param windowHours The lookback window in hours.
   * @returns The result of the drift check.
   */
  async checkDrift(metricName: string, windowHours: number): Promise<DriftCheckResult> {
    try {
      const response = await this.apiClient.get<DriftCheckResult>('/api/v1/metrics/drift', {
        params: { metric_name: metricName, window_hours: windowHours },
      });
      return response.data;
    } catch (error) {
      console.error(`Failed to check drift for metric ${metricName}:`, error);
      throw error;
    }
  }
}
