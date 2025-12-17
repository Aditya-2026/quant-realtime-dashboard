import subprocess
import time
import sys
import os

def run_app():
    print("🚀 Starting Quant Real-Time Dashboard...")

    # 1. Start Ingestion (Background Process)
    print("🔌 Launching Ingestion Engine (WebSocket)...")
    ingestion_process = subprocess.Popen(
        [sys.executable, "-m", "ingestion.websocket_client"],
        cwd=os.path.dirname(os.path.abspath(__file__))
    )

    # 2. Start Streamlit Dashboard
    print("📊 Launching Dashboard...")
    time.sleep(2)  # Give ingestion a moment to connect
    
    dashboard_path = os.path.join("frontend", "dashboard.py")
    
    try:
        # Run streamlit as a subprocess but keep it connected to this terminal
        subprocess.run(
            [sys.executable, "-m", "streamlit", "run", dashboard_path],
            check=True
        )
    except KeyboardInterrupt:
        print("\n🛑 Shutting down...")
    finally:
        # Cleanup
        print("Cleaning up processes...")
        ingestion_process.terminate()
        ingestion_process.wait()
        print("✅ Shutdown complete.")

if __name__ == "__main__":
    run_app()