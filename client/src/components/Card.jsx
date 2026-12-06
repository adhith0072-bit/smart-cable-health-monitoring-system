function Card({ title, subtitle, children, className = '', noPadding = false }) {
  return (
    <div className={`bg-gray-800/50 border border-gray-700 rounded-xl backdrop-blur ${noPadding ? '' : 'p-6'} ${className}`}>
      {(title || subtitle) && (
        <div className="mb-6">
          {title && <h3 className="text-lg font-bold text-white">{title}</h3>}
          {subtitle && <p className="text-sm text-gray-400 mt-1">{subtitle}</p>}
        </div>
      )}
      {children}
    </div>
  );
}

export default Card;
