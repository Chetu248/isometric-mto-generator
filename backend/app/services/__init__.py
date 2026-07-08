"""
Services package: the core pipeline logic, orchestrated by the routers.

Pipeline order (see architecture diagram):
    file_service -> pdf_service (if PDF) -> gemini_service -> postprocess_service -> csv_service
"""

from app.services.csv_service import generate_csv_text, load_csv_export, save_csv_export
from app.services.file_service import FileValidationError, StoredUpload, validate_and_store_upload
from app.services.gemini_service import ExtractionResult, extract_mto_from_image
from app.services.mock_service import generate_mock_extraction
from app.services.pdf_service import PDFConversionError, convert_first_page_to_png
from app.services.postprocess_service import PostprocessResult, run_postprocessing

__all__ = [
    "generate_csv_text",
    "load_csv_export",
    "save_csv_export",
    "FileValidationError",
    "StoredUpload",
    "validate_and_store_upload",
    "ExtractionResult",
    "extract_mto_from_image",
    "generate_mock_extraction",
    "PDFConversionError",
    "convert_first_page_to_png",
    "PostprocessResult",
    "run_postprocessing",
]
