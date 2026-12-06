function StatsBar({ stats }) {
  const statItems = [
    { label: 'Total', value: stats.total, color: 'text-blue-400' },
    { label: 'Normal', value: stats.byStatus?.normal || 0, color: 'text-green-400' },
    { label: 'Warning', value: stats.byStatus?.warning || 0, color: 'text-yellow-400' },
    { label: 'Fault', value: stats.byStatus?.fault || 0, color: 'text-red-400' },
    {
      label: 'Avg Confidence',
      value: `${Math.round(stats.averageConfidence || 0)}%`,
      color: 'text-purple-400',
    },
  ];

  return (
    <div className="grid grid-cols-2 md:grid-cols-5 gap-3">
      {statItems.map((item) => (
        <div key={item.label} className="bg-gray-800 rounded-lg p-3 border border-gray-700">
          <div className="text-xs text-gray-400 mb-1">{item.label}</div>
          <div className={`text-xl font-bold ${item.color}`}>{item.value}</div>
        </div>
      ))}
    </div>
  );
}

export default StatsBar;
