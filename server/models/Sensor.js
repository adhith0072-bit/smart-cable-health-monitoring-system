import mongoose from 'mongoose';

const SensorSchema = new mongoose.Schema(
    {
        temperature: {
            type: Number,
            required: true,
        },
        humidity: {
            type: Number,
            required: true,
        },
        vibration: {
            type: Number,
            required: true,
        },
        current: {
            type: Number,
            required: true,
        },
        voltage: {
            type: Number,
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

export default mongoose.model('Sensor', SensorSchema);
