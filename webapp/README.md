# NovaSignal Suite - Modern Web Application

A modern, responsive web application for the NovaSignal trading platform built with React, TypeScript, and Vite.

## 🚀 Features

- **Modern React Architecture**: Built with React 18, TypeScript, and modern hooks
- **Real-time Trading Charts**: Integration with ChartNova for advanced charting
- **Responsive Design**: Mobile-first design with Tailwind CSS
- **State Management**: Zustand for lightweight state management
- **Authentication**: Secure user authentication and session management
- **Trading Interface**: Advanced trading tools and order management
- **Portfolio Management**: Real-time portfolio tracking and analytics
- **WebSocket Integration**: Real-time data streaming for prices and updates

## 🛠️ Technology Stack

- **Frontend Framework**: React 18 with TypeScript
- **Build Tool**: Vite 5.x
- **Styling**: Tailwind CSS with custom design system
- **State Management**: Zustand
- **Data Fetching**: React Query + Axios
- **Routing**: React Router DOM
- **Charts**: ChartNova (integrated)
- **Icons**: Lucide React
- **Animations**: Framer Motion

## 🏗️ Project Structure

```
webapp/
├── src/
│   ├── components/          # Reusable UI components
│   │   ├── charts/         # Chart components and ChartNova integration
│   │   └── layout/         # Layout components (Header, Sidebar, etc.)
│   ├── pages/              # Page components
│   │   ├── Dashboard.tsx   # Main dashboard with portfolio overview
│   │   ├── Trading.tsx     # Advanced trading interface
│   │   ├── Portfolio.tsx   # Portfolio management
│   │   ├── Markets.tsx     # Market data and analysis
│   │   ├── Settings.tsx    # User settings and preferences
│   │   └── Login.tsx       # Authentication page
│   ├── stores/             # Zustand state stores
│   ├── services/           # API services and WebSocket management
│   ├── types/              # TypeScript type definitions
│   ├── hooks/              # Custom React hooks
│   ├── utils/              # Utility functions
│   └── assets/             # Static assets
├── public/                 # Public assets
└── dist/                   # Build output
```

## 🚦 Getting Started

### Prerequisites

- Node.js 16.0 or higher
- npm 8.0 or higher

### Installation

1. **Navigate to the webapp directory**:
   ```bash
   cd webapp
   ```

2. **Install dependencies**:
   ```bash
   npm install
   ```

3. **Start the development server**:
   ```bash
   npm run dev
   ```

4. **Open your browser** and navigate to `http://localhost:3003` (or the port shown in the terminal)

### Demo Login

Use these credentials to access the demo:
- **Email**: `demo@novasignal.com`
- **Password**: `demo123`

## 📜 Available Scripts

- `npm run dev` - Start development server with hot reload
- `npm run build` - Build for production
- `npm run preview` - Preview production build locally
- `npm run test` - Run tests
- `npm run lint` - Run ESLint
- `npm run format` - Format code with Prettier
- `npm run type-check` - Run TypeScript type checking

## 🎨 Design System

The application uses a custom design system based on Tailwind CSS with:

- **Dark Theme**: Modern dark UI optimized for trading
- **Color Palette**:
  - Primary: Blue (`#2563eb`)
  - Bullish: Green (`#22c55e`)
  - Bearish: Red (`#ef4444`)
- **Typography**: Inter font family with JetBrains Mono for monospace
- **Components**: Consistent button styles, cards, inputs, and layouts

## 🔌 API Integration

The webapp is designed to integrate with backend services:

- **REST API**: `/api/*` endpoints for data fetching
- **WebSocket**: `/ws` for real-time data streaming
- **Authentication**: JWT-based authentication

Configure API endpoints in the environment variables:
- `VITE_API_BASE_URL` - Backend API URL (default: `http://localhost:8000`)
- `VITE_WS_BASE_URL` - WebSocket URL (default: `ws://localhost:8001`)

## 📊 ChartNova Integration

The webapp includes integration with the ChartNova charting library:

- **Real-time Charts**: Live price data and candlestick charts
- **Technical Indicators**: RSI, MACD, Moving Averages, and more
- **Drawing Tools**: Trend lines, shapes, and annotations
- **Multiple Timeframes**: 1m, 5m, 15m, 1h, 4h, 1d, 1w
- **Responsive Design**: Charts adapt to screen size

## 🔧 Configuration

### Environment Variables

Create a `.env` file in the webapp root:

```env
VITE_API_BASE_URL=http://localhost:8000
VITE_WS_BASE_URL=ws://localhost:8001
VITE_APP_NAME=NovaSignal Suite
VITE_APP_VERSION=1.0.0
```

### Build Configuration

The Vite configuration includes:

- TypeScript support with path mapping
- Hot module replacement
- API proxy for development
- Optimized production builds
- Code splitting for better performance

## 🚀 Deployment

### Development Deployment

```bash
npm run build
npm run preview
```

### Production Deployment

1. **Build the application**:
   ```bash
   npm run build
   ```

2. **Deploy the `dist` folder** to your web server or CDN

3. **Configure environment variables** for production

## 🔒 Security

- **Authentication**: Secure JWT-based authentication
- **API Security**: Request interceptors for token management
- **Input Validation**: Form validation and sanitization
- **HTTPS**: Ensure HTTPS in production

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting
5. Submit a pull request

## 📄 License

This project is licensed under the Apache 2.0 License.

## 🔗 Related Projects

- **ChartNova**: Advanced charting library
- **NovaSignal Desktop**: WPF desktop application
- **NovaSignal Backend**: API and data services

---

Built with ❤️ by the Nova Signal Development Team