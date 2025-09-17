"""
Performance Monitoring & Optimization System
===========================================

Advanced monitoring, metrics collection, and performance optimization
for the NovaSignal real-time streaming system.

Features:
- Real-time performance metrics collection
- System health monitoring
- Automatic performance optimization
- Resource usage tracking
- Alert system for performance issues
- Detailed analytics and reporting
"""

import asyncio
import logging
import time
import psutil
import json
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, asdict
from collections import deque, defaultdict
import numpy as np
import threading
from concurrent.futures import ThreadPoolExecutor
import gc
import sys
import traceback
from contextlib import asynccontextmanager

# Configure logging
logger = logging.getLogger(__name__)

@dataclass
class PerformanceMetric:
    """Performance metric data point"""
    timestamp: datetime
    metric_name: str
    value: float
    unit: str
    source: str
    metadata: Optional[Dict[str, Any]] = None

@dataclass
class SystemHealth:
    """System health snapshot"""
    timestamp: datetime
    cpu_usage_percent: float
    memory_usage_percent: float
    memory_available_gb: float
    disk_usage_percent: float
    network_connections: int
    process_count: int
    thread_count: int
    load_average: Optional[List[float]] = None

@dataclass
class StreamingMetrics:
    """Streaming-specific performance metrics"""
    timestamp: datetime
    active_connections: int
    messages_per_second: float
    bytes_per_second: float
    average_latency_ms: float
    max_latency_ms: float
    error_rate_percent: float
    cache_hit_rate_percent: float
    database_query_time_ms: float
    memory_usage_mb: float

@dataclass
class PerformanceAlert:
    """Performance alert"""
    timestamp: datetime
    severity: str  # "info", "warning", "critical"
    component: str
    metric: str
    current_value: float
    threshold: float
    message: str
    suggested_action: Optional[str] = None

class MetricsCollector:
    """Collects and stores performance metrics"""

    def __init__(self, max_samples: int = 10000):
        self.max_samples = max_samples
        self.metrics: Dict[str, deque] = defaultdict(lambda: deque(maxlen=max_samples))
        self.metric_metadata: Dict[str, Dict] = {}
        self.lock = threading.Lock()

    def add_metric(self, metric: PerformanceMetric):
        """Add a performance metric"""
        with self.lock:
            self.metrics[metric.metric_name].append(metric)
            self.metric_metadata[metric.metric_name] = {
                "unit": metric.unit,
                "source": metric.source,
                "last_updated": metric.timestamp
            }

    def get_metric_history(self, metric_name: str,
                          hours: int = 1) -> List[PerformanceMetric]:
        """Get metric history for specified time period"""
        with self.lock:
            if metric_name not in self.metrics:
                return []

            cutoff_time = datetime.now() - timedelta(hours=hours)
            return [
                metric for metric in self.metrics[metric_name]
                if metric.timestamp >= cutoff_time
            ]

    def get_metric_stats(self, metric_name: str,
                        hours: int = 1) -> Optional[Dict[str, float]]:
        """Get statistical summary of metric"""
        history = self.get_metric_history(metric_name, hours)
        if not history:
            return None

        values = [metric.value for metric in history]
        return {
            "count": len(values),
            "min": min(values),
            "max": max(values),
            "mean": np.mean(values),
            "median": np.median(values),
            "std": np.std(values),
            "p95": np.percentile(values, 95),
            "p99": np.percentile(values, 99)
        }

    def get_all_metrics(self) -> Dict[str, Dict]:
        """Get all metric names and metadata"""
        with self.lock:
            return dict(self.metric_metadata)

class SystemMonitor:
    """Monitors system-level performance metrics"""

    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.process = psutil.Process()
        self.monitoring = False
        self.monitor_task = None

    async def start_monitoring(self, interval: float = 5.0):
        """Start system monitoring"""
        if self.monitoring:
            return

        self.monitoring = True
        self.monitor_task = asyncio.create_task(self._monitor_loop(interval))
        logger.info("System monitoring started")

    async def stop_monitoring(self):
        """Stop system monitoring"""
        self.monitoring = False
        if self.monitor_task:
            self.monitor_task.cancel()
            try:
                await self.monitor_task
            except asyncio.CancelledError:
                pass
        logger.info("System monitoring stopped")

    async def _monitor_loop(self, interval: float):
        """Main monitoring loop"""
        while self.monitoring:
            try:
                await self._collect_system_metrics()
                await asyncio.sleep(interval)
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in system monitoring: {e}")
                await asyncio.sleep(interval)

    async def _collect_system_metrics(self):
        """Collect system metrics"""
        timestamp = datetime.now()

        try:
            # CPU usage
            cpu_percent = psutil.cpu_percent(interval=None)
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="system.cpu.usage_percent",
                value=cpu_percent,
                unit="percent",
                source="system_monitor"
            ))

            # Memory usage
            memory = psutil.virtual_memory()
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="system.memory.usage_percent",
                value=memory.percent,
                unit="percent",
                source="system_monitor"
            ))

            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="system.memory.available_gb",
                value=memory.available / (1024**3),
                unit="gigabytes",
                source="system_monitor"
            ))

            # Disk usage
            disk = psutil.disk_usage('/')
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="system.disk.usage_percent",
                value=(disk.used / disk.total) * 100,
                unit="percent",
                source="system_monitor"
            ))

            # Network connections
            connections = len(psutil.net_connections())
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="system.network.connections",
                value=connections,
                unit="count",
                source="system_monitor"
            ))

            # Process-specific metrics
            process_memory = self.process.memory_info()
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="process.memory.rss_mb",
                value=process_memory.rss / (1024**2),
                unit="megabytes",
                source="system_monitor"
            ))

            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="process.memory.vms_mb",
                value=process_memory.vms / (1024**2),
                unit="megabytes",
                source="system_monitor"
            ))

            # Thread count
            thread_count = threading.active_count()
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name="process.threads.count",
                value=thread_count,
                unit="count",
                source="system_monitor"
            ))

        except Exception as e:
            logger.error(f"Error collecting system metrics: {e}")

class StreamingPerformanceMonitor:
    """Monitors streaming-specific performance metrics"""

    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.start_time = time.time()
        self.message_count = 0
        self.byte_count = 0
        self.error_count = 0
        self.latency_samples = deque(maxlen=1000)
        self.last_reset = time.time()

        # Connection tracking
        self.active_connections = 0
        self.connection_events = deque(maxlen=1000)

        # Cache metrics
        self.cache_hits = 0
        self.cache_misses = 0

        # Database metrics
        self.db_query_times = deque(maxlen=100)

    def record_message(self, size_bytes: int, latency_ms: float = None):
        """Record a processed message"""
        self.message_count += 1
        self.byte_count += size_bytes

        if latency_ms is not None:
            self.latency_samples.append(latency_ms)

    def record_error(self):
        """Record an error"""
        self.error_count += 1

    def record_connection_event(self, event_type: str):
        """Record connection event (connect/disconnect)"""
        timestamp = time.time()
        self.connection_events.append((timestamp, event_type))

        if event_type == "connect":
            self.active_connections += 1
        elif event_type == "disconnect":
            self.active_connections = max(0, self.active_connections - 1)

    def record_cache_hit(self):
        """Record cache hit"""
        self.cache_hits += 1

    def record_cache_miss(self):
        """Record cache miss"""
        self.cache_misses += 1

    def record_db_query(self, query_time_ms: float):
        """Record database query time"""
        self.db_query_times.append(query_time_ms)

    def get_current_metrics(self) -> StreamingMetrics:
        """Get current streaming metrics"""
        current_time = time.time()
        time_elapsed = current_time - self.last_reset

        # Calculate rates
        messages_per_second = self.message_count / max(time_elapsed, 1)
        bytes_per_second = self.byte_count / max(time_elapsed, 1)
        error_rate = (self.error_count / max(self.message_count, 1)) * 100

        # Calculate latency stats
        avg_latency = 0
        max_latency = 0
        if self.latency_samples:
            avg_latency = np.mean(self.latency_samples)
            max_latency = np.max(self.latency_samples)

        # Calculate cache hit rate
        total_cache_requests = self.cache_hits + self.cache_misses
        cache_hit_rate = (self.cache_hits / max(total_cache_requests, 1)) * 100

        # Calculate average DB query time
        avg_db_query_time = 0
        if self.db_query_times:
            avg_db_query_time = np.mean(self.db_query_times)

        # Get process memory usage
        process = psutil.Process()
        memory_mb = process.memory_info().rss / (1024**2)

        return StreamingMetrics(
            timestamp=datetime.now(),
            active_connections=self.active_connections,
            messages_per_second=messages_per_second,
            bytes_per_second=bytes_per_second,
            average_latency_ms=avg_latency,
            max_latency_ms=max_latency,
            error_rate_percent=error_rate,
            cache_hit_rate_percent=cache_hit_rate,
            database_query_time_ms=avg_db_query_time,
            memory_usage_mb=memory_mb
        )

    def reset_counters(self):
        """Reset rate counters"""
        self.message_count = 0
        self.byte_count = 0
        self.error_count = 0
        self.cache_hits = 0
        self.cache_misses = 0
        self.last_reset = time.time()

    def record_metrics_to_collector(self):
        """Record current metrics to the metrics collector"""
        metrics = self.get_current_metrics()
        timestamp = metrics.timestamp

        # Record each metric
        metric_mappings = [
            ("streaming.connections.active", metrics.active_connections, "count"),
            ("streaming.throughput.messages_per_second", metrics.messages_per_second, "messages/sec"),
            ("streaming.throughput.bytes_per_second", metrics.bytes_per_second, "bytes/sec"),
            ("streaming.latency.average_ms", metrics.average_latency_ms, "milliseconds"),
            ("streaming.latency.max_ms", metrics.max_latency_ms, "milliseconds"),
            ("streaming.errors.rate_percent", metrics.error_rate_percent, "percent"),
            ("streaming.cache.hit_rate_percent", metrics.cache_hit_rate_percent, "percent"),
            ("streaming.database.query_time_ms", metrics.database_query_time_ms, "milliseconds"),
            ("streaming.memory.usage_mb", metrics.memory_usage_mb, "megabytes")
        ]

        for metric_name, value, unit in metric_mappings:
            self.metrics_collector.add_metric(PerformanceMetric(
                timestamp=timestamp,
                metric_name=metric_name,
                value=value,
                unit=unit,
                source="streaming_monitor"
            ))

class PerformanceAlertManager:
    """Manages performance alerts and thresholds"""

    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.alert_callbacks: List[Callable] = []
        self.thresholds: Dict[str, Dict] = {
            # System thresholds
            "system.cpu.usage_percent": {"warning": 80, "critical": 95},
            "system.memory.usage_percent": {"warning": 85, "critical": 95},
            "system.disk.usage_percent": {"warning": 80, "critical": 90},

            # Streaming thresholds
            "streaming.latency.average_ms": {"warning": 100, "critical": 500},
            "streaming.errors.rate_percent": {"warning": 1, "critical": 5},
            "streaming.memory.usage_mb": {"warning": 1000, "critical": 2000},

            # Connection thresholds
            "streaming.connections.active": {"warning": 500, "critical": 900}
        }
        self.alert_cooldowns: Dict[str, datetime] = {}
        self.cooldown_period = timedelta(minutes=5)  # 5 minute cooldown between alerts

    def add_alert_callback(self, callback: Callable):
        """Add callback for alert notifications"""
        self.alert_callbacks.append(callback)

    def set_threshold(self, metric_name: str, warning: float, critical: float):
        """Set alert thresholds for a metric"""
        self.thresholds[metric_name] = {
            "warning": warning,
            "critical": critical
        }

    async def check_alerts(self):
        """Check all metrics for alert conditions"""
        alerts = []

        for metric_name, thresholds in self.thresholds.items():
            # Get recent metric values
            recent_metrics = self.metrics_collector.get_metric_history(metric_name, hours=0.1)  # Last 6 minutes
            if not recent_metrics:
                continue

            # Get latest value
            latest_metric = recent_metrics[-1]
            current_value = latest_metric.value

            # Check for threshold violations
            alert = self._check_metric_thresholds(metric_name, current_value, thresholds)
            if alert:
                # Check cooldown
                cooldown_key = f"{metric_name}:{alert.severity}"
                if cooldown_key not in self.alert_cooldowns or \
                   datetime.now() - self.alert_cooldowns[cooldown_key] > self.cooldown_period:

                    alerts.append(alert)
                    self.alert_cooldowns[cooldown_key] = datetime.now()

        # Send alerts
        for alert in alerts:
            await self._send_alert(alert)

        return alerts

    def _check_metric_thresholds(self, metric_name: str, value: float,
                                thresholds: Dict) -> Optional[PerformanceAlert]:
        """Check if metric violates thresholds"""
        if value >= thresholds.get("critical", float('inf')):
            return PerformanceAlert(
                timestamp=datetime.now(),
                severity="critical",
                component="streaming_system",
                metric=metric_name,
                current_value=value,
                threshold=thresholds["critical"],
                message=f"CRITICAL: {metric_name} is {value:.2f}, exceeding critical threshold of {thresholds['critical']}",
                suggested_action=self._get_suggested_action(metric_name, "critical")
            )
        elif value >= thresholds.get("warning", float('inf')):
            return PerformanceAlert(
                timestamp=datetime.now(),
                severity="warning",
                component="streaming_system",
                metric=metric_name,
                current_value=value,
                threshold=thresholds["warning"],
                message=f"WARNING: {metric_name} is {value:.2f}, exceeding warning threshold of {thresholds['warning']}",
                suggested_action=self._get_suggested_action(metric_name, "warning")
            )

        return None

    def _get_suggested_action(self, metric_name: str, severity: str) -> str:
        """Get suggested action for metric alert"""
        suggestions = {
            "system.cpu.usage_percent": {
                "warning": "Monitor CPU usage, consider scaling or optimizing processes",
                "critical": "Immediate action required: Scale resources or restart services"
            },
            "system.memory.usage_percent": {
                "warning": "Monitor memory usage, check for memory leaks",
                "critical": "Critical memory usage: Restart services or add more memory"
            },
            "streaming.latency.average_ms": {
                "warning": "Check network conditions and optimize data processing",
                "critical": "High latency detected: Check data sources and network connectivity"
            },
            "streaming.errors.rate_percent": {
                "warning": "Monitor error logs for patterns",
                "critical": "High error rate: Check data sources and system health"
            }
        }

        return suggestions.get(metric_name, {}).get(severity, "Monitor system and take appropriate action")

    async def _send_alert(self, alert: PerformanceAlert):
        """Send alert to all registered callbacks"""
        for callback in self.alert_callbacks:
            try:
                await callback(alert)
            except Exception as e:
                logger.error(f"Error sending alert: {e}")

class PerformanceOptimizer:
    """Automatic performance optimization system"""

    def __init__(self, metrics_collector: MetricsCollector):
        self.metrics_collector = metrics_collector
        self.optimization_history: List[Dict] = []
        self.optimization_enabled = True

    async def optimize_performance(self):
        """Run automatic performance optimizations"""
        if not self.optimization_enabled:
            return

        optimizations = []

        try:
            # Check memory usage and trigger garbage collection if needed
            memory_stats = self.metrics_collector.get_metric_stats("process.memory.rss_mb", hours=0.1)
            if memory_stats and memory_stats["mean"] > 500:  # > 500MB
                gc.collect()
                optimizations.append("garbage_collection")

            # Check connection count and suggest optimization
            connection_stats = self.metrics_collector.get_metric_stats("streaming.connections.active", hours=0.1)
            if connection_stats and connection_stats["mean"] > 300:
                optimizations.append("connection_optimization_suggested")

            # Check cache hit rate and suggest improvements
            cache_stats = self.metrics_collector.get_metric_stats("streaming.cache.hit_rate_percent", hours=1)
            if cache_stats and cache_stats["mean"] < 80:  # < 80% hit rate
                optimizations.append("cache_optimization_suggested")

            # Record optimization actions
            if optimizations:
                optimization_record = {
                    "timestamp": datetime.now(),
                    "optimizations": optimizations,
                    "metrics_snapshot": self._get_metrics_snapshot()
                }
                self.optimization_history.append(optimization_record)
                logger.info(f"Performance optimizations applied: {optimizations}")

        except Exception as e:
            logger.error(f"Error in performance optimization: {e}")

        return optimizations

    def _get_metrics_snapshot(self) -> Dict[str, float]:
        """Get snapshot of key metrics"""
        snapshot = {}
        key_metrics = [
            "system.cpu.usage_percent",
            "system.memory.usage_percent",
            "streaming.latency.average_ms",
            "streaming.connections.active"
        ]

        for metric in key_metrics:
            stats = self.metrics_collector.get_metric_stats(metric, hours=0.1)
            if stats:
                snapshot[metric] = stats["mean"]

        return snapshot

class PerformanceMonitoringSystem:
    """Main performance monitoring system coordinator"""

    def __init__(self):
        self.metrics_collector = MetricsCollector()
        self.system_monitor = SystemMonitor(self.metrics_collector)
        self.streaming_monitor = StreamingPerformanceMonitor(self.metrics_collector)
        self.alert_manager = PerformanceAlertManager(self.metrics_collector)
        self.optimizer = PerformanceOptimizer(self.metrics_collector)

        self.monitoring_tasks = []
        self.is_running = False

    async def start(self):
        """Start the monitoring system"""
        if self.is_running:
            return

        self.is_running = True

        # Start system monitoring
        await self.system_monitor.start_monitoring(interval=5.0)

        # Start periodic tasks
        self.monitoring_tasks = [
            asyncio.create_task(self._metrics_recording_loop()),
            asyncio.create_task(self._alert_checking_loop()),
            asyncio.create_task(self._optimization_loop())
        ]

        logger.info("Performance monitoring system started")

    async def stop(self):
        """Stop the monitoring system"""
        self.is_running = False

        # Stop system monitoring
        await self.system_monitor.stop_monitoring()

        # Cancel tasks
        for task in self.monitoring_tasks:
            task.cancel()

        # Wait for tasks to complete
        await asyncio.gather(*self.monitoring_tasks, return_exceptions=True)

        logger.info("Performance monitoring system stopped")

    async def _metrics_recording_loop(self):
        """Record streaming metrics periodically"""
        while self.is_running:
            try:
                self.streaming_monitor.record_metrics_to_collector()
                await asyncio.sleep(10)  # Record every 10 seconds
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in metrics recording loop: {e}")
                await asyncio.sleep(10)

    async def _alert_checking_loop(self):
        """Check for alerts periodically"""
        while self.is_running:
            try:
                await self.alert_manager.check_alerts()
                await asyncio.sleep(30)  # Check every 30 seconds
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in alert checking loop: {e}")
                await asyncio.sleep(30)

    async def _optimization_loop(self):
        """Run optimizations periodically"""
        while self.is_running:
            try:
                await self.optimizer.optimize_performance()
                await asyncio.sleep(300)  # Optimize every 5 minutes
            except asyncio.CancelledError:
                break
            except Exception as e:
                logger.error(f"Error in optimization loop: {e}")
                await asyncio.sleep(300)

    def get_system_status(self) -> Dict[str, Any]:
        """Get comprehensive system status"""
        streaming_metrics = self.streaming_monitor.get_current_metrics()

        # Get key metric statistics
        key_metrics = {}
        for metric_name in ["system.cpu.usage_percent", "system.memory.usage_percent",
                           "streaming.latency.average_ms", "streaming.connections.active"]:
            stats = self.metrics_collector.get_metric_stats(metric_name, hours=1)
            if stats:
                key_metrics[metric_name] = stats

        return {
            "monitoring_active": self.is_running,
            "streaming_metrics": asdict(streaming_metrics),
            "key_metrics": key_metrics,
            "total_metrics_collected": sum(len(deque_) for deque_ in self.metrics_collector.metrics.values()),
            "optimization_history_count": len(self.optimizer.optimization_history),
            "alert_cooldowns_active": len(self.alert_manager.alert_cooldowns)
        }

    # Public interface methods for external components
    def record_message(self, size_bytes: int, latency_ms: float = None):
        """Record a processed message"""
        self.streaming_monitor.record_message(size_bytes, latency_ms)

    def record_error(self):
        """Record an error"""
        self.streaming_monitor.record_error()

    def record_connection_event(self, event_type: str):
        """Record connection event"""
        self.streaming_monitor.record_connection_event(event_type)

    def record_cache_hit(self):
        """Record cache hit"""
        self.streaming_monitor.record_cache_hit()

    def record_cache_miss(self):
        """Record cache miss"""
        self.streaming_monitor.record_cache_miss()

    def record_db_query(self, query_time_ms: float):
        """Record database query time"""
        self.streaming_monitor.record_db_query(query_time_ms)

    def add_alert_callback(self, callback: Callable):
        """Add alert callback"""
        self.alert_manager.add_alert_callback(callback)

# Global monitoring instance
monitoring_system = PerformanceMonitoringSystem()