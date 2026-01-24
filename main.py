from pathlib import Path

from engine.engine_v1 import process_file

INPUT_DIR = Path("input_file")
OUTPUT_DIR = Path("output_file")


def main():
    for docx_path in INPUT_DIR.glob("*.docx"):
        output_path = OUTPUT_DIR / docx_path.with_suffix(".json").name
        process_file(docx_path, output_path)
        print(f"✅ Сохранено в: {output_path}")


if __name__ == "__main__":
    main()


