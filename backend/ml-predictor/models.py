"""
PyTorch models for cryptocurrency price prediction.
"""
import torch
import torch.nn as nn
import numpy as np
from typing import Tuple, Optional
import logging


class LSTMPredictor(nn.Module):
    """LSTM-based price prediction model."""
    
    def __init__(self, 
                 input_size: int = 5,  # OHLCV features
                 hidden_size: int = 128,
                 num_layers: int = 2,
                 output_size: int = 1,  # Predict next price
                 dropout: float = 0.2):
        """
        Initialize LSTM model.
        
        Args:
            input_size: Number of input features (OHLCV = 5)
            hidden_size: Hidden layer dimension
            num_layers: Number of LSTM layers
            output_size: Output dimension (1 for price prediction)
            dropout: Dropout rate for regularization
        """
        super(LSTMPredictor, self).__init__()
        
        self.input_size = input_size
        self.hidden_size = hidden_size
        self.num_layers = num_layers
        self.output_size = output_size
        
        # LSTM layers
        self.lstm = nn.LSTM(
            input_size=input_size,
            hidden_size=hidden_size,
            num_layers=num_layers,
            dropout=dropout if num_layers > 1 else 0,
            batch_first=True,
            bidirectional=False
        )
        
        # Fully connected layers
        self.fc1 = nn.Linear(hidden_size, hidden_size // 2)
        self.fc2 = nn.Linear(hidden_size // 2, hidden_size // 4)
        self.fc3 = nn.Linear(hidden_size // 4, output_size)
        
        # Activation and regularization
        self.relu = nn.ReLU()
        self.dropout = nn.Dropout(dropout)
        self.batch_norm1 = nn.BatchNorm1d(hidden_size // 2)
        self.batch_norm2 = nn.BatchNorm1d(hidden_size // 4)
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """
        Forward pass.
        
        Args:
            x: Input tensor of shape (batch_size, sequence_length, input_size)
            
        Returns:
            prediction: Price prediction
            confidence: Model confidence (based on hidden state variance)
        """
        batch_size = x.size(0)
        
        # Initialize hidden state
        h0 = torch.zeros(self.num_layers, batch_size, self.hidden_size, device=x.device)
        c0 = torch.zeros(self.num_layers, batch_size, self.hidden_size, device=x.device)
        
        # LSTM forward pass
        lstm_out, (hidden, cell) = self.lstm(x, (h0, c0))
        
        # Take the last output
        lstm_out = lstm_out[:, -1, :]
        
        # Fully connected layers with regularization
        out = self.fc1(lstm_out)
        out = self.batch_norm1(out)
        out = self.relu(out)
        out = self.dropout(out)
        
        out = self.fc2(out)
        out = self.batch_norm2(out)
        out = self.relu(out)
        out = self.dropout(out)
        
        prediction = self.fc3(out)
        
        # Calculate confidence based on hidden state variance
        hidden_var = torch.var(hidden[-1], dim=1, keepdim=True)
        confidence = torch.sigmoid(-hidden_var + 1.0)  # Higher variance = lower confidence
        
        return prediction, confidence


class TransformerPredictor(nn.Module):
    """Transformer-based price prediction model for comparison."""
    
    def __init__(self,
                 input_size: int = 5,
                 d_model: int = 128,
                 nhead: int = 8,
                 num_layers: int = 3,
                 dim_feedforward: int = 256,
                 dropout: float = 0.1,
                 max_seq_length: int = 60):
        """
        Initialize Transformer model.
        
        Args:
            input_size: Number of input features
            d_model: Embedding dimension
            nhead: Number of attention heads
            num_layers: Number of transformer layers
            dim_feedforward: Feedforward network dimension
            dropout: Dropout rate
            max_seq_length: Maximum sequence length
        """
        super(TransformerPredictor, self).__init__()
        
        self.d_model = d_model
        self.input_size = input_size
        
        # Input embedding
        self.input_projection = nn.Linear(input_size, d_model)
        
        # Positional encoding
        self.pos_encoding = self._create_positional_encoding(max_seq_length, d_model)
        
        # Transformer encoder
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=d_model,
            nhead=nhead,
            dim_feedforward=dim_feedforward,
            dropout=dropout,
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers)
        
        # Output layers
        self.output_projection = nn.Linear(d_model, 1)
        self.dropout = nn.Dropout(dropout)
        
    def _create_positional_encoding(self, max_seq_length: int, d_model: int) -> torch.Tensor:
        """Create positional encoding."""
        pe = torch.zeros(max_seq_length, d_model)
        position = torch.arange(0, max_seq_length).unsqueeze(1).float()
        
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * 
                           -(np.log(10000.0) / d_model))
        
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        
        return pe.unsqueeze(0)
    
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Forward pass."""
        batch_size, seq_len, _ = x.shape
        
        # Project input to d_model dimension
        x = self.input_projection(x)
        
        # Add positional encoding
        if seq_len <= self.pos_encoding.size(1):
            x = x + self.pos_encoding[:, :seq_len, :].to(x.device)
        
        # Transformer encoding
        x = self.transformer(x)
        
        # Take the last token for prediction
        x = x[:, -1, :]
        x = self.dropout(x)
        
        prediction = self.output_projection(x)
        
        # Simple confidence based on attention weights (simplified)
        confidence = torch.ones_like(prediction) * 0.8
        
        return prediction, confidence


class EnsemblePredictor(nn.Module):
    """Ensemble of LSTM and Transformer models."""
    
    def __init__(self, lstm_model: LSTMPredictor, transformer_model: TransformerPredictor):
        super(EnsemblePredictor, self).__init__()
        self.lstm = lstm_model
        self.transformer = transformer_model
        
        # Learned weighting
        self.weight_lstm = nn.Parameter(torch.tensor(0.6))
        self.weight_transformer = nn.Parameter(torch.tensor(0.4))
        
    def forward(self, x: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        """Forward pass combining both models."""
        lstm_pred, lstm_conf = self.lstm(x)
        transformer_pred, transformer_conf = self.transformer(x)
        
        # Weighted combination
        weights = torch.softmax(torch.stack([self.weight_lstm, self.weight_transformer]), dim=0)
        
        prediction = weights[0] * lstm_pred + weights[1] * transformer_pred
        confidence = weights[0] * lstm_conf + weights[1] * transformer_conf
        
        return prediction, confidence


def create_model(model_type: str = "lstm", **kwargs) -> nn.Module:
    """Factory function to create models."""
    if model_type.lower() == "lstm":
        return LSTMPredictor(**kwargs)
    elif model_type.lower() == "transformer":
        return TransformerPredictor(**kwargs)
    elif model_type.lower() == "ensemble":
        lstm_model = LSTMPredictor(**kwargs.get('lstm_params', {}))
        transformer_model = TransformerPredictor(**kwargs.get('transformer_params', {}))
        return EnsemblePredictor(lstm_model, transformer_model)
    else:
        raise ValueError(f"Unknown model type: {model_type}")


class ModelTrainer:
    """Training utilities for the prediction models."""
    
    def __init__(self, model: nn.Module, device: str = "auto"):
        self.model = model
        self.device = self._get_device(device)
        self.model.to(self.device)
        
        self.criterion = nn.MSELoss()
        self.optimizer = torch.optim.AdamW(model.parameters(), lr=0.001, weight_decay=1e-5)
        self.scheduler = torch.optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=10
        )
        
    def _get_device(self, device: str) -> str:
        """Get the best available device."""
        if device == "auto":
            return "cuda" if torch.cuda.is_available() else "cpu"
        return device
    
    def train_step(self, x: torch.Tensor, y: torch.Tensor) -> float:
        """Single training step."""
        self.model.train()
        x, y = x.to(self.device), y.to(self.device)
        
        self.optimizer.zero_grad()
        prediction, _ = self.model(x)
        loss = self.criterion(prediction, y)
        loss.backward()
        
        # Gradient clipping
        torch.nn.utils.clip_grad_norm_(self.model.parameters(), max_norm=1.0)
        
        self.optimizer.step()
        return loss.item()
    
    def validate_step(self, x: torch.Tensor, y: torch.Tensor) -> float:
        """Single validation step."""
        self.model.eval()
        x, y = x.to(self.device), y.to(self.device)
        
        with torch.no_grad():
            prediction, _ = self.model(x)
            loss = self.criterion(prediction, y)
        
        return loss.item()
    
    def predict(self, x: torch.Tensor) -> Tuple[np.ndarray, np.ndarray]:
        """Make predictions."""
        self.model.eval()
        x = x.to(self.device)
        
        with torch.no_grad():
            prediction, confidence = self.model(x)
            
        return prediction.cpu().numpy(), confidence.cpu().numpy()


# Model persistence utilities
def save_model(model: nn.Module, filepath: str):
    """Save model state dict."""
    torch.save({
        'model_state_dict': model.state_dict(),
        'model_class': model.__class__.__name__,
        'model_config': getattr(model, 'config', {})
    }, filepath)
    
def load_model(filepath: str, model_class: nn.Module) -> nn.Module:
    """Load model state dict."""
    checkpoint = torch.load(filepath, map_location='cpu')
    model = model_class
    model.load_state_dict(checkpoint['model_state_dict'])
    return model
