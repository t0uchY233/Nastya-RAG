import json
from pathlib import Path
from typing import Optional

import faiss
from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, ValidationError
from sentence_transformers import SentenceTransformer


class Answer(BaseModel):
    answer: Optional[str]
    is_known: bool
    source_fact: Optional[str]


FACTS_FILE = Path(__file__).resolve().parent / 'facts.jsonl'
LOG_FILE = Path(__file__).resolve().parent / 'logs' / 'requests.log'
MODEL_NAME = 'sentence-transformers/all-MiniLM-L6-v2'
LLM_MODEL = 'gpt-4o-mini'
THRESHOLD = 0.82


class RAGService:
    def __init__(self) -> None:
        load_dotenv()
        self.client = OpenAI()
        self._load_facts()
        self._build_index()

    def _load_facts(self) -> None:
        if not FACTS_FILE.exists():
            raise ValueError(f'Missing facts file {FACTS_FILE}')
        self.facts = []
        with FACTS_FILE.open('r', encoding='utf-8') as f:
            for line in f:
                try:
                    obj = json.loads(line)
                    self.facts.append(obj['text'])
                except (json.JSONDecodeError, KeyError) as exc:
                    raise ValueError('Invalid facts file') from exc
        if not self.facts:
            raise ValueError('Facts file is empty')

    def _build_index(self) -> None:
        self.model = SentenceTransformer(MODEL_NAME)
        embeddings = self.model.encode(self.facts, normalize_embeddings=True)
        dim = embeddings.shape[1]
        self.index = faiss.IndexFlatIP(dim)
        self.index.add(embeddings)

    def _retrieve_fact(self, question: str) -> Optional[str]:
        if not question.strip():
            return None
        q_emb = self.model.encode([question], normalize_embeddings=True)
        scores, idxs = self.index.search(q_emb, 1)
        score = float(scores[0][0])
        if score >= THRESHOLD:
            return self.facts[int(idxs[0][0])]
        return None

    def _call_llm(self, question: str, fact: Optional[str]) -> str:
        prompt = (
            'You are a factual assistant. Use the provided fact to answer the '
            'question. If no fact is provided, reply with "I don\'t know". '
            'Respond strictly in JSON matching this schema: '
            '{"answer": <string|null>, "is_known": <bool>, '
            '"source_fact": <string|null>}.'
        )
        messages = [
            {'role': 'system', 'content': prompt},
            {'role': 'user', 'content': f'Question: {question}\nFact: {fact}'}
        ]
        response = self.client.chat.completions.create(
            model=LLM_MODEL,
            messages=messages,
            temperature=0,
            response_format={'type': 'json_object'}
        )
        return response.choices[0].message.content

    def ask(self, question: str) -> Answer:
        fact = self._retrieve_fact(question)
        if fact is None:
            base = {'answer': None, 'is_known': False, 'source_fact': None}
        else:
            base = {'answer': None, 'is_known': True, 'source_fact': fact}
        raw = ''
        for _ in range(3):
            if fact is None:
                base['is_known'] = False
                base['source_fact'] = None
            try:
                raw = self._call_llm(question, fact)
                ans = Answer.model_validate_json(raw)
                break
            except ValidationError:
                continue
        else:
            ans = Answer(**base)
        LOG_FILE.parent.mkdir(parents=True, exist_ok=True)
        with LOG_FILE.open('a', encoding='utf-8') as f:
            f.write(json.dumps({'question': question, 'fact': fact, 'raw': raw}) + '\n')
        return ans


def main() -> None:
    import sys

    if len(sys.argv) < 2:
        print('Usage: qa_rag_nastya.py "<question>"')
        return
    service = RAGService()
    question = sys.argv[1]
    ans = service.ask(question)
    print(ans.model_dump_json())


if __name__ == '__main__':
    main()
