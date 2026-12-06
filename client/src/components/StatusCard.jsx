const getStatusStyles = (status) => {
  const styles = {
    normal: {
      bg: 'bg-green-500/20',
      border: 'border-green-500',
      text: 'text-green-400',
      badge: 'bg-green-500/30',
    },
    warning: {
      bg: 'bg-yellow-500/20',
      border: 'border-yellow-500',
      text: 'text-yellow-400',
      badge: 'bg-yellow-500/30',
    },
    fault: {
      bg: 'bg-red-500/20',
      border: 'border-red-500',
      text: 'text-red-400',
      badge: 'bg-red-500/30',
    },
  };
  return styles[status] || styles.normal;
};

function StatusCard({ prediction, onDelete }) {
  const styles = getStatusStyles(prediction.status);
  const isFault = prediction.status === 'fault';

  return (
    <div
      className={`border-2 rounded-lg p-4 ${styles.bg} ${styles.border} ${isFault ? 'pulse-glow-fault' : ''}`}
    >
      <div className="flex items-start justify-between mb-3">
        <div>
          <span
            className={`inline-block px-3 py-1 rounded-full text-sm font-semibold ${styles.text} ${styles.badge}`}
          >
            {prediction.status.toUpperCase()}
          </span>
        </div>
        <button
          onClick={() => onDelete(prediction._id)}
          className="text-gray-400 hover:text-red-400 transition"
          title="Delete record"
        >
          ✕
        </button>
      </div>

      {prediction.image && (
        <img
          src={`data:image/jpeg;base64,${prediction.image}`}
          alt="Thermal"
          className="w-full h-48 object-cover rounded-lg mb-3"
        />
      )}

      <div className="space-y-2">
        <div className="flex justify-between">
          <span className="text-gray-300">Confidence:</span>
          <span className={`font-bold ${styles.text}`}>{prediction.confidence}%</span>
        </div>

        <div className="w-full bg-gray-700 rounded-full h-2">
          <div
            className={`h-2 rounded-full transition-all ${
              prediction.status === 'fault'
                ? 'bg-red-500'
                : prediction.status === 'warning'
                ? 'bg-yellow-500'
                : 'bg-green-500'
            }`}
            style={{ width: `${prediction.confidence}%` }}
          ></div>
        </div>

        <div className="text-xs text-gray-400">
          {new Date(prediction.timestamp).toLocaleString()}
        </div>
      </div>
    </div>
  );
}

export default StatusCard;
