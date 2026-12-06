import {
  LineChart,
  Line,
  XAxis,
  YAxis,
  CartesianGrid,
  Tooltip,
  ResponsiveContainer,
  Legend,
} from 'recharts';
import Card from './Card';

function TrendChart({ records = [] }) {
  const chartData = (records || [])
    .slice()
    .reverse()
    .slice(0, 50)
    .map((record) => ({
      time: new Date(record.timestamp).toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
      }),
      confidence: record.confidence,
      status: record.status,
      timestamp: new Date(record.timestamp).getTime(),
    }));

  const getStatusColor = (status) => {
    const colors = { normal: '#10B981', warning: '#F59E0B', fault: '#EF4444' };
    return colors[status] || '#6B7280';
  };

  const CustomTooltip = ({ active, payload }) => {
    if (active && payload?.[0]) {
      const data = payload[0].payload;
      return (
        <div className="bg-gray-900 border border-gray-700 rounded px-3 py-2 text-xs">
          <p className="text-gray-300">{data.time}</p>
          <p className="text-white font-semibold">Confidence: {data.confidence}%</p>
          <p className={`font-semibold capitalize`}>
            Status:{' '}
            <span
              className={
                data.status === 'fault'
                  ? 'text-red-400'
                  : data.status === 'warning'
                  ? 'text-yellow-400'
                  : 'text-green-400'
              }
            >
              {data.status}
            </span>
          </p>
        </div>
      );
    }
    return null;
  };

  if (chartData.length === 0) {
    return (
      <Card title="Confidence Trend" subtitle="Last 50 predictions over time">
        <div className="h-64 flex items-center justify-center text-gray-400">
          Waiting for predictions...
        </div>
      </Card>
    );
  }

  return (
    <Card title="Confidence Trend" subtitle="Last 50 predictions over time">
      <ResponsiveContainer width="100%" height={300}>
        <LineChart data={chartData} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#374151" />
          <XAxis
            dataKey="time"
            tick={{ fill: '#9CA3AF', fontSize: 12 }}
            stroke="#4B5563"
          />
          <YAxis
            domain={[0, 100]}
            tick={{ fill: '#9CA3AF', fontSize: 12 }}
            stroke="#4B5563"
            label={{ value: 'Confidence %', angle: -90, position: 'insideLeft' }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend wrapperStyle={{ paddingTop: '20px' }} />
          <Line
            type="monotone"
            dataKey="confidence"
            stroke="#3B82F6"
            strokeWidth={2}
            dot={false}
            isAnimationActive={false}
            name="Confidence Level"
          />
        </LineChart>
      </ResponsiveContainer>
    </Card>
  );
}

export default TrendChart;
