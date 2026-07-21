from dataclasses import dataclass, field
from typing import Any

from langchain_core.documents import Document
from langchain_text_splitters import CharacterTextSplitter


@dataclass(slots=True)
class TextSection:
    text: str
    metadata: dict[str, Any] = field(default_factory=dict)


def chunk_sections(
    sections: list[TextSection],
    *,
    chunk_size: int = 1000,
    overlap: int = 160,
) -> list[Document]:
    """Split extracted sections into LangChain Documents while retaining metadata."""

    source_documents = [
        Document(page_content=section.text.strip(), metadata=dict(section.metadata))
        for section in sections
        if section.text and section.text.strip()
    ]
    if not source_documents:
        return []

    splitter = CharacterTextSplitter(
        separator="\n\n",
        chunk_size=chunk_size,
        chunk_overlap=overlap,
        length_function=len,
        keep_separator=False,
        add_start_index=True,
        strip_whitespace=True,
    )
    return splitter.split_documents(source_documents)
