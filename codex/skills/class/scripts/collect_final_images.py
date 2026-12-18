#!/usr/bin/env python3
"""섹션별 최종 수업 이미지를 00_전체이미지 폴더에 복사하고 검증한다."""

import argparse
import hashlib
import re
import shutil
from pathlib import Path


IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg"}
SECTION_DIR_PATTERN = re.compile(r"^\d{2}_.+")
SLIDE_NUMBER_PATTERN = re.compile(r"^(\d{2,3})_")
EXCLUDED_NAME_PARTS = ("미리보기", "preview", "thumbnail", "contact_sheet")


def file_hash(path):
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def collect_sources(root, output_name):
    records = []
    for section_dir in sorted(root.iterdir(), key=lambda path: path.name):
        if (
            not section_dir.is_dir()
            or section_dir.name == output_name
            or not SECTION_DIR_PATTERN.fullmatch(section_dir.name)
        ):
            continue

        for image in sorted(section_dir.iterdir(), key=lambda path: path.name):
            if not image.is_file() or image.suffix.lower() not in IMAGE_SUFFIXES:
                continue
            if any(part.lower() in image.name.lower() for part in EXCLUDED_NAME_PARTS):
                continue
            match = SLIDE_NUMBER_PATTERN.match(image.name)
            if not match:
                raise ValueError(f"슬라이드 번호로 시작하지 않는 파일입니다: {image}")
            records.append((int(match.group(1)), image))

    records.sort(key=lambda item: (item[0], item[1].name))
    return records


def validate_sources(records, expected_count):
    if not records:
        raise ValueError("섹션 폴더에서 최종 수업 이미지를 찾지 못했습니다.")

    numbers = [number for number, _ in records]
    duplicates = sorted({number for number in numbers if numbers.count(number) > 1})
    if duplicates:
        raise ValueError(f"중복된 슬라이드 번호가 있습니다: {duplicates}")

    expected_numbers = list(range(1, expected_count + 1))
    if numbers != expected_numbers:
        missing = sorted(set(expected_numbers) - set(numbers))
        extra = sorted(set(numbers) - set(expected_numbers))
        raise ValueError(f"슬라이드 번호가 연속적이지 않습니다. 누락={missing}, 범위 밖={extra}")

    names = [path.name for _, path in records]
    if len(names) != len(set(names)):
        raise ValueError("서로 다른 섹션에 같은 파일명이 있습니다.")


def sync_output(root, output_name, records):
    target = (root / output_name).resolve()
    if target.parent != root or target.name != output_name:
        raise ValueError("전체 이미지 폴더는 결과물 루트 바로 아래에만 만들 수 있습니다.")

    target.mkdir(parents=False, exist_ok=True)
    source_names = {path.name for _, path in records}

    for existing in target.iterdir():
        if (
            existing.is_file()
            and existing.suffix.lower() in IMAGE_SUFFIXES
            and existing.name not in source_names
        ):
            existing.unlink()

    for _, source in records:
        destination = target / source.name
        shutil.copy2(source, destination)
        if file_hash(source) != file_hash(destination):
            raise OSError(f"복사 후 파일 검증에 실패했습니다: {source.name}")

    output_images = sorted(
        path.name
        for path in target.iterdir()
        if path.is_file() and path.suffix.lower() in IMAGE_SUFFIXES
    )
    if output_images != sorted(source_names):
        raise ValueError("전체 이미지 폴더의 파일 목록이 섹션별 최종 이미지와 일치하지 않습니다.")

    return target


def main():
    parser = argparse.ArgumentParser(
        description="섹션별 최종 16:9 수업 이미지를 한 폴더로 복사하고 누락·중복을 검사합니다."
    )
    parser.add_argument("--root", required=True, help="수업이미지_최종 결과 폴더")
    parser.add_argument("--expected-count", required=True, type=int, help="최종 슬라이드 수")
    parser.add_argument("--output-name", default="00_전체이미지", help="취합 폴더명")
    args = parser.parse_args()

    root = Path(args.root).resolve()
    if not root.is_dir():
        raise NotADirectoryError(f"결과물 폴더를 찾을 수 없습니다: {root}")
    if args.expected_count < 1:
        raise ValueError("--expected-count는 1 이상이어야 합니다.")
    if Path(args.output_name).name != args.output_name or args.output_name in {".", ".."}:
        raise ValueError("--output-name에는 폴더 이름만 입력하세요.")

    records = collect_sources(root, args.output_name)
    validate_sources(records, args.expected_count)
    target = sync_output(root, args.output_name, records)

    print(f"PASS: {len(records)}개 이미지를 취합했습니다.")
    print(f"폴더: {target}")
    print(f"범위: {records[0][0]:02d}~{records[-1][0]:02d}")


if __name__ == "__main__":
    main()
