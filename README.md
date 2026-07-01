# Audio Books Generator

Convert readable PDF text into spoken audio using the voices installed on Windows.

## Setup

```powershell
python -m pip install -r requirements.txt
```

## Usage

Play a PDF aloud:

```powershell
python main.py "C:\path\to\book.pdf"
```

Save the PDF narration to an audio file:

```powershell
python main.py "C:\path\to\book.pdf" --output "output\book.wav"
```

Other useful options:

```powershell
python main.py --list-voices
python main.py "C:\path\to\book.pdf" --start-page 2 --end-page 5 --rate 170
```

If no PDF path is provided, the app opens a file picker.
