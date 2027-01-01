import os
from pprint import PrettyPrinter
from backend.decoder.neural_translator import NeuralTranslator
from backend.config.config import CONFIG

pp = PrettyPrinter(indent = 4)

MODEL_NAME = 'Gemma 4 31B IT'  # Gemini 3.5 Flash Lite
base_path = r'./'
prompt_path = os.path.join(base_path, 'prompt.txt')
source_path = os.path.join(base_path, 'source.txt')

with open(source_path, 'r', encoding = 'utf-8') as file:
    source_words = file.read().split()

translator = NeuralTranslator(
    model_name = MODEL_NAME,
    source_language = 'russian',
    target_language = 'german',
    model_temp = 0.0,
    model_seed = 0,
    api_key = CONFIG.api_key
)

models = translator.get_available_models()
pp.pprint(models)

NeuralTranslator.PROMPT = NeuralTranslator._load_prompt(prompt_path = prompt_path)

target_words = translator.translate_batch(source_words = source_words)

# from google import genai
# from neural_translator import TranslationResult
#
# print(f'Translate words with: {MODEL_NAME}')
# # system_instruction: define task and rules
# # contents: provide the text e.g. as table, which have to be translated
# response = translator._client.models.generate_content(
#     model = translator.models.get(MODEL_NAME),  # type: ignore[union-attr]
#     contents = translator._index_source(source_words),
#     config = genai.types.GenerateContentConfig(
#         system_instruction = translator._get_prompt(),
#         response_mime_type = 'application/json',
#         response_schema = TranslationResult,
#         temperature = translator.model_temp,
#         # top_k = 1,
#         # top_p = 0.1,
#         seed = translator.model_seed
#     ),
# )
# target_words = translator._check_content(
#     content = response.parsed,
#     source_words = source_words
# )
pp.pprint(list(zip(source_words, target_words)))
