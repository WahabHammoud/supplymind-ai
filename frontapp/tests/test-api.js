// Test API call from frontend
fetch('/api/ai/anomalies/')
  .then(response => {
    console.log('Response status:', response.status);
    return response.json();
  })
  .then(data => {
    console.log('API Response:', data);
    console.log('Anomalies count:', data.anomalies?.length || 0);
    console.log('Data structure:', Object.keys(data));
  })
  .catch(error => {
    console.error('Error:', error);
  });
