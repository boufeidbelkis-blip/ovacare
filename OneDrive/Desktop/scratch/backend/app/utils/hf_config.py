"""
Hugging Face Model Configuration Manager
Centralizes model repository configuration for easy updates
"""

import os
from typing import Dict, Optional
from dataclasses import dataclass
import json

@dataclass
class ModelConfig:
    """Configuration for a single model"""
    repo_id: str  # e.g., "username/model-name"
    model_file: str  # Main model file name
    config_file: Optional[str] = None  # Optional config file
    description: str = ""
    model_type: str = "pytorch"  # pytorch, sklearn, xgboost, config

class HFConfig:
    """Hugging Face Configuration Manager"""
    
    # Load from environment or use defaults
    HF_ORG = os.getenv("HF_ORG", "your-username")
    HF_TOKEN = os.getenv("HF_TOKEN", "")
    HF_CACHE_DIR = os.getenv("HF_CACHE_DIR", "./models/hf_cache")
    
    # Model Repository Mapping
    MODELS: Dict[str, ModelConfig] = {
        "acne": ModelConfig(
            repo_id=f"{HF_ORG}/acne-mobilenet-v2",
            model_file="acne_mobilenet_v2_phase2.pth",
            description="MobileNetV2 for acne severity classification",
            model_type="pytorch",
        ),
        "pcos_image": ModelConfig(
            repo_id=f"{HF_ORG}/pcos-resnet50-image",
            model_file="resnet50_layer234_best.pt",
            config_file="img_preprocess.json",
            description="ResNet50 for PCOS prediction from ultrasound images",
            model_type="pytorch",
        ),
        "pcos_tabular": ModelConfig(
            repo_id=f"{HF_ORG}/pcos-random-forest-tabular",
            model_file="best_rf_model.pkl",
            config_file="feature_columns.json",
            description="Random Forest for PCOS prediction from clinical features",
            model_type="sklearn",
        ),
        "treatment": ModelConfig(
            repo_id=f"{HF_ORG}/treatment-xgboost",
            model_file="best_xgboost_model.pkl",
            description="XGBoost for predicting treatment response",
            model_type="xgboost",
        ),
    }
    
    @classmethod
    def get_model_repo(cls, model_name: str) -> Optional[ModelConfig]:
        """Get repository config for a model"""
        return cls.MODELS.get(model_name)
    
    @classmethod
    def get_all_models(cls) -> Dict[str, ModelConfig]:
        """Get all model configurations"""
        return cls.MODELS
    
    @classmethod
    def to_dict(cls) -> dict:
        """Export configuration as dictionary"""
        return {
            "hf_org": cls.HF_ORG,
            "hf_cache_dir": cls.HF_CACHE_DIR,
            "models": {
                name: {
                    "repo_id": config.repo_id,
                    "model_file": config.model_file,
                    "config_file": config.config_file,
                    "description": config.description,
                    "model_type": config.model_type,
                    "url": f"https://huggingface.co/{config.repo_id}",
                }
                for name, config in cls.MODELS.items()
            }
        }
    
    @classmethod
    def print_info(cls):
        """Print configuration information"""
        config = cls.to_dict()
        print("\n" + "="*70)
        print("🤗 HUGGING FACE CONFIGURATION")
        print("="*70)
        print(f"Organization/Username: {config['hf_org']}")
        print(f"Cache Directory: {config['hf_cache_dir']}")
        print(f"\n📦 MODELS ({len(config['models'])} total):")
        print("-"*70)
        
        for name, model in config['models'].items():
            print(f"\n  {name.upper()}")
            print(f"    Repository: {model['repo_id']}")
            print(f"    Type: {model['model_type']}")
            print(f"    URL: {model['url']}")
            if model['config_file']:
                print(f"    Config: {model['config_file']}")
        
        print("\n" + "="*70 + "\n")


# Convenience methods for quick access
def get_acne_repo() -> str:
    """Get Acne model repository ID"""
    return HFConfig.MODELS["acne"].repo_id

def get_pcos_image_repo() -> str:
    """Get PCOS Image model repository ID"""
    return HFConfig.MODELS["pcos_image"].repo_id

def get_pcos_tabular_repo() -> str:
    """Get PCOS Tabular model repository ID"""
    return HFConfig.MODELS["pcos_tabular"].repo_id

def get_treatment_repo() -> str:
    """Get Treatment model repository ID"""
    return HFConfig.MODELS["treatment"].repo_id

def export_config_to_json(output_path: str = "hf_config.json"):
    """Export configuration to JSON file"""
    config = HFConfig.to_dict()
    with open(output_path, 'w') as f:
        json.dump(config, f, indent=2)
    print(f"✓ Configuration exported to {output_path}")

if __name__ == "__main__":
    # Show configuration when run directly
    HFConfig.print_info()
    
    # Export to JSON for reference
    export_config_to_json()
