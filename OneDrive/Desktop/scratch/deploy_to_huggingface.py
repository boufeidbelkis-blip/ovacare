#!/usr/bin/env python3
"""
Hugging Face Model Deployment Script
Uploads all models to Hugging Face Hub

SETUP:
1. pip install huggingface-hub
2. huggingface-cli login (or set HF_TOKEN env var)
3. Create an organization on Hugging Face (https://huggingface.co/organizations/new)
4. Set HF_ORG env var to your org name
5. Run: python deploy_to_huggingface.py

Example:
    HF_ORG=myorg HF_TOKEN=hf_xxxx python deploy_to_huggingface.py
"""

import os
import json
import logging
from pathlib import Path
from typing import Optional
from huggingface_hub import HfApi, create_repo

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Get from environment
HF_ORG = os.getenv("HF_ORG")
HF_TOKEN = os.getenv("HF_TOKEN")

if not HF_ORG:
    raise ValueError("HF_ORG environment variable not set. Set it to your Hugging Face username/org.")
if not HF_TOKEN:
    raise ValueError("HF_TOKEN environment variable not set. Run: huggingface-cli login")

# Model configurations
MODELS = {
    "acne-mobilenet-v2": {
        "description": "MobileNetV2 model for acne severity classification (4 classes)",
        "private": False,
        "files": [
            {
                "local": "models/Asma_Acne/acne_mobilenet_v2_phase2.pth",
                "remote": "acne_mobilenet_v2_phase2.pth",
            }
        ],
    },
    "pcos-resnet50-image": {
        "description": "ResNet50 model for PCOS prediction from ultrasound images",
        "private": False,
        "files": [
            {
                "local": "models/wajd/image/resnet50_layer234_best (1).pt",
                "remote": "resnet50_layer234_best.pt",
            },
            {
                "local": "models/wajd/image/img_preprocess.json",
                "remote": "img_preprocess.json",
            },
        ],
    },
    "pcos-random-forest-tabular": {
        "description": "Random Forest model for PCOS prediction from clinical features",
        "private": False,
        "files": [
            {
                "local": "models/wajd/tabular/best_rf_model.pkl",
                "remote": "best_rf_model.pkl",
            },
            {
                "local": "models/wajd/tabular/feature_columns.json",
                "remote": "feature_columns.json",
            },
        ],
    },
    "treatment-xgboost": {
        "description": "XGBoost model for predicting treatment response",
        "private": False,
        "files": [
            {
                "local": "models/Belkis_treatment/best_xgboost_model.pkl",
                "remote": "best_xgboost_model.pkl",
            }
        ],
    },
}


def create_model_card(
    repo_id: str,
    description: str,
    model_type: str,
    input_format: str,
    output_format: str,
) -> str:
    """Generate a Hugging Face model card"""
    return f"""---
license: mit
library_name: transformers
tags:
- medical
- classification
- prediction
---

# {repo_id}

## Model Description
{description}

**Model Type:** {model_type}

## Intended Use
This model is intended for research and clinical decision support purposes only. It should not be used for critical medical decisions without professional medical review.

## Input Format
{input_format}

## Output Format
{output_format}

## Usage

### Using Hugging Face Hub
```python
from huggingface_hub import hf_hub_download
import torch

model_path = hf_hub_download(
    repo_id="{repo_id}",
    filename="model.pth"
)
model = torch.load(model_path)
```

## Model Performance
See repository for detailed performance metrics and validation results.

## License
MIT

## Contact
For questions, open an issue in the repository.
"""


def upload_model(
    repo_id: str,
    model_config: dict,
    base_dir: Path = Path("."),
):
    """Upload a model to Hugging Face Hub"""
    api = HfApi(token=HF_TOKEN)
    full_repo_id = f"{HF_ORG}/{repo_id}"

    logger.info(f"\n{'='*60}")
    logger.info(f"Uploading: {full_repo_id}")
    logger.info(f"{'='*60}")

    try:
        # Create repository
        logger.info(f"Creating/checking repository: {full_repo_id}")
        repo_url = create_repo(
            repo_id=full_repo_id,
            token=HF_TOKEN,
            private=model_config.get("private", False),
            exist_ok=True,
        )
        logger.info(f"✓ Repository ready: {repo_url}")

        # Upload files
        for file_config in model_config["files"]:
            local_path = base_dir / file_config["local"]
            remote_name = file_config["remote"]

            if not local_path.exists():
                logger.warning(f"⚠ File not found: {local_path}")
                continue

            logger.info(f"Uploading: {remote_name} ({local_path.stat().st_size / 1e6:.1f} MB)")
            try:
                api.upload_file(
                    path_or_fileobj=str(local_path),
                    path_in_repo=remote_name,
                    repo_id=full_repo_id,
                    token=HF_TOKEN,
                )
                logger.info(f"✓ Uploaded: {remote_name}")
            except Exception as e:
                logger.error(f"✗ Failed to upload {remote_name}: {str(e)}")
                raise

        # Create and upload model card
        model_card = create_model_card(
            repo_id=full_repo_id,
            description=model_config["description"],
            model_type="PyTorch" if "pth" in model_config["files"][0]["local"] else "Scikit-learn",
            input_format="Image or tabular features",
            output_format="Probability scores",
        )

        api.upload_string(
            content=model_card,
            path_in_repo="README.md",
            repo_id=full_repo_id,
            token=HF_TOKEN,
        )
        logger.info(f"✓ Updated README.md")

        logger.info(f"✓ Successfully uploaded {full_repo_id}\n")

    except Exception as e:
        logger.error(f"✗ Failed to upload {full_repo_id}: {str(e)}")
        raise


def main():
    """Upload all models to Hugging Face"""
    base_dir = Path(".")

    logger.info("🚀 Starting Hugging Face Model Deployment")
    logger.info(f"Organization: {HF_ORG}")
    logger.info(f"Models to upload: {len(MODELS)}")

    uploaded = 0
    failed = 0

    for repo_id, model_config in MODELS.items():
        try:
            upload_model(repo_id, model_config, base_dir)
            uploaded += 1
        except Exception as e:
            logger.error(f"Failed to upload {repo_id}: {str(e)}")
            failed += 1

    logger.info("\n" + "="*60)
    logger.info(f"📊 Deployment Summary")
    logger.info(f"✓ Uploaded: {uploaded}/{len(MODELS)}")
    logger.info(f"✗ Failed: {failed}/{len(MODELS)}")
    logger.info("="*60)

    if failed == 0:
        logger.info("\n🎉 All models successfully deployed!")
        logger.info(f"View your models at: https://huggingface.co/{HF_ORG}")
    else:
        logger.warning(f"\n⚠ {failed} model(s) failed to upload")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
