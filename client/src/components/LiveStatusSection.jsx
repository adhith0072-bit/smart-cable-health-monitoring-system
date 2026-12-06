import Badge from './Badge';

function LiveStatusSection({ latestRecord }) {
  if (!latestRecord) {
    return (
      <div className="bg-gray-800/50 border border-gray-700 rounded-xl p-8 text-center">
        <div className="text-gray-400">No data yet</div>
      </div>
    );
  }

  const { status, confidence, timestamp } = latestRecord;
  const isNormal = status === 'normal';

  return (
    <div
      className={`relative rounded-xl p-8 overflow-hidden border-2 ${
        status === 'fault'
          ? 'border-red-500 bg-red-500/5 pulse-glow-fault'
          : status === 'warning'
          ? 'border-yellow-500 bg-yellow-500/5'
          : 'border-green-500 bg-green-500/5'
      }`}
    >
      <div className="relative z-10">
        <div className="text-center mb-6">
          <h2 className="text-sm text-gray-400 uppercase tracking-wider mb-4">Cable Status</h2>

          <div className="mb-6">
            <div
              className={`text-6xl font-bold ${
                status === 'fault'
                  ? 'text-red-400'
                  : status === 'warning'
                  ? 'text-yellow-400'
                  : 'text-green-400'
              }`}
            >
              {status === 'fault' ? '⚠️' : status === 'warning' ? '⚡' : '✓'}
            </div>
          </div>

          <Badge status={status || 'offline'}>
            {(status || 'offline').toUpperCase()}
          </Badge>
        </div>

        <div className="grid grid-cols-2 gap-4 mt-8">
          <div className="bg-gray-700/30 rounded-lg p-4">
            <div className="text-xs text-gray-400 mb-1">Confidence</div>
            <div className="text-3xl font-bold text-white">{confidence}%</div>
            <div className="w-full bg-gray-700 rounded-full h-2 mt-2">
              <div
                className={`h-2 rounded-full ${
                  status === 'fault' ? 'bg-red-500' : status === 'warning' ? 'bg-yellow-500' : 'bg-green-500'
                }`}
                style={{ width: `${confidence}%` }}
              />
            </div>
          </div>

          <div className="bg-gray-700/30 rounded-lg p-4">
            <div className="text-xs text-gray-400 mb-1">Last Update</div>
            <div className="text-sm font-mono text-white">
              {new Date(timestamp).toLocaleTimeString()}
            </div>
            <div className="text-xs text-gray-500 mt-1">
              {new Date(timestamp).toLocaleDateString()}
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default LiveStatusSection;
