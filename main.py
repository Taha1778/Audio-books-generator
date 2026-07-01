from __future__ import annotations

import argparse
from pathlib import Path
from tkinter import Tk
from tkinter.filedialog import askopenfilename

import pyttsx3
from pypdf import PdfReader


def choose_pdf() -> Path:
    root = Tk()
    root.withdraw()
    root.update()
    try:
        selected_file = askopenfilename(
            title="Select a PDF",
            filetypes=(("PDF files", "*.pdf"), ("All files", "*.*")),
        )
    finally:
        root.destroy()

    if not selected_file:
        raise SystemExit("No PDF selected.")

    return Path(selected_file)


def extract_text(pdf_path: Path, start_page: int, end_page: int | None) -> str:
    reader = PdfReader(str(pdf_path))
    page_count = len(reader.pages)

    if start_page < 1:
        raise SystemExit("--start-page must be 1 or greater.")

    last_page = end_page or page_count
    if last_page > page_count:
        raise SystemExit(f"--end-page cannot be greater than {page_count}.")
    if start_page > last_page:
        raise SystemExit("--start-page cannot be after --end-page.")

    chunks: list[str] = []
    for page_number in range(start_page - 1, last_page):
        text = reader.pages[page_number].extract_text() or ""
        if text.strip():
            chunks.append(text.strip())

    if not chunks:
        raise SystemExit("No readable text found in the selected page range.")

    return "\n\n".join(chunks)


def configure_engine(rate: int | None, voice: str | None) -> pyttsx3.Engine:
    engine = pyttsx3.init()

    if rate is not None:
        engine.setProperty("rate", rate)

    if voice:
        voices = engine.getProperty("voices")
        matching_voice = next(
            (
                item
                for item in voices
                if voice.lower() in item.id.lower() or voice.lower() in item.name.lower()
            ),
            None,
        )
        if matching_voice is None:
            raise SystemExit(f"No installed voice matched: {voice}")
        engine.setProperty("voice", matching_voice.id)

    return engine


def list_voices() -> None:
    engine = pyttsx3.init()
    for index, voice in enumerate(engine.getProperty("voices"), start=1):
        print(f"{index}. {voice.name} ({voice.id})")


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Read a PDF aloud or save it as an audio file.",
    )
    parser.add_argument(
        "pdf",
        nargs="?",
        type=Path,
        help="Path to the PDF. If omitted, a file picker opens.",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Save speech to an audio file instead of playing it aloud.",
    )
    parser.add_argument("--start-page", type=int, default=1)
    parser.add_argument("--end-page", type=int)
    parser.add_argument("--rate", type=int, help="Speech rate, for example 170.")
    parser.add_argument("--voice", help="Part of an installed voice name or id.")
    parser.add_argument(
        "--list-voices",
        action="store_true",
        help="Show installed text-to-speech voices and exit.",
    )
    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.list_voices:
        list_voices()
        return

    pdf_path = args.pdf or choose_pdf()
    if not pdf_path.exists():
        raise SystemExit(f"PDF not found: {pdf_path}")
    if pdf_path.suffix.lower() != ".pdf":
        raise SystemExit(f"Expected a PDF file, got: {pdf_path}")

    text = extract_text(pdf_path, args.start_page, args.end_page)
    engine = configure_engine(args.rate, args.voice)

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        engine.save_to_file(text, str(args.output))
        engine.runAndWait()
        print(f"Saved audio to {args.output}")
        return

    engine.say(text)
    engine.runAndWait()


if __name__ == "__main__":
    main()
