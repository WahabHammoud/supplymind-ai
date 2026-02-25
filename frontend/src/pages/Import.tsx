import React, { useState } from 'react';
import ExcelImport from '../components/ExcelImport';
import AutomatedExcelImport from '../components/AutomatedExcelImport';
import { Brain, Upload } from 'lucide-react';

const Import: React.FC = () => {
  const [activeTab, setActiveTab] = useState<'standard' | 'automated'>('automated');

  return (
    <div className="p-6 lg:p-8">
      <div className="mb-6">
        <h1 className="text-3xl font-bold text-gray-900 mb-2">Excel Import Center</h1>
        <p className="text-gray-500">
          Choose between standard import or AI-powered automated processing for large files
        </p>
      </div>

      {/* Tab Navigation */}
      <div className="mb-6 border-b border-gray-200">
        <nav className="flex space-x-8">
          <button
            onClick={() => setActiveTab('automated')}
            className={`flex items-center gap-2 py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
              activeTab === 'automated'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <Brain className="w-4 h-4" />
            AI-Powered Processing
          </button>
          <button
            onClick={() => setActiveTab('standard')}
            className={`flex items-center gap-2 py-2 px-1 border-b-2 font-medium text-sm transition-colors ${
              activeTab === 'standard'
                ? 'border-blue-500 text-blue-600'
                : 'border-transparent text-gray-500 hover:text-gray-700 hover:border-gray-300'
            }`}
          >
            <Upload className="w-4 h-4" />
            Standard Import
          </button>
        </nav>
      </div>

      {/* Tab Content */}
      <div className="mt-6">
        {activeTab === 'automated' ? (
          <div>
            <div className="mb-4 p-4 bg-blue-50 border border-blue-200 rounded-lg">
              <h3 className="font-semibold text-blue-900 mb-2 flex items-center gap-2">
                <Brain className="w-5 h-5" />
                Recommended for Large Files
              </h3>
              <p className="text-blue-800 text-sm">
                AI-powered processing with anomaly detection, data analysis, and demand forecasting. 
                Supports files up to 50MB with asynchronous processing.
              </p>
            </div>
            <AutomatedExcelImport />
          </div>
        ) : (
          <div>
            <div className="mb-4 p-4 bg-gray-50 border border-gray-200 rounded-lg">
              <h3 className="font-semibold text-gray-900 mb-2 flex items-center gap-2">
                <Upload className="w-5 h-5" />
                Standard Import
              </h3>
              <p className="text-gray-800 text-sm">
                Quick import for smaller files (up to 10MB) with basic validation and immediate processing.
              </p>
            </div>
            <ExcelImport />
          </div>
        )}
      </div>
    </div>
  );
};

export default Import;
