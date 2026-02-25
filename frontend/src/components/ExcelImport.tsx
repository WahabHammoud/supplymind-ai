import React, { useState, useCallback } from 'react';
import { Upload, FileSpreadsheet, AlertCircle, CheckCircle, XCircle, RefreshCw } from 'lucide-react';

interface ImportResult {
  status: string;
  imported: {
    inventory: number;
    orders: number;
    risk_analytics: number;
  };
  errors: string[];
  processed_sheets: string[];
}

interface ImportStatus {
  status: string;
  total_imports: number;
  last_import: string | null;
  collection_counts: {
    inventory: number;
    orders: number;
    risk_analytics: number;
  };
}

const ExcelImport: React.FC = () => {
  const [file, setFile] = useState<File | null>(null);
  const [uploading, setUploading] = useState(false);
  const [importResult, setImportResult] = useState<ImportResult | null>(null);
  const [importStatus, setImportStatus] = useState<ImportStatus | null>(null);
  const [error, setError] = useState<string | null>(null);

  const fetchImportStatus = useCallback(async () => {
    try {
      const response = await fetch('http://127.0.0.1:8000/api/import/status/');
      const data = await response.json();
      setImportStatus(data);
    } catch (err) {
      console.error('Failed to fetch import status:', err);
    }
  }, []);

  React.useEffect(() => {
    fetchImportStatus();
  }, [fetchImportStatus]);

  const handleFileChange = (event: React.ChangeEvent<HTMLInputElement>) => {
    const selectedFile = event.target.files?.[0];
    if (selectedFile) {
      // Validate file type
      if (!selectedFile.name.match(/\.(xlsx|xls)$/)) {
        setError('Please select an Excel file (.xlsx or .xls)');
        return;
      }
      
      // Validate file size (10MB max)
      if (selectedFile.size > 10 * 1024 * 1024) {
        setError('File size must be less than 10MB');
        return;
      }
      
      setFile(selectedFile);
      setError(null);
      setImportResult(null);
    }
  };

  const handleUpload = async () => {
    if (!file) {
      setError('Please select a file first');
      return;
    }

    setUploading(true);
    setError(null);
    setImportResult(null);

    try {
      const formData = new FormData();
      formData.append('file', file);

      const response = await fetch('http://127.0.0.1:8000/api/import/excel/', {
        method: 'POST',
        body: formData,
      });

      const result = await response.json();

      if (response.ok) {
        setImportResult(result);
        // Refresh import status after successful upload
        setTimeout(fetchImportStatus, 1000);
      } else {
        setError(result.error || 'Upload failed');
      }
    } catch (err) {
      setError('Network error. Please try again.');
      console.error('Upload error:', err);
    } finally {
      setUploading(false);
    }
  };

  const getStatusIcon = (status: string) => {
    switch (status) {
      case 'success':
        return <CheckCircle className="w-5 h-5 text-green-500" />;
      case 'partial_success':
        return <AlertCircle className="w-5 h-5 text-yellow-500" />;
      case 'error':
        return <XCircle className="w-5 h-5 text-red-500" />;
      default:
        return <AlertCircle className="w-5 h-5 text-gray-500" />;
    }
  };

  const getStatusColor = (status: string) => {
    switch (status) {
      case 'success':
        return 'text-green-600 bg-green-50 border-green-200';
      case 'partial_success':
        return 'text-yellow-600 bg-yellow-50 border-yellow-200';
      case 'error':
        return 'text-red-600 bg-red-50 border-red-200';
      default:
        return 'text-gray-600 bg-gray-50 border-gray-200';
    }
  };

  return (
    <div className="space-y-6">
      {/* Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-2xl font-bold text-gray-900">Excel Import</h2>
          <p className="text-gray-500 mt-1">
            Import inventory, orders, and risk analytics data from Excel files
          </p>
        </div>
        <button
          onClick={fetchImportStatus}
          className="flex items-center gap-2 px-4 py-2 text-gray-600 hover:text-gray-900 transition-colors"
          title="Refresh status"
        >
          <RefreshCw className="w-4 h-4" />
          Refresh
        </button>
      </div>

      {/* Import Status Card */}
      {importStatus && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <h3 className="text-lg font-semibold text-gray-900 mb-4">Import Status</h3>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="text-center">
              <div className="text-3xl font-bold text-blue-600">{importStatus.total_imports}</div>
              <div className="text-sm text-gray-500">Total Imports</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-green-600">{importStatus.collection_counts.inventory}</div>
              <div className="text-sm text-gray-500">Inventory Items</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-purple-600">{importStatus.collection_counts.orders}</div>
              <div className="text-sm text-gray-500">Orders</div>
            </div>
            <div className="text-center">
              <div className="text-3xl font-bold text-orange-600">{importStatus.collection_counts.risk_analytics}</div>
              <div className="text-sm text-gray-500">Risk Analytics</div>
            </div>
          </div>
          {importStatus.last_import && (
            <div className="mt-4 text-sm text-gray-500">
              Last import: {new Date(importStatus.last_import).toLocaleString()}
            </div>
          )}
        </div>
      )}

      {/* Upload Section */}
      <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
        <h3 className="text-lg font-semibold text-gray-900 mb-4">Upload Excel File</h3>
        
        {/* File Upload Area */}
        <div className="border-2 border-dashed border-gray-300 rounded-lg p-8 text-center hover:border-gray-400 transition-colors">
          <FileSpreadsheet className="w-12 h-12 text-gray-400 mx-auto mb-4" />
          <div className="space-y-2">
            <p className="text-gray-600">
              Drop your Excel file here, or{' '}
              <label className="text-blue-600 hover:text-blue-700 cursor-pointer">
                browse
                <input
                  type="file"
                  accept=".xlsx,.xls"
                  onChange={handleFileChange}
                  className="hidden"
                />
              </label>
            </p>
            <p className="text-sm text-gray-500">
              Supports .xlsx and .xls files (max 10MB)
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
                    {(file.size / 1024 / 1024).toFixed(2)} MB
                  </div>
                </div>
              </div>
              <button
                onClick={() => {
                  setFile(null);
                  setError(null);
                  setImportResult(null);
                }}
                className="text-blue-600 hover:text-blue-700"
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
                Uploading and Processing...
              </>
            ) : (
              <>
                <Upload className="w-5 h-5" />
                Upload and Import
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

      {/* Import Results */}
      {importResult && (
        <div className="bg-white rounded-lg shadow-sm border border-gray-200 p-6">
          <div className="flex items-center gap-3 mb-4">
            {getStatusIcon(importResult.status)}
            <h3 className="text-lg font-semibold text-gray-900">Import Results</h3>
            <span className={`px-3 py-1 rounded-full text-sm font-medium border ${getStatusColor(importResult.status)}`}>
              {importResult.status.replace('_', ' ').toUpperCase()}
            </span>
          </div>

          {/* Import Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="text-center p-4 bg-green-50 rounded-lg border border-green-200">
              <div className="text-2xl font-bold text-green-600">{importResult.imported.inventory}</div>
              <div className="text-sm text-green-700">Inventory Items</div>
            </div>
            <div className="text-center p-4 bg-purple-50 rounded-lg border border-purple-200">
              <div className="text-2xl font-bold text-purple-600">{importResult.imported.orders}</div>
              <div className="text-sm text-purple-700">Orders</div>
            </div>
            <div className="text-center p-4 bg-orange-50 rounded-lg border border-orange-200">
              <div className="text-2xl font-bold text-orange-600">{importResult.imported.risk_analytics}</div>
              <div className="text-sm text-orange-700">Risk Analytics</div>
            </div>
          </div>

          {/* Processed Sheets */}
          {importResult.processed_sheets.length > 0 && (
            <div className="mb-4">
              <h4 className="font-medium text-gray-900 mb-2">Processed Sheets:</h4>
              <div className="flex flex-wrap gap-2">
                {importResult.processed_sheets.map((sheet, index) => (
                  <span
                    key={index}
                    className="px-3 py-1 bg-gray-100 text-gray-700 rounded-full text-sm"
                  >
                    {sheet}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Errors */}
          {importResult.errors.length > 0 && (
            <div>
              <h4 className="font-medium text-gray-900 mb-2">Warnings/Errors:</h4>
              <div className="space-y-2">
                {importResult.errors.map((error, index) => (
                  <div key={index} className="flex items-start gap-2 text-sm text-yellow-700 bg-yellow-50 p-3 rounded-lg">
                    <AlertCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
                    {error}
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {/* Instructions */}
      <div className="bg-blue-50 rounded-lg border border-blue-200 p-6">
        <h3 className="text-lg font-semibold text-blue-900 mb-3">Excel File Requirements</h3>
        <div className="space-y-2 text-blue-800">
          <p>• Your Excel file must contain sheets named exactly: <strong>Inventory</strong>, <strong>Orders</strong>, or <strong>Risk Analytics</strong></p>
          <p>• Each sheet will be automatically routed to the corresponding MongoDB collection</p>
          <p>• Maximum file size: 10MB</p>
          <p>• Supported formats: .xlsx, .xls</p>
          <p>• Data will be validated before import to ensure consistency</p>
        </div>
      </div>
    </div>
  );
};

export default ExcelImport;
