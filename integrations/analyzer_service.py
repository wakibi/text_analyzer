from typing import List, Dict, Union
import logging
import re
from collections import Counter

from nltk import pos_tag
from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from langchain_openai import ChatOpenAI
from langchain.prompts import ChatPromptTemplate
from langchain.output_parsers import StructuredOutputParser, ResponseSchema
from langchain_core.exceptions import OutputParserException

from core.models import TextAnalysis

logger = logging.getLogger(__name__)

# --- Lazy singleton wrapper ---
class _LazyServiceSingleton:
    def __init__(self):
        self._instance = None

    def initialize(self):
        if self._instance is None:
            self._instance = TextAnalysisService()

    def get_instance(self):
        if self._instance is None:
            self.initialize()
        return self._instance

_service_singleton = _LazyServiceSingleton()


# --- Service Class ---
class TextAnalysisService:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o-mini", temperature=0)

        self.response_schemas = [
            ResponseSchema(name="title", description="A short, descriptive title for the text"),
            ResponseSchema(name="summary", description="A concise 1-2 sentence summary of the text"),
            ResponseSchema(name="topics", description="A list of key topics discussed in the text"),
            ResponseSchema(name="sentiment", description="Overall sentiment: positive, neutral, or negative"),
        ]
        self.output_parser = StructuredOutputParser.from_response_schemas(self.response_schemas)

        self.prompt = ChatPromptTemplate.from_template(
            """
You are a text analysis assistant.
Summarize the following input and extract structured metadata.

Text: {text}

{format_instructions}
            """
        )

        self.stop_words = set(stopwords.words("english"))
        self.lemmatizer = WordNetLemmatizer()

    def extract_keywords(self, text: str, top_n: int = 3) -> List[str]:
        
        tokens = word_tokenize(text)
        tagged_tokens = pos_tag(tokens)
        nouns = [
            word for word, pos in tagged_tokens
            if pos.startswith("NN") and word.isalpha() and word.lower() not in self.stop_words
        ]
        lemmas = [self.lemmatizer.lemmatize(word.lower()) for word in nouns]
        freq = Counter(lemmas)
        return [word for word, _ in freq.most_common(top_n)]

    @staticmethod
    def normalize_sentiment(sentiment: str) -> str:
        sentiment = sentiment.lower()
        if "pos" in sentiment:
            return "positive"
        elif "neg" in sentiment:
            return "negative"
        return "neutral"

    @staticmethod
    def normalize_topics(topics: Union[str, List[str]]) -> List[str]:
        if isinstance(topics, str):
            parts = re.split(r"[;,]", topics)
            parts = [p.strip() for p in parts if p.strip()]
        elif isinstance(topics, list):
            parts = [str(t).strip() for t in topics if str(t).strip()]
        else:
            parts = []
        return parts[:3]

    def analyze_text(self, text: str, user=None, save_to_db: bool = False) -> Dict:
        result = self._run_llm_analysis(text)

        result["sentiment"] = self.normalize_sentiment(result.get("sentiment", ""))
        result["topics"] = self.normalize_topics(result.get("topics", []))
        result["keywords"] = self.extract_keywords(text)
        if save_to_db:
            self._save_analysis(result, text, user=user)
        return result
    
    def _run_llm_analysis(self, text: str) -> dict:
        try:
            format_instructions = self.output_parser.get_format_instructions()
            chain = self.prompt | self.llm | self.output_parser
            response = chain.invoke({"text": text, "format_instructions": format_instructions})
            return response
        except OutputParserException as e:
            logger.exception("Failed to parse LLM response")
            raise RuntimeError("The AI response could not be parsed. Please try again.") from e
        except Exception as e:
            logger.exception("Unexpected error during LLM call")
            raise RuntimeError("An unexpected error occurred while analyzing text.") from e

    def _save_analysis(self, result: dict, text: str, user=None):
        """Internal method to save result in the DB with audit info."""
        TextAnalysis.objects.create(
            user=user,
            created_by=user,
            updated_by=user,
            text=text,
            title=result.get("title", ""),
            topics=result.get("topics", []),
            sentiment=result.get("sentiment", ""),
            keywords=result.get("keywords", []),
        )


# --- Public function for Django views/tasks ---
def analyze_text(text: str, user=None, save_to_db: bool = False) -> Dict:
    """Thread-safe access to singleton service."""
    service = _service_singleton.get_instance()
    return service.analyze_text(text, user=user, save_to_db=save_to_db)
