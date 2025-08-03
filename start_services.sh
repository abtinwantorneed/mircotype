#!/bin/bash

# Start all microservices

echo "Starting Video Processing Service on port 5001..."
cd video_processing/video_processing_service
source venv/bin/activate
export FLASK_RUN_PORT=5001
python src/main.py &
VIDEO_PID=$!
cd ../..

echo "Starting Transcription Service on port 5002..."
cd transcription/transcription_service
source venv/bin/activate
export FLASK_RUN_PORT=5002
python src/main.py &
TRANSCRIPTION_PID=$!
cd ../..

echo "Starting Alignment Service on port 5003..."
cd alignment/alignment_service
source venv/bin/activate
export FLASK_RUN_PORT=5003
python src/main.py &
ALIGNMENT_PID=$!
cd ../..

echo "Starting Subtitle Rendering Service on port 5004..."
cd subtitle_rendering/subtitle_rendering_service
source venv/bin/activate
export FLASK_RUN_PORT=5004
python src/main.py &
SUBTITLE_PID=$!
cd ../..

echo "Starting API Gateway (Streamlit) on port 8501..."
cd api_gateway
pip install -r requirements.txt
streamlit run main.py --server.port 8501 &
GATEWAY_PID=$!
cd ..

echo "All services started!"
echo "Video Processing Service PID: $VIDEO_PID"
echo "Transcription Service PID: $TRANSCRIPTION_PID"
echo "Alignment Service PID: $ALIGNMENT_PID"
echo "Subtitle Rendering Service PID: $SUBTITLE_PID"
echo "API Gateway PID: $GATEWAY_PID"

echo "Press Ctrl+C to stop all services"

# Wait for user to stop services
trap "kill $VIDEO_PID $TRANSCRIPTION_PID $ALIGNMENT_PID $SUBTITLE_PID $GATEWAY_PID; exit" INT
wait

