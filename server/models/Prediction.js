import mongoose from 'mongoose';

const PredictionSchema = new mongoose.Schema(
  {
    status: {
      type: String,
      enum: ['normal', 'warning', 'fault'],
      required: true,
    },
    confidence: {
      type: Number,
      required: true,
      min: 0,
      max: 100,
    },
    image: {
      type: String,
      required: true,
    },
    timestamp: {
      type: Date,
      default: Date.now,
      index: true,
    },
  },
  { timestamps: true }
);

export default mongoose.model('Prediction', PredictionSchema);
