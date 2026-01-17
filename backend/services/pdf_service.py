# import os
# from dotenv import load_dotenv
# from langchain_community.document_loaders import PyMuPDFLoader
# # from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_google_genai import ChatGoogleGenerativeAI
# from langchain_core.messages import HumanMessage

# load_dotenv()
# api_key = os.getenv("GEMINI_API_KEY")

# def extract_text_with_gemini_vision(image_bytes: bytes) -> str:
#     """
#     Uses Gemini Vision to extract text from an image.
#     Text extraction ONLY (no interpretation).
#     """
#     llm = ChatGoogleGenerativeAI(
#         model="gemini-2.5-flash-lite",
#         temperature=0.1,
#         max_tokens=2048,
#         google_api_key=api_key
#     )

#     prompt = HumanMessage(
#         content=[
#             {
#                 "type": "text",
#                 "text": (
#                     "Extract ALL visible text from this medical document image. "
#                     "Do NOT summarize. Do NOT interpret. "
#                     "Return text exactly as written."
#                 )
#             },
#             {
#                 "type": "image_url",
#                 "image_url": {
#                     "url": "data:image/png;base64," + image_bytes.decode()
#                 }
#             }
#         ]
#     )

#     response = llm.invoke([prompt])
#     return response.content.strip()


# def extract_text_from_pdf(pdf_path: str) -> str:
#     """
#     1. Try normal text-based PDF extraction
#     2. If empty, fallback to Gemini Vision OCR
#     """

#     # ---------- Step 1: Text-based extraction ----------
#     loader = PyMuPDFLoader(pdf_path)
#     docs = loader.load()

#     text = "\n".join(doc.page_content for doc in docs).strip()

#     if len(text) > 100:
#         return text

#     # ---------- Step 2: Gemini Vision OCR fallback ----------
#     with open(pdf_path, "rb") as f:
#         pdf_bytes = f.read()

#     # Gemini Vision can handle PDF bytes directly
#     llm = ChatGoogleGenerativeAI(
#         model="gemini-2.5-flash-lite",
#         temperature=0.1,
#         max_tokens=2048,
#         google_api_key=api_key
#     )

#     prompt = HumanMessage(
#         content=[
#             {
#                 "type": "text",
#                 "text": (
#                     "Extract ALL visible text from this medical report. "
#                     "Do NOT interpret. Do NOT add information."
#                 )
#             },
#             {
#                 "type": "image_url",
#                 "image_url": {
#                     "url": "data:application/pdf;base64," + pdf_bytes.hex()
#                 }
#             }
#         ]
#     )

#     response = llm.invoke([prompt])
#     return response.content.strip()
from langchain_community.document_loaders import PyMuPDFLoader

def extract_text_from_pdf(pdf_path: str) -> str:
    """
    Extract text from text-based PDFs only.
    Scanned PDFs will return empty text.
    """

    loader = PyMuPDFLoader(pdf_path)
    documents = loader.load()

    text = "\n".join(doc.page_content for doc in documents).strip()
    return text
