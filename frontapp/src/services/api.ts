import axios, { AxiosError, AxiosResponse, InternalAxiosRequestConfig } from 'axios';

const API_BASE_URL = process.env.REACT_APP_API_URL || 'http://localhost:8000/api';

// Retry configuration
const MAX_RETRIES = 3;
const RETRY_DELAY = 1000; // 1 second
const RETRY_STATUS_CODES = [408, 429, 500, 502, 503, 504];

// Extended interface for our custom config properties
interface ExtendedAxiosRequestConfig extends InternalAxiosRequestConfig {
  _retryCount?: number;
  __isRetry?: boolean;
  metadata?: {
    startTime: Date;
  };
}

class ApiError extends Error {
  constructor(
    message: string,
    public status?: number,
    public code?: string,
    public response?: any
  ) {
    super(message);
    this.name = 'ApiError';
  }
}

const sleep = (ms: number) => new Promise(resolve => setTimeout(resolve, ms));

const shouldRetry = (error: AxiosError, retryCount: number) => {
  return (
    retryCount < MAX_RETRIES &&
    RETRY_STATUS_CODES.includes(error.response?.status || 0) &&
    !(error.config as ExtendedAxiosRequestConfig)?.__isRetry
  );
};

const createApiInstance = () => {
  const api = axios.create({
    baseURL: API_BASE_URL,
    headers: {
      'Content-Type': 'application/json',
    },
    timeout: 30000, // 30 seconds timeout
  });

  // Request interceptor
  api.interceptors.request.use(
    (config: InternalAxiosRequestConfig): ExtendedAxiosRequestConfig => {
      // Add request timestamp for debugging
      const extendedConfig = config as ExtendedAxiosRequestConfig;
      extendedConfig.metadata = { startTime: new Date() };
      
      return extendedConfig;
    },
    (error) => {
      return Promise.reject(new ApiError('Request setup failed', undefined, 'REQUEST_SETUP_ERROR'));
    }
  );

  // Response interceptor with retry logic
  api.interceptors.response.use(
    (response: AxiosResponse) => {
      // Log request duration for monitoring
      const endTime = new Date();
      const config = response.config as ExtendedAxiosRequestConfig;
      const duration = endTime.getTime() - (config.metadata?.startTime?.getTime() || 0);
      
      if (process.env.NODE_ENV === 'development') {
        console.log(`API Request to ${response.config.url} took ${duration}ms`);
      }
      
      return response;
    },
    async (error: AxiosError) => {
      const originalRequest = error.config as ExtendedAxiosRequestConfig;
      
      // Handle network errors and retries
      if (!error.response && shouldRetry(error, originalRequest?._retryCount || 0)) {
        if (originalRequest) {
          originalRequest._retryCount = (originalRequest._retryCount || 0) + 1;
          originalRequest.__isRetry = true;
          
          console.warn(`Retrying request to ${originalRequest.url} (attempt ${originalRequest._retryCount})`);
          
          await sleep(RETRY_DELAY * (originalRequest._retryCount || 1));
          
          return api(originalRequest);
        }
      }
      
      // Handle retryable server errors
      if (error.response && shouldRetry(error, originalRequest?._retryCount || 0)) {
        if (originalRequest) {
          originalRequest._retryCount = (originalRequest._retryCount || 0) + 1;
          originalRequest.__isRetry = true;
          
          console.warn(`Retrying request to ${originalRequest.url} due to server error ${error.response.status} (attempt ${originalRequest._retryCount})`);
          
          await sleep(RETRY_DELAY * (originalRequest._retryCount || 1));
          
          return api(originalRequest);
        }
      }
      
      // Handle rate limiting
      if (error.response?.status === 429) {
        const retryAfter = error.response.headers['retry-after'];
        const delay = retryAfter ? parseInt(retryAfter) * 1000 : RETRY_DELAY * 2;
        
        if (originalRequest && (originalRequest._retryCount || 0) < MAX_RETRIES) {
          originalRequest._retryCount = (originalRequest._retryCount || 0) + 1;
          originalRequest.__isRetry = true;
          
          console.warn(`Rate limited. Retrying after ${delay}ms (attempt ${originalRequest._retryCount})`);
          
          await sleep(delay);
          return api(originalRequest);
        }
      }
      
      // Create user-friendly error messages
      let errorMessage = 'An unexpected error occurred';
      let errorCode = 'UNKNOWN_ERROR';
      
      if (error.response) {
        // Server responded with error status
        const status = error.response.status;
        const data = error.response.data as any;
        
        switch (status) {
          case 400:
            errorMessage = data?.message || 'Invalid request data';
            errorCode = 'BAD_REQUEST';
            break;
          case 403:
            errorMessage = 'You do not have permission to perform this action';
            errorCode = 'FORBIDDEN';
            break;
          case 404:
            errorMessage = 'The requested resource was not found';
            errorCode = 'NOT_FOUND';
            break;
          case 422:
            errorMessage = data?.detail || 'Validation failed';
            errorCode = 'VALIDATION_ERROR';
            break;
          case 500:
            errorMessage = 'Server error. Please try again later';
            errorCode = 'SERVER_ERROR';
            break;
          case 502:
          case 503:
          case 504:
            errorMessage = 'Service temporarily unavailable. Please try again later';
            errorCode = 'SERVICE_UNAVAILABLE';
            break;
          default:
            errorMessage = data?.message || `Request failed with status ${status}`;
            errorCode = 'HTTP_ERROR';
        }
      } else if (error.request) {
        // Network error
        errorMessage = 'Network error. Please check your connection and try again';
        errorCode = 'NETWORK_ERROR';
      } else {
        // Other error
        errorMessage = error.message || 'An unexpected error occurred';
        errorCode = 'REQUEST_ERROR';
      }
      
      return Promise.reject(new ApiError(
        errorMessage,
        error.response?.status,
        errorCode,
        error.response?.data
      ));
    }
  );
  
  return api;
};

export const api = createApiInstance();

// Utility functions for common error scenarios
export const isNetworkError = (error: any): boolean => {
  return error instanceof ApiError && error.code === 'NETWORK_ERROR';
};

export const isValidationError = (error: any): boolean => {
  return error instanceof ApiError && error.code === 'VALIDATION_ERROR';
};

export const isServerError = (error: any): boolean => {
  return error instanceof ApiError && (
    error.code === 'SERVER_ERROR' || 
    error.code === 'SERVICE_UNAVAILABLE'
  );
};

// Export ApiError class for use in components
export { ApiError };

export default api;
