import re
from uuid import NAMESPACE_URL, uuid5

from langchain_core.documents import Document
from langchain_text_splitters import RecursiveCharacterTextSplitter

from quizgecko.multimodal.structured import ExtractedContent

TIMES = re.compile(r"\[(\d+)s-(\d)s\]")


def chunk_content(
    item: ExtractedContent, chunk_size: int = 1200, chunk_overlap: int = 300
) -> list[Document]:
    """Split one file's content into LangChain documents, one per chunk."""

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
        separators=["\n\n", "\n", ". ", " ", ""],
        keep_separator="end",
    )

    source = item.metadata.get("source_id", item.metadata["filename"])

    chunks = []
    for number, piece in enumerate(splitter.create_documents([item.content])):
        chunk_id = str(uuid5(NAMESPACE_URL, f"{source}/{number}"))
        metadata = {
            **item.metadata,
            "source_type": item.source_type,
            "title": item.title,
            "chunk_id": chunk_id,
        }

        times = TIMES.findall(piece.page_content)
        if times:
            metadata["start_time"] = int[times[0][0]]
            metadata["end_time"] = int[times[-1][1]]
        text = TIMES.sub("", piece.page_content).strip()
        chunks.append(Document(id=chunk_id, page_content=text, metadata=metadata))
    return chunks