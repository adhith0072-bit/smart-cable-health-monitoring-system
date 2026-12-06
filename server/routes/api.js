import express from 'express';
import crypto from 'crypto';

const router = express.Router();

// ============ In-Memory Storage ============
const predictions = [];
const sensors = [];

// Generate a tiny 1x1 red/green/yellow PNG as base64 placeholder
function generatePlaceholderImage() {
  // Minimal valid PNG (1x1 pixel, gray)
  return 'iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8/5+hHgAHggJ/PchI7wAAAABJRU5ErkJggg==';
}

// Seed with sample data so the dashboard isn't empty
function seedData() {
  const statuses = ['normal', 'normal', 'normal', 'warning', 'fault', 'normal', 'normal', 'warning', 'normal', 'normal',
                    'normal', 'fault', 'normal', 'normal', 'warning', 'normal', 'normal', 'normal', 'fault', 'normal'];
  const now = Date.now();

  for (let i = 0; i < 20; i++) {
    const status = statuses[i];
    const confidence = status === 'fault' ? Math.floor(Math.random() * 15 + 85) :
                       status === 'warning' ? Math.floor(Math.random() * 20 + 60) :
                       Math.floor(Math.random() * 15 + 80);

    predictions.push({
      _id: crypto.randomUUID(),
      status,
      confidence,
      image: generatePlaceholderImage(),
      timestamp: new Date(now - (20 - i) * 30000).toISOString(),
      createdAt: new Date(now - (20 - i) * 30000).toISOString(),
      updatedAt: new Date(now - (20 - i) * 30000).toISOString(),
    });
  }

  console.log(`🌱 Seeded ${predictions.length} sample predictions`);
}

seedData();

// ============ Prediction Routes ============

// POST /api/store - Store a new prediction
router.post('/store', (req, res) => {
  try {
    const { status, confidence, image } = req.body;

    if (!status || confidence === undefined || !image) {
      return res.status(400).json({
        error: 'Missing required fields: status, confidence, image',
      });
    }

    if (!['normal', 'warning', 'fault'].includes(status)) {
      return res.status(400).json({
        error: 'Invalid status. Must be: normal, warning, or fault',
      });
    }

    if (typeof confidence !== 'number' || confidence < 0 || confidence > 100) {
      return res.status(400).json({
        error: 'Confidence must be a number between 0 and 100',
      });
    }

    const prediction = {
      _id: crypto.randomUUID(),
      status,
      confidence: Math.round(confidence),
      image,
      timestamp: new Date().toISOString(),
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    predictions.push(prediction);

    res.status(201).json({
      message: 'Prediction stored successfully',
      data: prediction,
    });
  } catch (error) {
    console.error('Error storing prediction:', error);
    res.status(500).json({
      error: 'Failed to store prediction',
      message: error.message,
    });
  }
});

// GET /api/records - Get prediction records
router.get('/records', (req, res) => {
  try {
    const { limit = 50, status: statusFilter } = req.query;
    let records = [...predictions];

    if (statusFilter && ['normal', 'warning', 'fault'].includes(statusFilter)) {
      records = records.filter(r => r.status === statusFilter);
    }

    // Sort by timestamp descending
    records.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
    records = records.slice(0, parseInt(limit));

    res.json({
      count: records.length,
      data: records,
    });
  } catch (error) {
    console.error('Error fetching records:', error);
    res.status(500).json({
      error: 'Failed to fetch records',
      message: error.message,
    });
  }
});

// GET /api/records/:id - Get a single record
router.get('/records/:id', (req, res) => {
  try {
    const record = predictions.find(p => p._id === req.params.id);

    if (!record) {
      return res.status(404).json({ error: 'Record not found' });
    }

    res.json(record);
  } catch (error) {
    res.status(500).json({
      error: 'Failed to fetch record',
      message: error.message,
    });
  }
});

// GET /api/stats - Get statistics
router.get('/stats', (req, res) => {
  try {
    const total = predictions.length;
    const normal = predictions.filter(p => p.status === 'normal').length;
    const warning = predictions.filter(p => p.status === 'warning').length;
    const fault = predictions.filter(p => p.status === 'fault').length;

    const avgConfidence = total > 0
      ? predictions.reduce((sum, p) => sum + p.confidence, 0) / total
      : 0;

    res.json({
      total,
      byStatus: { normal, warning, fault },
      averageConfidence: Math.round(avgConfidence * 100) / 100,
    });
  } catch (error) {
    res.status(500).json({
      error: 'Failed to fetch statistics',
      message: error.message,
    });
  }
});

// DELETE /api/records/:id - Delete a record
router.delete('/records/:id', (req, res) => {
  try {
    const index = predictions.findIndex(p => p._id === req.params.id);

    if (index === -1) {
      return res.status(404).json({ error: 'Record not found' });
    }

    const [deleted] = predictions.splice(index, 1);
    res.json({ message: 'Record deleted successfully', data: deleted });
  } catch (error) {
    res.status(500).json({
      error: 'Failed to delete record',
      message: error.message,
    });
  }
});

// ============ Sensor Routes ============

// GET /api/sensors - Get simulated sensor data
router.get('/sensors', (req, res) => {
  try {
    const sensorData = {
      temperature: Math.floor(Math.random() * 10 + 20),
      humidity: Math.floor(Math.random() * 30 + 40),
      vibration: (Math.random() * 5).toFixed(2),
      current: (Math.random() * 10 + 5).toFixed(2),
      voltage: (230 + Math.random() * 10).toFixed(1),
      timestamp: new Date().toISOString(),
    };

    res.json(sensorData);
  } catch (error) {
    res.status(500).json({
      error: 'Failed to fetch sensor data',
      message: error.message,
    });
  }
});

// POST /api/sensor - Receive sensor data from ESP32
router.post('/sensor', (req, res) => {
  try {
    const data = req.body;
    console.log("📥 Data from ESP32:", data);

    const sensor = {
      _id: crypto.randomUUID(),
      ...data,
      timestamp: new Date().toISOString(),
      createdAt: new Date().toISOString(),
      updatedAt: new Date().toISOString(),
    };

    sensors.push(sensor);

    res.status(201).json({ message: "Data received successfully", data: sensor });
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Server error", message: error.message });
  }
});

// GET /api/sensor/latest - Get latest sensor data
router.get('/sensor/latest', (req, res) => {
  try {
    if (sensors.length === 0) {
      // Return simulated data if no real sensor data
      return res.json({
        temperature: Math.floor(Math.random() * 10 + 20),
        humidity: Math.floor(Math.random() * 30 + 40),
        vibration: parseFloat((Math.random() * 5).toFixed(2)),
        current: parseFloat((Math.random() * 10 + 5).toFixed(2)),
        voltage: parseFloat((230 + Math.random() * 10).toFixed(1)),
        timestamp: new Date().toISOString(),
      });
    }

    const latest = sensors[sensors.length - 1];
    res.json(latest);
  } catch (error) {
    console.error(error);
    res.status(500).json({ error: "Server error", message: error.message });
  }
});

export default router;
