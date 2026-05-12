# 🔗 Service Integration Guide

**Exact code changes needed to update 4 service files**

---

## Overview

You need to update 4 service files to load models from Hugging Face instead of local files. Each change follows the same pattern:

**Before (Local):**
```python
model = torch.load("models/path/model.pth")
config = json.load(open("models/path/config.json"))
```

**After (Hugging Face):**
```python
from app.utils.hf_model_loader import load_acne_model
model = load_acne_model()
```

---

## File 1: Acne Service

**Path:** `backend/app/services/asma_acne/acne_service.py`

### Find This:
```python
import torch
import logging

logger = logging.getLogger(__name__)

# Load model at module import time
MODEL = torch.load("models/Asma_Acne/acne_mobilenet_v2_phase2.pth")
```

### Replace With:
```python
import torch
import logging
from app.utils.hf_model_loader import load_acne_model

logger = logging.getLogger(__name__)

# Load model at module import time (from Hugging Face)
try:
    MODEL = load_acne_model()
    logger.info("✓ Acne model loaded from Hugging Face")
except Exception as e:
    logger.error(f"Failed to load acne model: {e}")
    raise
```

### What Changed:
1. Added import: `from app.utils.hf_model_loader import load_acne_model`
2. Replaced `torch.load()` with `load_acne_model()`
3. Added error handling with logging

### Testing:
```bash
# Verify this works
from backend.app.services.asma_acne.acne_service import MODEL
print(f"✓ Model loaded: {type(MODEL)}")
```

---

## File 2: Image Service

**Path:** `backend/app/services/image_service.py`

### Find This:
```python
class ImageService:
    def __init__(self):
        # Load checkpoint
        device = "cuda" if torch.cuda.is_available() else "cpu"
        checkpoint = torch.load(
            f"models/wajd/image/resnet50_layer234_best (1).pt",
            map_location=device
        )
        
        # Load preprocessing config
        with open("models/wajd/image/img_preprocess.json") as f:
            self.preprocess_config = json.load(f)
        
        # Build and load model...
```

### Replace With:
```python
class ImageService:
    def __init__(self):
        # Load checkpoint and config from Hugging Face
        device = "cuda" if torch.cuda.is_available() else "cpu"
        
        from app.utils.hf_model_loader import (
            load_pcos_image_model,
            load_pcos_image_preprocess
        )
        
        try:
            checkpoint = load_pcos_image_model(device=device)
            self.preprocess_config = load_pcos_image_preprocess()
            logger.info("✓ PCOS image model loaded from Hugging Face")
        except Exception as e:
            logger.error(f"Failed to load image model: {e}")
            raise
        
        # Build and load model...
```

### What Changed:
1. Added imports for HF model loaders
2. Replaced `torch.load()` with `load_pcos_image_model()`
3. Replaced JSON file read with `load_pcos_image_preprocess()`
4. Added device parameter to model loader
5. Added error handling

### Testing:
```bash
# Verify this works
from backend.app.services.image_service import ImageService
service = ImageService()
print(f"✓ Image service initialized")
print(f"✓ Config loaded: {service.preprocess_config}")
```

---

## File 3: Tabular Service

**Path:** `backend/app/services/tabular_service.py`

### Find This:
```python
import joblib
import json

class TabularService:
    def __init__(self):
        # Load model
        self.model = joblib.load("models/wajd/tabular/best_rf_model.pkl")
        
        # Load feature columns
        with open("models/wajd/tabular/feature_columns.json") as f:
            self.feature_columns = json.load(f)
```

### Replace With:
```python
import joblib
import json
from app.utils.hf_model_loader import (
    load_pcos_tabular_model,
    load_pcos_tabular_features
)

class TabularService:
    def __init__(self):
        try:
            # Load model and features from Hugging Face
            self.model = load_pcos_tabular_model()
            self.feature_columns = load_pcos_tabular_features()
            logger.info("✓ PCOS tabular model loaded from Hugging Face")
        except Exception as e:
            logger.error(f"Failed to load tabular model: {e}")
            raise
```

### What Changed:
1. Added imports for HF model loaders
2. Replaced `joblib.load()` with `load_pcos_tabular_model()`
3. Replaced JSON file read with `load_pcos_tabular_features()`
4. Added error handling with logging

### Testing:
```bash
# Verify this works
from backend.app.services.tabular_service import TabularService
service = TabularService()
print(f"✓ Tabular service initialized")
print(f"✓ Feature columns: {service.feature_columns}")
```

---

## File 4: Treatment Service

**Path:** `backend/app/services/belkis_treatment/treatment_service.py`

### Find This:
```python
import joblib
import logging

logger = logging.getLogger(__name__)

class TreatmentService:
    def __init__(self):
        try:
            self.model = joblib.load(
                "models/Belkis_treatment/best_xgboost_model.pkl"
            )
        except Exception as e:
            logger.error(f"Error loading treatment model: {e}")
            self.model = None
```

### Replace With:
```python
import joblib
import logging
from app.utils.hf_model_loader import load_treatment_model

logger = logging.getLogger(__name__)

class TreatmentService:
    def __init__(self):
        try:
            # Load treatment model from Hugging Face
            self.model = load_treatment_model()
            logger.info("✓ Treatment model loaded from Hugging Face")
        except Exception as e:
            logger.error(f"Error loading treatment model: {e}")
            self.model = None
```

### What Changed:
1. Added import for HF model loader
2. Replaced `joblib.load()` with `load_treatment_model()`
3. Kept existing error handling pattern

### Testing:
```bash
# Verify this works
from backend.app.services.belkis_treatment.treatment_service import TreatmentService
service = TreatmentService()
print(f"✓ Treatment service initialized")
print(f"✓ Model loaded: {service.model is not None}")
```

---

## Step-by-Step Update Process

### 1. Update File 1: Acne Service
```bash
# Edit: backend/app/services/asma_acne/acne_service.py
# Change: MODEL = torch.load(...) → load_acne_model()
```

### 2. Update File 2: Image Service
```bash
# Edit: backend/app/services/image_service.py
# Change: __init__ model loading to use HF loaders
```

### 3. Update File 3: Tabular Service
```bash
# Edit: backend/app/services/tabular_service.py
# Change: joblib.load() → load_pcos_tabular_model()
```

### 4. Update File 4: Treatment Service
```bash
# Edit: backend/app/services/belkis_treatment/treatment_service.py
# Change: joblib.load() → load_treatment_model()
```

### 5. Test All Updates
```bash
python test_hf_loading.py
```

### 6. Start API
```bash
cd backend
python -m uvicorn app.main:app --reload
```

---

## Common Issues During Integration

### Issue 1: Import Error
**Error:** `ModuleNotFoundError: No module named 'app.utils.hf_model_loader'`

**Solution:** Make sure files are in correct location:
```
backend/
  app/
    utils/
      __init__.py          # Empty file
      hf_model_loader.py   # ✓ Must exist
      hf_config.py         # ✓ Must exist
```

### Issue 2: HF Token Not Available
**Error:** `HF_TOKEN not set`

**Solution:** Set environment variable:
```bash
export HF_TOKEN="hf_xxxxxxxxxxxxxxxxxxxx"
```

### Issue 3: Model File Name Mismatch
**Error:** `Repository not found`

**Solution:** Check HF_ORG environment variable:
```bash
export HF_ORG="your-username"
```

### Issue 4: First Load is Slow
**Expected behavior:** First model load downloads (~1-2 minutes)
- This is normal
- Subsequent loads are instant (uses cache)
- Cache directory: `./models/hf_cache/`

---

## Validation Checklist

After updating all 4 files:

- [ ] All imports added correctly
- [ ] All model loads replaced
- [ ] Error handling in place
- [ ] API starts without errors
- [ ] `test_hf_loading.py` passes
- [ ] Services initialize successfully
- [ ] Models download on first load
- [ ] Model cache is created
- [ ] Second load is instant
- [ ] API endpoints return correct predictions

---

## Rollback Plan

If you need to revert to local models:

```python
# Revert just the import
import torch

# Revert model loading
MODEL = torch.load("models/Asma_Acne/acne_mobilenet_v2_phase2.pth")
```

**But HF version is better!** Benefits:
- ✅ No local files needed
- ✅ Easy to update models
- ✅ Version control on HF
- ✅ Shareable with team

---

## API Testing After Integration

### Test Acne Endpoint
```bash
curl -X POST http://localhost:8000/acne/analyze \
  -F "file=@test_image.jpg"

# Expected: ✓ 200 OK with classification
```

### Test PCOS Image Endpoint
```bash
curl -X POST http://localhost:8000/pcos/predict-image \
  -F "file=@ultrasound.jpg"

# Expected: ✓ 200 OK with probability
```

### Test PCOS Tabular Endpoint
```bash
curl -X POST http://localhost:8000/pcos/predict-tabular \
  -H "Content-Type: application/json" \
  -d '{
    "age": 28,
    "bmi": 24.5,
    "cycles": "regular",
    "symptoms": [1,0,1],
    "FSH_LH": 2.5,
    "AMH": 3.2
  }'

# Expected: ✓ 200 OK with probability
```

### Test Treatment Endpoint
```bash
curl -X POST http://localhost:8000/model-runs/treatment-response \
  -H "Content-Type: application/json" \
  -d '{
    "lab_tests": {...},
    "symptoms": [...]
  }'

# Expected: ✓ 200 OK with prediction
```

---

## Final Verification

```bash
# 1. Check models are on HF
curl https://huggingface.co/your-username

# 2. Check cache exists
ls -la ./models/hf_cache/

# 3. Check logs for successful loading
grep "loaded from Hugging Face" logs/*

# 4. Verify cache is being used
# (Look for model loading in logs - should be much faster on 2nd call)
```

---

## Next Steps

1. ✅ Make all 4 code changes above
2. ✅ Run `python test_hf_loading.py`
3. ✅ Start API and test endpoints
4. ✅ Monitor logs for successful loading
5. ✅ Deploy to production

**You're done!** Your API now uses models from Hugging Face Hub.

---

**Questions?** See README_DEPLOYMENT.md for more details.
