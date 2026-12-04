main - v1에서 상시 업데이트 중...

# AutoClicker for macOS

![Python](https://img.shields.io/badge/Python-3.11-3776AB?logo=python&logoColor=white)
![macOS](https://img.shields.io/badge/macOS-000000?logo=apple&logoColor=white)
![GitHub Actions](https://img.shields.io/badge/GitHub%20Actions-2088FF?logo=githubactions&logoColor=white)
![AWS S3](https://img.shields.io/badge/Amazon%20S3-569A31?logo=amazons3&logoColor=white)

## 📌 Overview

서버 시간 또는 기기 시간을 기준으로 지정된 시각에 마우스 클릭을 수행하는 macOS 전용 오토클릭 프로그램.

## ✨ Features

- 외부 서버 시간 조회 및 동기화
- 서버 시간 / 기기 시간 모드 지원
- 클릭 좌표, 예약 시간 및 클릭 횟수 설정
- 지정된 시각에 자동 반복 클릭
- GUI 기반 사용자 인터페이스
- Apple Silicon 및 Intel 아키텍처 대응

## 🛠 Tech Stack

| Category | Technology |
|---|---|
| Language | Python |
| Mouse Control | Quartz, pynput |
| HTTP | Requests |
| Build | PyInstaller |
| CI/CD | GitHub Actions |
| Distribution | AWS S3 |

## 📦 Installation

| Architecture | File |
|---|---|
| Apple Silicon | `AutoClicker-arm64.dmg` |
| Intel | `AutoClicker-x86_64.dmg` |
| Universal | `AutoClicker-Universal.dmg` |

1. 기기에 맞는 DMG 파일 다운로드
2. AutoClicker 앱을 응용 프로그램 폴더로 이동
3. 시스템 설정 → 개인정보 보호 및 보안 → 손쉬운 사용 권한 허용

## 🚀 Usage

1. 서버 시간 또는 기기 시간 모드 선택
2. 클릭 좌표 설정
3. 예약 시간 및 클릭 횟수 입력
4. 클릭 예약 버튼 선택

## 🔄 Build & Distribution

- GitHub Actions 기반 빌드 및 패키징 자동화
- ARM64, x86_64, Universal 아키텍처별 빌드
- PyInstaller를 활용한 macOS 애플리케이션 패키징
- DMG 및 ZIP 배포 파일 생성
- AWS S3 기반 배포 파일 제공

## 💻 Local Execution

    pip install pynput requests pyinstaller
    python3 main.py
