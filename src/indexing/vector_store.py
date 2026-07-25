import json
from pathlib import Path

import faiss
import numpy as np
from sentence_transformers import SentenceTransformer

from src.exceptions import VectorStoreError
from src.models import RetrievedChunk, TextChunk


class LocalVectorStore:
    def __init__(self, directory: Path, model_name: str) -> None:
        self.directory = directory
        self.model_name = model_name
        self.index_path = directory / "index.faiss"
        self.chunks_path = directory / "chunks.json"
        self.manifest_path = directory / "manifest.json"
        self._model: SentenceTransformer | None = None

    @property
    def model(self) -> SentenceTransformer:
        if self._model is None:
            self._model = SentenceTransformer(self.model_name)
        return self._model

    def _read_chunks(self) -> list[dict]:
        if not self.chunks_path.exists():
            return []
        return json.loads(self.chunks_path.read_text(encoding="utf-8"))

    def _write_index(self, raw_chunks: list[dict]) -> None:
        chunks = [
            TextChunk(page_content=item["page_content"], metadata=item["metadata"])
            for item in raw_chunks
        ]
        if not chunks:
            raise VectorStoreError("没有可索引的文本块")
        self.directory.mkdir(parents=True, exist_ok=True)
        texts = [chunk.page_content for chunk in chunks]
        vectors = self.model.encode(
            texts,
            batch_size=32,
            normalize_embeddings=True,
            show_progress_bar=True,
        )
        matrix = np.asarray(vectors, dtype=np.float32)
        index = faiss.IndexFlatIP(matrix.shape[1])
        index.add(matrix)
        faiss.write_index(index, str(self.index_path))
        self.chunks_path.write_text(json.dumps(raw_chunks, ensure_ascii=False), encoding="utf-8")
        self._write_manifest(raw_chunks)

    def _write_manifest(self, raw_chunks: list[dict]) -> None:
        documents: dict[str, dict] = {}
        for item in raw_chunks:
            metadata = item["metadata"]
            document_id = metadata["document_id"]
            if document_id not in documents:
                documents[document_id] = {
                    "document_id": document_id,
                    "file_name": metadata["file_name"],
                    "company_name": metadata.get("company_name"),
                    "stock_code": metadata.get("stock_code"),
                    "report_year": metadata.get("report_year"),
                    "chunk_count": 0,
                }
            documents[document_id]["chunk_count"] += 1
        self.manifest_path.write_text(
            json.dumps(
                {
                    "embedding_model": self.model_name,
                    "chunk_count": len(raw_chunks),
                    "documents": list(documents.values()),
                },
                ensure_ascii=False,
                indent=2,
            ),
            encoding="utf-8",
        )

    def add_document(self, chunks: list[TextChunk]) -> str:
        if not chunks:
            raise VectorStoreError("没有可索引的文本块")
        document_id = chunks[0].metadata["document_id"]
        existing = self._read_chunks()
        matching = [item for item in existing if item["metadata"].get("document_id") == document_id]
        if matching:
            old_metadata = matching[0]["metadata"]
            new_metadata = chunks[0].metadata
            metadata_changed = any(
                old_metadata.get(key) != new_metadata.get(key)
                for key in ("company_name", "stock_code", "report_year")
            )
            if not metadata_changed:
                return "duplicate"
            existing = [
                item for item in existing if item["metadata"].get("document_id") != document_id
            ]
            status = "updated"
        else:
            status = "added"
        new_items = [chunk.to_dict() for chunk in chunks]
        if status == "added" and self.exists():
            index = faiss.read_index(str(self.index_path))
            vectors = self.model.encode(
                [chunk.page_content for chunk in chunks],
                batch_size=32,
                normalize_embeddings=True,
                show_progress_bar=True,
            )
            index.add(np.asarray(vectors, dtype=np.float32))
            faiss.write_index(index, str(self.index_path))
            existing.extend(new_items)
            self.chunks_path.write_text(json.dumps(existing, ensure_ascii=False), encoding="utf-8")
            self._write_manifest(existing)
        else:
            existing.extend(new_items)
            self._write_index(existing)
        return status

    def list_documents(self) -> list[dict]:
        if not self.manifest_path.exists():
            return []
        manifest = json.loads(self.manifest_path.read_text(encoding="utf-8"))
        return manifest.get("documents", [])

    def exists(self) -> bool:
        return self.index_path.exists() and self.chunks_path.exists()

    def search(
        self,
        query: str,
        top_k: int = 5,
        *,
        document_ids: set[str] | None = None,
        companies: set[str] | None = None,
        years: set[int] | None = None,
    ) -> list[RetrievedChunk]:
        if not self.exists():
            raise VectorStoreError("本地索引不存在，请先处理 PDF")
        index = faiss.read_index(str(self.index_path))
        raw_chunks = self._read_chunks()
        query_vector = self.model.encode([query], normalize_embeddings=True)
        candidate_count = index.ntotal if any((document_ids, companies, years)) else top_k
        scores, positions = index.search(
            np.asarray(query_vector, dtype=np.float32), candidate_count
        )
        results: list[RetrievedChunk] = []
        for score, position in zip(scores[0], positions[0], strict=False):
            if position < 0:
                continue
            item = raw_chunks[position]
            metadata = item["metadata"]
            if document_ids and metadata["document_id"] not in document_ids:
                continue
            if companies and metadata.get("company_name") not in companies:
                continue
            if years and metadata.get("report_year") not in years:
                continue
            results.append(
                RetrievedChunk(
                    content=item["page_content"],
                    score=float(score),
                    file_name=metadata["file_name"],
                    page_number=int(metadata["page_number"]),
                    chunk_id=metadata["chunk_id"],
                    document_id=metadata["document_id"],
                    company_name=metadata.get("company_name"),
                    stock_code=metadata.get("stock_code"),
                    report_year=metadata.get("report_year"),
                )
            )
            if len(results) >= top_k:
                break
        return results
