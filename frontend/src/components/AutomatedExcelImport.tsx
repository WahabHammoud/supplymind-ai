import React, { useState, useCallback, useEffect } from 'react';
import { Upload, FileSpreadsheet, AlertCircle, CheckCircle, XCircle, RefreshCw, Brain, TrendingUp, Shield, Clock, Activity } from 'lucide-react';

interface AutomationTask {
  task_id: string;
  status: string;
  progress: number;
  message: string;
  file_name: string;
  file_size: number;
  options: {
    auto_analyze: boolean;
    detect_anomalies: boolean;
    generate_forecasts: boolean;
  };
  started_at: string;
  results?: {
    imported: {
      inventory: number;
      orders: number;
      risk_analytics: number;
    };
    ai_results: {
      data_analysis: any;
      anomaly_detection: any;
      forecasts: any;
    };
    processed_sheets: string[];
    completed_at: string;
  };
  errors: string[];
}

const AutomatedExcelImport: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [currentTask, setCurrentTask] = useState<AutomationTask | null>(null);
  const [tasks, setTasks] = useState<AutomationTask[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [options, setOptions] = useState({
    auto_analyze: true,
    detect_anomalies: true,
    generate_forecasts: true
  });

  const fetchTasks = useCallback(async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/automation/tasks/');
      const data = await response.json();
      setTasks(data.tasks || []);
    } catch (err) {
      console.error('Failed to fetch tasks:', err);
    }
  }, []);

  const fetchTaskStatus = useCallback(async (taskId: string) => {
    try {
      const response = await fetch(`http://127.0.0.1:8000/api/automation/status/${taskId}/`);
      const data = await response.json();
      return data;
    } catch (err) {
      console.error('Failed to fetch task status:', err);
      return null;
    }
  }, []);

  useEffect(() => {
    fetchTasks();
    
    // Poll for task updates if there's an active task
    if (currentTask && (currentTask.status === 'queued' || currentTask.status === 'processing')) {
      const interval = setInterval(async () => {
        const updatedTask = await fetchTaskStatus(currentTask.task_id);
        if (updatedTask) {
          setCurrentTask(updatedTask);
          if (updatedTask.status === 'completed' || updatedTask.status === 'error') {
            setUploading(false);
            clearInterval(interval);
            fetchTasks(); // Refresh task list
          }
        }
      }, 2000); // Poll every 2 seconds
      
      return () => clearInterval(interval);
    }
  }, [currentTask, fetchTaskStatus, fetchTasks]);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile) {
      // Validate file type
      if (!selectedFile.name.match(/\.(xlsx|xls)$/)) {
        setError('Please select an Excel file (.xlsx or .xls)');
        return;
      }
      
      // Validate file size (50MB max for automated processing)
      if (selectedFile.size > 50 * 1024 * 1024) {
        setError('File size must be less than 50MB for automated processing');
        return;
      }
      
      setFile(selectedFile);
      setError(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setUploading(true);
    setError(null);
    setCurrentTask(null);

    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('auto_analyze', options.auto_analyze.toString());
      formData.append('detect_anomalies', options.detect_anomalies.toString());
      formData.append('generate_forecasts', options.generate_forecasts.toString());

      const response = await fetch('http://127.0.0.1:8000/api/automation/import-excel/', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (response.ok) {
        setCurrentTask({
          task_id: result.task_id,
          status: result.status,
          progress: 0,
          message: result.message,
          file_name: file.name,
          file_size: file.size,
          options: options,
          started_at: new Date().toISOString(),
          errors: []
        });
        setFile(null);
      } else {
        setError(result.error || 'Upload failed');
        setUploading(false);
      }
    } catch (err) {
      setError('Network error. Please try again.');
      setUploading(false);
      console.error('Upload error:', err);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'completed':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'processing':
        return <RefreshCw className="w-5 h-5 text-blue-500 animate-spin" />;
      case 'queued':
        return <Clock className="w-5 h-5 text-yellow-500" />;
      case 'error':
        return <XCircle className="w-5 h-5 text-red-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'completed':
        return 'text-green-600 bg-green-50 border-green-200';
      case 'processing':
        return 'text-blue-600 bg-blue-50 border-blue-200';
      case 'queued':
        return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'error':
        return 'text-red-600 bg-red-50 border-red-200';
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes === 0) return '0 Bytes';
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    return parseFloat((bytes / Math.pow(k, i)).toFixed(2)) + ' ' + sizes[i];
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Automated Excel Import</h2>
          <p className="text-gray-500 mt-1">
            Advanced AI-powered processing for large Excel files with anomaly detection and forecasting
          </p>
        </div>
        <button
          onClick={fetchTasks}
          className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-gray-900 transition-colors"
          title="Refresh tasks"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Current Task Progress */}
      {currentTask && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center gap-3 mb-4">
            {getStatusIcon(currentTask.status)}
            <h3 className="text-lg font-semibold text-gray-900">Processing: {currentTask.file_name}</h3>
            <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(currentTask.status)}`}>
              {currentTask.status.toUpperCase()}
            </span>
          </div>
          
          {/* Progress Bar */}
          <div className="mb-4">
            <div className="flex justify-between text-sm text-gray-600 mb-2">
              <span>{currentTask.message}</span>
              <span>{currentTask.progress}%</span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-2">
              <div 
                className="bg-blue-600 h-2 rounded-full transition-all duration-300"
                style={{ width: `${currentTask.progress}%` }}
              />
            </div>
          </div>
          
          {/* Task Details */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 text-sm">
            <div>
              <span className="text-gray-500">File Size:</span>
              <span className="ml-2 font-medium">{formatFileSize(currentTask.file_size)}</span>
            </div>
            <div>
              <span className="text-gray-500">Started:</span>
              <span className="ml-2 font-medium">
                {new Date(currentTask.started_at).toLocaleTimeString()}
              </span>
            </div>
            <div>
              <span className="text-gray-500">Task ID:</span>
              <span className="ml-2 font-mono text-xs">{currentTask.task_id.slice(0, 8)}...</span>
            </div>
          </div>
          
          {/* AI Options */}
          <div className="mt-4 flex flex-wrap gap-2">
            {options.auto_analyze && (
              <span className="px-2 py-1 bg-purple-100 text-purple-700 rounded-full text-xs flex items-center gap-1">
                <Brain className="w-3 h-3" />
                Data Analysis
              </span>
            )}
            {options.detect_anomalies && (
              <span className="px-2 py-1 bg-orange-100 text-orange-700 rounded-full text-xs flex items-center gap-1">
                <Shield className="w-3 h-3" />
                Anomaly Detection
              </span>
            )}
            {options.generate_forecasts && (
              <span className="px-2 py-1 bg-green-100 text-green-700 rounded-full text-xs flex items-center gap-1">
                <TrendingUp className="w-3 h-3" />
                Forecasting
              </span>
            )}
          </div>
        </div>
      )}

      {/* Upload Section */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Upload Excel File for AI Processing</h3>
        
        {/* AI Options */}
        <div className="mb-6 p-4 bg-gray-50 rounded-lg">
          <h4 className="font-medium text-gray-900 mb-3 flex items-center gap-2">
            <Brain className="w-4 h-4" />
            AI Processing Options
          </h4>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={options.auto_analyze}
                onChange={(e) => setOptions({...options, auto_analyze: e.target.checked})}
                className="rounded text-blue-600"
              />
              <span className="text-sm">Auto Data Analysis</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={options.detect_anomalies}
                onChange={(e) => setOptions({...options, detect_anomalies: e.target.checked})}
                className="rounded text-blue-600"
              />
              <span className="text-sm">Anomaly Detection</span>
            </label>
            <label className="flex items-center gap-2 cursor-pointer">
              <input
                type="checkbox"
                checked={options.generate_forecasts}
                onChange={(e) => setOptions({...options, generate_forecasts: e.target.checked})}
                className="rounded text-blue-600"
              />
              <span className="text-sm">Demand Forecasting</span>
            </label>
          </div>
        </div>
        
        {/* File Upload Area */}
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-gray-400 transition-colors">
          <FileSpreadsheet className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <div className="space-y-2">
            <p className="text-gray-600">
              Drop your large Excel file here, or{' '}
              <label className="text-blue-600 hover:text-blue-700 cursor-pointer">
                browse
                <input
                  type="file"
                  accept=".xlsx,.xls"
                  onChange={handleFileChange}
                  className="hidden"
                  disabled={uploading}
                />
              </label>
            </p>
            <p className="text-sm text-gray-500">
              Supports .xlsx and .xls files (max 50MB for automated processing)
            </p>
          </div>
        </div>

        {/* Selected File Info */}
        {file && (
          <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
            <div className="flex items-center justify-between">
              <div className="flex items-center gap-3">
                <FileSpreadsheet className="w-5 h-5 text-blue-600" />
                <div>
                  <div className="font-medium text-blue-900">{file.name}</div>
                  <div className="text-sm text-blue-600">
                    {formatFileSize(file.size)}
                  </div>
                </div>
              </div>
              <button
                onClick={() => {
                  setFile(null);
                  setError(null);
                }}
                className="text-blue-600 hover:text-blue-700"
                disabled={uploading}
              >
                Remove
              </button>
            </div>
          </div>
        )}

        {/* Upload Button */}
        <div className="mt-4">
          <button
            onClick={handleUpload}
            disabled={!file || uploading}
            className="w-full px-4 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 disabled:bg-gray-400 disabled:cursor-not-allowed transition-colors flex items-center justify-center gap-2"
          >
            {uploading ? (
              <>
                <RefreshCw className="w-5 h-5 animate-spin" />
                Processing with AI...
              </>
            ) : (
              <>
                <Brain className="w-5 h-5" />
                Start Automated Processing
              </>
            )}
          </button>
        </div>

        {/* Error Message */}
        {error && (
          <div className="mt-4 p-4 bg-red-50 rounded-lg border border-red-200">
            <div className="flex items-center gap-3">
              <XCircle className="w-5 h-5 text-red-600" />
              <div className="text-red-800">{error}</div>
            </div>
          </div>
        )}
      </div>

      {/* Task Results */}
      {currentTask && currentTask.status === 'completed' && currentTask.results && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4 flex items-center gap-2">
            <CheckCircle className="w-5 h-5 text-green-600" />
            AI Processing Results
          </h3>
          
          {/* Import Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="text-center p-4 bg-green-50 rounded-lg border border-green-200">
              <div className="text-2xl font-bold text-green-600">
                {currentTask.results.imported.inventory}
              </div>
              <div className="text-sm text-green-700">Inventory Items</div>
            </div>
            <div className="text-center p-4 bg-purple-50 rounded-lg border border-purple-200">
              <div className="text-2xl font-bold text-purple-600">
                {currentTask.results.imported.orders}
              </div>
              <div className="text-sm text-purple-700">Orders</div>
            </div>
            <div className="text-center p-4 bg-orange-50 rounded-lg border border-orange-200">
              <div className="text-2xl font-bold text-orange-600">
                {currentTask.results.imported.risk_analytics}
              </div>
              <div className="text-sm text-orange-700">Risk Analytics</div>
            </div>
          </div>
          
          {/* AI Results */}
          {options.auto_analyze && currentTask.results.ai_results.data_analysis && (
            <div className="mb-6">
              <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                <Activity className="w-4 h-4" />
                Data Analysis Results
              </h4>
              <div className="bg-gray-50 rounded-lg p-4">
                <pre className="text-sm text-gray-700 overflow-x-auto">
                  {JSON.stringify(currentTask.results.ai_results.data_analysis, null, 2)}
                </pre>
              </div>
            </div>
          )}
          
          {options.detect_anomalies && currentTask.results.ai_results.anomaly_detection && (
            <div className="mb-6">
              <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                <Shield className="w-4 h-4" />
                Anomaly Detection Results
              </h4>
              <div className="bg-orange-50 rounded-lg p-4">
                <pre className="text-sm text-gray-700 overflow-x-auto">
                  {JSON.stringify(currentTask.results.ai_results.anomaly_detection, null, 2)}
                </pre>
              </div>
            </div>
          )}
          
          {options.generate_forecasts && currentTask.results.ai_results.forecasts && (
            <div className="mb-6">
              <h4 className="font-medium text-gray-900 mb-2 flex items-center gap-2">
                <TrendingUp className="w-4 h-4" />
                Demand Forecasting Results
              </h4>
              <div className="bg-green-50 rounded-lg p-4">
                <pre className="text-sm text-gray-700 overflow-x-auto">
                  {JSON.stringify(currentTask.results.ai_results.forecasts, null, 2)}
                </pre>
              </div>
            </div>
          )}
        </div>
      )}

      {/* Recent Tasks */}
      {tasks.length > 0 && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Recent Automated Tasks</h3>
          <div className="space-y-3">
            {tasks.slice(0, 5).map((task) => (
              <div key={task.task_id} className="flex items-center justify-between p-3 bg-gray-50 rounded-lg">
                <div className="flex items-center gap-3">
                  {getStatusIcon(task.status)}
                  <div>
                    <div className="font-medium text-gray-900">{task.file_name}</div>
                    <div className="text-sm text-gray-500">
                      {new Date(task.started_at).toLocaleString()}
                    </div>
                  </div>
                </div>
                <div className="flex items-center gap-2">
                  <span className={`px-2 py-1 rounded-full text-xs font-medium border ${getStatusColor(task.status)}`}>
                    {task.status}
                  </span>
                  {task.progress > 0 && task.status === 'processing' && (
                    <span className="text-sm text-gray-600">{task.progress}%</span>
                  )}
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Instructions */}
      <div className="bg-blue-50 rounded-lg border border-blue-200 p-6">
        <h3 className="text-lg font-semibold text-blue-900 mb-3 flex items-center gap-2">
          <Brain className="w-5 h-5" />
          AI-Powered Automated Processing
        </h3>
        <div className="space-y-2 text-blue-800">
          <p>• <strong>Large File Support:</strong> Process Excel files up to 50MB automatically</p>
          <p>• <strong>Asynchronous Processing:</strong> Files are processed in the background with real-time progress updates</p>
          <p>• <strong>AI Data Analysis:</strong> Comprehensive statistical analysis and data quality assessment</p>
          <p>• <strong>Anomaly Detection:</strong> Automatic identification of outliers, unusual patterns, and potential issues</p>
          <p>• <strong>Demand Forecasting:</strong> Generate predictions based on historical data trends</p>
          <p>• <strong>Historical Tracking:</strong> All imported data is stored for future AI model training</p>
        </div>
      </div>
    </div>
  );
};

export default AutomatedExcelImport;
