# Installing AIM.AI V3 on Windows 10/11

## 1. Install Python 3.12

Download the 64-bit installer from python.org. During setup, tick **Add python.exe to
PATH** and keep the **py launcher** option. Check in a new terminal:

```bat
py -3.12 --version
```

## 2. Get the project

Unzip `AIM_AI_V3_Standalone.zip` to a folder such as `C:\Apps\AIM_AI_V3`.

## 3. Run from source

Double-click `run_windows.bat`, or in a terminal in the project folder:

```bat
py -3.12 -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

The first start creates `%APPDATA%\AIM_AI_V3\` with your database and settings.

`opencv-python` in `requirements.txt` is only used by the optional recording review. If
it fails to install you can remove that line; everything else keeps working.

## 4. Build the .exe (optional)

```bat
build_windows.bat
```

This creates a virtual environment, installs requirements, runs the test suite and
builds `dist\AIM_AI_V3\AIM_AI_V3.exe` with PyInstaller. Copy the whole
`dist\AIM_AI_V3` folder anywhere; it does not need Python. Your data stays in
`%APPDATA%\AIM_AI_V3\`, so rebuilding or moving the app never touches it.

Windows SmartScreen may warn about an unsigned executable the first time. That is normal
for self-built apps; choose *More info → Run anyway*, or sign the build with your own
certificate.

## 5. Optional: local AI model (RTX 3080 12 GB)

1. Install Ollama for Windows from ollama.com.
2. In a terminal: `ollama pull llama3.1:8b-instruct-q4_K_M` (≈5 GB, fits fully in 12 GB VRAM).
3. In AIM.AI: **Settings → Local AI coach** → tick *Use a local language model*,
   press *Test connection*, then *Save AI settings*.
4. CPU only: set *GPU layers* to `0` and use a smaller model (3B–4B).

Without a model the coach still analyses your training, builds plans and answers
knowledge questions from the local database.

## 6. Optional: GPU status through PyTorch

The Command Center reads GPU name and VRAM through `nvidia-smi` (installed with the
NVIDIA driver). Installing the CUDA build of PyTorch from pytorch.org also enables the
CUDA check. Neither is required.

## Backups and moving to a new PC

**Settings → Your data**: *Back up database* writes a copy to
`%APPDATA%\AIM_AI_V3\backups\`. *Export to JSON* writes a portable file you can import on
another PC (*merge* adds to existing data; *replace* swaps it after making a backup).

## Uninstall

Delete the program folder. To also remove your data, delete `%APPDATA%\AIM_AI_V3\`.
