# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-01-23

### Added

- **Store: Infinite scroll** — replaces pagination; automatically loads more games as you scroll down
- **Store: Advanced filters panel** (collapsible)
  - Price range sliders (min/max in dollars)
  - Release date range pickers with calendar popup
  - Category chips with searchable dropdown
  - Genre chips with searchable dropdown
  - Minimum recommendations filter
  - Sort dropdown (title, price, developer, release date, recommendations)
  - Order dropdown (ascending/descending)
- **Store: Table view** with sortable columns (Title, Price, Developer)
- **Library: Table view** with columns (Title, Developer, Release Date)
- Completer dropdowns show all options when input is empty or focused
- DB-level sorting — sort order applies to entire filtered dataset

### Changed

- Store now uses `QTableWidget` instead of `QListWidget`
- Library now uses `QTableWidget` instead of `QListWidget`
- Removed pagination buttons in favor of infinite scroll
- Improved dark theme styling for completer popup (visible text/background)

### Fixed

- Category/genre values with semicolon separators now parsed correctly
- Completer popup visibility on dark theme

## [0.1.0] - 2026-01-19

### Added

- Initial release
- User authentication (login/register)
- Store page with game browsing and search
- Library page showing purchased games
- Creator page for adding/editing games
- SQLite database with SQLAlchemy ORM
- Steam dataset loader script
- Dark minimalist UI theme
- SQL query viewer for debugging
