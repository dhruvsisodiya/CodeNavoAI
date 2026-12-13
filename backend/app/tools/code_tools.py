from backend.app.services.rag_service import RAGService


class CodeTools:

    def __init__(self, rag_service: RAGService):
        self.rag_service = rag_service

    def search_code(self, query: str, top_k: int = 5):
        return self.rag_service.retrieve(
            question=query,
            top_k=top_k
        )

    def explain_code(self, question: str, top_k: int = 5):
        return self.rag_service.ask(
            question=question,
            top_k=top_k
        )

    def repository_info(self):
        repository = self.rag_service.repository

        return {
            "repository": repository,
            "indexed": repository is not None
        }