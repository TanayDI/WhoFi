import torch
import torch.nn.functional as F
import torch.optim as optim
from model import WhoFiModel

def in_batch_negative_loss(query_features, gallery_features, temperature=0.1):
    """
    query_features: Shape [N, D]
    gallery_features: Shape [N, D]
    Calculates the cross-entropy loss over the similarity matrix.
    Diagonal elements are positive pairs; off-diagonal are negatives.
    """
    sim_matrix = torch.matmul(query_features, gallery_features.T) / temperature
    N = sim_matrix.size(0)
    labels = torch.arange(N, device=sim_matrix.device)
    loss = F.cross_entropy(sim_matrix, labels)
    return loss

def apply_augmentation(csi_data, sigma=0.02):
    """ Data Augmentation """
    # 1. Gaussian noise
    noise = torch.randn_like(csi_data) * sigma
    augmented = csi_data + noise
    
    # 2. Scaling
    scale = torch.empty(csi_data.size(0), 1, 1).uniform_(0.9, 1.1).to(csi_data.device)
    augmented = augmented * scale
    
    return augmented

def train():
    device = torch.device('cuda' if torch.cuda.is_available() else 'cpu')
    model = WhoFiModel().to(device)
    optimizer = optim.Adam(model.parameters(), lr=1e-4)
    scheduler = optim.lr_scheduler.StepLR(optimizer, step_size=50, gamma=0.95)
    
    print("Starting Dummy Training Loop...")
    model.train()
    
    for epoch in range(2):
        dummy_query = torch.randn(8, 200, 64).to(device)
        dummy_gallery = dummy_query.clone()
        
        # Make gallery slightly different
        dummy_query = apply_augmentation(dummy_query)
        dummy_gallery = apply_augmentation(dummy_gallery)
        
        optimizer.zero_grad()
        q_sig = model(dummy_query)
        g_sig = model(dummy_gallery)
        
        loss = in_batch_negative_loss(q_sig, g_sig)
        loss.backward()
        optimizer.step()
        
        print(f"Epoch {epoch+1}, Loss: {loss.item():.4f}")
    
    print("Training loop setup complete.")

if __name__ == "__main__":
    train()
