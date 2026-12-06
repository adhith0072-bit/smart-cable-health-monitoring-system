import Card from './Card';
import Badge from './Badge';

function SystemInfoSection({ stats = {}, lastUpdate = null, fpsRate = 2 }) {
  const systemStatus = 'online';
  const mlModelStatus = stats.total > 0 ? 'running' : 'idle';

  return (
    <Card title="System Information" subtitle="Backend and ML model status">
      <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
        <div className="bg-gray-700/30 rounded-lg p-4 border border-gray-700/50">
          <div className="text-xs text-gray-400 mb-2">System Status</div>
          <Badge status={systemStatus}>
            {systemStatus.toUpperCase()}
          </Badge>
        </div>

        <div className="bg-gray-700/30 rounded-lg p-4 border border-gray-700/50">
          <div className="text-xs text-gray-400 mb-2">ML Model</div>
          <Badge status={mlModelStatus}>
            {mlModelStatus.toUpperCase()}
          </Badge>
        </div>

        <div className="bg-gray-700/30 rounded-lg p-4 border border-gray-700/50">
          <div className="text-xs text-gray-400 mb-2">Refresh Rate</div>
          <div className="text-xl font-bold text-blue-400">{fpsRate} s</div>
        </div>

        <div className="bg-gray-700/30 rounded-lg p-4 border border-gray-700/50">
          <div className="text-xs text-gray-400 mb-2">Last Update</div>
          <div className="text-xs text-white font-mono">
            {lastUpdate ? new Date(lastUpdate).toLocaleTimeString() : 'N/A'}
          </div>
        </div>
      </div>

      <div className="mt-6 grid grid-cols-3 gap-4">
        <div className="text-center">
          <div className="text-2xl text-blue-400 font-bold">{stats.total || 0}</div>
          <div className="text-xs text-gray-400 mt-1">Total Records</div>
        </div>
        <div className="text-center">
          <div className="text-2xl text-red-400 font-bold">{stats.byStatus?.fault || 0}</div>
          <div className="text-xs text-gray-400 mt-1">Faults Detected</div>
        </div>
        <div className="text-center">
          <div className="text-2xl text-green-400 font-bold">{Math.round(stats.averageConfidence || 0)}%</div>
          <div className="text-xs text-gray-400 mt-1">Avg Confidence</div>
        </div>
      </div>
    </Card>
  );
}

export default SystemInfoSection;
