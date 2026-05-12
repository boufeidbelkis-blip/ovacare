# 🚀 OvaCare - Hugging Face Model Deployment

**Complete solution for deploying ML models to Hugging Face Hub and integrating with your FastAPI backend**

---

## 📦 What's Included

This deployment package includes:

| Component | File | Purpose |
|-----------|------|---------|
| **Core Loader** | `backend/app/utils/hf_model_loader.py` | Downloads & caches models from HF |
| **Config Manager** | `backend/app/utils/hf_config.py` | Centralized model configuration |
| **Deployment Script** | `deploy_to_huggingface.py` | Uploads all models to HF in one command |
| **Setup Wizard** | `setup_huggingface.py` | Interactive guided setup (3 minutes) |
| **Test Suite** | `test_hf_loading.py` | Verifies integration works |
| **Quick Start** | `QUICK_START.md` | 5-minute deployment guide |
| **Full Docs** | `HF_DEPLOYMENT_GUIDE.md` | Complete reference documentation |
| **Dependencies** | `backend/requirements.txt` | Updated with huggingface-hub |
| **Config Template** | `.env.example` | Environment variables template |

---

## ⚡ Start Here - 15 Minutes to Deployment

### Step 1: Prerequisites (2 min)
```bash
# 1. Create free Hugging Face account
#    https://huggingface.co/join
#
# 2. Create API token (write access)
#    https://huggingface.co/settings/tokens
#
# 3. (Optional) Create organization
#    https://huggingface.co/organizations/new

# 4. Install/update dependencies
cd backend
pip install -r requirements.txt
cd ..
```

### Step 2: Run Setup (3 min)
```bash
# Interactive setup - you'll be asked for HF username and token
python setup_huggingface.py

# It will:
# ✓ Check all prerequisites
# ✓ Create .env file with your credentials
# ✓ Ask if you want to deploy immediately
```

### Step 3: Deploy Models (5 min)
```bash
# If setup didn't deploy, run this:
python deploy_to_huggingface.py

# Watch as models are uploaded to Hugging Face Hub
# Expected output: ✓ Uploaded 4/4 models
```

### Step 4: Update API Services (3 min)
Update 4 service files to load models from Hugging Face:

**See INTEGRATION_GUIDE.md for exact code changes**

### Step 5: Verify & Test (2 min)
```bash
# Test that everything works
python test_hf_loading.py

# Expected: ✓ All tests passed!
```

---

## 🏗️ Architecture Overview

```
┌─────────────────────────────────────────────────────────────┐
│                    Your FastAPI Backend                      │
├─────────────────────────────────────────────────────────────┤
│                                                               │
│  ┌──────────────────┐  ┌──────────────────┐                 │
│  │ ImageService    │  │ TabularService   │                 │
│  │                  │  │                  │                 │
│  │ load_pcos_      │  │ load_pcos_      │                 │
│  │ image_model()   │  │ tabular_model() │                 │
│  └────────┬─────────┘  └────────┬────────┘                 │
│           │                     │                           │
│  ┌────────────────────────────────────────┐                │
│  │  hf_model_loader.py (HFModelLoader)    │                │
│  │                                         │                │
│  │  Handles:                              │                │
│  │  • Download from HF Hub               │                │
│  │  • Local caching                      │                │
│  │  • Fallback error handling            │                │
│  └────────────┬─────────────────────────┘                │
│               │                                            │
│  ┌────────────────────────────────────────┐                │
│  │   Hugging Face Hub (Cloud)              │                │
│  │                                         │                │
│  │  📦 acne-mobilenet-v2 (45 MB)         │                │
│  │  📦 pcos-resnet50-image (120 MB)      │                │
│  │  📦 pcos-random-forest-tabular (5 MB) │                │
│  │  📦 treatment-xgboost (3 MB)          │                │
│  │                                         │                │
│  │  🔗 https://huggingface.co/your-org   │                │
│  └──────────────────────────────────────┘                │
│                                                            │
│  ┌────────────────────────────────────────┐               │
│  │   Local Cache (~170 MB total)           │               │
│  │                                         │               │
│  │   ./models/hf_cache/                   │               │
│  │   ├── models--your-org--acne-...       │               │
│  │   ├── models--your-org--pcos-image-... │               │
│  │   ├── models--your-org--pcos-tabular...│               │
│  │   └── models--your-org--treatment-...  │               │
│  └──────────────────────────────────────┘               │
│                                                            │
└────────────────────────────────────────────────────────────┘

Flow:
  API Request
    ↓
  Service calls load_model()
    ↓
  Check local cache
    ├─ HIT: Use cached model (instant)
    └─ MISS: Download from HF, cache it (1-2 min)
    ↓
  Model ready for inference
```

---

## 📂 Model Repositories Created

After deployment, your models will be at:

| Model | Type | URL |
|-------|------|-----|
| **Acne MobileNetV2** | PyTorch | `https://huggingface.co/your-username/acne-mobilenet-v2` |
| **PCOS ResNet50 Image** | PyTorch | `https://huggingface.co/your-username/pcos-resnet50-image` |
| **PCOS Random Forest Tabular** | scikit-learn | `https://huggingface.co/your-username/pcos-random-forest-tabular` |
| **Treatment XGBoost** | XGBoost | `https://huggingface.co/your-username/treatment-xgboost` |

Each repository includes:
- ✅ Model weights file
- ✅ Config/preprocessing files  
- ✅ Model card (README)
- ✅ Version history
- ✅ Download statistics

---

## 🔧 Key Features

### 1. **Automatic Caching**
```python
# First call: Downloads model (~1-2 min)
model = load_acne_model()

# Second call: Instant (uses cache)
model = load_acne_model()
```

### 2. **Error Handling**
```python
# Safe fallback if HF is unavailable
try:
    model = load_acne_model()
except Exception as e:
    logger.error(f"Failed to load from HF: {e}")
    # Can fall back to local model if needed
```

### 3. **Version Control**
```python
# Pin to specific version
model_path = hf_hub_download(
    repo_id="username/model",
    filename="model.pth",
    revision="v1.0"  # Specific version
)
```

### 4. **Environment Configuration**
```bash
# .env file
HF_ORG=your-username
HF_TOKEN=hf_xxxx
HF_CACHE_DIR=./models/hf_cache
TORCH_DEVICE=cuda  # or cpu
```

---

## 📋 Files to Update

After deploying to Hugging Face, update these 4 API service files:

### 1. Acne Service
**File:** `backend/app/services/asma_acne/acne_service.py`  
**Change:** Replace local model loading with HF loader  
**Lines:** ~Line 1-20 (model initialization)

### 2. Image Service  
**File:** `backend/app/services/image_service.py`  
**Change:** Replace checkpoint loading with HF loader  
**Lines:** ~Line constructor (__init__)

### 3. Tabular Service
**File:** `backend/app/services/tabular_service.py`  
**Change:** Replace joblib.load() with HF loader  
**Lines:** ~Line constructor

### 4. Treatment Service
**File:** `backend/app/services/belkis_treatment/treatment_service.py`  
**Change:** Replace model loading with HF loader  
**Lines:** ~Line constructor

**See INTEGRATION_GUIDE.md for exact code snippets for each file**

---

## 🧪 Testing & Verification

```bash
# Test everything works
python test_hf_loading.py

# Expected output (all ✓):
# ✓ Dependencies installed
# ✓ Environment variables set
# ✓ Cache directory accessible
# ✓ HF loader module available
# ✓ Models load from HF
```

**Individual model tests:**
```python
from backend.app.utils.hf_model_loader import (
    load_acne_model,
    load_pcos_image_model,
    load_pcos_tabular_model,
    load_treatment_model
)

# Test each model
model = load_acne_model()
print("✓ Acne model loaded")

# All models download on first load
```

---

## 🚀 Deployment to Production

### Local Development
```bash
# Start API with HF models
cd backend
export HF_ORG=your-username
export HF_TOKEN=hf_xxxx
python -m uvicorn app.main:app --reload
```

### Docker/Production
```dockerfile
# In Dockerfile
ENV HF_ORG=your-username
ENV HF_TOKEN=${HF_TOKEN}
ENV TORCH_DEVICE=cuda

# Models download automatically on first startup
```

### Environment Variables (Required)
```bash
HF_ORG              # Your HF username
HF_TOKEN            # HF API token (keep secret!)
HF_CACHE_DIR        # Where to cache models locally
```

---

## 📊 Performance Impact

### Model Download Times (First Load)
| Model | Size | Time |
|-------|------|------|
| Acne MobileNetV2 | 45 MB | 30-60 sec |
| PCOS ResNet50 | 120 MB | 1-2 min |
| PCOS Random Forest | 5 MB | 10-20 sec |
| Treatment XGBoost | 3 MB | 10-20 sec |
| **Total** | **~170 MB** | **~2-3 min** |

### Cached Load Times (Subsequent Loads)
- **Acne Model:** <100 ms
- **Image Model:** <100 ms
- **Tabular Model:** <50 ms
- **Treatment Model:** <50 ms

### Inference Times (No Change)
Actual model predictions unaffected - same as before

---

## 🐛 Troubleshooting

### Problem: "HF_TOKEN not set"
```bash
# Solution:
export HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"

# Verify:
echo $HF_TOKEN
```

### Problem: "Repository not found"
```bash
# Solution:
1. Check HF_ORG is correct
2. Run deployment: python deploy_to_huggingface.py
3. Verify at: https://huggingface.co/your-username
```

### Problem: "Connection timeout"
```python
# Increase timeout or use fallback
os.environ["HF_HUB_READ_TIMEOUT"] = "60"

# Or check internet connection
```

### Problem: "Disk space issues"
```bash
# Clear cache if needed
rm -rf ./models/hf_cache

# Or change cache location
export HF_CACHE_DIR=/larger/disk/path
```

---

## 📚 Documentation

| Document | Purpose |
|----------|---------|
| **QUICK_START.md** | 5-minute deployment summary |
| **HF_DEPLOYMENT_GUIDE.md** | Complete detailed guide |
| **INTEGRATION_GUIDE.md** | Code examples for updating services |
| **Inline Comments** | In hf_model_loader.py and utilities |

---

## 🎯 Next Steps

### Immediate
1. ✅ Run `python setup_huggingface.py`
2. ✅ Run `python deploy_to_huggingface.py`
3. ✅ Update 4 service files
4. ✅ Run `python test_hf_loading.py`

### Short Term
5. Test API endpoints
6. Deploy backend to production
7. Monitor model loading in logs

### Ongoing
8. Update models on Hugging Face as needed
9. Pin specific versions in production
10. Monitor cache hits/misses

---

## 🔗 Resources

- **Hugging Face Account:** https://huggingface.co/join
- **API Tokens:** https://huggingface.co/settings/tokens
- **Hub Documentation:** https://huggingface.co/docs/hub
- **This Project:** https://huggingface.co/your-username

---

## ✅ Verification Checklist

Before going to production:

- [ ] HF account created
- [ ] API token generated (write access)
- [ ] `.env` file created with credentials
- [ ] `deploy_to_huggingface.py` ran successfully
- [ ] All 4 models visible on HF
- [ ] Service files updated (4 files)
- [ ] `test_hf_loading.py` passes all tests
- [ ] API starts without errors
- [ ] Test endpoints return predictions
- [ ] Model cache working (2nd load is fast)
- [ ] Logs show successful model loading

---

## 💡 Tips & Best Practices

✅ **Do:**
- Test locally before production deployment
- Pin model versions for reproducibility
- Monitor download times in logs
- Back up `.env` file securely
- Document any custom model loading logic

❌ **Don't:**
- Commit `.env` with token to git
- Use test token in production
- Store models locally if using HF
- Share HF token publicly
- Modify model files without versioning

---

## 🎉 Success Criteria

You'll know deployment is successful when:

1. ✅ Models download on first API call
2. ✅ Cached loads are instant (<200 ms)
3. ✅ Model predictions work as before
4. ✅ No local model files needed
5. ✅ Easy model updates via HF

---

**Questions?** See HF_DEPLOYMENT_GUIDE.md or check the troubleshooting section.

**Ready?** Start with: `python setup_huggingface.py`

