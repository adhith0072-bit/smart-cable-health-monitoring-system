import Card from './Card';

function LiveThermalImage({ latestImage, loading = false }) {
  return (
    <Card title="Live Thermal Image" subtitle="Latest capture from ML model">
      <div className="relative bg-gray-900 rounded-lg overflow-hidden aspect-video flex items-center justify-center">
        {loading && (
          <div className="absolute inset-0 bg-gray-900/50 flex items-center justify-center z-20">
            <div className="text-center">
              <div className="animate-spin text-3xl mb-2">⚙️</div>
              <div className="text-gray-400 text-sm">Loading...</div>
            </div>
          </div>
        )}

        {latestImage ? (
          <img
            src={`data:image/jpeg;base64,${latestImage}`}
            alt="Latest thermal image"
            className="w-full h-full object-contain"
          />
        ) : (
          <div className="text-center">
            <div className="text-4xl mb-2">📷</div>
            <div className="text-gray-400 text-sm">Waiting for thermal image...</div>
          </div>
        )}

        <div className="absolute top-4 right-4 bg-black/50 rounded-lg px-3 py-1 text-xs text-green-400 font-mono">
          🔴 LIVE
        </div>
      </div>
    </Card>
  );
}

export default LiveThermalImage;
