from typing import Generator

from tuxos.storage.config import Feature
from tuxos.storage.log import logger

class FeatureFlagCommand:
    @staticmethod
    def list_features():
        features = Feature.list_all()
        if not features:
            return "No features found."
        return "\n".join([f"{k}: {'Enabled' if v else 'Disabled'}" for k, v in features.items()])

    @staticmethod
    def handle(text) -> Generator[str, None, None]:
        if text.strip() == "list":
            yield FeatureFlagCommand.list_features()
        try:
            feature_name, enabled = text.split()
        except ValueError:
            logger.error("Invalid command format: " + text)
            yield "Usage: /feature <feature_name> <enable/disable>"
        if "enable" in enabled.lower():
            enabled = True
        elif "disable" in enabled.lower():
            enabled = False
        else:
            logger.error(f"Invalid feature flag status: {enabled}")
            yield "Usage: /feature <feature_name> <enable/disable>"
    
        logger.info(f"Setting feature '{feature_name}' to {'enabled' if enabled else 'disabled'}")
        if not Feature.set(feature_name, enabled):
            logger.warning(f"Feature '{feature_name}' does not exist!")
            yield f"Feature '{feature_name}' does not exist!"

        logger.info(f"Feature '{feature_name}' has been {'enabled' if enabled else 'disabled'}.")
        yield f"Feature '{feature_name}' has been {'enabled' if enabled else 'disabled'}."
