# NovaSignal Desktop Trading Suite

## 🚀 Complete Trading Platform with AI Integration

NovaSignal Desktop is a comprehensive trading platform featuring:
- **Desktop Application** (WPF/C#)
- **Web Application** (React/TypeScript)
- **AI Trading Assistant** (SuperNova AI)
- **Real-time Market Data**
- **Advanced Charting** (ChartNova Engine)
- **Automated Updates** (GitHub Releases)

## 📦 Quick Start

### Desktop Version
```bash
# Run the launcher
./launcher/bin/Release/net8.0-windows/win-x64/NovaSignalLauncher.exe
```

### Web Version
```bash
# Start the webapp
cd webapp
npm install
npm run dev
```

## 🔧 Project Structure

```
NovaSignal-Desktop/
├── launcher/              # Windows launcher application
├── frontend/
│   ├── desktop-ui/        # WPF desktop application
│   └── webapp/            # React web application
├── backend/               # Python trading services
├── supernova/             # AI components
└── docs/                  # Documentation
```

## 🔄 Update System

This repository is configured for automatic updates via GitHub Releases:

1. **Create a Release** on GitHub with version tag (e.g., `v1.0.1`)
2. **Attach application files** as release assets
3. **Launcher automatically detects** new versions
4. **Users can update** with one click

## 🛠 Development

### Prerequisites
- .NET 8.0+ (Desktop app)
- Node.js 18+ (Web app)
- Python 3.9+ (Backend services)

### Building
```bash
# Desktop app
cd frontend/desktop-ui
dotnet build -c Release

# Web app
cd webapp
npm run build

# Launcher
cd launcher
dotnet build -c Release
```

## 📋 Features

### Trading Features
- ✅ Real-time market data
- ✅ Advanced charting with indicators
- ✅ Portfolio management
- ✅ Risk management tools
- ✅ Automated trading strategies

### AI Features
- ✅ SuperNova AI assistant
- ✅ Market sentiment analysis
- ✅ Predictive analytics
- ✅ News sentiment analysis
- ✅ Smart alerts

### Technical Features
- ✅ Multi-platform support (Desktop + Web)
- ✅ Real-time streaming data
- ✅ Secure credential management
- ✅ Automated updates
- ✅ Plugin architecture

## 🔐 Security

- Environment-based configuration
- Encrypted credential storage
- Security scanning with pre-commit hooks
- No hardcoded API keys

## 📖 Documentation

- [Update Setup Guide](UPDATE_SETUP_GUIDE.md)
- [Google Drive Setup](GOOGLE_DRIVE_SETUP.md)
- [Security Features](SECURITY_AUDIT_REPORT.md)
- [WPF Integration](WPF_INTEGRATION_GUIDE.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and security checks
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 🏷️ Latest Release

Check the [Releases](https://github.com/kaydenraquel-crypto/Update/releases) page for the latest version and update your installation.

---

**Built with ❤️ for traders who demand excellence**