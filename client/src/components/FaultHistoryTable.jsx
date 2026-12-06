import Card from './Card';

function FaultHistoryTable({ records, onImageClick = () => {} }) {
  if (!records || records.length === 0) {
    return (
      <Card title="Fault History" subtitle="Recent detection records">
        <div className="text-center py-8 text-gray-400">
          No records yet. Waiting for predictions...
        </div>
      </Card>
    );
  }

  const getStatusColor = (status) => {
    const colors = {
      normal: 'text-green-400',
      warning: 'text-yellow-400',
      fault: 'text-red-400',
    };
    return colors[status] || 'text-gray-400';
  };

  return (
    <Card title="Fault History" subtitle={`Showing ${records.length} recent records`}>
      <div className="overflow-x-auto">
        <table className="w-full text-sm">
          <thead>
            <tr className="border-b border-gray-700">
              <th className="text-left py-3 px-4 text-gray-400 font-semibold">Time</th>
              <th className="text-left py-3 px-4 text-gray-400 font-semibold">Status</th>
              <th className="text-left py-3 px-4 text-gray-400 font-semibold">Confidence</th>
              <th className="text-left py-3 px-4 text-gray-400 font-semibold">Image</th>
            </tr>
          </thead>
          <tbody>
            {records.map((record, idx) => (
              <tr key={record._id || idx} className="border-b border-gray-700/50 hover:bg-gray-700/20 transition">
                <td className="py-3 px-4 text-gray-300 font-mono text-xs">
                  {new Date(record.timestamp).toLocaleTimeString()}
                </td>
                <td className="py-3 px-4">
                  <span className={`font-semibold ${getStatusColor(record.status)}`}>
                    {record.status.toUpperCase()}
                  </span>
                </td>
                <td className="py-3 px-4">
                  <div className="flex items-center gap-2">
                    <div className="w-16 bg-gray-700 rounded h-5">
                      <div
                        className={`h-full rounded ${
                          record.status === 'fault'
                            ? 'bg-red-500'
                            : record.status === 'warning'
                            ? 'bg-yellow-500'
                            : 'bg-green-500'
                        }`}
                        style={{ width: `${record.confidence}%` }}
                      />
                    </div>
                    <span className="text-white font-semibold">{record.confidence}%</span>
                  </div>
                </td>
                <td className="py-3 px-4">
                  {record.image ? (
                    <button
                      onClick={() => onImageClick(record)}
                      className="w-12 h-12 rounded-lg overflow-hidden border border-gray-600 hover:border-gray-400 transition cursor-pointer hover:scale-110"
                      title="Click to view full image"
                    >
                      <img
                        src={`data:image/jpeg;base64,${record.image.substring(0, 500)}...`}
                        onError={(e) => {
                          e.target.src = `data:image/jpeg;base64,${record.image}`;
                        }}
                        alt="Thermal thumbnail"
                        className="w-full h-full object-cover"
                      />
                    </button>
                  ) : (
                    <span className="text-gray-500">-</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </Card>
  );
}

export default FaultHistoryTable;
