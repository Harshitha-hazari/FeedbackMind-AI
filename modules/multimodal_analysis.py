
from modules.analysis import analyze_feedback
from modules.vision_analysis import analyze_product_image


def analyze_multimodal_feedback(
    image_file,
    product_name,
    complaint
):
    """
    Combine existing NLP analysis with hosted Vision AI findings.
    """

    if not complaint or not complaint.strip():
        return {
            "success": False,
            "error": "Customer complaint cannot be empty."
        }

    # Existing FeedbackMind NLP analysis
    text_result = analyze_feedback(complaint)

    # Hosted Vision AI analysis
    vision_result = analyze_product_image(
        image_file=image_file,
        product_name=product_name,
        complaint=complaint
    )

    if not vision_result["success"]:
        return {
            "success": False,
            "error": vision_result["error"],
            "text_analysis": text_result
        }

    return {
        "success": True,
        "product_name": product_name,
        "customer_complaint": complaint,
        "text_analysis": text_result,
        "visual_analysis": vision_result["raw_analysis"],
        "vision_model": vision_result["model"],
        "analysis_type": "Text + Vision Multimodal Analysis"
    }
