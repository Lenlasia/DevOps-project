# Changelog

Формат: [Keep a Changelog](https://keepachangelog.com/ru/1.1.0/), версии: [SemVer](https://semver.org/lang/ru/).

## [Unreleased]

## [1.0.1] - 2026-12-16
### Changed
- Заголовок сервиса в Swagger.

## [1.0.0] - 2026-12-10
### Added
- REST-сервис над моделью Iris: `/health`, `/predict`, `/model/info`, `/metrics`.
- CI на GitHub Actions (ruff, pytest, сборка Docker-образа).
- Docker-образ и docker-compose.
- Публикация версионированного образа в GHCR по тегу.