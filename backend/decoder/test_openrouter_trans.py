import os
from pprint import PrettyPrinter
from backend.decoder.openrouter_translator import NeuralTranslator
from backend.config.config import CONFIG

API_URL = 'https://openrouter.ai/api/v1'
API_KEY = 'c2stb3ItdjEtMzQzMGQ0ZTQyNzYwYTliMWMzMThlNjZhODM2YTUwNDI5MTI2OWZkM2IyNWMzYzJiNTYwMGFmMTY5YTlhMzVmYw=='
pp = PrettyPrinter(indent = 4)

MODEL_NAME = 'Google: Gemma 4 31B'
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
    api_url = API_URL,
    api_key = API_KEY
)
NeuralTranslator.PROMPT = NeuralTranslator._load_prompt(prompt_path = prompt_path)

target_words = translator.translate_batch(source_words = source_words)

# system: define task and rules
# user: provide the text e.g. CSV input for the translation process
# assistant: offer a sample translation or expected output format

# print(f'Translate words with: {MODEL_NAME}')
# response = translator._client.chat.completions.create(
#     messages = [  # system, user, assistant
#         {'role': 'system', 'content': translator._get_prompt()},
#         {'role': 'user', 'content': translator._to_csv(source_words)},
#         # {'role': 'assistant', 'content': 'Source\tTarget\n'}
#     ],
#     model = translator.models.get(MODEL_NAME),
#     temperature = 0.0,
#     seed = 0,
# )
# target_words = translator._check_content(
#     content = response.choices[0].message.content,
#     csv_len = len(source_words) + 1
# )

pp.pprint(list(zip(source_words, target_words)))
