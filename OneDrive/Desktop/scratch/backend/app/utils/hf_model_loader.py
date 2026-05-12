"""
Hugging Face Model Loader Utility
Handles downloading and caching models from Hugging Face Hub
"""
import os
import logging
from pathlib import Path
from typing import Optional, Union
import torch
import joblib
from huggingface_hub import hf_hub_download, model_info

logger = logging.getLogger(__name__)

# Default Hugging Face org/username (change this to your HF username)
DEFAULT_HF_ORG = os.getenv("HF_ORG", "your-username")  # Set HF_ORG environment variable
CACHE_DIR = Path(os.getenv("HF_CACHE_DIR", "./models/hf_cache"))
CACHE_DIR.mkdir(parents=True, exist_ok=True)


class HFModelLoader:
    """Unified Hugging Face model loader for all model types"""

    @staticmethod
    def load_torch_model(
        repo_id: str,
        filename: str = "model.pth",
        device: str = "cuda" if torch.cuda.is_available() else "cpu",
        use_auth_token: Optional[str] = None,
    ) -> torch.nn.Module:
        """
        Load a PyTorch model from Hugging Face Hub
        
        Args:
            repo_id: Repository ID (e.g., "username/model-name")
            filename: Model filename in the repo
            device: Device to load model to
            use_auth_token: HF auth token (from env if not provided)
        
        Returns:
            Loaded PyTorch model
        """
        try:
            if use_auth_token is None:
                use_auth_token = os.getenv("HF_TOKEN")
            
            logger.info(f"Downloading PyTorch model from {repo_id}/{filename}")
            model_path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                cache_dir=str(CACHE_DIR),
                token=use_auth_token,
            )
            
            model = torch.load(model_path, map_location=device)
            logger.info(f"Successfully loaded PyTorch model from {repo_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to load PyTorch model from {repo_id}: {str(e)}")
            raise

    @staticmethod
    def load_sklearn_model(
        repo_id: str,
        filename: str = "model.pkl",
        use_auth_token: Optional[str] = None,
    ):
        """
        Load a scikit-learn/XGBoost model from Hugging Face Hub
        
        Args:
            repo_id: Repository ID (e.g., "username/model-name")
            filename: Model filename in the repo
            use_auth_token: HF auth token (from env if not provided)
        
        Returns:
            Loaded sklearn/XGBoost model
        """
        try:
            if use_auth_token is None:
                use_auth_token = os.getenv("HF_TOKEN")
            
            logger.info(f"Downloading sklearn model from {repo_id}/{filename}")
            model_path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                cache_dir=str(CACHE_DIR),
                token=use_auth_token,
            )
            
            model = joblib.load(model_path)
            logger.info(f"Successfully loaded sklearn model from {repo_id}")
            return model
        except Exception as e:
            logger.error(f"Failed to load sklearn model from {repo_id}: {str(e)}")
            raise

    @staticmethod
    def load_json_config(
        repo_id: str,
        filename: str = "config.json",
        use_auth_token: Optional[str] = None,
    ) -> dict:
        """
        Load a JSON config file from Hugging Face Hub
        
        Args:
            repo_id: Repository ID
            filename: JSON filename in the repo
            use_auth_token: HF auth token
        
        Returns:
            Dictionary from JSON file
        """
        import json
        try:
            if use_auth_token is None:
                use_auth_token = os.getenv("HF_TOKEN")
            
            logger.info(f"Downloading config from {repo_id}/{filename}")
            config_path = hf_hub_download(
                repo_id=repo_id,
                filename=filename,
                cache_dir=str(CACHE_DIR),
                token=use_auth_token,
            )
            
            with open(config_path, "r") as f:
                config = json.load(f)
            logger.info(f"Successfully loaded config from {repo_id}")
            return config
        except Exception as e:
            logger.error(f"Failed to load config from {repo_id}: {str(e)}")
            raise

    @staticmethod
    def get_model_info(repo_id: str, use_auth_token: Optional[str] = None):
        """Get repository info from Hugging Face Hub"""
        try:
            if use_auth_token is None:
                use_auth_token = os.getenv("HF_TOKEN")
            
            info = model_info(repo_id, token=use_auth_token)
            return info
        except Exception as e:
            logger.error(f"Failed to get model info for {repo_id}: {str(e)}")
            raise


# Convenience functions for each model
def load_acne_model(device: str = "cuda" if torch.cuda.is_available() else "cpu"):
    """Load Acne MobileNetV2 model from HF"""
    repo_id = f"{DEFAULT_HF_ORG}/acne-mobilenet-v2"
    return HFModelLoader.load_torch_model(repo_id, "acne_mobilenet_v2_phase2.pth", device)


def load_pcos_image_model(device: str = "cuda" if torch.cuda.is_available() else "cpu"):
    """Load PCOS ResNet50 image model from HF"""
    repo_id = f"{DEFAULT_HF_ORG}/pcos-resnet50-image"
    return HFModelLoader.load_torch_model(repo_id, "resnet50_layer234_best.pt", device)


def load_pcos_tabular_model():
    """Load PCOS Random Forest tabular model from HF"""
    repo_id = f"{DEFAULT_HF_ORG}/pcos-random-forest-tabular"
    return HFModelLoader.load_sklearn_model(repo_id, "best_rf_model.pkl")


def load_pcos_tabular_features():
    """Load PCOS tabular feature columns from HF"""
    repo_id = f"{DEFAULT_HF_ORG}/pcos-random-forest-tabular"
    return HFModelLoader.load_json_config(repo_id, "feature_columns.json")


def load_pcos_image_preprocess():
    """Load PCOS image preprocessing config from HF"""
    repo_id = f"{DEFAULT_HF_ORG}/pcos-resnet50-image"
    return HFModelLoader.load_json_config(repo_id, "img_preprocess.json")


def load_treatment_model():
    """Load Treatment XGBoost model from HF"""
    repo_id = f"{DEFAULT_HF_ORG}/treatment-xgboost"
    return HFModelLoader.load_sklearn_model(repo_id, "best_xgboost_model.pkl")
