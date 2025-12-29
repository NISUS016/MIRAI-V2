# Mirai AI Avatar V2 (Web Pivot)

Mirai is a real-time, interactive AI avatar designed to provide a visually engaging conversational experience. It combines local LLM intelligence with high-quality text-to-speech and a reactive visual interface.

## 🌟 Features

*   **Visual Core**: "Mirai Orb" - A volumetric, gradient-based energy orb that reacts to speech and "thinking" states.
*   **Audio Engine**: Low-latency TTS using `kokoro-onnx` with adaptive intonation handling.
*   **Intelligence**: Integration with local LLMs (via LM Studio) for private, offline interactions.
*   **Interface**: 
    *   Currently: Pygame-based reactive window with "Cinematic HUD".
    *   Planned: Modern Web/React frontend (Phase 10).

## 🚀 Getting Started

### Prerequisites

*   Python 3.10+
*   [LM Studio](https://lmstudio.ai/) (running a local server)
*   Required Python packages (see `requirements.txt`)

### Installation

1.  Clone the repository:
    ```bash
    git clone https://github.com/YOUR_USERNAME/mirai-ai-avatar.git
    cd mirai-ai-avatar
    ```

2.  Install dependencies:
    ```bash
    pip install -r requirements.txt
    ```

3.  **Model Setup**: 
    *   Download `kokoro-v1.0.onnx` and `voices-v1.0.bin`.
    *   Place them in the `models/` directory.

### Usage

1.  Start your local LM Studio server.
2.  Run the application:
    ```bash
    python -m src.main
    ```

## 📂 Project Structure

*   `src/` - Core source code (Main loop, Display, Handlers).
*   `config/` - Configuration settings and system prompts.
*   `models/` - (Ignored) Place your ONNX and Voice binary files here.
*   `output/` - (Ignored) Generated audio artifacts.

## 🤝 Contributing

This project is currently in active development (Phase 9/10). 

## 📄 License

[MIT License](LICENSE)
