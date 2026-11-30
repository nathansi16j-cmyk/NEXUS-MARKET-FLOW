
from fastapi import FastAPI
from fastapi.responses import HTMLResponse
from datetime import datetime, timezone

app = FastAPI(
    title="NEXUS MARKET FLOW",
    version="2.0.0"
)

@app.get("/health")
def health():
    return {"status": "online"}

@app.get("/api/status")
def status():
    return {
        "system": "NEXUS MARKET FLOW",
        "version": "2.0.0",
        "live_scanner": "initializing",
        "prematch_scanner": "initializing",
        "timestamp": datetime.now(timezone.utc).isoformat()
    }

@app.get("/", response_class=HTMLResponse)
def dashboard():
    return """
    <!DOCTYPE html>
    <html>
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1">
        <title>NEXUS MARKET FLOW</title>
        <link rel="stylesheet" href="/static/style.css">
    </head>
    <body>
        <header>
            <h1>NEXUS</h1>
            <p>MARKET FLOW 2.0 | INTELLIGENCE TERMINAL</p>
            <span>● SYSTEM ONLINE</span>
        </header>

        <main>
            <h2>MARKET OVERVIEW</h2>

            <section class="grid">
                <article class="card">
                    LIVE MATCHES
                    <strong id="live">--</strong>
                </article>

                <article class="card">
                    WRONG LINES
                    <strong id="wrong">--</strong>
                </article>

                <article class="card">
                    STEAM MOVES
                    <strong id="steam">--</strong>
                </article>

                <article class="card">
                    PREMATCH
                    <strong id="prematch">--</strong>
                </article>
            </section>

            <h2>INTELLIGENCE MODULES</h2>

            <section class="grid">
                <article class="card">WRONG LINE DETECTOR</article>
                <article class="card">ODDS DROP DETECTOR</article>
                <article class="card">STEAM MOVE DETECTOR</article>
                <article class="card">MONEY FLOW DETECTOR</article>
                <article class="card">LINE MISMATCH DETECTOR</article>
                <article class="card">HISTORICAL ANALYSIS</article>
            </section>

            <footer>
                NEXUS MARKET FLOW 2.0
            </footer>
        </main>

        <script>
        async function update() {
            try {
                const r = await fetch('/api/status');
                const data = await r.json();
                document.getElementById('prematch').textContent =
                    data.prematch_scanner.toUpperCase();
            } catch (e) {
                console.error(e);
            }
        }
        update();
        setInterval(update, 10000);
        </script>
    </body>
    </html>
    """

