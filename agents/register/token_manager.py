"""
Token Management System for Multi-Agent File Coordination

Implements check-in/check-out token mechanism to prevent simultaneous 
conflicting changes by multiple agents.
"""
import asyncio
import json
import time
import uuid
from typing import Dict, Set, Optional, List
from dataclasses import dataclass, asdict
from enum import Enum
import aioredis
import structlog


class TokenStatus(Enum):
    """Token status enumeration."""
    AVAILABLE = "available"
    CHECKED_OUT = "checked_out" 
    EXPIRED = "expired"
    LOCKED = "locked"


@dataclass
class Token:
    """File access token."""
    token_id: str
    file_path: str
    agent_id: str
    status: TokenStatus
    checked_out_at: float
    expires_at: float
    operation_type: str  # read, write, modify, delete
    metadata: Dict[str, str]
    
    def is_expired(self) -> bool:
        """Check if token has expired."""
        return time.time() > self.expires_at
    
    def to_dict(self) -> Dict:
        """Convert to dictionary."""
        data = asdict(self)
        data['status'] = self.status.value
        return data
    
    @classmethod
    def from_dict(cls, data: Dict) -> 'Token':
        """Create from dictionary."""
        data['status'] = TokenStatus(data['status'])
        return cls(**data)


class TokenManager:
    """Manages file access tokens for multi-agent coordination."""
    
    def __init__(self, redis: aioredis.Redis, config: Optional[Dict] = None):
        self.redis = redis
        self.logger = structlog.get_logger(__name__)
        
        # Configuration
        self.config = config or {}
        self.default_token_ttl = self.config.get('default_token_ttl', 300)  # 5 minutes
        self.max_tokens_per_agent = self.config.get('max_tokens_per_agent', 10)
        self.cleanup_interval = self.config.get('cleanup_interval', 60)  # 1 minute
        
        # Redis keys
        self.tokens_key = "agent_tokens"
        self.file_locks_key = "file_locks"
        self.agent_tokens_key = "agent_tokens_by_agent"
        
        # In-memory tracking
        self.active_tokens: Dict[str, Token] = {}
        self.file_locks: Dict[str, str] = {}  # file_path -> token_id
        self.agent_tokens: Dict[str, Set[str]] = {}  # agent_id -> set of token_ids
        
        self.running = False
        
    async def start(self):
        """Start the token manager."""
        self.running = True
        self.logger.info("Starting token manager")
        
        # Load existing tokens from Redis
        await self._load_tokens()
        
        # Start cleanup task
        asyncio.create_task(self._cleanup_expired_tokens())
        
        self.logger.info("Token manager started", active_tokens=len(self.active_tokens))
    
    async def stop(self):
        """Stop the token manager."""
        self.running = False
        
        # Save current state to Redis
        await self._save_tokens()
        
        self.logger.info("Token manager stopped")
    
    async def request_token(self, agent_id: str, file_path: str, operation_type: str, 
                          ttl: Optional[int] = None, metadata: Optional[Dict] = None) -> Optional[Token]:
        """Request a token for file access."""
        try:
            # Normalize file path
            file_path = self._normalize_path(file_path)
            
            # Check if agent has too many tokens
            agent_token_count = len(self.agent_tokens.get(agent_id, set()))
            if agent_token_count >= self.max_tokens_per_agent:
                self.logger.warning("Agent token limit exceeded", 
                                  agent_id=agent_id, 
                                  current_count=agent_token_count)
                return None
            
            # Check if file is already locked by another agent
            existing_lock = self.file_locks.get(file_path)
            if existing_lock:
                existing_token = self.active_tokens.get(existing_lock)
                if existing_token and existing_token.agent_id != agent_id and not existing_token.is_expired():
                    self.logger.info("File already locked by another agent",
                                   file_path=file_path,
                                   locked_by=existing_token.agent_id,
                                   requesting_agent=agent_id)
                    return None
            
            # Create new token
            token = Token(
                token_id=str(uuid.uuid4()),
                file_path=file_path,
                agent_id=agent_id,
                status=TokenStatus.CHECKED_OUT,
                checked_out_at=time.time(),
                expires_at=time.time() + (ttl or self.default_token_ttl),
                operation_type=operation_type,
                metadata=metadata or {}
            )
            
            # Store token
            self.active_tokens[token.token_id] = token
            self.file_locks[file_path] = token.token_id
            
            # Track by agent
            if agent_id not in self.agent_tokens:
                self.agent_tokens[agent_id] = set()
            self.agent_tokens[agent_id].add(token.token_id)
            
            # Save to Redis
            await self._save_token(token)
            
            # Log activity
            await self._log_activity("token_requested", {
                "token_id": token.token_id,
                "agent_id": agent_id,
                "file_path": file_path,
                "operation_type": operation_type
            })
            
            self.logger.info("Token granted", 
                           token_id=token.token_id,
                           agent_id=agent_id,
                           file_path=file_path,
                           operation_type=operation_type)
            
            return token
            
        except Exception as e:
            self.logger.error("Failed to request token", 
                            agent_id=agent_id,
                            file_path=file_path,
                            error=str(e))
            return None
    
    async def release_token(self, token_id: str, agent_id: str) -> bool:
        """Release a token."""
        try:
            token = self.active_tokens.get(token_id)
            if not token:
                self.logger.warning("Token not found for release", token_id=token_id)
                return False
            
            # Verify ownership
            if token.agent_id != agent_id:
                self.logger.warning("Token ownership mismatch", 
                                  token_id=token_id,
                                  token_owner=token.agent_id,
                                  requesting_agent=agent_id)
                return False
            
            # Remove token
            del self.active_tokens[token_id]
            
            # Remove file lock
            if self.file_locks.get(token.file_path) == token_id:
                del self.file_locks[token.file_path]
            
            # Remove from agent tracking
            if agent_id in self.agent_tokens:
                self.agent_tokens[agent_id].discard(token_id)
            
            # Remove from Redis
            await self.redis.hdel(self.tokens_key, token_id)
            
            # Log activity
            await self._log_activity("token_released", {
                "token_id": token_id,
                "agent_id": agent_id,
                "file_path": token.file_path
            })
            
            self.logger.info("Token released", 
                           token_id=token_id,
                           agent_id=agent_id,
                           file_path=token.file_path)
            
            return True
            
        except Exception as e:
            self.logger.error("Failed to release token", 
                            token_id=token_id,
                            agent_id=agent_id,
                            error=str(e))
            return False
    
    async def extend_token(self, token_id: str, agent_id: str, additional_ttl: int) -> bool:
        """Extend token expiration."""
        try:
            token = self.active_tokens.get(token_id)
            if not token:
                return False
            
            if token.agent_id != agent_id:
                return False
            
            if token.is_expired():
                return False
            
            # Extend expiration
            token.expires_at += additional_ttl
            
            # Save to Redis
            await self._save_token(token)
            
            # Log activity
            await self._log_activity("token_extended", {
                "token_id": token_id,
                "agent_id": agent_id,
                "additional_ttl": additional_ttl
            })
            
            self.logger.info("Token extended", 
                           token_id=token_id,
                           agent_id=agent_id,
                           new_expiry=token.expires_at)
            
            return True
            
        except Exception as e:
            self.logger.error("Failed to extend token", error=str(e))
            return False
    
    async def get_token_status(self, token_id: str) -> Optional[Token]:
        """Get token status."""
        return self.active_tokens.get(token_id)
    
    async def list_agent_tokens(self, agent_id: str) -> List[Token]:
        """List all tokens for an agent."""
        agent_token_ids = self.agent_tokens.get(agent_id, set())
        return [self.active_tokens[token_id] for token_id in agent_token_ids 
                if token_id in self.active_tokens]
    
    async def is_file_locked(self, file_path: str) -> Optional[Token]:
        """Check if file is locked and return the token."""
        file_path = self._normalize_path(file_path)
        token_id = self.file_locks.get(file_path)
        if token_id:
            token = self.active_tokens.get(token_id)
            if token and not token.is_expired():
                return token
        return None
    
    async def force_release_agent_tokens(self, agent_id: str) -> int:
        """Force release all tokens for an agent (for cleanup/shutdown)."""
        agent_token_ids = list(self.agent_tokens.get(agent_id, set()))
        released_count = 0
        
        for token_id in agent_token_ids:
            if await self.release_token(token_id, agent_id):
                released_count += 1
        
        self.logger.info("Force released agent tokens", 
                       agent_id=agent_id,
                       count=released_count)
        
        return released_count
    
    async def _cleanup_expired_tokens(self):
        """Background task to cleanup expired tokens."""
        while self.running:
            try:
                expired_tokens = []
                current_time = time.time()
                
                for token_id, token in list(self.active_tokens.items()):
                    if token.is_expired():
                        expired_tokens.append((token_id, token))
                
                # Remove expired tokens
                for token_id, token in expired_tokens:
                    await self.release_token(token_id, token.agent_id)
                    await self._log_activity("token_expired", {
                        "token_id": token_id,
                        "agent_id": token.agent_id,
                        "file_path": token.file_path
                    })
                
                if expired_tokens:
                    self.logger.info("Cleaned up expired tokens", count=len(expired_tokens))
                
                await asyncio.sleep(self.cleanup_interval)
                
            except Exception as e:
                self.logger.error("Error in token cleanup", error=str(e))
                await asyncio.sleep(self.cleanup_interval)
    
    async def _load_tokens(self):
        """Load tokens from Redis."""
        try:
            token_data = await self.redis.hgetall(self.tokens_key)
            for token_id, data in token_data.items():
                token = Token.from_dict(json.loads(data))
                if not token.is_expired():
                    self.active_tokens[token.token_id] = token
                    self.file_locks[token.file_path] = token.token_id
                    
                    if token.agent_id not in self.agent_tokens:
                        self.agent_tokens[token.agent_id] = set()
                    self.agent_tokens[token.agent_id].add(token.token_id)
        
        except Exception as e:
            self.logger.error("Failed to load tokens from Redis", error=str(e))
    
    async def _save_tokens(self):
        """Save all tokens to Redis."""
        try:
            pipe = self.redis.pipeline()
            for token in self.active_tokens.values():
                pipe.hset(self.tokens_key, token.token_id, json.dumps(token.to_dict()))
            await pipe.execute()
        except Exception as e:
            self.logger.error("Failed to save tokens to Redis", error=str(e))
    
    async def _save_token(self, token: Token):
        """Save single token to Redis."""
        try:
            await self.redis.hset(self.tokens_key, token.token_id, json.dumps(token.to_dict()))
        except Exception as e:
            self.logger.error("Failed to save token to Redis", token_id=token.token_id, error=str(e))
    
    async def _log_activity(self, activity_type: str, data: Dict):
        """Log activity to community logs."""
        try:
            log_entry = {
                "timestamp": time.time(),
                "activity_type": activity_type,
                "data": data
            }
            
            await self.redis.lpush("agent_activity_log", json.dumps(log_entry))
            await self.redis.ltrim("agent_activity_log", 0, 1000)  # Keep last 1000 entries
            
        except Exception as e:
            self.logger.error("Failed to log activity", error=str(e))
    
    def _normalize_path(self, file_path: str) -> str:
        """Normalize file path for consistent comparison."""
        return file_path.replace("\\", "/").lower()
