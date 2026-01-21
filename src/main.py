"""
AI Phone Call & Chat Agent - Main Application
"""
import os
from pathlib import Path
from fastapi import FastAPI, Request
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from src.config import get_settings
from src.api.routes import chat_router, voice_router, webhook_router, menu_router

# Create data directory
data_dir = Path("data")
data_dir.mkdir(exist_ok=True)

# Initialize FastAPI app
app = FastAPI(
    title="AI Phone Call & Chat Agent",
    description="AI-powered phone and chat agent for restaurants and businesses",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure appropriately for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount static files
static_dir = Path(__file__).parent.parent / "static"
if static_dir.exists():
    app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")

# Setup templates
templates_dir = Path(__file__).parent.parent / "templates"
templates = Jinja2Templates(directory=str(templates_dir)) if templates_dir.exists() else None

# Include routers
app.include_router(chat_router)
app.include_router(voice_router)
app.include_router(webhook_router)
app.include_router(menu_router)


@app.get("/", response_class=HTMLResponse)
async def root(request: Request):
    """Serve the main landing page / POC demo"""
    settings = get_settings()

    if templates:
        return templates.TemplateResponse("index.html", {
            "request": request,
            "business_name": settings.business_name,
        })
    else:
        return HTMLResponse("""
        <html>
            <head>
                <title>AI Phone Call & Chat Agent</title>
                <style>
                    body { font-family: Arial, sans-serif; max-width: 800px; margin: 50px auto; padding: 20px; }
                    h1 { color: #4a90d9; }
                    .endpoint { background: #f5f5f5; padding: 10px; margin: 10px 0; border-radius: 5px; }
                </style>
            </head>
            <body>
                <h1>🤖 AI Phone Call & Chat Agent</h1>
                <p>Welcome to the AI-powered phone and chat agent API.</p>

                <h2>Available Endpoints:</h2>
                <div class="endpoint">
                    <strong>Chat API:</strong> POST /api/chat/message
                </div>
                <div class="endpoint">
                    <strong>Voice API:</strong> POST /api/voice/incoming
                </div>
                <div class="endpoint">
                    <strong>Menu API:</strong> GET /api/menu/
                </div>
                <div class="endpoint">
                    <strong>Health Check:</strong> GET /api/webhook/health
                </div>

                <p>Visit <a href="/docs">/docs</a> for interactive API documentation.</p>
                <p>Visit <a href="/demo">/demo</a> for the investor POC demo.</p>
            </body>
        </html>
        """)


@app.get("/demo", response_class=HTMLResponse)
async def demo_page(request: Request):
    """Serve the demo/POC page"""
    settings = get_settings()

    if templates:
        return templates.TemplateResponse("demo.html", {
            "request": request,
            "business_name": settings.business_name,
        })
    else:
        # Return inline demo page
        return HTMLResponse(get_inline_demo_html(settings))


def get_inline_demo_html(settings):
    """Generate inline demo HTML when templates not available"""
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <title>AI Agent Demo - """ + settings.business_name + """</title>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <style>
            * { box-sizing: border-box; margin: 0; padding: 0; }
            body { font-family: 'Segoe UI', Arial, sans-serif; background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }
            .container { max-width: 1200px; margin: 0 auto; padding: 20px; }
            header { text-align: center; color: white; padding: 40px 0; }
            header h1 { font-size: 2.5em; margin-bottom: 10px; }
            header p { font-size: 1.2em; opacity: 0.9; }
            .demo-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(350px, 1fr)); gap: 20px; margin-top: 30px; }
            .card { background: white; border-radius: 15px; box-shadow: 0 10px 30px rgba(0,0,0,0.2); overflow: hidden; }
            .card-header { background: #4a90d9; color: white; padding: 15px 20px; }
            .card-header h2 { font-size: 1.3em; }
            .chat-container { height: 400px; display: flex; flex-direction: column; }
            .messages { flex: 1; overflow-y: auto; padding: 15px; background: #f8f9fa; }
            .message { margin: 10px 0; padding: 12px 15px; border-radius: 15px; max-width: 80%; }
            .message.user { background: #4a90d9; color: white; margin-left: auto; }
            .message.bot { background: white; border: 1px solid #e0e0e0; }
            .input-area { padding: 15px; background: white; border-top: 1px solid #e0e0e0; display: flex; gap: 10px; }
            .input-area input { flex: 1; padding: 12px; border: 1px solid #ddd; border-radius: 25px; font-size: 14px; }
            .input-area button { padding: 12px 25px; background: #4a90d9; color: white; border: none; border-radius: 25px; cursor: pointer; font-weight: bold; }
            .input-area button:hover { background: #357abd; }
            .features { padding: 20px; }
            .feature { display: flex; align-items: center; padding: 15px; border-bottom: 1px solid #f0f0f0; }
            .feature:last-child { border-bottom: none; }
            .feature-icon { font-size: 2em; margin-right: 15px; }
            .feature-text h3 { color: #333; margin-bottom: 5px; }
            .feature-text p { color: #666; font-size: 0.9em; }
            .quick-actions { padding: 15px; background: #f8f9fa; display: flex; flex-wrap: wrap; gap: 8px; }
            .quick-btn { padding: 8px 15px; background: white; border: 1px solid #4a90d9; color: #4a90d9; border-radius: 20px; cursor: pointer; font-size: 13px; }
            .quick-btn:hover { background: #4a90d9; color: white; }
            .stats { display: grid; grid-template-columns: repeat(4, 1fr); gap: 15px; margin-top: 30px; }
            .stat { background: white; padding: 25px; border-radius: 10px; text-align: center; }
            .stat-value { font-size: 2.5em; font-weight: bold; color: #4a90d9; }
            .stat-label { color: #666; margin-top: 5px; }
            .workflow-preview { background: white; border-radius: 15px; padding: 20px; margin-top: 30px; }
            .workflow-preview h2 { color: #333; margin-bottom: 20px; }
            .workflow-nodes { display: flex; align-items: center; justify-content: center; flex-wrap: wrap; gap: 10px; }
            .node { background: #f0f4ff; padding: 15px 20px; border-radius: 10px; text-align: center; min-width: 120px; }
            .node-icon { font-size: 1.5em; margin-bottom: 5px; }
            .arrow { font-size: 1.5em; color: #4a90d9; }
        </style>
    </head>
    <body>
        <div class="container">
            <header>
                <h1>🤖 AI Call + Chat Agent</h1>
                <p>Intelligent automation for """ + settings.business_name + """</p>
            </header>

            <div class="stats">
                <div class="stat">
                    <div class="stat-value">24/7</div>
                    <div class="stat-label">Availability</div>
                </div>
                <div class="stat">
                    <div class="stat-value">&lt;3s</div>
                    <div class="stat-label">Response Time</div>
                </div>
                <div class="stat">
                    <div class="stat-value">95%</div>
                    <div class="stat-label">Resolution Rate</div>
                </div>
                <div class="stat">
                    <div class="stat-value">50%</div>
                    <div class="stat-label">Cost Savings</div>
                </div>
            </div>

            <div class="demo-grid">
                <div class="card">
                    <div class="card-header">
                        <h2>💬 Live Chat Demo</h2>
                    </div>
                    <div class="quick-actions">
                        <button class="quick-btn" onclick="quickMessage('What are your hours?')">Hours</button>
                        <button class="quick-btn" onclick="quickMessage('I want to make a reservation')">Reservation</button>
                        <button class="quick-btn" onclick="quickMessage('I want to place a takeout order')">Takeout</button>
                        <button class="quick-btn" onclick="quickMessage('What vegetarian options do you have?')">Menu</button>
                    </div>
                    <div class="chat-container">
                        <div class="messages" id="messages">
                            <div class="message bot">Hello! Welcome to """ + settings.business_name + """. I'm your AI assistant. I can help you with our hours, reservations, takeout orders, or menu questions. How can I help you today?</div>
                        </div>
                        <div class="input-area">
                            <input type="text" id="userInput" placeholder="Type your message..." onkeypress="if(event.key==='Enter')sendMessage()">
                            <button onclick="sendMessage()">Send</button>
                        </div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h2>✨ Key Features</h2>
                    </div>
                    <div class="features">
                        <div class="feature">
                            <div class="feature-icon">📞</div>
                            <div class="feature-text">
                                <h3>Phone Call Handling</h3>
                                <p>Answers calls when staff is busy, provides natural conversation</p>
                            </div>
                        </div>
                        <div class="feature">
                            <div class="feature-icon">🕐</div>
                            <div class="feature-text">
                                <h3>Hours & Information</h3>
                                <p>Instantly provides business hours and location info</p>
                            </div>
                        </div>
                        <div class="feature">
                            <div class="feature-icon">📅</div>
                            <div class="feature-text">
                                <h3>Reservations</h3>
                                <p>Books tables and sends confirmation to customers</p>
                            </div>
                        </div>
                        <div class="feature">
                            <div class="feature-icon">🍕</div>
                            <div class="feature-text">
                                <h3>Takeout Orders</h3>
                                <p>Takes orders and sends to kitchen/POS system</p>
                            </div>
                        </div>
                        <div class="feature">
                            <div class="feature-icon">📧</div>
                            <div class="feature-text">
                                <h3>Smart Notifications</h3>
                                <p>Sends summaries to phone, email, and POS</p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>

            <div class="workflow-preview">
                <h2>🔄 n8n Workflow Integration</h2>
                <div class="workflow-nodes">
                    <div class="node">
                        <div class="node-icon">📞💬</div>
                        <div>Call/Chat</div>
                    </div>
                    <div class="arrow">→</div>
                    <div class="node">
                        <div class="node-icon">🤖</div>
                        <div>AI Agent</div>
                    </div>
                    <div class="arrow">→</div>
                    <div class="node">
                        <div class="node-icon">🧠</div>
                        <div>Process</div>
                    </div>
                    <div class="arrow">→</div>
                    <div class="node">
                        <div class="node-icon">📧📱</div>
                        <div>Notify</div>
                    </div>
                    <div class="arrow">→</div>
                    <div class="node">
                        <div class="node-icon">🖥️</div>
                        <div>POS/CRM</div>
                    </div>
                </div>
            </div>
        </div>

        <script>
            let conversationId = null;
            const API_BASE = '';

            async function sendMessage() {
                const input = document.getElementById('userInput');
                const message = input.value.trim();
                if (!message) return;

                addMessage(message, 'user');
                input.value = '';

                try {
                    const response = await fetch(API_BASE + '/api/chat/message', {
                        method: 'POST',
                        headers: { 'Content-Type': 'application/json' },
                        body: JSON.stringify({
                            message: message,
                            conversation_id: conversationId
                        })
                    });
                    const data = await response.json();
                    conversationId = data.conversation_id;
                    addMessage(data.response, 'bot');
                } catch (error) {
                    addMessage('Sorry, I encountered an error. Please try again.', 'bot');
                }
            }

            function quickMessage(msg) {
                document.getElementById('userInput').value = msg;
                sendMessage();
            }

            function addMessage(text, sender) {
                const messages = document.getElementById('messages');
                const div = document.createElement('div');
                div.className = 'message ' + sender;
                div.textContent = text;
                messages.appendChild(div);
                messages.scrollTop = messages.scrollHeight;
            }
        </script>
    </body>
    </html>
    """


if __name__ == "__main__":
    import uvicorn
    settings = get_settings()
    uvicorn.run(
        "src.main:app",
        host=settings.host,
        port=settings.port,
        reload=settings.debug
    )
