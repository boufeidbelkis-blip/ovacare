#!/usr/bin/env python3
"""
Test script to verify Hugging Face model loading works correctly
Run this after deploying models to HF to ensure API integration is ready
"""

import os
import sys
import json
import logging
from pathlib import Path

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def test_hf_loader_module():
    """Test that the HF loader module exists and imports"""
    logger.info("Testing HF model loader module...")
    try:
        from app.utils.hf_model_loader import (
            HFModelLoader,
            load_acne_model,
            load_pcos_image_model,
            load_pcos_tabular_model,
            load_treatment_model,
        )
        logger.info("✓ HF model loader module imported successfully")
        return True
    except ImportError as e:
        logger.error(f"✗ Failed to import HF model loader: {str(e)}")
        return False

def test_environment_variables():
    """Test that required environment variables are set"""
    logger.info("\nTesting environment variables...")
    
    required_vars = {
        "HF_ORG": "Hugging Face organization/username",
        "HF_TOKEN": "Hugging Face API token",
    }
    
    missing = []
    for var, description in required_vars.items():
        if os.getenv(var):
            logger.info(f"✓ {var} is set ({description})")
        else:
            logger.warning(f"⚠ {var} not set ({description})")
            missing.append(var)
    
    if missing:
        logger.warning(f"\n⚠ Some environment variables are missing: {', '.join(missing)}")
        logger.info("Set them with:")
        for var in missing:
            logger.info(f"  export {var}=<value>")
        return False
    
    return True

def test_model_loading_dry_run():
    """Test that model loading functions can be called (without downloading)"""
    logger.info("\nTesting model loading functions...")
    
    try:
        from app.utils.hf_model_loader import (
            load_acne_model,
            load_pcos_image_model,
            load_pcos_tabular_model,
            load_treatment_model,
            load_pcos_tabular_features,
            load_pcos_image_preprocess,
        )
        
        functions = [
            ("Acne Model", load_acne_model),
            ("PCOS Image Model", load_pcos_image_model),
            ("PCOS Tabular Model", load_pcos_tabular_model),
            ("Treatment Model", load_treatment_model),
            ("PCOS Tabular Features", load_pcos_tabular_features),
            ("PCOS Image Preprocess Config", load_pcos_image_preprocess),
        ]
        
        logger.info("\nAttempting to load models from Hugging Face...")
        logger.info("(First load may take 1-2 minutes as models are downloaded)")
        
        loaded = 0
        failed = 0
        
        for name, func in functions:
            try:
                logger.info(f"\nLoading {name}...")
                result = func()
                logger.info(f"✓ {name} loaded successfully")
                loaded += 1
            except Exception as e:
                logger.error(f"✗ {name} failed to load: {str(e)}")
                failed += 1
        
        logger.info(f"\n📊 Model Loading Results: {loaded}/{len(functions)} successful")
        
        return failed == 0
        
    except Exception as e:
        logger.error(f"✗ Model loading test failed: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

def test_cache_directory():
    """Test that model cache directory is accessible"""
    logger.info("\nTesting cache directory...")
    
    cache_dir = Path(os.getenv("HF_CACHE_DIR", "./models/hf_cache"))
    
    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        test_file = cache_dir / ".test_write"
        test_file.write_text("test")
        test_file.unlink()
        logger.info(f"✓ Cache directory accessible: {cache_dir}")
        return True
    except Exception as e:
        logger.error(f"✗ Cache directory not accessible: {str(e)}")
        return False

def test_dependencies():
    """Test that required Python packages are installed"""
    logger.info("\nTesting Python dependencies...")
    
    dependencies = {
        "torch": "PyTorch",
        "huggingface_hub": "Hugging Face Hub",
        "sklearn": "scikit-learn",
        "xgboost": "XGBoost",
        "cv2": "OpenCV",
        "numpy": "NumPy",
        "pandas": "Pandas",
    }
    
    missing = []
    for module, name in dependencies.items():
        try:
            __import__(module)
            logger.info(f"✓ {name} installed")
        except ImportError:
            logger.warning(f"✗ {name} not installed")
            missing.append(name)
    
    if missing:
        logger.warning(f"\n⚠ Missing dependencies: {', '.join(missing)}")
        logger.info("Install with: pip install -r backend/requirements.txt")
        return False
    
    return True

def print_summary(results):
    """Print test summary"""
    logger.info("\n" + "="*60)
    logger.info("📋 TEST SUMMARY")
    logger.info("="*60)
    
    all_passed = all(results.values())
    
    for test_name, result in results.items():
        status = "✓ PASS" if result else "✗ FAIL"
        logger.info(f"{status}: {test_name}")
    
    logger.info("="*60)
    
    if all_passed:
        logger.info("✅ All tests passed! Your API is ready to use HF models.")
        logger.info("\nNext steps:")
        logger.info("1. Update your API service files to use hf_model_loader")
        logger.info("2. Start your API: python -m uvicorn app.main:app --reload")
        logger.info("3. Test endpoints with curl or Postman")
    else:
        logger.warning("\n⚠ Some tests failed. Fix the issues above and try again.")
        logger.info("\nFor help, see: HF_DEPLOYMENT_GUIDE.md")
    
    return all_passed

def main():
    """Run all tests"""
    logger.info("\n🧪 HUGGING FACE INTEGRATION TEST SUITE")
    logger.info("="*60)
    
    results = {}
    
    # Run tests
    results["Dependencies installed"] = test_dependencies()
    results["Environment variables set"] = test_environment_variables()
    results["Cache directory accessible"] = test_cache_directory()
    results["HF loader module available"] = test_hf_loader_module()
    
    # Only test actual model loading if other tests pass
    if results["HF loader module available"] and results["Environment variables set"]:
        results["Models load from HF"] = test_model_loading_dry_run()
    else:
        logger.warning("\n⏭ Skipping model loading test (prerequisites not met)")
        results["Models load from HF"] = False
    
    # Print summary
    all_passed = print_summary(results)
    
    return 0 if all_passed else 1

if __name__ == "__main__":
    try:
        exit_code = main()
        sys.exit(exit_code)
    except Exception as e:
        logger.error(f"\n✗ Unexpected error: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)
