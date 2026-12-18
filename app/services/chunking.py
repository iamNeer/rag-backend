"""Two selectable chunking strategies."""
import re
from abc import ABC, abstractmethod

from app.schemas import ChunkStrategy


class Chunker(ABC):
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        if chunk_size <= 0:
            raise ValueError("chunk_size must be positive")
        if not 0 <= chunk_overlap < chunk_size:
            raise ValueError("chunk_overlap must be >= 0 and < chunk_size")
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    @abstractmethod
    def split(self, text: str) -> list[str]: ...


class FixedSizeChunker(Chunker):
    
    def split(self, text: str) -> list[str]:
        text = re.sub(r"\s+", " ", text).strip()
        step = self.chunk_size - self.chunk_overlap
        chunks: list[str] = []
        start = 0
        while start < len(text):
            end = start + self.chunk_size
            chunks.append(text[start:end].strip())
            if end >= len(text):  # this chunk already reached the end, so stop
                break
            start += step
        return [c for c in chunks if c]

class SentenceChunker(Chunker):
    """Packs whole sentences up to chunk_size, with sentence-level overlap."""

    _SENTENCE_END = re.compile(r"(?<=[.!?])\s+|\n{2,}")

    def split(self, text: str) -> list[str]:
        sentences = [s.strip() for s in self._SENTENCE_END.split(text) if s.strip()]

        pieces: list[str] = []
        for s in sentences:
            if len(s) <= self.chunk_size:
                pieces.append(s)
            else:  # one huge sentence: fall back to fixed cutting
                pieces.extend(FixedSizeChunker(self.chunk_size, 0).split(s))

        chunks: list[str] = []
        current: list[str] = []
        length = 0
        for piece in pieces:
            if current and length + len(piece) + 1 > self.chunk_size:
                chunks.append(" ".join(current))
                current, length = self._overlap_tail(current)
            current.append(piece)
            length += len(piece) + 1
        if current:
            chunks.append(" ".join(current))
        return chunks

    def _overlap_tail(self, sentences: list[str]) -> tuple[list[str], int]:
        tail: list[str] = []
        length = 0
        for s in reversed(sentences):
            if length + len(s) + 1 > self.chunk_overlap:
                break
            tail.insert(0, s)
            length += len(s) + 1
        return tail, length


_STRATEGIES: dict[ChunkStrategy, type[Chunker]] = {
    ChunkStrategy.FIXED: FixedSizeChunker,
    ChunkStrategy.SENTENCE: SentenceChunker,
}


def chunk_text(
    text: str, strategy: ChunkStrategy, chunk_size: int = 800, chunk_overlap: int = 100
) -> list[str]:
    return _STRATEGIES[strategy](chunk_size, chunk_overlap).split(text)