#!/usr/bin/env python3
"""
Run script for AI Phone Call & Chat Agent
"""
import os
import sys

# Add the project root to the path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

if __name__ == "__main__":
    import uvicorn
    from src.config import get_settings

    settings = get_settings()

    print(f"""
╔══════════════════════════════════════════════════════════════╗
║         🤖 AI Phone Call & Chat Agent                        ║
╠══════════════════════════════════════════════════════════════╣
║  Business: {settings.business_name:<47} ║
║  AI Provider: {settings.ai_provider:<44} ║
║  Server: http://{settings.host}:{settings.port:<38} ║
╠══════════════════════════════════════════════════════════════╣
║  Endpoints:                                                  ║
║  • API Docs:  http://{settings.host}:{settings.port}/docs{' '*25}║
║  • Demo:      http://{settings.host}:{settings.port}/demo{' '*25}║
║  • Chat API:  http://{settings.host}:{settings.port}/api/chat{' '*21}║
║  • Voice API: http://{settings.host}:{settings.port}/api/voice{' '*20}║
╚══════════════════════════════════════════════════════════════╝
    """)

    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug,
        log_level="info" if settings.debug else "warning",
    )
