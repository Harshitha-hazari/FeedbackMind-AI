
import os
import tempfile
from functools import lru_cache

from gradio_client import Client


SPACE_ID = "developer0hye/Qwen2.5-VL-7B-Instruct"
API_NAME = "/qwen_vl_inference"

MAX_IMAGE_SIZE = 8 * 1024 * 1024

VISION_PROMPT = """
You are a visual product inspection assistant for FeedbackMind AI.

Product: {product_name}

Customer complaint:
{complaint}

Carefully examine the uploaded photograph.

Identify:
1. Clearly visible scratches.
2. Packaging damage, if packaging is visible.
3. Broken or missing visible components.
4. Other visible product damage or abnormalities.

Return your findings under these headings:

VISUAL OBSERVATIONS:
Describe only what is visible.

POSSIBLE ISSUES:
List possible issues supported by the photograph.

NOT DETERMINABLE:
Mention anything that cannot be confirmed from this image.

COMPLAINT COMPARISON:
Explain whether the visual observations support, contradict,
or cannot determine the customer's written complaint.

CONFIDENCE:
State whether the findings are clear, uncertain, or inconclusive.

IMPORTANT:
- Never invent damage.
- Do not claim that a visible defect is necessarily a manufacturing defect.
- A photograph cannot establish when or how damage occurred.
- Do not claim a component is missing without sufficient visual evidence.
"""


@lru_cache(maxsize=1)
def get_vision_client():
    """Create and reuse the hosted Gradio client."""
    return Client(SPACE_ID)


def analyze_product_image(image_file, product_name, complaint):
    """
    Analyse an uploaded product image using hosted Vision AI.

    image_file: Streamlit UploadedFile or file-like object.
    """

    if image_file is None:
        return {
            "success": False,
            "error": "Please upload a product image."
        }

    image_name = getattr(image_file, "name", "product_image.jpg")
    image_type = getattr(image_file, "type", "")

    allowed_types = {
        "image/jpeg",
        "image/png",
        "image/webp"
    }

    if image_type and image_type not in allowed_types:
        return {
            "success": False,
            "error": "Only JPG, PNG and WEBP images are supported."
        }

    image_bytes = image_file.getvalue()

    if not image_bytes:
        return {
            "success": False,
            "error": "The uploaded image is empty."
        }

    if len(image_bytes) > MAX_IMAGE_SIZE:
        return {
            "success": False,
            "error": "Image must be smaller than 8 MB."
        }

    extension = os.path.splitext(image_name)[1].lower()

    if extension not in {".jpg", ".jpeg", ".png", ".webp"}:
        return {
            "success": False,
            "error": "Unsupported image extension."
        }

    prompt = VISION_PROMPT.format(
        product_name=product_name or "Not specified",
        complaint=complaint or "No written complaint provided"
    )

    try:
        with tempfile.NamedTemporaryFile(
            suffix=extension,
            delete=True
        ) as temp_file:

            temp_file.write(image_bytes)
            temp_file.flush()

            client = get_vision_client()

            result = client.predict(
                image_path=temp_file.name,
                text_input=prompt,
                api_name=API_NAME
            )

        return {
            "success": True,
            "model": "Qwen2.5-VL-7B-Instruct",
            "raw_analysis": str(result)
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
