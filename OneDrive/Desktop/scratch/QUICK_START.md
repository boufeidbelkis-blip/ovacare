# 🚀 Hugging Face Deployment - Quick Start

## What You Have
✅ **HF Model Loader** (`backend/app/utils/hf_model_loader.py`) - Downloads models from Hugging Face  
✅ **Deployment Script** (`deploy_to_huggingface.py`) - Uploads all models to HF  
✅ **Setup Script** (`setup_huggingface.py`) - Interactive guided setup  
✅ **Test Script** (`test_hf_loading.py`) - Verify everything works  
✅ **Full Documentation** (`HF_DEPLOYMENT_GUIDE.md`) - Detailed integration guide  
✅ **Updated Dependencies** (`backend/requirements.txt`) - Includes huggingface-hub  

---

## ⚡ 5-Minute Quick Start

### 1️⃣ Setup (2 minutes)
```bash
# Run interactive setup
python setup_huggingface.py

# What it does:
# - Checks prerequisites
# - Asks for your HF credentials
# - Creates .env file
# - Optionally runs deployment
```

### 2️⃣ Deploy Models to Hugging Face (3+ minutes)
```bash
# If setup didn't deploy, run:
python deploy_to_huggingface.py

# Models uploaded to:
# https://huggingface.co/your-username/acne-mobilenet-v2
# https://huggingface.co/your-username/pcos-resnet50-image
# https://huggingface.co/your-username/pcos-random-forest-tabular
# https://huggingface.co/your-username/treatment-xgboost
```

### 3️⃣ Update Your API Services
Update these 4 files to load models from Hugging Face instead of local files:

**File 1: `backend/app/services/asma_acne/acne_service.py`**
```python
# Change this line at top of file:
# MODEL = torch.load("models/Asma_Acne/acne_mobilenet_v2_phase2.pth")

# To this:
from app.utils.hf_model_loader import load_acne_model
MODEL = load_acne_model()
```

**File 2: `backend/app/services/image_service.py`**
```python
# In the __init__ method, change:
# checkpoint = torch.load(f"models/wajd/image/resnet50_layer234_best (1).pt")
# with open("models/wajd/image/img_preprocess.json") as f:
#     self.preprocess_config = json.load(f)

# To:
from app.utils.hf_model_loader import load_pcos_image_model, load_pcos_image_preprocess
checkpoint = load_pcos_image_model()
self.preprocess_config = load_pcos_image_preprocess()
```

**File 3: `backend/app/services/tabular_service.py`**
```python
# In the __init__ method, change:
# self.model = joblib.load("models/wajd/tabular/best_rf_model.pkl")
# with open("models/wajd/tabular/feature_columns.json") as f:
#     self.feature_columns = json.load(f)

# To:
from app.utils.hf_model_loader import load_pcos_tabular_model, load_pcos_tabular_features
self.model = load_pcos_tabular_model()
self.feature_columns = load_pcos_tabular_features()
```

**File 4: `backend/app/services/belkis_treatment/treatment_service.py`**
```python
# Change:
# self.model = joblib.load("models/Belkis_treatment/best_xgboost_model.pkl")

# To:
from app.utils.hf_model_loader import load_treatment_model
self.model = load_treatment_model()
```

### 4️⃣ Test Integration
```bash
# Verify everything works
python test_hf_loading.py

# Expected output:
# ✓ Dependencies installed
# ✓ Environment variables set
# ✓ Cache directory accessible
# ✓ HF loader module available
# ✓ Models load from HF
```

### 5️⃣ Start Your API
```bash
cd backend
python -m uvicorn app.main:app --reload
```

---

## 📋 Files Created

| File | Purpose |
|------|---------|
| `backend/app/utils/hf_model_loader.py` | Core utility to download & load models from HF |
| `deploy_to_huggingface.py` | Uploads all models to Hugging Face Hub |
| `setup_huggingface.py` | Interactive setup wizard |
| `test_hf_loading.py` | Tests HF integration |
| `HF_DEPLOYMENT_GUIDE.md` | Complete documentation |
| `.env.example` | Environment configuration template |
| `backend/requirements.txt` | Updated dependencies |

---

## 🔑 Environment Setup

Create `.env` file in project root:
```bash
HF_ORG=your-username
HF_TOKEN=hf_xxxxxxxxxxxxxxxxxxxx
HF_CACHE_DIR=./models/hf_cache
TORCH_DEVICE=cuda  # or cpu
```

Get token from: https://huggingface.co/settings/tokens

---

## ✅ Verification Checklist

- [ ] Hugging Face account created
- [ ] Access token generated
- [ ] `.env` file created with credentials
- [ ] `python deploy_to_huggingface.py` succeeded
- [ ] All 4 models appear on https://huggingface.co/your-username
- [ ] Updated all 4 service files
- [ ] `python test_hf_loading.py` passes all tests
- [ ] API starts without errors
- [ ] Test endpoints return predictions

---

## 🐛 Common Issues

### "HF_TOKEN not set"
```bash
export HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"
```

### "Repository not found"
Make sure to run deployment script first:
```bash
python deploy_to_huggingface.py
```

### "Model takes too long to download"
Models are cached locally after first download. Subsequent requests are instant:
```
First load: ~1-2 minutes (downloads ~45-150 MB)
Second load: <1 second (uses cache)
```

### Connection issues?
Check internet connection, then run:
```bash
python test_hf_loading.py
```

---

## 📚 Architecture

```
Your API
├── Endpoint /pcos/predict-image
│   └── ImageService
│       └── load_pcos_image_model()  ← Downloads from HF
│
├── Endpoint /pcos/predict-tabular
│   └── TabularService
│       └── load_pcos_tabular_model()  ← Downloads from HF
│
├── Endpoint /acne/analyze
│   └── AcneService
│       └── load_acne_model()  ← Downloads from HF
│
└── Endpoint /model-runs/treatment-response
    └── TreatmentService
        └── load_treatment_model()  ← Downloads from HF

All models cached locally after first download
```

---

## 🎯 Benefits After Deployment

✅ **No local model files needed** - Deploy without large model files  
✅ **Easy model updates** - Push new versions to HF, API pulls automatically  
✅ **Version control** - HF tracks all model versions  
✅ **Collaboration** - Share models with team on HF  
✅ **Scalability** - Load models on demand from anywhere  
✅ **Reproducibility** - Pin specific model versions in code  

---

## 📞 Next Steps

1. **Immediate:** Run `python setup_huggingface.py`
2. **Deploy:** `python deploy_to_huggingface.py`
3. **Integrate:** Update 4 service files (5 min)
4. **Test:** `python test_hf_loading.py`
5. **Deploy Backend:** Push code to production
6. **Monitor:** Watch model loading in logs

---

## 📖 Detailed Documentation

For complete step-by-step guide, see: `HF_DEPLOYMENT_GUIDE.md`

For API-specific issues, check: `backend/` service files

For model info, visit: `https://huggingface.co/your-username`

---

**Questions?** Check the troubleshooting section in `HF_DEPLOYMENT_GUIDE.md`
