import torch
import torch.nn as nn
import torch.nn.functional as F

class TransformerEncoder(nn.Module):
    def __init__(self, input_dim=64, hidden_dim=128, num_heads=4, num_layers=1, dropout=0.1):
        super(TransformerEncoder, self).__init__()
        self.input_projection = nn.Linear(input_dim, hidden_dim)
        
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_dim, 
            nhead=num_heads, 
            dim_feedforward=hidden_dim * 2, 
            dropout=dropout,
            batch_first=True
        )
        self.transformer_encoder = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        
    def forward(self, x):
        # x: [Batch, SequenceLength, Features(64)]
        x = self.input_projection(x)
        encoded = self.transformer_encoder(x)
        pooled = encoded.mean(dim=1)
        return pooled

class SignatureModule(nn.Module):
    def __init__(self, hidden_dim=128, signature_dim=64):
        super(SignatureModule, self).__init__()
        self.linear = nn.Linear(hidden_dim, signature_dim)
        
    def forward(self, x):
        signature = self.linear(x)
        # l2 Normalization
        signature = F.normalize(signature, p=2, dim=1)
        return signature

class WhoFiModel(nn.Module):
    def __init__(self, input_dim=64, hidden_dim=128, signature_dim=64, num_layers=1):
        super(WhoFiModel, self).__init__()
        self.encoder = TransformerEncoder(input_dim=input_dim, hidden_dim=hidden_dim, num_layers=num_layers)
        self.signature = SignatureModule(hidden_dim=hidden_dim, signature_dim=signature_dim)
        
    def forward(self, x):
        encoded = self.encoder(x)
        signature = self.signature(encoded)
        return signature

if __name__ == "__main__":
    # Test Forward Pass
    bs, seq_len, feats = 8, 200, 64
    dummy_input = torch.randn(bs, seq_len, feats)
    model = WhoFiModel(input_dim=feats)
    output = model(dummy_input)
    print("Model initialized and forward pass successful.")
    print(f"Output signature shape: {output.shape} (Expected: [8, {output.shape[1]}])")
    print(f"L2 Norm per sample: {torch.norm(output, p=2, dim=1).mean().item():.2f} (Expected: 1.00)")
