[![Codacy Badge](https://app.codacy.com/project/badge/Grade/189e93dbd2c54357b60dfb3ea0111be8)](https://app.codacy.com/gh/PumucklRandom/language-decoder/dashboard?utm_source=gh&utm_medium=referral&utm_content=&utm_campaign=Badge_grade)

## Language Decoder

The LanguageDecoder translates a given text from the source language to a desired target language word by word
(decoding). For this purpose, the Google translator is used in the backend (Or alternatively with Google AI Studio
LLMs). To improve the translation, a dictionary can be created to automatically correct common translation errors.
Afterwards, the decoded text can be exported to a PDF file.

The LanguageDecoder can also be used to create language learning lessons based on
the [Birkenbihl approach.](https://blog.brain-friendly.com/easy-language-learning-by-vera-f-birkenbihl-the-decoding-method/)

![Upload](_data/upload.png)
![Decoding](_data/decoding.png)
![Dicts](_data/dicts.png)
![PDF](_data/pdf.png)

### Usage

To use the LanguageDecoder you can either clone the repo with git:

```
git clone https://github.com/PumucklRandom/language-decoder.git
```

```
cd language-decoder
```

```
uv sync
```

```
python ./__main__.py
```

or just download the latest desktop application from the releases.\
For Windows (browser interface) use `LanguageDecoder.zip`, extract the files and execute `LanguageDecoder.exe`.\
For Linux (browser interface)  use `LanguageDecoder-lx.zip`, extract the files and execute `LanguageDecoder.desktop`.\
For Windows (window interface) use `LanguageDecoder-native.zip`, extract the files and execute `LanguageDecoder.exe`.

With the build.py file you can create your own local desktop application.\
(Install packages with `uv sync --extra dev`)

The LanguageDecoder requires a common modern browser such as Edge, Chrome or Firefox and a free port on localhost port
8080 (`127.0.0.1:8080`). If this port is occupied, the IP address and the port can be adjusted as desired in the config
file: `language-decoder/backend/config/config.yml`; For the desktop application:
`LanguageDecoder/_internal/backend/config/config.yml`

To use the translation feature with the LLMs from Google AI Studio, a free API key can be obtained
from [Google AI Studio](https://aistudio.google.com/). ⁠ Add this API key to the config file
`language-decoder/backend/config/config.yml` or `LanguageDecoder/_internal/backend/config/config.yml` respectively.

```
api_key: '*'
```

### Known issues

Windows Security may block the desktop application. Workaround: Run `unblock.bat` in application root!

### Credits

[Nicegui](https://nicegui.io/) for the grafical user interface\
[FPDF2](https://github.com/py-pdf/fpdf2/) for the pdf creation\
[TextStudio](https://www.textstudio.com/) for the application icon
