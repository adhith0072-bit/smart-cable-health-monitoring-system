import { useState, useEffect } from 'react';
import toast from 'react-hot-toast';
import StatusCard from '../components/StatusCard';
import StatsBar from '../components/StatsBar';
import { fetchRecords, fetchStats, deleteRecord } from '../api/api';

function Dashboard() {
  const [records, setRecords] = useState([]);
  const [stats, setStats] = useState({
    total: 0,
    byStatus: { normal: 0, warning: 0, fault: 0 },
    averageConfidence: 0,
  });
  const [loading, setLoading] = useState(true);
  const [filterStatus, setFilterStatus] = useState(null);
  const [lastFaultId, setLastFaultId] = useState(null);

  const loadData = async () => {
    try {
      setLoading(true);
      const [recordsData, statsData] = await Promise.all([
        fetchRecords(50, filterStatus),
        fetchStats(),
      ]);

      const newRecords = recordsData.data || [];

      const newFault = newRecords.find(
        (r) => r.status === 'fault' && r._id !== lastFaultId
      );

      if (newFault) {
        setLastFaultId(newFault._id);
        toast.error('🚨 CABLE FAULT DETECTED!', {
          duration: 5000,
          style: {
            background: '#1F2937',
            color: '#fff',
            border: '2px solid #EF4444',
            fontSize: '16px',
            fontWeight: 'bold',
          },
        });
      }

      setRecords(newRecords);
      setStats(statsData);
    } catch (error) {
      toast.error('Failed to load data');
      console.error(error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
    const interval = setInterval(loadData, 2000);
    return () => clearInterval(interval);
  }, [filterStatus]);

  const handleDelete = async (id) => {
    try {
      await deleteRecord(id);
      toast.success('Record deleted');
      setRecords((prev) => prev.filter((r) => r._id !== id));
    } catch (error) {
      toast.error('Failed to delete record');
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-900 to-black p-4 md:p-8">
      <div className="max-w-7xl mx-auto">
        <div className="mb-8">
          <h1 className="text-4xl font-bold text-white mb-2">
            🔌 Cable Health Monitor
          </h1>
          <p className="text-gray-400">Real-time AI-powered fault detection system</p>
        </div>

        <StatsBar stats={stats} />

        <div className="mt-8">
          <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-6">
            <h2 className="text-2xl font-bold text-white">Detection Records</h2>
            <div className="flex gap-2 flex-wrap">
              <button
                onClick={() => setFilterStatus(null)}
                className={`px-4 py-2 rounded-lg transition ${
                  filterStatus === null
                    ? 'bg-blue-500 text-white'
                    : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                }`}
              >
                All
              </button>
              <button
                onClick={() => setFilterStatus('fault')}
                className={`px-4 py-2 rounded-lg transition ${
                  filterStatus === 'fault'
                    ? 'bg-red-500 text-white'
                    : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                }`}
              >
                Faults Only
              </button>
              <button
                onClick={() => setFilterStatus('warning')}
                className={`px-4 py-2 rounded-lg transition ${
                  filterStatus === 'warning'
                    ? 'bg-yellow-500 text-white'
                    : 'bg-gray-800 text-gray-300 hover:bg-gray-700'
                }`}
              >
                Warnings
              </button>
            </div>
          </div>

          {loading && records.length === 0 ? (
            <div className="text-center py-12">
              <div className="inline-block animate-spin text-3xl">⚙️</div>
              <p className="text-gray-400 mt-4">Loading data...</p>
            </div>
          ) : records.length === 0 ? (
            <div className="bg-gray-800 border-2 border-gray-700 rounded-lg p-12 text-center">
              <p className="text-gray-400 text-lg">No records found</p>
              <p className="text-gray-500 text-sm mt-2">
                Waiting for predictions from ML model...
              </p>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
              {records.map((record) => (
                <StatusCard
                  key={record._id}
                  prediction={record}
                  onDelete={handleDelete}
                />
              ))}
            </div>
          )}
        </div>

        <div className="mt-8 text-center text-gray-500 text-sm">
          <p>Auto-refreshing every 2 seconds • Last updated: {new Date().toLocaleTimeString()}</p>
        </div>
      </div>
    </div>
  );
}

export default Dashboard;
