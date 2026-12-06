const getStatusColor = (status) => {
  const colors = {
    normal: 'bg-green-500/20 text-green-400 border-green-500',
    warning: 'bg-yellow-500/20 text-yellow-400 border-yellow-500',
    fault: 'bg-red-500/20 text-red-400 border-red-500',
    online: 'bg-blue-500/20 text-blue-400 border-blue-500',
    offline: 'bg-gray-500/20 text-gray-400 border-gray-500',
  };
  return colors[status] || colors.offline;
};

function Badge({ status, children, className = '' }) {
  const colors = getStatusColor(status);
  return (
    <span className={`inline-block px-3 py-1 rounded-full text-sm font-semibold border ${colors} ${className}`}>
      {children}
    </span>
  );
}

export default Badge;
