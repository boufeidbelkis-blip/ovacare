# 🚀 Hugging Face Model Deployment Guide

## Overview
This guide shows how to deploy your ML models to Hugging Face Hub and integrate them with your API.

**Benefits:**
- ✅ Free cloud hosting for models
- ✅ Version control for models
- ✅ Easy sharing & collaboration
- ✅ Automatic model caching
- ✅ API integration with one line of code

---

## 📋 Prerequisites

### 1. Create Hugging Face Account
- Go to [huggingface.co](https://huggingface.co)
- Sign up for a free account
- Create an organization (optional but recommended): https://huggingface.co/organizations/new

### 2. Create Access Token
1. Go to [huggingface.co/settings/tokens](https://huggingface.co/settings/tokens)
2. Click "New token"
3. Name it "OvaCare Deployment"
4. Set role to "Write" (for uploading models)
5. Copy the token

### 3. Install Dependencies
```bash
cd backend
pip install -r requirements.txt
```

---

## 🔐 Setup Credentials

### Option A: Environment Variables (Recommended)
```bash
# Linux/Mac
export HF_ORG="your-username"
export HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"

# Windows PowerShell
$env:HF_ORG="your-username"
$env:HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"
```

### Option B: Hugging Face CLI
```bash
pip install huggingface-hub
huggingface-cli login
# Follow prompts to enter token
```

---

## 📤 Deploy Models to Hugging Face

### Step 1: Update Configuration
Edit the model repo IDs in `deploy_to_huggingface.py` if needed:
```python
HF_ORG = os.getenv("HF_ORG")  # Your HF username/org
```

### Step 2: Run Deployment
```bash
# From project root
cd ..  # Go to scratch folder
python deploy_to_huggingface.py
```

**Expected Output:**
```
🚀 Starting Hugging Face Model Deployment
Organization: your-username
Models to upload: 4

============================================================
Uploading: your-username/acne-mobilenet-v2
============================================================
Creating/checking repository: your-username/acne-mobilenet-v2
✓ Repository ready: https://huggingface.co/your-username/acne-mobilenet-v2
Uploading: acne_mobilenet_v2_phase2.pth (45.3 MB)
✓ Uploaded: acne_mobilenet_v2_phase2.pth
✓ Updated README.md
✓ Successfully uploaded your-username/acne-mobilenet-v2

... [more models] ...

📊 Deployment Summary
✓ Uploaded: 4/4
✗ Failed: 0/4

🎉 All models successfully deployed!
View your models at: https://huggingface.co/your-username
```

### Step 3: Verify on Hugging Face
Visit `https://huggingface.co/your-username` and confirm all models are there.

---

## 🔧 Update API to Use Hugging Face Models

### Current Setup (Local Models)
```python
# Old way - models stored locally
model = torch.load("models/Asma_Acne/acne_mobilenet_v2_phase2.pth")
```

### New Setup (Hugging Face Models)
```python
# New way - models downloaded from HF
from app.utils.hf_model_loader import load_acne_model
model = load_acne_model()
```

### Integration Steps

**1. Update Service Files:**

#### `services/asma_acne/acne_service.py`
```python
# Replace this:
# MODEL = torch.load("models/Asma_Acne/acne_mobilenet_v2_phase2.pth")

# With this:
from app.utils.hf_model_loader import load_acne_model
MODEL = load_acne_model()
```

#### `services/image_service.py`
```python
# In __init__ method, replace:
# checkpoint = torch.load(f"models/wajd/image/resnet50_layer234_best (1).pt")

# With:
from app.utils.hf_model_loader import load_pcos_image_model, load_pcos_image_preprocess
checkpoint = load_pcos_image_model()
self.preprocess_config = load_pcos_image_preprocess()
```

#### `services/tabular_service.py`
```python
# In __init__ method, replace:
# self.model = joblib.load("models/wajd/tabular/best_rf_model.pkl")
# with open("models/wajd/tabular/feature_columns.json") as f:
#     self.feature_columns = json.load(f)

# With:
from app.utils.hf_model_loader import load_pcos_tabular_model, load_pcos_tabular_features
self.model = load_pcos_tabular_model()
self.feature_columns = load_pcos_tabular_features()
```

#### `app/services/belkis_treatment/treatment_service.py`
```python
# Replace:
# self.model = joblib.load("models/Belkis_treatment/best_xgboost_model.pkl")

# With:
from app.utils.hf_model_loader import load_treatment_model
self.model = load_treatment_model()
```

**2. Environment Configuration**

Create/update `.env` in your backend directory:
```
HF_ORG=your-username
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxx
HF_CACHE_DIR=./models/hf_cache
```

**3. Update main.py**

Add startup logging to see model loading:
```python
@app.on_event("startup")
async def startup():
    logger.info("Loading models from Hugging Face...")
    # Models will be auto-loaded by services on first use
    logger.info("✓ Ready to serve predictions")
```

---

## 🧪 Test the Integration

### Test Local (Before Deploying)
```python
# test_hf_loading.py
from app.utils.hf_model_loader import (
    load_acne_model,
    load_pcos_image_model,
    load_pcos_tabular_model,
    load_treatment_model
)

print("Testing model loading...")
acne = load_acne_model()
print("✓ Acne model loaded")

image = load_pcos_image_model()
print("✓ Image model loaded")

tabular = load_pcos_tabular_model()
print("✓ Tabular model loaded")

treatment = load_treatment_model()
print("✓ Treatment model loaded")

print("\n🎉 All models load successfully!")
```

Run it:
```bash
python test_hf_loading.py
```

### Test API Endpoints
After deploying, test with curl:
```bash
# Test acne analysis
curl -X POST http://localhost:8000/acne/analyze \
  -F "file=@test_acne_image.jpg"

# Test PCOS image prediction
curl -X POST http://localhost:8000/pcos/predict-image \
  -F "file=@test_ultrasound.jpg"

# Test PCOS tabular prediction
curl -X POST http://localhost:8000/pcos/predict-tabular \
  -H "Content-Type: application/json" \
  -d '{"age": 28, "bmi": 24.5, "cycles": "regular"}'
```

---

## 📊 Model Repository Structure

Each model repo will have:
```
your-username/acne-mobilenet-v2
├── README.md                              # Model card
├── acne_mobilenet_v2_phase2.pth          # Model file
└── .gitattributes                        # Git LFS tracking
```

---

## 🔄 Continuous Deployment

### Update Model on Hugging Face
```bash
# 1. Update local model file
# 2. Run deployment again
python deploy_to_huggingface.py

# Models are version controlled on HF
# See history at: https://huggingface.co/your-username/model-name/tree/main
```

### Rollback to Previous Version
```python
# In hf_model_loader.py, specify revision:
model = hf_hub_download(
    repo_id="your-username/acne-mobilenet-v2",
    filename="acne_mobilenet_v2_phase2.pth",
    revision="v1.0"  # Specific version
)
```

---

## 🐛 Troubleshooting

### "HF_TOKEN not set" Error
```bash
# Make sure to set environment variable:
export HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"
```

### "Repository not found" Error
```bash
# Create repo manually on Hugging Face first:
# https://huggingface.co/new
```

### Model Download Slow
Models are cached locally. Subsequent loads will be instant:
```python
# First call: downloads (~1 min)
model = load_acne_model()

# Second call: uses cache (instant)
model = load_acne_model()
```

### Change Cache Location
```python
# In .env:
HF_CACHE_DIR=/path/to/custom/cache

# Or in code:
os.environ["HF_HOME"] = "/custom/cache"
```

---

## 📚 Reference

- **Hugging Face Hub Docs**: https://huggingface.co/docs/hub/security-tokens
- **Model Card Guide**: https://huggingface.co/docs/hub/model-cards
- **huggingface_hub Library**: https://huggingface.co/docs/hub/security-tokens

---

## 📝 Model Repository URLs

After deployment, your models will be at:
- 🔬 Acne: https://huggingface.co/your-username/acne-mobilenet-v2
- 🩺 PCOS Image: https://huggingface.co/your-username/pcos-resnet50-image
- 📋 PCOS Tabular: https://huggingface.co/your-username/pcos-random-forest-tabular
- 💊 Treatment: https://huggingface.co/your-username/treatment-xgboost

---

**Next Steps:**
1. ✅ Create HF account & token
2. ✅ Run `python deploy_to_huggingface.py`
3. ✅ Update service files to use HF loader
4. ✅ Test endpoints
5. ✅ Deploy backend with HF integration
