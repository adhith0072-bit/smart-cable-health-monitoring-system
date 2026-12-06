import { useEffect, useState } from 'react';
import DashboardProfessional from './pages/DashboardProfessional';
import { Toaster } from 'react-hot-toast';

function App() {
  const [hasError, setHasError] = useState(false);

  useEffect(() => {
    console.log('✅ App component mounted');
    console.log('API URL:', import.meta.env.REACT_APP_API_URL || 'http://localhost:5001/api');

    window.addEventListener('error', (e) => {
      console.error('Global error:', e.error);
      setHasError(true);
    });

    return () => window.removeEventListener('error', console.error);
  }, []);

  if (hasError) {
    return (
      <div style={{
        minHeight: '100vh',
        display: 'flex',
        alignItems: 'center',
        justifyContent: 'center',
        background: 'linear-gradient(135deg, #1f2937 0%, #111827 100%)',
        color: '#fff',
        fontFamily: 'system-ui'
      }}>
        <div style={{ textAlign: 'center' }}>
          <h1 style={{ fontSize: '24px', marginBottom: '16px' }}>⚠️ Application Error</h1>
          <p style={{ color: '#9CA3AF', marginBottom: '24px' }}>Check browser console for details</p>
          <button
            onClick={() => {
              setHasError(false);
              window.location.reload();
            }}
            style={{
              padding: '8px 16px',
              background: '#3B82F6',
              color: '#fff',
              border: 'none',
              borderRadius: '6px',
              cursor: 'pointer'
            }}
          >
            Reload
          </button>
        </div>
      </div>
    );
  }

  return (
    <>
      <Toaster position="top-right" />
      <DashboardProfessional />
    </>
  );
}

export default App;
