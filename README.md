# Fallacy Detector

A Python CLI tool that analyzes text for logical fallacies.

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)

## Features

- Detects common logical fallacies in text
- Annotates text with inline markers
- Provides explanations and a summary table
- Supports multiple analysis modes

## Installation

```bash
pip install -r requirements.txt
```

## Usage

```bash
python fallacy_detector.py <input_file>
```

Or from stdin:

```bash
echo "Your text here" | python fallacy_detector.py -
```

## Supported Fallacies

- Ad hominem
- Straw man
- Appeal to authority
- Appeal to emotion
- False dichotomy
- Slippery slope
- Red herring
- Circular reasoning
- Hasty generalization
- Tu quoque (whataboutism)
- Moving the goalposts
- Bandwagon/appeal to popularity
- False equivalence
- Cherry picking
- Non sequitur

## Output

The tool outputs:
1. Annotated text with inline markers `[FALLACY: type]`
2. A summary table with fallacy type, location, and explanation
