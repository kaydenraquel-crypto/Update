#!/usr/bin/env python3
"""
NovaAgent System Testing and Demonstration

This script demonstrates how the NovaAgent system works and helps you understand
what's happening when you see agent activity in your NovaSignal Desktop app.
"""

import time
import random
from datetime import datetime, timedelta
from typing import List, Dict, Any

class MockNovaAgentDemo:
    """
    Mock demonstration of the NovaAgent system behavior
    This simulates what's actually happening in your C# desktop app
    """
    
    def __init__(self):
        self.agents = {
            "moving_average": {
                "name": "Moving Average Agent",
                "type": "Strategy",
                "status": "Running",
                "parameters": {
                    "fast_period": 10,
                    "slow_period": 20,
                    "position_size": 100.0,
                    "symbol": "BTCUSDT",
                    "update_interval": 3000
                },
                "performance": {
                    "total_pnl": 0.0,
                    "daily_pnl": 0.0,
                    "total_trades": 0,
                    "winning_trades": 0,
                    "last_signal": None
                }
            },
            "risk_manager": {
                "name": "Risk Manager Agent", 
                "type": "Risk",
                "status": "Running",
                "parameters": {
                    "max_portfolio_risk": 0.02,
                    "max_position_size": 0.10,
                    "stop_loss_percent": 0.02,
                    "max_daily_loss": 0.05,
                    "portfolio_value": 100000.0
                },
                "performance": {
                    "total_pnl": 0.0,
                    "risk_events": 0,
                    "positions_monitored": 0
                }
            }
        }
        
        self.price_history = self._generate_initial_price_data()
        self.ma_fast_history = []
        self.ma_slow_history = []
        self.current_position = None
        self.trade_signals = []
        
    def _generate_initial_price_data(self) -> List[float]:
        """Generate realistic Bitcoin price data"""
        base_price = 45000.0
        prices = []
        
        for i in range(50):  # Start with 50 data points
            # Random walk with slight upward bias
            change = random.uniform(-200, 250)  # Slightly bullish bias
            base_price = max(base_price + change, 20000)  # Don't go below $20k
            prices.append(base_price)
            
        return prices
    
    def _calculate_moving_averages(self):
        """Calculate fast and slow moving averages"""
        fast_period = self.agents["moving_average"]["parameters"]["fast_period"]
        slow_period = self.agents["moving_average"]["parameters"]["slow_period"]
        
        if len(self.price_history) >= fast_period:
            fast_ma = sum(self.price_history[-fast_period:]) / fast_period
            self.ma_fast_history.append(fast_ma)
            
        if len(self.price_history) >= slow_period:
            slow_ma = sum(self.price_history[-slow_period:]) / slow_period
            self.ma_slow_history.append(slow_ma)
            
        # Keep only last 50 MA values
        if len(self.ma_fast_history) > 50:
            self.ma_fast_history.pop(0)
        if len(self.ma_slow_history) > 50:
            self.ma_slow_history.pop(0)
    
    def _check_trading_signals(self):
        """Check for moving average crossover signals"""
        if len(self.ma_fast_history) < 2 or len(self.ma_slow_history) < 2:
            return None
            
        current_fast = self.ma_fast_history[-1]
        previous_fast = self.ma_fast_history[-2]
        current_slow = self.ma_slow_history[-1]
        previous_slow = self.ma_slow_history[-2]
        
        # Bullish crossover (fast MA crosses above slow MA)
        if previous_fast <= previous_slow and current_fast > current_slow:
            return self._generate_buy_signal(current_fast, current_slow)
            
        # Bearish crossover (fast MA crosses below slow MA)  
        elif previous_fast >= previous_slow and current_fast < current_slow:
            return self._generate_sell_signal(current_fast, current_slow)
            
        return None
    
    def _generate_buy_signal(self, fast_ma, slow_ma):
        """Generate a buy signal"""
        price = self.price_history[-1]
        signal = {
            "agent": "Moving Average Agent",
            "action": "BUY",
            "symbol": "BTCUSDT",
            "price": price,
            "quantity": self.agents["moving_average"]["parameters"]["position_size"],
            "reason": f"Bullish crossover: Fast MA ({fast_ma:.2f}) > Slow MA ({slow_ma:.2f})",
            "timestamp": datetime.now(),
            "confidence": random.uniform(0.6, 0.9)
        }
        
        self.current_position = {
            "type": "LONG",
            "entry_price": price,
            "quantity": signal["quantity"],
            "entry_time": datetime.now()
        }
        
        return signal
    
    def _generate_sell_signal(self, fast_ma, slow_ma):
        """Generate a sell signal"""
        price = self.price_history[-1]
        signal = {
            "agent": "Moving Average Agent", 
            "action": "SELL",
            "symbol": "BTCUSDT",
            "price": price,
            "quantity": self.agents["moving_average"]["parameters"]["position_size"],
            "reason": f"Bearish crossover: Fast MA ({fast_ma:.2f}) < Slow MA ({slow_ma:.2f})",
            "timestamp": datetime.now(),
            "confidence": random.uniform(0.6, 0.9)
        }
        
        # Close any existing long position
        if self.current_position and self.current_position["type"] == "LONG":
            self._close_position(price)
            
        self.current_position = {
            "type": "SHORT",
            "entry_price": price,
            "quantity": signal["quantity"],
            "entry_time": datetime.now()
        }
        
        return signal
    
    def _close_position(self, exit_price):
        """Close current position and calculate P&L"""
        if not self.current_position:
            return
            
        entry_price = self.current_position["entry_price"]
        quantity = self.current_position["quantity"]
        
        if self.current_position["type"] == "LONG":
            pnl = (exit_price - entry_price) * quantity
        else:  # SHORT
            pnl = (entry_price - exit_price) * quantity
            
        # Update performance metrics
        agent = self.agents["moving_average"]["performance"]
        agent["total_pnl"] += pnl
        agent["daily_pnl"] += pnl
        agent["total_trades"] += 1
        
        if pnl > 0:
            agent["winning_trades"] += 1
            
        print(f"    💰 Position closed: {pnl:+.2f} USD P&L")
        
    def _check_risk_management(self):
        """Simulate risk management checks"""
        if not self.current_position:
            return []
            
        current_price = self.price_history[-1]
        entry_price = self.current_position["entry_price"]
        risk_events = []
        
        # Check stop-loss
        stop_loss_pct = self.agents["risk_manager"]["parameters"]["stop_loss_percent"]
        
        if self.current_position["type"] == "LONG":
            stop_price = entry_price * (1 - stop_loss_pct)
            if current_price <= stop_price:
                risk_events.append({
                    "type": "STOP_LOSS_TRIGGERED",
                    "message": f"Stop-loss triggered for LONG at ${current_price:.2f}",
                    "severity": "MEDIUM"
                })
                self._close_position(current_price)
                self.current_position = None
                
        else:  # SHORT
            stop_price = entry_price * (1 + stop_loss_pct)
            if current_price >= stop_price:
                risk_events.append({
                    "type": "STOP_LOSS_TRIGGERED", 
                    "message": f"Stop-loss triggered for SHORT at ${current_price:.2f}",
                    "severity": "MEDIUM"
                })
                self._close_position(current_price)
                self.current_position = None
                
        return risk_events
    
    def simulate_tick(self):
        """Simulate one market tick and agent processing"""
        # Generate new price
        last_price = self.price_history[-1]
        price_change = random.uniform(-300, 350)  # Realistic BTC volatility
        new_price = max(last_price + price_change, 20000)
        self.price_history.append(new_price)
        
        # Keep only last 100 prices
        if len(self.price_history) > 100:
            self.price_history.pop(0)
            
        # Calculate moving averages
        self._calculate_moving_averages()
        
        # Check for trading signals
        signal = self._check_trading_signals()
        
        # Check risk management
        risk_events = self._check_risk_management()
        
        return {
            "price": new_price,
            "price_change": price_change,
            "fast_ma": self.ma_fast_history[-1] if self.ma_fast_history else None,
            "slow_ma": self.ma_slow_history[-1] if self.ma_slow_history else None,
            "signal": signal,
            "risk_events": risk_events,
            "position": self.current_position
        }
    
    def print_agent_status(self):
        """Print current agent status like in the desktop app"""
        print("\n" + "="*60)
        print("🤖 NOVAAGENT SYSTEM STATUS")
        print("="*60)
        
        for agent_id, agent in self.agents.items():
            status_color = {
                "Running": "🟢",
                "Paused": "🟡", 
                "Error": "🔴",
                "Stopped": "⚪"
            }
            
            print(f"{status_color.get(agent['status'], '🔵')} {agent['name']} - {agent['status']}")
            
            if agent["type"] == "Strategy":
                perf = agent["performance"]
                win_rate = (perf["winning_trades"] / perf["total_trades"]) * 100 if perf["total_trades"] > 0 else 0
                print(f"    📊 Total P&L: ${perf['total_pnl']:+.2f}")
                print(f"    📈 Trades: {perf['total_trades']} (Win Rate: {win_rate:.1f}%)")
                print(f"    ⚙️ Parameters: Fast={agent['parameters']['fast_period']}, Slow={agent['parameters']['slow_period']}")
                
            elif agent["type"] == "Risk":
                print(f"    💼 Portfolio Value: ${agent['parameters']['portfolio_value']:,.0f}")
                print(f"    🛡️ Max Risk: {agent['parameters']['max_portfolio_risk']:.1%}")
                print(f"    📏 Max Position: {agent['parameters']['max_position_size']:.1%}")

def run_demo():
    """Run the NovaAgent system demonstration"""
    print("🚀 NovaAgent System Demo")
    print("This simulates what's happening in your NovaSignal Desktop app")
    print("Press Ctrl+C to stop the demo\n")
    
    demo = MockNovaAgentDemo()
    tick_count = 0
    
    try:
        while True:
            tick_count += 1
            timestamp = datetime.now().strftime("%H:%M:%S")
            
            # Simulate market tick
            result = demo.simulate_tick()
            
            # Print price update
            change_symbol = "📈" if result["price_change"] > 0 else "📉"
            print(f"[{timestamp}] {change_symbol} BTC Price: ${result['price']:,.2f} (Change: ${result['price_change']:+.2f})")
            
            # Print moving averages if available
            if result["fast_ma"] and result["slow_ma"]:
                print(f"    📊 Fast MA: ${result['fast_ma']:.2f}, Slow MA: ${result['slow_ma']:.2f}")
            
            # Print current position
            if result["position"]:
                entry_price = result["position"]["entry_price"]
                current_pnl = (result["price"] - entry_price) * result["position"]["quantity"]
                if result["position"]["type"] == "SHORT":
                    current_pnl = -current_pnl
                print(f"    💼 Position: {result['position']['type']} @ ${entry_price:.2f} (P&L: ${current_pnl:+.2f})")
            
            # Print trading signals
            if result["signal"]:
                signal = result["signal"]
                print(f"    🎯 TRADE SIGNAL: {signal['action']} {signal['quantity']} {signal['symbol']} @ ${signal['price']:.2f}")
                print(f"        Reason: {signal['reason']}")
                print(f"        Confidence: {signal['confidence']:.1%}")
                demo.trade_signals.append(signal)
            
            # Print risk events
            for event in result["risk_events"]:
                severity_icon = {"LOW": "ℹ️", "MEDIUM": "⚠️", "HIGH": "🚨", "CRITICAL": "🆘"}
                print(f"    {severity_icon.get(event['severity'], '⚠️')} RISK EVENT: {event['message']}")
                demo.agents["risk_manager"]["performance"]["risk_events"] += 1
            
            # Print agent status every 10 ticks
            if tick_count % 10 == 0:
                demo.print_agent_status()
                print(f"\n📊 System Statistics after {tick_count} ticks:")
                print(f"    💹 Total Signals Generated: {len(demo.trade_signals)}")
                print(f"    🛡️ Risk Events: {demo.agents['risk_manager']['performance']['risk_events']}")
                print(f"    📈 Current Position: {'YES' if result['position'] else 'NONE'}")
                
            print("-" * 60)
            time.sleep(2)  # Simulate real-time updates every 2 seconds
            
    except KeyboardInterrupt:
        print("\n\n🔚 Demo stopped by user")
        
        # Final summary
        demo.print_agent_status()
        
        print(f"\n📊 FINAL SUMMARY:")
        print(f"Total Ticks Processed: {tick_count}")
        print(f"Trading Signals Generated: {len(demo.trade_signals)}")
        print(f"Risk Events: {demo.agents['risk_manager']['performance']['risk_events']}")
        
        ma_perf = demo.agents["moving_average"]["performance"]
        print(f"\n💰 Moving Average Agent Performance:")
        print(f"Total P&L: ${ma_perf['total_pnl']:+.2f}")
        print(f"Total Trades: {ma_perf['total_trades']}")
        
        if ma_perf["total_trades"] > 0:
            win_rate = (ma_perf["winning_trades"] / ma_perf["total_trades"]) * 100
            print(f"Win Rate: {win_rate:.1f}%")
        
        print("\n🎉 This demonstrates what your NovaAgent system does in the desktop app!")

if __name__ == "__main__":
    run_demo()
