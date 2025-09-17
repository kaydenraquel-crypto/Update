import React, { useState, useEffect, useRef } from 'react';
import { Send, Bot, User, TrendingUp, AlertTriangle, Target, Settings } from 'lucide-react';

interface Message {
  id: string;
  content: string;
  sender: 'user' | 'ai';
  timestamp: Date;
  type?: 'text' | 'recommendation' | 'analysis';
  data?: any;
}

interface Recommendation {
  action: string;
  symbol: string;
  confidence: number;
  entry_price: number;
  target_price: number;
  stop_loss: number;
  rationale: string;
}

interface SuperNovaChatProps {
  onRecommendation?: (recommendation: Recommendation) => void;
  className?: string;
}

const SuperNovaChat: React.FC<SuperNovaChatProps> = ({ onRecommendation, className = '' }) => {
  const [messages, setMessages] = useState<Message[]>([
    {
      id: '1',
      content: '👋 Hey there! I\'m SuperNova, your AI trading mentor. Ask me anything about markets, get stock recommendations, or chat about trading strategies!',
      sender: 'ai',
      timestamp: new Date(),
      type: 'text'
    }
  ]);

  const [inputValue, setInputValue] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const [isConnected, setIsConnected] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement>(null);
  const inputRef = useRef<HTMLInputElement>(null);

  const API_BASE = process.env.REACT_APP_AI_SERVICE_URL || 'http://localhost:5001';

  useEffect(() => {
    scrollToBottom();
  }, [messages]);

  useEffect(() => {
    checkConnection();
    const interval = setInterval(checkConnection, 30000); // Check every 30 seconds
    return () => clearInterval(interval);
  }, []);

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  };

  const checkConnection = async () => {
    try {
      const response = await fetch(`${API_BASE}/health`);
      setIsConnected(response.ok);
    } catch (error) {
      setIsConnected(false);
    }
  };

  const sendMessage = async () => {
    if (!inputValue.trim() || isLoading) return;

    const userMessage: Message = {
      id: Date.now().toString(),
      content: inputValue,
      sender: 'user',
      timestamp: new Date(),
      type: 'text'
    };

    setMessages(prev => [...prev, userMessage]);
    setInputValue('');
    setIsLoading(true);

    try {
      const response = await fetch(`${API_BASE}/ai/chat`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          query: inputValue,
          portfolio_value: 10000
        })
      });

      if (!response.ok) {
        throw new Error(`HTTP error! status: ${response.status}`);
      }

      const data = await response.json();

      const aiMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: data.response || 'I apologize, I encountered an issue processing your request.',
        sender: 'ai',
        timestamp: new Date(),
        type: data.insights && data.insights.length > 0 ? 'analysis' : 'text',
        data: data
      };

      setMessages(prev => [...prev, aiMessage]);

      // If there's a recommendation, trigger the callback
      if (data.insights) {
        const recommendation = data.insights.find((insight: any) =>
          insight.type === 'recommendation' && insight.data
        );

        if (recommendation && onRecommendation) {
          onRecommendation(recommendation.data);
        }
      }

    } catch (error) {
      console.error('Error sending message:', error);

      const errorMessage: Message = {
        id: (Date.now() + 1).toString(),
        content: 'Sorry, I encountered an error. Please make sure the AI service is running and try again.',
        sender: 'ai',
        timestamp: new Date(),
        type: 'text'
      };

      setMessages(prev => [...prev, errorMessage]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyPress = (e: React.KeyboardEvent) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      sendMessage();
    }
  };

  const quickActions = [
    { text: '💎 High Risk Crypto', query: 'I want high-risk crypto recommendations' },
    { text: '🛡️ Safe Stocks', query: 'Give me safe stock recommendations' },
    { text: '📊 Market Analysis', query: 'Analyze current market conditions' },
    { text: '🎯 Portfolio Review', query: 'Review my portfolio allocation' }
  ];

  const handleQuickAction = (query: string) => {
    setInputValue(query);
    setTimeout(() => sendMessage(), 100);
  };

  const formatMessage = (message: Message) => {
    if (message.type === 'analysis' && message.data?.insights) {
      return (
        <div className="space-y-3">
          <div className="text-white">{message.content}</div>

          {message.data.insights.map((insight: any, index: number) => (
            <div key={index} className="bg-blue-900/30 rounded-lg p-3 border border-blue-500/30">
              <div className="flex items-center gap-2 mb-2">
                <div className="w-2 h-2 rounded-full bg-blue-400"></div>
                <span className="text-blue-300 text-sm font-medium">
                  {insight.type.replace('_', ' ').toUpperCase()}
                </span>
                <span className="text-xs text-gray-400">
                  {(insight.confidence * 100).toFixed(1)}% confidence
                </span>
              </div>
              <p className="text-gray-300 text-sm">{insight.message}</p>

              {insight.data && insight.data.action && (
                <div className="mt-2 flex items-center gap-4 text-xs">
                  <span className={`px-2 py-1 rounded ${
                    insight.data.action === 'BUY'
                      ? 'bg-green-600 text-white'
                      : insight.data.action === 'SELL'
                      ? 'bg-red-600 text-white'
                      : 'bg-yellow-600 text-black'
                  }`}>
                    {insight.data.action} {insight.data.symbol}
                  </span>

                  {insight.data.entry_price && (
                    <span className="text-gray-400">
                      Entry: ${insight.data.entry_price.toFixed(2)}
                    </span>
                  )}

                  {insight.data.target_price && (
                    <span className="text-green-400">
                      Target: ${insight.data.target_price.toFixed(2)}
                    </span>
                  )}
                </div>
              )}
            </div>
          ))}
        </div>
      );
    }

    return <div className="text-white">{message.content}</div>;
  };

  return (
    <div className={`bg-gray-900 border border-gray-700 rounded-lg flex flex-col h-full ${className}`}>
      {/* Header */}
      <div className="bg-gradient-to-r from-blue-600 to-purple-600 p-4 rounded-t-lg">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 bg-yellow-400 rounded-full flex items-center justify-center">
              <Bot className="w-5 h-5 text-gray-900" />
            </div>
            <div>
              <h3 className="text-white font-semibold">SuperNova AI</h3>
              <p className="text-blue-100 text-sm">Your AI Trading Mentor</p>
            </div>
          </div>

          <div className="flex items-center gap-2">
            <div className={`w-2 h-2 rounded-full ${isConnected ? 'bg-green-400' : 'bg-red-400'}`}></div>
            <span className="text-xs text-blue-100">
              {isConnected ? 'Online' : 'Offline'}
            </span>
            <Settings className="w-4 h-4 text-blue-100 cursor-pointer hover:text-white" />
          </div>
        </div>
      </div>

      {/* Messages */}
      <div className="flex-1 overflow-y-auto p-4 space-y-4">
        {messages.map((message) => (
          <div
            key={message.id}
            className={`flex gap-3 ${message.sender === 'user' ? 'justify-end' : 'justify-start'}`}
          >
            {message.sender === 'ai' && (
              <div className="w-6 h-6 bg-blue-600 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <Bot className="w-4 h-4 text-white" />
              </div>
            )}

            <div
              className={`max-w-xs lg:max-w-md px-4 py-2 rounded-lg ${
                message.sender === 'user'
                  ? 'bg-blue-600 text-white'
                  : 'bg-gray-800 border border-gray-700'
              }`}
            >
              {formatMessage(message)}
              <div className="text-xs opacity-60 mt-1">
                {message.timestamp.toLocaleTimeString()}
              </div>
            </div>

            {message.sender === 'user' && (
              <div className="w-6 h-6 bg-gray-600 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
                <User className="w-4 h-4 text-white" />
              </div>
            )}
          </div>
        ))}

        {isLoading && (
          <div className="flex gap-3 justify-start">
            <div className="w-6 h-6 bg-blue-600 rounded-full flex items-center justify-center flex-shrink-0 mt-1">
              <Bot className="w-4 h-4 text-white" />
            </div>
            <div className="bg-gray-800 border border-gray-700 px-4 py-2 rounded-lg">
              <div className="flex items-center gap-2">
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce"></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0.1s' }}></div>
                <div className="w-2 h-2 bg-blue-400 rounded-full animate-bounce" style={{ animationDelay: '0.2s' }}></div>
                <span className="text-gray-400 text-sm ml-2">SuperNova is thinking...</span>
              </div>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Quick Actions */}
      {messages.length === 1 && (
        <div className="px-4 pb-2">
          <div className="grid grid-cols-2 gap-2">
            {quickActions.map((action, index) => (
              <button
                key={index}
                onClick={() => handleQuickAction(action.query)}
                className="text-xs bg-gray-800 hover:bg-gray-700 text-gray-300 hover:text-white
                         border border-gray-600 rounded-lg py-2 px-3 transition-colors"
              >
                {action.text}
              </button>
            ))}
          </div>
        </div>
      )}

      {/* Input */}
      <div className="p-4 border-t border-gray-700">
        <div className="flex gap-2">
          <input
            ref={inputRef}
            type="text"
            value={inputValue}
            onChange={(e) => setInputValue(e.target.value)}
            onKeyPress={handleKeyPress}
            placeholder="Ask SuperNova anything about trading..."
            className="flex-1 bg-gray-800 border border-gray-600 rounded-lg px-4 py-2
                     text-white placeholder-gray-400 focus:outline-none focus:border-blue-500"
            disabled={isLoading}
          />
          <button
            onClick={sendMessage}
            disabled={!inputValue.trim() || isLoading}
            className="bg-blue-600 hover:bg-blue-700 disabled:bg-gray-600 disabled:cursor-not-allowed
                     text-white rounded-lg px-4 py-2 transition-colors"
          >
            <Send className="w-4 h-4" />
          </button>
        </div>

        <div className="text-xs text-gray-500 mt-2 text-center">
          {isConnected
            ? '🟢 SuperNova AI is online and ready to help'
            : '🔴 SuperNova AI is offline - check your connection'
          }
        </div>
      </div>
    </div>
  );
};

export default SuperNovaChat;