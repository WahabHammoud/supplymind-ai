import { useEffect, useState } from 'react';
import type { NextPage } from 'next';

const Home: NextPage = () => {
  const [data, setData] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  useEffect(() => {
    const fetchData = async () => {
      try {
        const response = await fetch('http://localhost:8000/api/health/');
        const result = await response.json();
        setData(result);
      } catch (err) {
        setError('Failed to connect to backend');
        console.error('Error:', err);
      } finally {
        setLoading(false);
      }
    };

    fetchData();
  }, []);

  return (
    <div className="min-h-screen bg-gray-50 py-12 px-4 sm:px-6 lg:px-8">
      <div className="max-w-7xl mx-auto">
        <div className="text-center">
          <h1 className="text-4xl font-bold text-gray-900 mb-8">
            SupplyMind AI Platform
          </h1>
          
          <div className="bg-white rounded-lg shadow-lg p-8 mb-8">
            <h2 className="text-2xl font-semibold text-gray-800 mb-4">
              Backend API Status
            </h2>
            
            {loading && (
              <div className="text-blue-600">
                Connecting to backend...
              </div>
            )}
            
            {error && (
              <div className="text-red-600 bg-red-50 p-4 rounded-lg">
                {error}
              </div>
            )}
            
            {data && (
              <div className="space-y-4">
                <div className="flex items-center justify-between">
                  <span className="text-gray-600">Status:</span>
                  <span className={`px-3 py-1 rounded-full text-sm font-medium ${
                    data.status === 'healthy' 
                      ? 'bg-green-100 text-green-800' 
                      : 'bg-yellow-100 text-yellow-800'
                  }`}>
                    {data.status}
                  </span>
                </div>
                <div className="text-gray-700">
                  <p><strong>Message:</strong> {data.message}</p>
                  <p><strong>Version:</strong> {data.version}</p>
                </div>
              </div>
            )}
          </div>

          <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
            <div className="bg-white rounded-lg shadow p-6">
              <div className="text-3xl font-bold text-blue-600 mb-2">15,420</div>
              <div className="text-gray-600">Total Inventory</div>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="text-3xl font-bold text-green-600 mb-2">234</div>
              <div className="text-gray-600">Active Orders</div>
            </div>
            <div className="bg-white rounded-lg shadow p-6">
              <div className="text-3xl font-bold text-purple-600 mb-2">45</div>
              <div className="text-gray-600">Suppliers</div>
            </div>
          </div>

          <div className="mt-8">
            <h3 className="text-xl font-semibold text-gray-800 mb-4">
              Available Features
            </h3>
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
              <div className="bg-blue-50 rounded-lg p-4 text-blue-800">
                <h4 className="font-semibold mb-2">📊 Dashboard</h4>
                <p className="text-sm">Real-time KPIs and metrics</p>
              </div>
              <div className="bg-green-50 rounded-lg p-4 text-green-800">
                <h4 className="font-semibold mb-2">📦 Inventory</h4>
                <p className="text-sm">Stock management and tracking</p>
              </div>
              <div className="bg-purple-50 rounded-lg p-4 text-purple-800">
                <h4 className="font-semibold mb-2">🤖 AI Copilot</h4>
                <p className="text-sm">Smart supply chain assistant</p>
              </div>
              <div className="bg-orange-50 rounded-lg p-4 text-orange-800">
                <h4 className="font-semibold mb-2">📈 Analytics</h4>
                <p className="text-sm">Advanced forecasting insights</p>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

export default Home;
