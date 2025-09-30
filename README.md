# Groq Chatbot

A modern, responsive chatbot application built with Flask and powered by Groq's lightning-fast LLM API. This chatbot features a sleek, contemporary UI with smooth animations and an intuitive user experience.

## Features

- 🚀 **Lightning Fast**: Powered by Groq's high-performance LLM API
- 🎨 **Modern UI**: Beautiful dark theme with glass-morphism effects
- 💬 **Real-time Chat**: Instant responses with typing indicators
- ⚙️ **Customizable**: Adjustable temperature, memory, and model selection
- 📱 **Responsive**: Works seamlessly on desktop and mobile devices
- 🔄 **Session Management**: Persistent conversation history
- ✨ **Smooth Animations**: Polished user experience with transitions

## Screenshots

The chatbot features a modern interface with:
- Welcome section with quick action buttons
- Auto-resizing input field
- Smooth message animations
- Status indicators
- Settings modal for customization

## Prerequisites

- Python 3.8 or higher
- A Groq API key (get one at [console.groq.com](https://console.groq.com))

## Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/Chiru9604/Chatbot-Using-Groq.git
   cd Chatbot-Using-Groq
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   - Create a `.env` file in the project root
   - Add your Groq API key:
   ```
   GROQ_API_KEY=your_groq_api_key_here
   ```

## Usage

1. **Start the application**
   ```bash
   python flask_app.py
   ```

2. **Open your browser**
   - Navigate to `http://localhost:5000`
   - Start chatting with the AI assistant!

## Configuration

The chatbot supports several configuration options through the settings panel:

- **Model Selection**: Choose from various Groq models
- **Temperature**: Control response creativity (0.0 - 1.0)
- **Memory**: Set conversation context length

## Project Structure

```
Groq Chatbot/
├── flask_app.py          # Main Flask application
├── templates/
│   └── index.html        # HTML template
├── static/
│   ├── styles.css        # Modern CSS styling
│   └── app.js           # JavaScript functionality
├── requirements.txt      # Python dependencies
├── .env                 # Environment variables (create this)
├── .gitignore           # Git ignore rules
└── README.md            # This file
```

## API Endpoints

- `GET /` - Main chatbot interface
- `POST /api/chat` - Send messages and get responses
- `GET /api/history` - Retrieve conversation history
- `POST /api/settings` - Update chatbot settings

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source and available under the [MIT License](LICENSE).

## Support

If you encounter any issues or have questions, please open an issue on GitHub.

---

**Note**: Make sure to keep your Groq API key secure and never commit it to version control. The `.env` file is already included in `.gitignore` to prevent accidental commits.