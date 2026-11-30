"""
============================================================
services/rag_service.py — 하차 확인 의무·대응 수칙 RAG  (AI ③)
============================================================
LangChain + Chroma 버전 (PDF 문서 전용)

흐름
   ① 색인 (문서가 바뀔 때만)
      knowledge/ 의 PDF
        → PyPDFLoader (쪽 단위 Document, metadata.page)
        → RecursiveCharacterTextSplitter (조문 '제○조' · 매뉴얼 제목 ❑/❍/■ 앞에서 우선 자름)
        → GeminiEmbeddings (gemini-embedding-2, 768차원 — langchain Embeddings 구현)
        → Chroma (chroma_db/ 에 저장). 조각 id = 내용 해시 → 바뀐 조각만 다시 임베딩
   ② 검색 (요청마다)
      질문 → Chroma.similarity_search_with_score (코사인) → 상위 k 조각
      → 근거로만 Gemini 답변 · 출처(파일명 p.쪽 · 조문) 표시
   검색(R)은 이 파일(LangChain·Chroma), 답변 생성(G)은 Gemini (gemini_client)

📤 검색 결과 형식
   [{"title": "도로교통법 — 제53조(…)", "source": "도로교통법.pdf p.12", "content": "..."}]
📤 질문 답변 형식 (POST /rag/ask)
   {"answer": "...[1]...", "sources": [...], "mode": "real" | "mock" | "mock-fallback"}

.env
   RAG_ENABLED=true          # false 면 글자 매칭 검색 + 문서 발췌 답변 (GEMINI_API_KEY 없으면 자동 false)
   RAG_KNOWLEDGE_DIR=knowledge
   RAG_CHROMA_DIR=chroma_db  # Chroma 저장 폴더 (저장소에 올리지 않음)
   RAG_COLLECTION=bus_safety_rules
============================================================
"""
import hashlib
import logging
import os
import re
import threading
from pathlib import Path

from dotenv import load_dotenv

from services import gemini_client

load_dotenv()
log = logging.getLogger("rag")

BASE_DIR = Path(__file__).resolve().parent.parent
KNOWLEDGE_DIR = BASE_DIR / os.getenv("RAG_KNOWLEDGE_DIR", "knowledge")
CHROMA_DIR = BASE_DIR / os.getenv("RAG_CHROMA_DIR", "chroma_db")
COLLECTION = os.getenv("RAG_COLLECTION", "bus_safety_rules")

USE_REAL_AI = os.getenv("RAG_ENABLED", "true").lower() == "true" and gemini_client.available()
FALLBACK_ON_ERROR = True

CHUNK_SIZE = 700           # 조문 하나 / 매뉴얼 소제목 하나가 되도록
CHUNK_OVERLAP = 100
EMBED_BATCH = 10           # 무료 한도 보호용
CONTENT_PREVIEW = 220
NOT_FOUND = "등록된 수칙·안내 문서에서 관련 내용을 찾지 못했습니다. 관리자(학교·기관)에게 문의해 주세요."

# 조문 머리: "제53조(어린이통학버스 운전자 및 운영자 등의 의무)", "제53조의3(…)"
_ARTICLE_RE = re.compile(r"^\s*(제\s*\d+\s*조(?:\s*의\s*\d+)?)\s*(\([^)]{1,60}\))")
# 매뉴얼 제목 기호: 큰 제목 ❑ □ ■, 작은 제목 ❍ ○ ◎
_HEADING_RE = re.compile(r"^\s*[❑□■❍○◎]\s*(.{2,60})$")

_SPLITTER_SEPARATORS = [
    r"\n(?=\s*제\s*\d+\s*조(?:\s*의\s*\d+)?\s*\()",   # 조문 시작
    r"\n(?=\s*[❑□■])",                                 # 큰 제목
    r"\n(?=\s*[❍○◎])",                                 # 작은 제목
    r"\n\s*\n",
    r"\n",
    r"(?<=[.다])\s",
    r" ",
    r"",
]


# ---------- 1) PDF 읽기 (LangChain PyPDFLoader) ----------
def _pdf_files() -> list[Path]:
    """knowledge/ 아래(하위 폴더 포함) PDF. '_' 로 시작하는 파일·폴더는 건너뛴다"""
    if not KNOWLEDGE_DIR.exists():
        log.warning("⚠️ [RAG] '%s/' 폴더가 없습니다.", KNOWLEDGE_DIR.name)
        return []
    out = []
    for path in sorted(KNOWLEDGE_DIR.rglob("*")):
        rel = path.relative_to(KNOWLEDGE_DIR).parts
        if not path.is_file() or any(p.startswith((".", "~", "_")) for p in rel):
            continue
        if path.suffix.lower() == ".pdf":
            out.append(path)
        elif path.suffix.lower() in (".hwp", ".hwpx", ".docx", ".md", ".txt"):
            log.warning("⚠️ [RAG] %s: PDF 만 읽습니다. PDF 로 저장해서 넣어 주세요.", path.name)
    return out


def _clean_pages(pages: list) -> list:
    """제어문자 제거 + 매 쪽 반복되는 머리말·꼬리말(예: '법제처 3 국가법령정보센터') 제거"""
    for d in pages:
        d.page_content = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", " ", d.page_content or "")
    if len(pages) < 2:
        return pages

    def key(line: str) -> str:
        return re.sub(r"\d+", "#", line.strip())

    def edges(t: str) -> list[str]:
        ls = [l for l in t.splitlines() if l.strip()]
        return ls[:2] + ls[-2:]

    counts: dict[str, int] = {}
    for d in pages:
        for k in {key(l) for l in edges(d.page_content)}:
            counts[k] = counts.get(k, 0) + 1
    need = max(2, 0.6 * len(pages))
    repeated = {k for k, c in counts.items() if c >= need and len(k) < 60}
    for d in pages:
        edge = {key(l) for l in edges(d.page_content)}
        d.page_content = "\n".join(
            l for l in d.page_content.splitlines() if not (key(l) in repeated and key(l) in edge)
        )
    return pages


def _section_of(text: str, last: str) -> str:
    """조각의 조문·제목 — 조각 안에서 처음 나오는 것, 없으면 앞 조각의 것을 이어받는다"""
    for line in text.splitlines():
        m = _ARTICLE_RE.match(line)
        if m:
            return re.sub(r"\s+", "", m.group(1)) + m.group(2)
        h = _HEADING_RE.match(line)
        if h:
            return h.group(1).strip()
    return last


def _chunk_id(source: str, text: str) -> str:
    return hashlib.sha256(f"{source}\n{text}".encode()).hexdigest()[:32]


def _split_pdf(path: Path) -> list:
    """PDF 하나 → 조각 Document 목록 (metadata: title, section, source, page, file)"""
    from langchain_community.document_loaders import PyPDFLoader
    from langchain_text_splitters import RecursiveCharacterTextSplitter

    pages = _clean_pages(PyPDFLoader(str(path)).load())
    if sum(len(d.page_content.strip()) for d in pages) < 50:
        log.warning("⚠️ [RAG] %s: 글자를 읽을 수 없습니다 (스캔 PDF 는 OCR 후 넣어 주세요)", path.name)
        return []
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP,
        separators=_SPLITTER_SEPARATORS, is_separator_regex=True, keep_separator="start",
    )
    title = path.stem.replace("_", " ")
    out, section = [], ""
    for d in splitter.split_documents([p for p in pages if len(re.sub(r"\s", "", p.page_content)) >= 30]):
        text = d.page_content.strip()
        if len(re.sub(r"\s", "", text)) < 10:
            continue
        page = int(d.metadata.get("page", 0)) + 1          # PyPDFLoader 는 0부터
        section = _section_of(text, section)
        source = f"{path.name} p.{page}"
        d.page_content = text
        d.metadata = {"title": title, "section": section or f"{page}쪽", "source": source,
                      "page": page, "file": path.name}
        d.id = _chunk_id(source, text)
        out.append(d)
    return out


_file_cache: dict[str, tuple[tuple, list]] = {}


def _load_docs() -> list:
    """모든 PDF 조각. 파일이 바뀌지 않았으면 다시 읽지 않는다 (PDF 읽기는 느리므로)"""
    docs = []
    for path in _pdf_files():
        st = path.stat()
        sig = (st.st_mtime_ns, st.st_size)
        cached = _file_cache.get(str(path))
        if cached and cached[0] == sig:
            docs.extend(cached[1])
            continue
        try:
            got = _split_pdf(path)
        except Exception as e:  # noqa: BLE001  (깨진 PDF 하나 때문에 전체가 멈추지 않게)
            log.warning("⚠️ [RAG] %s 읽기 실패: %s: %s", path.name, type(e).__name__, e)
            got = []
        _file_cache[str(path)] = (sig, got)
        docs.extend(got)
    # 같은 내용이 두 번 나오면(겹침 등) id 하나만
    seen, uniq = set(), []
    for d in docs:
        if d.id not in seen:
            seen.add(d.id)
            uniq.append(d)
    return uniq


def _display_title(meta: dict) -> str:
    return f"{meta['title']} — {meta['section']}" if meta.get("section") else meta.get("title", "")


def _as_result(d, score: float | None = None) -> dict:
    r = {"title": _display_title(d.metadata), "source": d.metadata.get("source", ""),
         "content": d.page_content}
    if score is not None:
        r["score"] = round(score, 3)
    return r


def _normalize(docs) -> list[dict]:
    out = []
    for d in docs or []:
        if not isinstance(d, dict):
            continue
        content = str(d.get("content") or d.get("text") or "")
        out.append({
            "title": str(d.get("title") or "관련 수칙"),
            "source": str(d.get("source") or ""),
            "content": content[:CONTENT_PREVIEW] + ("..." if len(content) > CONTENT_PREVIEW else ""),
        })
    return out


# ---------- 2) 임베딩 (LangChain Embeddings ← gemini_client) ----------
def _embeddings():
    from langchain_core.embeddings import Embeddings

    class GeminiEmbeddings(Embeddings):
        """gemini_client.embed 를 LangChain 임베딩으로 감싼 것
        (gemini-embedding-2 의 질문/문서 구분 · 768차원 · 429 재시도를 그대로 사용)"""

        def embed_documents(self, texts: list[str]) -> list[list[float]]:
            out: list[list[float]] = []
            for i in range(0, len(texts), EMBED_BATCH):
                out.extend(gemini_client.embed(texts[i:i + EMBED_BATCH], kind="document"))
            return out

        def embed_query(self, text: str) -> list[float]:
            return gemini_client.embed([text], kind="query")[0]

    return GeminiEmbeddings()


# ---------- 3) 벡터DB (Chroma) ----------
_store = None
_synced_sig: tuple | None = None
_lock = threading.Lock()


def _get_store():
    global _store
    if _store is None:
        from langchain_chroma import Chroma

        # 모델·차원이 바뀌면 다른 컬렉션을 쓴다 (벡터가 섞이지 않게)
        tag = re.sub(r"[^a-zA-Z0-9]", "", gemini_client.GEMINI_EMBED_MODEL)[-20:]
        _store = Chroma(
            collection_name=f"{COLLECTION}_{tag}_{gemini_client.EMBED_DIM}",
            embedding_function=_embeddings(),
            persist_directory=str(CHROMA_DIR),
            collection_metadata={"hnsw:space": "cosine"},
        )
    return _store


def _sync_index():
    """knowledge/ 의 PDF 조각과 Chroma 를 맞춘다 — 새 조각만 임베딩, 없어진 조각은 삭제"""
    global _synced_sig
    docs = _load_docs()
    if not docs:
        raise RuntimeError(f"'{KNOWLEDGE_DIR.name}/' 에 PDF 문서가 없습니다.")
    sig = tuple(sorted(d.id for d in docs))
    with _lock:
        if sig == _synced_sig:
            return _store
        store = _get_store()
        have = set(store.get(include=[])["ids"])
        want = {d.id for d in docs}
        new = [d for d in docs if d.id not in have]
        if new:
            log.info("📚 [RAG] 새 문서 조각 %d개를 임베딩합니다 (전체 %d개)...", len(new), len(docs))
            for i in range(0, len(new), EMBED_BATCH * 5):
                part = new[i:i + EMBED_BATCH * 5]
                store.add_documents(part, ids=[d.id for d in part])
        stale = list(have - want)
        if stale:
            store.delete(ids=stale)
        _synced_sig = sig
        return store


def _real_search(query: str, k: int) -> list[dict]:
    store = _sync_index()
    hits = store.similarity_search_with_score(query, k=k)    # cosine 거리 (작을수록 가까움)
    return [_as_result(d, 1.0 - dist) for d, dist in hits]


# ---------- mock 검색: 글자 조각(2~4글자) 매칭 — 키 없음·한도 초과 시 같은 PDF 로 ----------
def _tokenize(text: str) -> list[str]:
    return [text[i:i + n] for n in (4, 3, 2) for i in range(len(text) - n + 1)]


def _mock_search(query: str, k: int) -> list[dict]:
    tokens = set(_tokenize(re.sub(r"\s+", "", (query or "").lower())))
    scored = []
    for d in _load_docs():
        hay = re.sub(r"\s+", "", (_display_title(d.metadata) + d.page_content).lower())
        score = sum(len(t) for t in tokens if t in hay)
        if score > 0:
            scored.append((score, d))
    scored.sort(key=lambda x: x[0], reverse=True)
    return [_as_result(d) for _, d in scored[:k]]


def search(query: str, k: int = 3) -> tuple[list[dict], str]:
    """검색 결과(본문 전체)와 모드("real" | "mock" | "mock-fallback") — 답변·챗봇에서 LLM 에 넘길 때 사용"""
    if not USE_REAL_AI:
        return _mock_search(query, k), "mock"
    try:
        return _real_search(query, k), "real"
    except Exception as e:  # noqa: BLE001
        log.warning("❌ [RAG] 검색 실패: %s: %s", type(e).__name__, e)
        if not FALLBACK_ON_ERROR:
            raise
        log.info("↩️  [RAG] 글자 매칭 검색으로 대체합니다")
        return _mock_search(query, k), "mock-fallback"


def search_by_text(query: str, k: int = 3) -> list[dict]:
    """질문 문장으로 수칙 검색 (agent_service 도 사용) — 응답용으로 본문을 줄인 형식"""
    return _normalize(search(query, k)[0])


def sources_of(docs: list[dict]) -> list[dict]:
    """API 응답에 싣는 출처 목록 (본문은 앞부분만)"""
    return _normalize(docs)


# ---------- 질문 답변 ----------
def guide_question(level: str | None) -> str:
    """경고 상세 화면의 '대응 수칙' 카드에서 질문 없이 부를 때 쓰는 기본 질문"""
    if level == "URGENT":
        return "미하차 의심 긴급 경고가 발생했을 때 기사와 관리자, 보호자는 무엇을 해야 하나요?"
    if level == "CHECK":
        return "확인 필요 경고가 발생했을 때 어떻게 처리해야 하나요?"
    return "운행을 마친 뒤 어린이 하차 확인은 어떻게 해야 하나요?"


def _mock_answer(question: str, docs: list[dict]) -> str:
    if not docs:
        return NOT_FOUND
    lines = ["관련 수칙을 찾았습니다.\n"]
    for i, d in enumerate(docs, 1):
        lines.append(f"[{i}] {d['title']}\n{d['content']}\n")
    lines.append("※ 지금은 AI 답변이 어려워 문서 발췌로 대신했습니다. "
                 f"급한 경우 기관({INSTITUTION_PHONE})에 바로 연락해 주세요.")
    return "\n".join(lines)


INSTITUTION_PHONE = os.getenv("INSTITUTION_PHONE", "010-0000-0000")

_SYSTEM = """당신은 어린이 통학버스 미하차 예방 서비스(앱 이름: 통학이)의 안전 안내 AI입니다.
목표: 수칙을 그대로 읽어 주지 말고, [현재 경고 상황]에 맞춰 '지금 무엇을 하면 되는지'를 알려 주세요.

- 첫 문장에서 지금 상황을 한 줄로 정리하세요. (예: "1호차에서 미하차 의심 경고가 나서 기관이 확인 중이에요.")
- 이어서 할 일을 1. 2. 3. 번호로 짧게 (보호자라면: 경고 상태 확인 → 아이가 오늘 안 탔으면 기관에 알리기 → 급하면 기관 전화).
- 근거는 [문서]에서 찾고, 쓴 문장 끝에 [1], [2]처럼 번호를 붙이세요. 관련 없는 문서는 무시하세요.
- 문서에 딱 맞는 내용이 없어도 거절만 하지 말고, 확인할 것과 연락할 곳을 안내하세요.
- 법 조항·벌칙 금액은 문서에 있는 것만 말하세요. 추측하지 마세요.
- 기관 연락처는 {phone} 입니다. 기관에 연락하라고 할 때 함께 적고, 다른 번호는 지어내지 마세요(119 제외).
- 아이가 차에 남아 있을 수 있으면 무엇보다 먼저 '즉시 차량 직접 확인, 상태가 나쁘면 119'.
- 확인되지 않은 일로 "괜찮을 거예요"라고 안심시키지 마세요.
- 친절한 존댓말, 3~6문장. 답변 글만 쓰세요(JSON·머리말 없이)."""


def _real_answer(question: str, docs: list[dict], context: str | None) -> str:
    doc_txt = "\n\n".join(f"[{i}] {d['title']} ({d['source']})\n{d['content']}" for i, d in enumerate(docs, 1))
    prompt = f"""[현재 경고 상황]
{context or '(없음)'}

[문서]
{doc_txt}

[질문] {question}"""
    # JSON 모드는 답이 잘리면 통째로 실패해 '문서 발췌'로 떨어졌다 → 글로 받는다
    return gemini_client.generate_text(
        prompt, system=_SYSTEM.format(phone=INSTITUTION_PHONE), max_tokens=1200, temperature=0.4,
    )


def answer(question: str, context: str | None = None, k: int = 4) -> dict:
    """POST /rag/ask 본체 → {"answer", "sources", "mode"}"""
    query = question if not context else f"{question}\n{context}"
    docs, mode = search(query, k)
    if mode != "real":
        shown = _normalize(docs)
        return {"answer": _mock_answer(question, shown), "sources": shown, "mode": mode}
    try:
        text = _real_answer(question, docs, context) if docs else NOT_FOUND   # LLM 에는 본문 전체
        if not text:
            raise ValueError("빈 답변")
        return {"answer": text, "sources": _normalize(docs), "mode": "real"}
    except Exception as e:  # noqa: BLE001
        log.warning("❌ [RAG] 답변 실패: %s: %s", type(e).__name__, e)
        if not FALLBACK_ON_ERROR:
            raise
        shown = _normalize(docs)
        return {"answer": _mock_answer(question, shown), "sources": shown, "mode": "mock-fallback"}


def status() -> dict:
    docs = _load_docs()
    files = {d.metadata["file"] for d in docs}
    return {"rag_enabled": USE_REAL_AI, "rag_engine": "langchain+chroma",
            "knowledge_files": len(files), "knowledge_pdfs": len(files),
            "knowledge_chunks": len(docs)}
