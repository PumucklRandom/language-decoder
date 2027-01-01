import os
import io
import re
import csv
import traceback
from google import genai
from google.genai.errors import APIError, ClientError, ServerError
from pydantic import BaseModel, Field
from requests.exceptions import ConnectionError as HTTPConnectionError, ProxyError
from backend.error.error import ConfigError, NeuralTranslatorError
from backend.logger.logger import logger
from backend.config.config import CONFIG
from backend.utils import utilities as utils

FILE_DIR = os.path.dirname(os.path.relpath(__file__))


class WordTranslation(BaseModel):
    index: int = Field(description = '0-based index matching the input word')
    source: str = Field(description = 'Exact original word with punctuation and capitalization')
    target: str = Field(description = 'Literal contextual translation in the target language')


class TranslationResult(BaseModel):
    translations: list[WordTranslation]


class NeuralTranslator(object):
    """
    The NeuralTranslator uses NLP to literal translate source words to the desired target words.
    For that open and free available LLMs/GPTs are used to perform the translation.
    """

    __slots__ = (
        'model_name',
        'source_language',
        'target_language',
        'endofs',
        'quotes',
        'model_types',
        'model_min_version',
        'model_temp',
        'model_seed',
        'pattern',
        '_client',
        'models'
    )

    PROMPT: str = ''

    def __init__(self,
                 model_name: str = '',
                 source_language: str = 'auto',
                 target_language: str = 'english',
                 proxy: str | None = None,
                 endofs: str = CONFIG.Regex.endofs,
                 quotes: str = CONFIG.Regex.quotes,
                 model_types: tuple = CONFIG.model_types,
                 model_min_version: str = CONFIG.model_min_version,
                 model_temp: float = CONFIG.model_temp,
                 model_seed: int = CONFIG.model_seed,
                 api_key: str = CONFIG.api_key) -> None:
        """
        :param model_name: LLM/GPT model name
        :param source_language: the translation source language
        :param target_language: the translation target language
        :param proxy: set proxy for translator
        :param endofs: end of sentence characters to split sentences
        :param quotes: quote characters to split sentences
        :param model_types: a tuple of model type names
        :param model_min_version: the minimum required model version
        :param model_temp: model temperature to adapt model 'creativity' and 'determinism'
        :param model_seed: model seed to adapt 'determinism'
        :param api_key: api key to get access
        """
        self.model_name = model_name
        self.source_language = source_language
        self.target_language = target_language
        self.endofs = endofs
        self.quotes = quotes
        self.model_types = model_types
        self.model_min_version = model_min_version
        self.model_temp = model_temp
        self.model_seed = model_seed
        self.pattern = re.compile(r'models/.*?[-_](\d+)(?:\.(\d+))?')
        if not NeuralTranslator.PROMPT:
            NeuralTranslator.PROMPT = self._load_prompt()
        self._client = genai.Client(
            api_key = api_key,
            http_options = genai.types.HttpOptions(
                client_args = {"proxy": proxy},
                async_client_args = {"proxy": proxy},
            ),
        )
        self.models = self.get_available_models()
        if not self.model_name:
            self.model_name = list(self.models.keys())[0]

    def __config__(self, source_language: str, target_language: str,
                   model_name: str, endofs: str = '', quotes: str = '') -> None:
        self.source_language = source_language
        self.target_language = target_language
        self.model_name = model_name
        if endofs: self.endofs = endofs
        if quotes: self.quotes = quotes

    @staticmethod
    def _parse_version(version: str) -> tuple[int, int]:
        parts = version.split('.')
        return int(parts[0]), int(parts[1]) if len(parts) > 1 else 0

    def _version(self, model_id: str) -> tuple[int, int]:
        match = self.pattern.search(model_id)
        if match: return int(match.group(1)), int(match.group(2) or 0)
        return 0, 0

    def get_available_models(self) -> dict[str, str]:
        models = [
            model for model in self._client.models.list()
            if 'generateContent' in model.supported_actions  # type: ignore[union-attr]
               and model.display_name.startswith(self.model_types)  # type: ignore[union-attr]
               and self._version(model.name) >= self._parse_version(self.model_min_version)  # type: ignore[union-attr]
        ]
        models.sort(key = lambda model: (0 if model.display_name.startswith('Gemma') else 1, model.display_name))
        return {model.display_name: model.name for model in models}  # type: ignore[union-attr]

    def translate_batch(self, source_words: list[str]) -> list[str]:
        result = []
        for batch in utils.yield_batch_eos(
                source_words, word_limit = CONFIG.trans_word_limit,
                endofs = self.endofs, quotes = self.quotes
        ):
            result.extend(self._translate(batch))
        return result

    def _translate(self, source_words: list[str]) -> list[str]:
        try:
            logger.info(f'Translate words with: {self.model_name}')
            response = self._client.models.generate_content(
                model = self.models.get(self.model_name),  # type: ignore[union-attr]
                contents = self._index_source(source_words = source_words),
                config = genai.types.GenerateContentConfig(
                    system_instruction = self._get_prompt(),
                    response_mime_type = 'application/json',
                    response_schema = TranslationResult,
                    temperature = self.model_temp,
                    # top_k = 1,
                    # top_p = 0.1,
                    seed = self.model_seed
                ),
            )
            return self._check_content(
                content = response.parsed,  # type: ignore[union-attr]
                source_words = source_words
            )
        except ProxyError as exception:
            message = 'Proxy Error! Check your proxy settings!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise ProxyError
        except HTTPConnectionError as exception:
            message = 'Connection Error! Check your internet connection!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise HTTPConnectionError
        except ClientError as exception:
            if exception.code == 429:
                message = 'Rate Limit is reached! Try again on another day!'
            elif exception.code in (400, 401, 403):
                message = 'Bad Request Error! Check your request and try again!'
            else:
                message = f'Client Error {exception.code}!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise NeuralTranslatorError(message, code = exception.code)
        except ServerError as exception:
            message = 'Unexpected API Error!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise NeuralTranslatorError(message, code = exception.code)
        except APIError as exception:
            message = 'Unexpected API Error!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise NeuralTranslatorError(message, code = exception.code)

    @staticmethod
    def _index_source(source_words: list[str]) -> str:
        return '\n'.join(f'{i}: {word}' for i, word in enumerate(source_words))

    @staticmethod
    def _check_content(content: TranslationResult, source_words: list[str]) -> list[str]:
        if not content or not getattr(content, "translations", None): return source_words.copy()
        seen: set[int] = set()  # match each index only once
        target_words = source_words.copy()  # source words as fallback
        length = len(source_words)
        for item in content.translations:
            if isinstance(item.index, int) and 0 <= item.index < length and item.index not in seen:
                seen.add(item.index)
                if item.target and item.target.strip():
                    target_words[item.index] = item.target.strip()
        return target_words

    def _get_prompt(self) -> str:
        return self.PROMPT.replace('<SOURCE>', self.source_language).replace('<TARGET>', self.target_language)

    @classmethod
    def _load_prompt(cls, prompt_path: str = 'prompt.txt') -> str:
        prompt_path = os.path.join(FILE_DIR, prompt_path)
        if not os.path.isfile(prompt_path):
            message = f'Prompt file not found at "{prompt_path}"'
            logger.critical(message)
            raise ConfigError(message)
        try:
            with open(file = prompt_path, mode = 'r', encoding = 'utf-8') as file:
                return file.read()
        except Exception:
            message = f'Could not parse prompt file with exception:\n{traceback.format_exc()}'
            logger.critical(message)
            raise ConfigError(message)
