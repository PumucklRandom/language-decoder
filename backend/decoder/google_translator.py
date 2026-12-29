import traceback
from typing import Optional
from pprint import PrettyPrinter
from requests.exceptions import ConnectionError as HTTPConnectionError, ProxyError, HTTPError
import google_translate_unofficial as google_translate
from backend.error.error import NormalTranslatorError
from backend.logger.logger import logger
from backend.config.config import CONFIG
from backend.utils import utilities as utils

NORMAL_TRANSLATOR = 'Google Translate'


class NormalTranslator(object):
    """
    NormalTranslator is used to provide a simple interface for normal translators like GoogleTranslate.
    """

    __slots__ = (
        '_source',
        '_target',
        'endofs',
        'quotes'
    )

    def __init__(self,
                 source_language: str = 'auto',
                 target_language: str = 'english',
                 proxies: Optional[dict] = None,  # not supported by google_translate_unofficial
                 endofs: str = CONFIG.Regex.endofs,
                 quotes: str = CONFIG.Regex.quotes,
                 **kwargs) -> None:
        """
        :param source_language: the translation source language
        :param target_language: the translation target language
        :param proxies: set proxies for translator
        :param endofs: end of sentence characters to split sentences
        :param quotes: quote characters to split sentences
        """
        self._source = source_language
        self._target = target_language
        self.endofs = endofs
        self.quotes = quotes

    def __config__(self, source_language: str, target_language: str,
                   proxies: Optional[dict] = None, endofs: str = '', quotes: str = '') -> None:
        self._source = source_language
        self._target = target_language
        if endofs: self.endofs = endofs
        if quotes: self.quotes = quotes

    @staticmethod
    def get_supported_languages(show: bool = False) -> list[str]:
        languages = google_translate.get_languages()
        if show: PrettyPrinter(indent = 4).pprint(languages)
        return languages

    def translate_batch(self, source_words: list[str]) -> list[str]:
        result = []
        for batch in utils.yield_batch_eos_char_limit(
                source_words, char_limit = CONFIG.trans_char_limit,
                endofs = self.endofs, quotes = self.quotes
        ):
            result.extend(self._translate(batch))
        return result

    def _translate(self, source_words: list[str]) -> list[str]:
        try:
            return google_translate.translate('\n'.join(source_words), self._source, self._target).split('\n')
        except ProxyError as exception:
            message = 'Proxy Error! Check your proxy settings!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise
        except HTTPConnectionError as exception:
            message = 'Connection Error! Check your internet connection!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise
        except HTTPError as exception:
            status = getattr(exception.response, 'status_code', 500)
            if status == 429:
                message = 'Too many requests! Try again later!'
            elif status == 400:
                message = 'Bad Request Error! Check your request and try again!'
            else:
                message = 'Unexpected API Error!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise NormalTranslatorError(message, code = status)
        except Exception as exception:
            message = 'Unexpected Error!'
            logger.error(f'{message} with exception: {exception}\n{traceback.format_exc()}')
            raise NormalTranslatorError(message, code = 500)
