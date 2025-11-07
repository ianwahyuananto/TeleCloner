# Contributing to TeleCloner

Thank you for your interest in contributing to TeleCloner! This document provides guidelines and information for contributors.

## Getting Started

### Prerequisites

- Python 3.8+
- FFmpeg (for video compression)
- Telegram API credentials
- Git

### Setup Development Environment

1. **Fork the repository**
   ```bash
   git clone https://github.com/yourusername/telecloner.git
   cd telecloner
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp .env.example .env
   # Edit .env with your credentials
   ```

## Development Guidelines

### Code Style

- Follow PEP 8 style guidelines
- Use type hints for all functions
- Write descriptive docstrings
- Keep functions focused and small
- Use meaningful variable names

### Project Structure

```
telecloner/
├── telecloner/
│   ├── config.py          # Configuration and environment
│   ├── database.py         # Database operations
│   ├── utils.py            # Utility functions
│   ├── progress.py         # Progress tracking
│   ├── video/             # Video processing
│   │   ├── compressor.py   # Video compression
│   │   ├── metadata.py     # Video metadata
│   │   └── thumbnail.py   # Thumbnail extraction
│   ├── handlers/           # Event handlers
│   │   ├── base.py        # Base handler class
│   │   ├── menu.py        # Menu handlers
│   │   ├── download.py    # Download handlers
│   │   ├── bulk.py        # Bulk handlers
│   │   ├── clone.py       # Clone handlers
│   │   └── settings.py    # Settings handlers
│   └── services/           # Business logic
│       ├── download_service.py
│       ├── upload_service.py
│       └── compression_service.py
├── main.py                # Entry point
├── requirements.txt        # Dependencies
├── .env.example          # Environment template
└── README.md             # Project documentation
```

### Adding New Features

1. **Create a feature branch**
   ```bash
   git checkout -b feature/your-feature-name
   ```

2. **Implement your feature**
   - Add appropriate type hints
   - Include error handling
   - Write tests if applicable
   - Update documentation

3. **Test your changes**
   - Run the bot locally
   - Test edge cases
   - Verify existing functionality

4. **Submit a pull request**
   - Provide a clear description
   - Reference related issues
   - Include screenshots if applicable

## Testing

### Running Tests

```bash
python -m pytest tests/
```

### Writing Tests

- Write tests for new functionality
- Use descriptive test names
- Test both success and failure cases
- Mock external dependencies when appropriate

## Documentation

### Code Documentation

- Use Google-style docstrings
- Include parameter types and return types
- Provide usage examples for complex functions

### README Updates

- Update installation instructions if needed
- Document new features
- Update configuration options

## Submitting Changes

### Commit Messages

Use clear and descriptive commit messages:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation changes
- `style`: Code style changes
- `refactor`: Code refactoring
- `test`: Test changes
- `chore`: Maintenance tasks

Examples:
```
feat(download): add batch download progress tracking

fix(compression): handle invalid video metadata gracefully

docs(readme): update installation instructions
```

### Pull Request Process

1. Ensure your branch is up to date
   ```bash
   git checkout main
   git pull upstream main
   git checkout feature/your-feature-name
   git rebase main
   ```

2. Create a pull request
   - Use a descriptive title
   - Fill out the PR template
   - Link to relevant issues

3. Address review feedback
   - Respond to comments promptly
   - Make requested changes
   - Keep the PR updated

## Code Review Guidelines

### Reviewing Pull Requests

- Check for code style consistency
- Verify functionality
- Test the changes if possible
- Provide constructive feedback

### Getting Reviews

- Request reviews from maintainers
- Be patient for responses
- Address feedback promptly

## Bug Reports

### Reporting Issues

1. Check existing issues first
2. Use the issue template
3. Provide detailed information:
   - Python version
   - Operating system
   - Error messages
   - Steps to reproduce
   - Expected vs actual behavior

## Security

### Reporting Security Issues

- Do not report security issues publicly
- Send details to: security@telecloner.dev
- Include steps to reproduce
- Wait for confirmation before disclosing

## Community

### Code of Conduct

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Follow Telegram's Terms of Service

### Getting Help

- Check the documentation
- Search existing issues
- Ask questions in discussions
- Join our Telegram group

## Release Process

### Versioning

We follow Semantic Versioning:
- `MAJOR.MINOR.PATCH`
- `MAJOR`: Breaking changes
- `MINOR`: New features
- `PATCH`: Bug fixes

### Release Checklist

- [ ] All tests pass
- [ ] Documentation updated
- [ ] Version number updated
- [ ] Changelog updated
- [ ] Tagged correctly

Thank you for contributing to TeleCloner! 🎉