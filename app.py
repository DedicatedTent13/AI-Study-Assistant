
import io
import streamlit as st
import fitz
import pytesseract
from PIL import Image
from google import genai
from agent import study_agent
from config import GEMINI_API_KEY, TAVILY_API_KEY

# ---------- PAGE SETUP ----------
st.set_page_config(
    page_title="AI Study Assistant",
    page_icon="📚"
)

st.title("AI Study Assistant")
st.write("Upload a PDF and ask questions about it.")




# ---------- TESSERACT SETUP ----------
pytesseract.pytesseract.tesseract_cmd = (
    r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)


# ---------- GEMINI SETUP ----------
if not GEMINI_API_KEY or GEMINI_API_KEY == "PASTE_YOUR_GEMINI_KEY_HERE":
    st.error("Please add your Gemini API key inside app.py")
    st.stop()

client = genai.Client(api_key=GEMINI_API_KEY)


# ---------- SESSION STATE ----------
if "result" not in st.session_state:
    st.session_state["result"] = ""

if "answer" not in st.session_state:
    st.session_state["answer"] = ""

if "sources" not in st.session_state:
    st.session_state["sources"] = []


# ---------- UPLOAD PDF ----------
uploaded_file = st.file_uploader(
    "Choose a PDF",
    type=["pdf"]
)

if uploaded_file is not None:

    if st.button("Read PDF"):

        with st.spinner("Reading your document..."):

            try:
                document = fitz.open(
                    stream=uploaded_file.getvalue(),
                    filetype="pdf"
                )

                extracted_pages = []

                for page_number, page in enumerate(document, start=1):

                    text = page.get_text(
                        "text",
                        sort=True
                    ).strip()

                    # OCR if text is missing or incomplete
                    if len(text) < 100:

                        pix = page.get_pixmap(
                            matrix=fitz.Matrix(3, 3),
                            colorspace=fitz.csGRAY,
                            alpha=False
                        )

                        image = Image.open(
                            io.BytesIO(pix.tobytes("png"))
                        )

                        ocr_text = pytesseract.image_to_string(
                            image,
                            lang="eng",
                            config="--psm 6"
                        ).strip()

                        if len(ocr_text) > len(text):
                            text = ocr_text

                    extracted_pages.append(
                        f"Page {page_number}\n\n{text}"
                    )

                document.close()

                st.session_state["result"] = (
                    "\n\n".join(extracted_pages)
                )

                st.session_state["answer"] = ""
                st.session_state["sources"] = []

                st.success("PDF reading complete!")

            except Exception as error:
                st.error("Could not read this PDF.")
                st.caption(str(error))


# ---------- DISPLAY EXTRACTED TEXT ----------
result = st.session_state["result"]

if result:

    st.subheader("Extracted Text")

    st.text_area(
        "PDF content",
        value=result,
        height=300
    )

    st.download_button(
        "Download extracted text",
        data=result,
        file_name="extracted_text.txt",
        mime="text/plain"
    )

    st.divider()

    # ---------- ASK AI AGENT ----------
    st.subheader("Ask AI about this document")

    question = st.text_input(
        "Enter your question",
        key="document_question",
        placeholder="Explain question 1 in simple language"
    )

    use_web_search = st.checkbox(
        "Use web research (uses Tavily credits)",
        value=False,
        help="Enable this when you need information beyond your PDF."
    )

    if use_web_search and not TAVILY_API_KEY:
        st.warning(
            "Tavily key is missing. "
            "The AI will answer using the PDF and Gemini only."
        )

    generated_now = False

    # ---------- GENERATE STREAMING ANSWER ----------
    if st.button("Generate Answer"):

        if not question.strip():
            st.warning("Please enter a question.")

        else:

            try:
                answer_stream, sources = study_agent(
                    client=client,
                    model="gemini-3.8-flash",
                    question=question,
                    document_text=result,
                    use_web=use_web_search,
                    tavily_key=TAVILY_API_KEY
                )

                st.subheader("AI Answer")

                with st.spinner("Preparing answer..."):
                    full_answer = st.write_stream(answer_stream)

                st.session_state["answer"] = full_answer
                st.session_state["sources"] = sources
                generated_now = True

            except Exception as error:
                st.error("Could not generate an answer.")
                st.caption(str(error))


    # ---------- DISPLAY SAVED ANSWER ----------
    if st.session_state["answer"] and not generated_now:

        st.subheader("AI Answer")
        st.markdown(st.session_state["answer"])


    # ---------- DISPLAY WEB SOURCES ----------
    if st.session_state["sources"]:

        st.subheader("Web Sources")

        for item in st.session_state["sources"]:

            st.markdown(
                f"- [{item.get('title', 'Source')}]"
                f"({item.get('url', '')})"
            )

else:

    st.info("Upload a PDF and click Read PDF to begin.")
