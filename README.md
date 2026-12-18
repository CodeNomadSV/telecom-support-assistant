# AI-Powered Telecom Support Assistant

A Persian-language support chatbot prototype for internet bundles, subscriber services, and tariffs. It ships with nine fictional knowledge records and runs locally without any credentials. Enable the optional language-model mode to generate answers from retrieved records.

## Run locally

Requires Python 3.10 or later. Run these commands in the repository folder.

**Windows PowerShell**

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m streamlit run app.py
```

**macOS / Linux**

```bash
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m streamlit run app.py
```

## Try the demo

| Question | Expected source |
| --- | --- |
| بسته ماهانه ۱۰ گیگ چند تومنه؟ | P03 |
| چقدر اینترنت مونده؟ | S01 |
| تعرفه تماس داخلی چقدره؟ | T02 |
| بسته هفتگی و بسته ماهانه چه فرقی دارند؟ | P02, P03 |
| تعرفه تماس رومینگ چقدره؟ | No evidence |

## Enable RAG with an LLM

Set these environment variables in the same terminal before starting Streamlit. Use your provider's OpenAI-compatible API base URL, typically ending in `/v1`, and its exact model ID. The app adds `/chat/completions`. Keep your API key outside Git.

```powershell
$env:TELECOM_LLM_BASE_URL = "https://YOUR-PROVIDER/v1"
$env:TELECOM_LLM_MODEL = "YOUR-MODEL-ID"
$env:TELECOM_LLM_API_KEY = Read-Host "API key" -MaskInput
.\.venv\Scripts\python.exe -m streamlit run app.py
```

`-MaskInput` requires PowerShell 7. On macOS/Linux, export the same three variables. In the Streamlit sidebar, turn on **استفاده از مدل زبانی**. This mode sends your current question and retrieved excerpts to the configured provider.

## How it works

1. Normalize Persian and Arabic characters, digits, and separators.
2. Retrieve matching records from `data/knowledge.json` using curated phrase aliases.
3. In local mode, display the matching excerpts. In LLM mode, pass them to the model and validate returned source IDs.
4. Fall back to the excerpts on timeout or invalid model output. When retrieval finds no match, report insufficient evidence without calling the model.

The demo uses fictional prices and content and has no access to subscriber accounts. Each question is retrieved independently. Phrase matching can miss unseen paraphrases. Citation validation checks source IDs and does not verify each generated claim.

## Tests

```bash
python -m unittest discover -s tests -v
```

Tests cover Persian normalization, service lookup, comparison, unsupported questions, and a mocked LLM response, timeout, and invalid citation.

## Resume bullet

> Built a Persian-language telecom support prototype in Python and Streamlit, combining document retrieval with optional LLM-generated answers, traceable source IDs, and a local fallback.

## انتشار روی GitHub

اگر پروژه را از ZIP گرفته‌اید، فایل را Extract کنید و در پوشه‌ای که `app.py` قرار دارد دستورهای زیر را اجرا کنید. اگر پروژه را از Git bundle کلون کرده‌اید، کامیت اولیه از قبل وجود دارد و فقط به ورود و ساخت مخزن نیاز دارید.

```powershell
git init -b main
git add .
git commit -m "Build Persian telecom support assistant prototype"
gh auth login --web --hostname github.com --git-protocol https
gh repo create telecom-support-assistant --public --source=. --remote=origin --push
```

دستور بالا مخزن را عمومی می‌کند تا بتوانید لینک آن را در رزومه قرار دهید. اگر مخزن را از قبل در سایت ساخته‌اید، URL آن را با `git remote add origin <REPO-URL>` اضافه کنید و `git push -u origin main` را اجرا کنید.
