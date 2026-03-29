# ContactBook 📒

A modern, animated Contact Book desktop application built with Python and CustomTkinter.

## Features

- 🌙 Dark / ☀️ Light theme with neon accents
- 🗂️ Sidebar navigation (Dashboard, Contacts, Favorites, Settings)
- 🃏 Card-based contact display with animations
- 🔍 Live search (updates as you type)
- ⭐ Favorite contacts with visual highlight
- 🏷️ Contact categories with colored tags
- 🔤 Initial-based avatar circles with unique colors
- ✎ Add, Edit, Delete contacts via modal dialog
- 📤 Export contacts as CSV or JSON
- 💾 Auto-save to JSON (local file)

## Requirements

- Python 3.10+
- customtkinter

## Installation

```bash
# 1. Clone or download the project
cd contact_book

# 2. (Recommended) Create a virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependencies
pip install -r requirements.txt
```

## Running the App

```bash
# From the contact_book directory:
python main.py

# Or from the parent directory:
python -m contact_book.main
```

## Project Structure

```
contact_book/
├── main.py                  # Entry point
├── requirements.txt
├── data/
│   └── contacts.json        # Auto-created on first run
├── core/
│   ├── __init__.py
│   ├── contact.py           # Contact dataclass
│   └── manager.py           # CRUD + JSON persistence
└── ui/
    ├── __init__.py
    ├── theme.py             # Dark/Light color palettes + fonts
    ├── widgets.py           # HoverButton, AvatarCanvas, SearchBar, etc.
    ├── card.py              # ContactCard widget
    ├── sidebar.py           # Sidebar navigation
    ├── modal.py             # Add/Edit modal dialog
    ├── views.py             # Dashboard, Contacts, Favorites, Settings views
    └── app.py               # Main App class (orchestrator)
```

## Architecture

- **`Contact`** — dataclass with computed properties (initials, avatar color, category color)
- **`ContactManager`** — handles all CRUD operations and JSON persistence with observer pattern
- **`App`** — root `CTk` window; owns all views and orchestrates navigation + theming
- Views (`DashboardView`, `ContactsView`, `FavoritesView`, `SettingsView`) — independent, subscribe to manager for updates
- Animations via `widget.after()` for slide-in and hover transitions
