import Modal from './Modal';
import Badge from './Badge';

function ImageGalleryModal({ isOpen, onClose, records = [] }) {
  const imagesWithData = records.filter((r) => r.image);

  return (
    <Modal isOpen={isOpen} onClose={onClose} title="Thermal Image Gallery" size="xl">
      {imagesWithData.length === 0 ? (
        <div className="text-center py-12 text-gray-400">
          No images available
        </div>
      ) : (
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
          {imagesWithData.map((record) => (
            <div
              key={record._id}
              className="group bg-gray-700/30 rounded-lg overflow-hidden border border-gray-700 hover:border-gray-600 transition"
            >
              <div className="relative aspect-square overflow-hidden bg-gray-900">
                <img
                  src={`data:image/jpeg;base64,${record.image}`}
                  alt="Thermal"
                  className="w-full h-full object-cover group-hover:scale-105 transition"
                />

                <div className="absolute inset-0 bg-black/50 opacity-0 group-hover:opacity-100 transition flex items-center justify-center">
                  <div className="text-center">
                    <div className="text-3xl mb-2">🔍</div>
                    <div className="text-white text-sm">View Details</div>
                  </div>
                </div>

                <div className="absolute top-2 right-2 z-10">
                  <Badge status={record.status}>{record.status.toUpperCase()}</Badge>
                </div>
              </div>

              <div className="p-4">
                <div className="flex justify-between items-center mb-3">
                  <span className="text-sm font-semibold text-white">{record.confidence}%</span>
                  <span className="text-xs text-gray-400">
                    {new Date(record.timestamp).toLocaleDateString()}
                  </span>
                </div>

                <div className="text-xs text-gray-500">
                  {new Date(record.timestamp).toLocaleTimeString()}
                </div>
              </div>
            </div>
          ))}
        </div>
      )}
    </Modal>
  );
}

export default ImageGalleryModal;
